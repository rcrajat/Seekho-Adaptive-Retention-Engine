import json
from fastapi import APIRouter, HTTPException
from database import get_db
from models import VideoOut, WatchVideoRequest
from services.concept_extractor import extract_concepts
from services.rag import index_video_transcript

router = APIRouter(prefix="/api/videos", tags=["videos"])


@router.get("")
def list_videos(learner_id: int = 1):
    conn = get_db()
    videos = conn.execute("SELECT * FROM videos ORDER BY id").fetchall()

    result = []
    for v in videos:
        watched = conn.execute(
            "SELECT completed FROM watch_history WHERE learner_id = ? AND video_id = ? ORDER BY watched_at DESC LIMIT 1",
            (learner_id, v["id"]),
        ).fetchone()

        concept_count = conn.execute(
            "SELECT COUNT(*) as cnt FROM concepts WHERE video_id = ?", (v["id"],)
        ).fetchone()["cnt"]

        result.append({
            "id": v["id"],
            "title": v["title"],
            "topic": v["topic"],
            "youtube_id": v["youtube_id"],
            "has_concepts": v["concept_graph_json"] is not None,
            "concept_count": concept_count,
            "watched": bool(watched and watched["completed"]),
        })

    conn.close()
    return result


@router.get("/{video_id}")
def get_video(video_id: int, learner_id: int = 1):
    conn = get_db()
    video = conn.execute("SELECT * FROM videos WHERE id = ?", (video_id,)).fetchone()
    if not video:
        conn.close()
        raise HTTPException(status_code=404, detail="Video not found")

    concepts = conn.execute(
        "SELECT * FROM concepts WHERE video_id = ?", (video_id,)
    ).fetchall()

    watched = conn.execute(
        "SELECT completed FROM watch_history WHERE learner_id = ? AND video_id = ? ORDER BY watched_at DESC LIMIT 1",
        (learner_id, video_id),
    ).fetchone()

    # Get learner mastery for each concept
    concept_list = []
    for c in concepts:
        state = conn.execute(
            "SELECT mastery_score, bloom_level_reached FROM learner_concept_state WHERE learner_id = ? AND concept_id = ?",
            (learner_id, c["id"]),
        ).fetchone()

        concept_list.append({
            "id": c["id"],
            "name": c["name"],
            "description": c["description"],
            "bloom_level": c["bloom_level"],
            "key_points": json.loads(c["key_points_json"]) if c["key_points_json"] else [],
            "mastery_score": state["mastery_score"] if state else 0.0,
            "bloom_level_reached": state["bloom_level_reached"] if state else "none",
        })

    conn.close()
    return {
        "id": video["id"],
        "title": video["title"],
        "topic": video["topic"],
        "youtube_id": video["youtube_id"],
        "transcript": video["transcript"],
        "concepts": concept_list,
        "watched": bool(watched and watched["completed"]),
    }


@router.post("/{video_id}/watch")
def mark_watched(video_id: int, req: WatchVideoRequest):
    conn = get_db()
    video = conn.execute("SELECT id FROM videos WHERE id = ?", (video_id,)).fetchone()
    if not video:
        conn.close()
        raise HTTPException(status_code=404, detail="Video not found")

    conn.execute(
        "INSERT INTO watch_history (learner_id, video_id, completed) VALUES (?, ?, 1)",
        (req.learner_id, video_id),
    )
    conn.commit()
    conn.close()
    return {"status": "watched", "video_id": video_id}


@router.post("/{video_id}/extract-concepts")
def extract_video_concepts(video_id: int):
    conn = get_db()
    video = conn.execute("SELECT * FROM videos WHERE id = ?", (video_id,)).fetchone()
    if not video:
        conn.close()
        raise HTTPException(status_code=404, detail="Video not found")

    # Index transcript into vector store (idempotent)
    index_video_transcript(video_id, video["title"], video["topic"], video["transcript"])

    # Check if concepts already extracted
    existing = conn.execute(
        "SELECT COUNT(*) as cnt FROM concepts WHERE video_id = ?", (video_id,)
    ).fetchone()["cnt"]
    if existing > 0:
        conn.close()
        return {"status": "already_extracted", "concept_count": existing}

    # Extract concepts using Claude
    result = extract_concepts(video["title"], video["topic"], video["transcript"])

    concepts = result.get("concepts", [])
    for concept in concepts:
        conn.execute(
            "INSERT INTO concepts (video_id, name, description, bloom_level, key_points_json) VALUES (?, ?, ?, ?, ?)",
            (
                video_id,
                concept["name"],
                concept["description"],
                concept.get("bloom_level", "understand"),
                json.dumps(concept.get("key_points", [])),
            ),
        )

    conn.execute(
        "UPDATE videos SET concept_graph_json = ? WHERE id = ?",
        (json.dumps(result), video_id),
    )
    conn.commit()

    # If multiple videos have concepts, build cross-video edges
    videos_with_concepts = conn.execute(
        "SELECT COUNT(DISTINCT video_id) as cnt FROM concepts"
    ).fetchone()["cnt"]
    conn.close()

    edges_result = None
    if videos_with_concepts >= 2:
        try:
            from services.recommender import build_cross_video_edges
            edges_result = build_cross_video_edges()
        except Exception as e:
            print(f"Edge building failed (non-critical): {e}")

    return {
        "status": "extracted",
        "concept_count": len(concepts),
        "concepts": concepts,
        "edges": edges_result,
    }
