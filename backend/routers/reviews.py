"""Review/Intervention endpoints for spaced repetition."""

import json
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from database import get_db
from services.forgetting_curve import get_due_reviews, update_after_review
from services.intervention_gen import generate_intervention, score_intervention_response
from services.email_service import send_review_notification

router = APIRouter(prefix="/api/reviews", tags=["reviews"])


class ReviewResponseRequest(BaseModel):
    learner_response: str


@router.get("/{learner_id}")
def get_reviews(learner_id: int):
    """Get all pending reviews for a learner (due and upcoming)."""
    reviews = get_due_reviews(learner_id)

    due = [r for r in reviews if r["is_due"]]
    upcoming = [r for r in reviews if not r["is_due"]]

    return {
        "due_count": len(due),
        "upcoming_count": len(upcoming),
        "due": due,
        "upcoming": upcoming,
    }


@router.post("/{intervention_id}/generate")
def generate_review_content(intervention_id: int):
    """Generate the micro-challenge content for a pending intervention."""
    conn = get_db()

    intervention = conn.execute(
        """SELECT i.*, c.name as concept_name, c.description as concept_description,
                  c.video_id, v.title as video_title
           FROM interventions i
           JOIN concepts c ON i.concept_id = c.id
           JOIN videos v ON c.video_id = v.id
           WHERE i.id = ?""",
        (intervention_id,),
    ).fetchone()

    if not intervention:
        conn.close()
        raise HTTPException(status_code=404, detail="Intervention not found")

    # If content already generated, send email and return it
    if intervention["content_json"]:
        content = json.loads(intervention["content_json"])
        try:
            learner = conn.execute(
                "SELECT name FROM learners WHERE id = ?", (intervention["learner_id"],)
            ).fetchone()
            learner_name = learner["name"] if learner else "Learner"
            send_review_notification(
                learner_name=learner_name,
                concept_name=intervention["concept_name"],
                challenge_question=content.get("question", "Review this concept"),
                intervention_id=intervention_id,
                video_title=intervention["video_title"],
            )
        except Exception as e:
            print(f"[Email] Non-critical email send failed: {e}")
        conn.close()
        return {
            "intervention_id": intervention_id,
            "concept_name": intervention["concept_name"],
            "video_title": intervention["video_title"],
            "type": intervention["type"],
            "content": content,
        }

    # Get learner's previous gaps for this concept
    state = conn.execute(
        "SELECT mastery_score FROM learner_concept_state WHERE learner_id = ? AND concept_id = ?",
        (intervention["learner_id"], intervention["concept_id"]),
    ).fetchone()

    mastery = state["mastery_score"] if state else 0.5

    # Generate the challenge
    content = generate_intervention(
        concept_name=intervention["concept_name"],
        concept_description=intervention["concept_description"],
        mastery_score=mastery,
        gaps=[],  # Could pull from last session's concept_scores
        intervention_type=intervention["type"],
    )

    # Save generated content
    conn.execute(
        "UPDATE interventions SET content_json = ? WHERE id = ?",
        (json.dumps(content), intervention_id),
    )
    conn.commit()

    # Send email notification via MCP
    try:
        learner = conn.execute(
            "SELECT name FROM learners WHERE id = ?", (intervention["learner_id"],)
        ).fetchone()
        learner_name = learner["name"] if learner else "Learner"

        send_review_notification(
            learner_name=learner_name,
            concept_name=intervention["concept_name"],
            challenge_question=content.get("question", "Review this concept"),
            intervention_id=intervention_id,
            video_title=intervention["video_title"],
        )
    except Exception as e:
        print(f"[Email] Non-critical email send failed: {e}")

    conn.close()

    return {
        "intervention_id": intervention_id,
        "concept_name": intervention["concept_name"],
        "video_title": intervention["video_title"],
        "type": intervention["type"],
        "content": content,
    }


@router.get("/{intervention_id}/detail")
def get_review_detail(intervention_id: int):
    """Get full details of a specific intervention."""
    conn = get_db()

    intervention = conn.execute(
        """SELECT i.*, c.name as concept_name, c.description as concept_description,
                  c.video_id, v.title as video_title
           FROM interventions i
           JOIN concepts c ON i.concept_id = c.id
           JOIN videos v ON c.video_id = v.id
           WHERE i.id = ?""",
        (intervention_id,),
    ).fetchone()

    if not intervention:
        conn.close()
        raise HTTPException(status_code=404, detail="Intervention not found")

    content = json.loads(intervention["content_json"]) if intervention["content_json"] else None

    conn.close()

    return {
        "id": intervention["id"],
        "concept_id": intervention["concept_id"],
        "concept_name": intervention["concept_name"],
        "concept_description": intervention["concept_description"],
        "video_id": intervention["video_id"],
        "video_title": intervention["video_title"],
        "type": intervention["type"],
        "status": intervention["status"],
        "scheduled_at": intervention["scheduled_at"],
        "content": content,
        "score": intervention["score"],
        "completed_at": intervention["completed_at"],
    }


@router.post("/{intervention_id}/complete")
def complete_review(intervention_id: int, req: ReviewResponseRequest):
    """Submit a learner's response to a review challenge and score it."""
    conn = get_db()

    intervention = conn.execute(
        """SELECT i.*, c.name as concept_name, c.description as concept_description
           FROM interventions i
           JOIN concepts c ON i.concept_id = c.id
           WHERE i.id = ?""",
        (intervention_id,),
    ).fetchone()

    if not intervention:
        conn.close()
        raise HTTPException(status_code=404, detail="Intervention not found")

    if intervention["status"] == "completed":
        conn.close()
        raise HTTPException(status_code=400, detail="Review already completed")

    content = json.loads(intervention["content_json"]) if intervention["content_json"] else {}

    # Score the response using Claude
    score_result = score_intervention_response(
        concept_name=intervention["concept_name"],
        concept_description=intervention["concept_description"],
        question=content.get("question", ""),
        expected_answer=content.get("expected_answer", ""),
        learner_response=req.learner_response,
    )

    new_mastery = score_result.get("mastery_score", 0.5)
    feedback = score_result.get("feedback", "Review complete!")

    # Mark intervention as completed
    conn.execute(
        """UPDATE interventions
           SET status = 'completed', response_text = ?, score = ?, completed_at = CURRENT_TIMESTAMP
           WHERE id = ?""",
        (req.learner_response, new_mastery, intervention_id),
    )
    conn.commit()
    conn.close()

    # Update FSRS parameters and schedule next review
    next_review_info = update_after_review(
        learner_id=intervention["learner_id"],
        concept_id=intervention["concept_id"],
        new_mastery=new_mastery,
    )

    return {
        "intervention_id": intervention_id,
        "mastery_score": new_mastery,
        "feedback": feedback,
        "next_review": next_review_info,
    }


@router.post("/{learner_id}/generate-all")
def generate_all_due_reviews(learner_id: int):
    """Generate content for all due interventions and send email notifications."""
    reviews = get_due_reviews(learner_id)
    due = [r for r in reviews if r["is_due"]]

    generated = []
    for review in due:
        if review.get("content"):
            continue  # Already has content
        try:
            result = generate_review_content(review["id"])
            generated.append(result)
        except Exception as e:
            print(f"Failed to generate review {review['id']}: {e}")

    return {
        "generated_count": len(generated),
        "reviews": generated,
    }
