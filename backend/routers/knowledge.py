import json
from fastapi import APIRouter
from database import get_db

router = APIRouter(prefix="/api/learner", tags=["knowledge"])


@router.get("/{learner_id}/knowledge")
def get_knowledge_state(learner_id: int):
    conn = get_db()

    # Get all concepts with learner mastery
    rows = conn.execute(
        """SELECT c.id, c.name, c.description, c.bloom_level, c.video_id, v.title as video_title,
                  COALESCE(lcs.mastery_score, 0.0) as mastery_score,
                  COALESCE(lcs.bloom_level_reached, 'none') as bloom_level_reached
           FROM concepts c
           JOIN videos v ON c.video_id = v.id
           LEFT JOIN learner_concept_state lcs ON lcs.concept_id = c.id AND lcs.learner_id = ?
           ORDER BY c.video_id, c.id""",
        (learner_id,),
    ).fetchall()

    concepts = []
    for r in rows:
        concepts.append({
            "id": r["id"],
            "name": r["name"],
            "description": r["description"],
            "bloom_level": r["bloom_level"],
            "video_id": r["video_id"],
            "video_title": r["video_title"],
            "mastery_score": r["mastery_score"],
            "bloom_level_reached": r["bloom_level_reached"],
        })

    conn.close()
    return {"learner_id": learner_id, "concepts": concepts}


@router.get("/{learner_id}/dashboard")
def get_dashboard(learner_id: int):
    conn = get_db()

    # Overall stats
    total_concepts = conn.execute("SELECT COUNT(*) as cnt FROM concepts").fetchone()["cnt"]
    learned_concepts = conn.execute(
        "SELECT COUNT(*) as cnt FROM learner_concept_state WHERE learner_id = ? AND mastery_score > 0.0",
        (learner_id,),
    ).fetchone()["cnt"]
    mastered_concepts = conn.execute(
        "SELECT COUNT(*) as cnt FROM learner_concept_state WHERE learner_id = ? AND mastery_score >= 0.7",
        (learner_id,),
    ).fetchone()["cnt"]

    avg_mastery = conn.execute(
        "SELECT COALESCE(AVG(mastery_score), 0.0) as avg FROM learner_concept_state WHERE learner_id = ?",
        (learner_id,),
    ).fetchone()["avg"]

    # Videos watched
    videos_watched = conn.execute(
        "SELECT COUNT(DISTINCT video_id) as cnt FROM watch_history WHERE learner_id = ? AND completed = 1",
        (learner_id,),
    ).fetchone()["cnt"]

    total_videos = conn.execute("SELECT COUNT(*) as cnt FROM videos").fetchone()["cnt"]

    # Sessions completed
    sessions_completed = conn.execute(
        "SELECT COUNT(*) as cnt FROM feynman_sessions WHERE learner_id = ? AND status = 'completed'",
        (learner_id,),
    ).fetchone()["cnt"]

    # Concept scores for chart
    concept_scores = conn.execute(
        """SELECT c.name, lcs.mastery_score, lcs.bloom_level_reached
           FROM learner_concept_state lcs
           JOIN concepts c ON c.id = lcs.concept_id
           WHERE lcs.learner_id = ?
           ORDER BY lcs.mastery_score DESC""",
        (learner_id,),
    ).fetchall()

    conn.close()

    return {
        "learner_id": learner_id,
        "total_concepts": total_concepts,
        "learned_concepts": learned_concepts,
        "mastered_concepts": mastered_concepts,
        "average_mastery": round(avg_mastery, 2),
        "videos_watched": videos_watched,
        "total_videos": total_videos,
        "sessions_completed": sessions_completed,
        "concept_scores": [
            {
                "name": r["name"],
                "mastery_score": r["mastery_score"],
                "bloom_level_reached": r["bloom_level_reached"],
            }
            for r in concept_scores
        ],
    }
