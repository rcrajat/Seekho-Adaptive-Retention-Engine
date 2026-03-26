"""Simplified FSRS (Free Spaced Repetition Scheduler) for forgetting curve tracking."""

from datetime import datetime, timedelta
from database import get_db


def calculate_next_review(mastery_score: float, stability: float, difficulty: float) -> tuple:
    """
    Simplified FSRS scheduling.
    Returns (new_stability, new_difficulty, interval_hours).

    - mastery_score: 0.0 to 1.0 (from Feynman session or review)
    - stability: how strong the memory is (grows with successful reviews)
    - difficulty: how hard this concept is for this learner (0.1 to 0.9)
    """
    # Base interval depends on mastery score
    if mastery_score >= 0.9:
        base_hours = 48     # 2 days
    elif mastery_score >= 0.7:
        base_hours = 24     # 1 day
    elif mastery_score >= 0.5:
        base_hours = 4      # 4 hours
    elif mastery_score >= 0.3:
        base_hours = 0.5    # 30 minutes
    else:
        base_hours = 0.25   # 15 minutes

    # Stability multiplier — grows with each successful review
    interval = base_hours * stability

    # Difficulty adjustment — harder concepts need more frequent review
    interval = interval * (1.1 - difficulty)

    # Update stability: good scores increase it, bad scores decrease it
    if mastery_score >= 0.5:
        new_stability = min(10.0, stability * (1 + 0.4 * mastery_score))
    else:
        new_stability = max(0.5, stability * 0.8)

    # Update difficulty: good scores make it easier, bad scores make it harder
    new_difficulty = max(0.1, min(0.9, difficulty - 0.1 * (mastery_score - 0.5)))

    return new_stability, new_difficulty, max(0.25, interval)


def schedule_reviews_after_session(learner_id: int, concept_scores: dict, video_id: int):
    """
    After a Feynman session completes, schedule review interventions
    for each concept based on the learner's mastery scores.
    """
    conn = get_db()

    # Get concept IDs for this video
    concepts = conn.execute(
        "SELECT id, name FROM concepts WHERE video_id = ?", (video_id,)
    ).fetchall()

    concept_map = {c["name"]: c["id"] for c in concepts}

    scheduled = []

    for concept_name, score_data in concept_scores.items():
        concept_id = concept_map.get(concept_name)
        if not concept_id:
            continue

        mastery = score_data.get("mastery_score", 0.0)

        # Get current stability/difficulty from learner_concept_state
        state = conn.execute(
            "SELECT stability, difficulty FROM learner_concept_state WHERE learner_id = ? AND concept_id = ?",
            (learner_id, concept_id),
        ).fetchone()

        stability = state["stability"] if state else 1.0
        difficulty = state["difficulty"] if state else 0.5

        # Calculate next review
        new_stability, new_difficulty, interval_hours = calculate_next_review(
            mastery, stability, difficulty
        )

        now = datetime.now()
        next_review = now + timedelta(hours=interval_hours)

        # Update learner_concept_state with FSRS parameters
        conn.execute(
            """UPDATE learner_concept_state
               SET stability = ?, difficulty = ?, last_review = ?, next_review = ?
               WHERE learner_id = ? AND concept_id = ?""",
            (new_stability, new_difficulty, now.isoformat(), next_review.isoformat(),
             learner_id, concept_id),
        )

        # Create intervention record (pending)
        # Pick intervention type based on mastery
        if mastery < 0.3:
            intervention_type = "explain_simple"
        elif mastery < 0.5:
            intervention_type = "scenario"
        elif mastery < 0.7:
            intervention_type = "spot_error"
        else:
            intervention_type = "quick_recall"

        conn.execute(
            """INSERT INTO interventions (learner_id, concept_id, scheduled_at, type, status)
               VALUES (?, ?, ?, ?, 'pending')""",
            (learner_id, concept_id, next_review.isoformat(), intervention_type),
        )

        scheduled.append({
            "concept_name": concept_name,
            "concept_id": concept_id,
            "mastery_score": mastery,
            "next_review": next_review.isoformat(),
            "interval_hours": round(interval_hours, 1),
            "type": intervention_type,
        })

    conn.commit()
    conn.close()

    return scheduled


def update_after_review(learner_id: int, concept_id: int, new_mastery: float):
    """
    After a review/intervention is completed, update FSRS parameters
    and schedule the next review.
    """
    conn = get_db()

    state = conn.execute(
        "SELECT stability, difficulty FROM learner_concept_state WHERE learner_id = ? AND concept_id = ?",
        (learner_id, concept_id),
    ).fetchone()

    stability = state["stability"] if state else 1.0
    difficulty = state["difficulty"] if state else 0.5

    new_stability, new_difficulty, interval_hours = calculate_next_review(
        new_mastery, stability, difficulty
    )

    now = datetime.now()
    next_review = now + timedelta(hours=interval_hours)

    conn.execute(
        """UPDATE learner_concept_state
           SET mastery_score = ?, stability = ?, difficulty = ?,
               last_review = ?, next_review = ?
           WHERE learner_id = ? AND concept_id = ?""",
        (new_mastery, new_stability, new_difficulty,
         now.isoformat(), next_review.isoformat(),
         learner_id, concept_id),
    )

    conn.commit()
    conn.close()

    return {
        "new_mastery": new_mastery,
        "next_review": next_review.isoformat(),
        "interval_hours": round(interval_hours, 1),
        "stability": round(new_stability, 2),
        "difficulty": round(new_difficulty, 2),
    }


def get_due_reviews(learner_id: int) -> list[dict]:
    """Get all reviews that are due or upcoming for a learner."""
    conn = get_db()

    now = datetime.now().isoformat()

    # Get due reviews (scheduled_at <= now, status = pending)
    due = conn.execute(
        """SELECT i.*, c.name as concept_name, c.description as concept_description,
                  c.video_id, v.title as video_title
           FROM interventions i
           JOIN concepts c ON i.concept_id = c.id
           JOIN videos v ON c.video_id = v.id
           WHERE i.learner_id = ? AND i.status = 'pending'
           ORDER BY i.scheduled_at ASC""",
        (learner_id,),
    ).fetchall()

    reviews = []
    for r in due:
        is_due = r["scheduled_at"] <= now
        reviews.append({
            "id": r["id"],
            "concept_id": r["concept_id"],
            "concept_name": r["concept_name"],
            "concept_description": r["concept_description"],
            "video_id": r["video_id"],
            "video_title": r["video_title"],
            "scheduled_at": r["scheduled_at"],
            "type": r["type"],
            "is_due": is_due,
            "content": r["content_json"],
        })

    conn.close()
    return reviews
