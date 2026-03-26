import json
from fastapi import APIRouter, HTTPException
from database import get_db
from models import FeynmanStartRequest, FeynmanRespondRequest
from services.feynman_engine import generate_start_message, generate_next_concept_message, generate_followup, generate_session_summary
from services.rag import retrieve_for_concept
from services.forgetting_curve import schedule_reviews_after_session
from services.email_service import send_session_summary

router = APIRouter(prefix="/api/feynman", tags=["feynman"])


def _get_concepts_for_video(conn, video_id: int) -> list[dict]:
    rows = conn.execute(
        "SELECT * FROM concepts WHERE video_id = ? ORDER BY id", (video_id,)
    ).fetchall()
    return [
        {
            "id": row["id"],
            "name": row["name"],
            "description": row["description"],
            "bloom_level": row["bloom_level"],
            "key_points": json.loads(row["key_points_json"]) if row["key_points_json"] else [],
        }
        for row in rows
    ]


def _build_conversation_text(turns: list[dict]) -> str:
    lines = []
    for turn in turns:
        if turn["role"] == "ai":
            lines.append(f"AI Intern: {turn['message']}")
        elif turn["role"] == "learner":
            lines.append(f"Learner: {turn['message']}")
        elif turn["role"] == "guidance":
            lines.append(f"AI Intern (guidance): {turn['message']}")
        # Skip score_card turns — they're UI-only, not conversation context
    return "\n".join(lines)


@router.post("/start")
def start_session(req: FeynmanStartRequest):
    conn = get_db()

    video = conn.execute("SELECT * FROM videos WHERE id = ?", (req.video_id,)).fetchone()
    if not video:
        conn.close()
        raise HTTPException(status_code=404, detail="Video not found")

    concepts = _get_concepts_for_video(conn, req.video_id)
    if not concepts:
        conn.close()
        raise HTTPException(
            status_code=400,
            detail="No concepts extracted for this video. Extract concepts first.",
        )

    # Generate the opening message for the first concept
    first_concept = concepts[0]
    ai_message = generate_start_message(
        first_concept["name"],
        first_concept["description"],
        first_concept["key_points"],
    )

    turns = [{"role": "ai", "message": ai_message, "concept": first_concept["name"]}]

    # Create session
    cursor = conn.execute(
        "INSERT INTO feynman_sessions (learner_id, video_id, status, current_concept_index, turns_json, concept_scores_json) VALUES (?, ?, 'active', 0, ?, '{}')",
        (req.learner_id, req.video_id, json.dumps(turns)),
    )
    session_id = cursor.lastrowid
    conn.commit()
    conn.close()

    return {
        "session_id": session_id,
        "status": "active",
        "current_concept": first_concept["name"],
        "total_concepts": len(concepts),
        "ai_message": ai_message,
        "turns": turns,
        "concept_scores": {},
    }


@router.post("/respond")
def respond_to_session(req: FeynmanRespondRequest):
    conn = get_db()

    session = conn.execute(
        "SELECT * FROM feynman_sessions WHERE id = ?", (req.session_id,)
    ).fetchone()
    if not session:
        conn.close()
        raise HTTPException(status_code=404, detail="Session not found")

    if session["status"] != "active":
        conn.close()
        raise HTTPException(status_code=400, detail="Session is not active")

    concepts = _get_concepts_for_video(conn, session["video_id"])
    current_index = session["current_concept_index"]
    current_concept = concepts[current_index]

    turns = json.loads(session["turns_json"])
    concept_scores = json.loads(session["concept_scores_json"])

    # Add learner's message to turns
    turns.append({
        "role": "learner",
        "message": req.learner_message,
        "concept": current_concept["name"],
    })

    # RAG: retrieve relevant transcript chunks for this concept + learner's answer
    transcript_context = ""
    try:
        transcript_context = retrieve_for_concept(
            current_concept["name"],
            current_concept["description"],
            req.learner_message,
            video_id=session["video_id"],
            n_results=4,
        )
    except Exception as e:
        print(f"RAG retrieval failed (non-critical): {e}")

    # Get AI follow-up with RAG context
    conversation_text = _build_conversation_text(turns)
    result = generate_followup(
        current_concept["name"],
        current_concept["description"],
        current_concept["key_points"],
        conversation_text,
        req.learner_message,
        transcript_context=transcript_context,
    )

    analysis = result.get("analysis", {})
    guidance_text = result.get("guidance", None)
    followup_question = result.get("followup_question", result.get("response", "Could you tell me more about that?"))
    should_move_on = result.get("should_move_on", False)
    has_guidance = guidance_text is not None and guidance_text.strip() != ""

    # Hard cap: force move-on after 3 learner exchanges on same concept
    MAX_EXCHANGES_PER_CONCEPT = 3
    exchanges_on_concept = sum(
        1 for t in turns if t.get("role") == "learner" and t.get("concept") == current_concept["name"]
    )
    if exchanges_on_concept >= MAX_EXCHANGES_PER_CONCEPT and not should_move_on:
        should_move_on = True

    # Update concept score
    concept_scores[current_concept["name"]] = {
        "mastery_score": analysis.get("mastery_score", 0.0),
        "bloom_level": analysis.get("bloom_level", "remember"),
        "gaps": analysis.get("gaps", []),
        "misconceptions": analysis.get("misconceptions", []),
        "points_covered": analysis.get("points_covered", []),
        "guidance_given": has_guidance,
    }

    # Update learner_concept_state
    conn.execute(
        """INSERT INTO learner_concept_state (learner_id, concept_id, mastery_score, bloom_level_reached)
           VALUES (?, ?, ?, ?)
           ON CONFLICT(learner_id, concept_id)
           DO UPDATE SET mastery_score = ?, bloom_level_reached = ?""",
        (
            session["learner_id"],
            current_concept["id"],
            analysis.get("mastery_score", 0.0),
            analysis.get("bloom_level", "remember"),
            analysis.get("mastery_score", 0.0),
            analysis.get("bloom_level", "remember"),
        ),
    )

    # --- Build structured turns: score_card → guidance (if any) → question ---

    # 1. Score card turn (always added after learner response)
    turns.append({
        "role": "score_card",
        "concept": current_concept["name"],
        "mastery_score": analysis.get("mastery_score", 0.0),
        "bloom_level": analysis.get("bloom_level", "remember"),
        "points_covered": analysis.get("points_covered", []),
        "gaps": analysis.get("gaps", []),
        "misconceptions": analysis.get("misconceptions", []),
    })

    # 2. Guidance turn (only if score < 0.5 and guidance provided)
    if has_guidance:
        turns.append({
            "role": "guidance",
            "message": guidance_text,
            "concept": current_concept["name"],
        })

    session_status = "active"
    next_concept_name = current_concept["name"]

    MAX_CONCEPTS_PER_SESSION = 2  # Change to len(concepts) for production

    if should_move_on:
        next_index = current_index + 1
        if next_index >= min(len(concepts), MAX_CONCEPTS_PER_SESSION):
            # All concepts covered — generate summary and complete session
            video = conn.execute(
                "SELECT title FROM videos WHERE id = ?", (session["video_id"],)
            ).fetchone()

            summary = generate_session_summary(
                video["title"],
                [c["name"] for c in concepts],
                concept_scores,
                conversation_text,
            )

            summary_message = f"Great job! Here's your session summary:\n\n{summary.get('summary', 'Session complete!')}"
            turns.append({"role": "ai", "type": "summary", "message": summary_message, "concept": "summary"})

            session_status = "completed"
            next_concept_name = None

            conn.execute(
                "UPDATE feynman_sessions SET status = 'completed', turns_json = ?, concept_scores_json = ?, completed_at = CURRENT_TIMESTAMP WHERE id = ?",
                (json.dumps(turns), json.dumps(concept_scores), req.session_id),
            )
            conn.commit()
            conn.close()

            # Schedule spaced repetition reviews for all concepts
            scheduled_reviews = []
            try:
                scheduled_reviews = schedule_reviews_after_session(
                    session["learner_id"], concept_scores, session["video_id"]
                )
            except Exception as e:
                print(f"[Review Scheduling] Non-critical error: {e}")

            # Send session summary email + first review challenge email via MCP
            try:
                overall_mastery = summary.get("overall_mastery", 0.5)
                send_session_summary(
                    learner_name="Demo Learner",
                    video_title=video["title"],
                    concept_scores=concept_scores,
                    overall_mastery=overall_mastery,
                )
            except Exception as e:
                print(f"[MCP Email] Summary email non-critical error: {e}")

            # Generate & send the first review challenge email immediately (POC demo)
            try:
                if scheduled_reviews:
                    first_review = scheduled_reviews[0]
                    from services.intervention_gen import generate_intervention
                    from services.email_service import send_review_notification

                    content = generate_intervention(
                        concept_name=first_review["concept_name"],
                        concept_description="",
                        mastery_score=first_review["mastery_score"],
                        gaps=[],
                        intervention_type=first_review["type"],
                    )

                    # Save generated content to DB
                    db = get_db()
                    db.execute(
                        "UPDATE interventions SET content_json = ? WHERE concept_id = ? AND learner_id = ? AND status = 'pending'",
                        (json.dumps(content), first_review["concept_id"], session["learner_id"]),
                    )
                    db.commit()
                    db.close()

                    send_review_notification(
                        learner_name="Demo Learner",
                        concept_name=first_review["concept_name"],
                        challenge_question=content.get("question", "Review this concept"),
                        intervention_id=first_review.get("concept_id", 1),
                        video_title=video["title"],
                    )
            except Exception as e:
                print(f"[MCP Email] Review email non-critical error: {e}")

            return {
                "session_id": req.session_id,
                "status": "completed",
                "current_concept": None,
                "ai_message": summary_message,
                "turns": turns,
                "concept_scores": concept_scores,
                "summary": summary,
                "scheduled_reviews": scheduled_reviews,
            }
        else:
            # Move to next concept
            next_concept = concepts[next_index]
            next_concept_name = next_concept["name"]
            current_index = next_index

            # Add transition message
            turns.append({
                "role": "ai",
                "type": "transition",
                "message": f"Thanks for explaining that! I think I get {current_concept['name']} now.",
                "concept": current_concept["name"],
            })

            # Generate transition question for next concept (no re-introduction)
            followup_question = generate_next_concept_message(
                next_concept["name"],
                next_concept["description"],
                next_concept["key_points"],
            )

    # 3. Follow-up question turn
    turns.append({
        "role": "ai",
        "type": "question",
        "message": followup_question,
        "concept": next_concept_name,
    })

    conn.execute(
        "UPDATE feynman_sessions SET current_concept_index = ?, turns_json = ?, concept_scores_json = ? WHERE id = ?",
        (current_index, json.dumps(turns), json.dumps(concept_scores), req.session_id),
    )
    conn.commit()
    conn.close()

    return {
        "session_id": req.session_id,
        "status": session_status,
        "current_concept": next_concept_name,
        "ai_message": followup_question,
        "turns": turns,
        "concept_scores": concept_scores,
        "analysis": analysis,
    }


@router.get("/sessions/{learner_id}")
def list_sessions(learner_id: int):
    conn = get_db()
    sessions = conn.execute(
        """SELECT fs.*, v.title as video_title
           FROM feynman_sessions fs
           JOIN videos v ON fs.video_id = v.id
           WHERE fs.learner_id = ?
           ORDER BY fs.created_at DESC""",
        (learner_id,),
    ).fetchall()

    result = []
    for s in sessions:
        concept_scores = json.loads(s["concept_scores_json"]) if s["concept_scores_json"] else {}
        avg_score = (
            sum(v.get("mastery_score", 0) for v in concept_scores.values()) / len(concept_scores)
            if concept_scores
            else 0.0
        )
        result.append({
            "id": s["id"],
            "video_id": s["video_id"],
            "video_title": s["video_title"],
            "status": s["status"],
            "concept_scores": concept_scores,
            "average_mastery": round(avg_score, 2),
            "created_at": s["created_at"],
            "completed_at": s["completed_at"],
        })

    conn.close()
    return result


@router.get("/session/{session_id}")
def get_session(session_id: int):
    conn = get_db()
    session = conn.execute(
        """SELECT fs.*, v.title as video_title
           FROM feynman_sessions fs
           JOIN videos v ON fs.video_id = v.id
           WHERE fs.id = ?""",
        (session_id,),
    ).fetchone()

    if not session:
        conn.close()
        raise HTTPException(status_code=404, detail="Session not found")

    concepts = _get_concepts_for_video(conn, session["video_id"])
    current_concept = concepts[session["current_concept_index"]] if session["current_concept_index"] < len(concepts) else None

    conn.close()
    return {
        "id": session["id"],
        "video_id": session["video_id"],
        "video_title": session["video_title"],
        "status": session["status"],
        "current_concept": current_concept["name"] if current_concept else None,
        "total_concepts": len(concepts),
        "current_concept_index": session["current_concept_index"],
        "turns": json.loads(session["turns_json"]),
        "concept_scores": json.loads(session["concept_scores_json"]) if session["concept_scores_json"] else {},
        "created_at": session["created_at"],
        "completed_at": session["completed_at"],
    }
