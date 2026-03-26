import json
import anthropic
from database import get_db

client = anthropic.Anthropic()

CROSS_LINK_PROMPT = """You are an expert educator. Given these concepts extracted from different videos, identify prerequisite relationships ACROSS videos.

CONCEPTS BY VIDEO:
{concepts_by_video}

For each cross-video relationship, identify where understanding concept A from one video is a prerequisite or strongly related to understanding concept B from another video.

Return ONLY valid JSON:
{{
    "edges": [
        {{
            "from_concept": "Concept Name from Video X",
            "to_concept": "Concept Name from Video Y",
            "relationship": "prerequisite" or "reinforces" or "builds_on"
        }}
    ]
}}

Only include meaningful relationships. Aim for 5-15 edges total."""


def build_cross_video_edges():
    """Use Claude to identify prerequisite relationships across videos."""
    conn = get_db()

    # Get all concepts grouped by video
    videos = conn.execute("SELECT id, title FROM videos").fetchall()
    concepts_by_video = {}
    concept_name_to_id = {}

    for v in videos:
        concepts = conn.execute(
            "SELECT id, name, description FROM concepts WHERE video_id = ?", (v["id"],)
        ).fetchall()
        if concepts:
            concepts_by_video[v["title"]] = [
                {"name": c["name"], "description": c["description"]} for c in concepts
            ]
            for c in concepts:
                concept_name_to_id[c["name"].lower()] = c["id"]

    if len(concepts_by_video) < 2:
        conn.close()
        return {"status": "need_more_videos", "edges_created": 0}

    # Ask Claude to find cross-video relationships
    prompt = CROSS_LINK_PROMPT.format(
        concepts_by_video=json.dumps(concepts_by_video, indent=2)
    )

    message = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1500,
        messages=[{"role": "user", "content": prompt}],
    )

    response_text = message.content[0].text
    try:
        result = json.loads(response_text)
    except json.JSONDecodeError:
        start = response_text.find("{")
        end = response_text.rfind("}") + 1
        if start != -1 and end > start:
            result = json.loads(response_text[start:end])
        else:
            conn.close()
            return {"status": "parse_error", "edges_created": 0}

    # Clear existing cross-video edges and insert new ones
    conn.execute("DELETE FROM concept_edges")
    edges_created = 0

    for edge in result.get("edges", []):
        from_name = edge["from_concept"].lower()
        to_name = edge["to_concept"].lower()
        from_id = concept_name_to_id.get(from_name)
        to_id = concept_name_to_id.get(to_name)

        if from_id and to_id and from_id != to_id:
            conn.execute(
                "INSERT INTO concept_edges (from_concept_id, to_concept_id, relationship) VALUES (?, ?, ?)",
                (from_id, to_id, edge.get("relationship", "prerequisite")),
            )
            edges_created += 1

    conn.commit()
    conn.close()
    return {"status": "ok", "edges_created": edges_created, "edges": result.get("edges", [])}


def get_recommendations(learner_id: int, limit: int = 3):
    """Recommend next videos based on knowledge gap analysis."""
    conn = get_db()

    # Get all videos with concept info
    videos = conn.execute("SELECT * FROM videos ORDER BY id").fetchall()

    # Get watched videos
    watched_ids = set()
    rows = conn.execute(
        "SELECT DISTINCT video_id FROM watch_history WHERE learner_id = ? AND completed = 1",
        (learner_id,),
    ).fetchall()
    for r in rows:
        watched_ids.add(r["video_id"])

    # Get learner's concept mastery
    mastery_map = {}
    states = conn.execute(
        """SELECT c.name, c.video_id, lcs.mastery_score
           FROM learner_concept_state lcs
           JOIN concepts c ON c.id = lcs.concept_id
           WHERE lcs.learner_id = ?""",
        (learner_id,),
    ).fetchall()
    for s in states:
        mastery_map[s["name"].lower()] = {
            "score": s["mastery_score"],
            "video_id": s["video_id"],
        }

    # Get concept edges for prerequisite analysis
    edges = conn.execute(
        """SELECT c1.name as from_name, c1.video_id as from_video,
                  c2.name as to_name, c2.video_id as to_video,
                  ce.relationship
           FROM concept_edges ce
           JOIN concepts c1 ON c1.id = ce.from_concept_id
           JOIN concepts c2 ON c2.id = ce.to_concept_id"""
    ).fetchall()

    recommendations = []

    for video in videos:
        video_concepts = conn.execute(
            "SELECT * FROM concepts WHERE video_id = ?", (video["id"],)
        ).fetchall()

        if not video_concepts:
            continue

        # Calculate scores for this video
        weak_prerequisites = []
        reinforces_weak = []
        avg_mastery = 0.0
        concepts_with_mastery = 0

        for vc in video_concepts:
            m = mastery_map.get(vc["name"].lower())
            if m:
                avg_mastery += m["score"]
                concepts_with_mastery += 1

        if concepts_with_mastery > 0:
            avg_mastery /= concepts_with_mastery

        # Check what weak concepts this video's prerequisites relate to
        for edge in edges:
            if edge["to_video"] == video["id"]:
                # This video depends on from_concept
                from_mastery = mastery_map.get(edge["from_name"].lower(), {}).get("score", 0)
                if from_mastery < 0.5:
                    weak_prerequisites.append({
                        "concept": edge["from_name"],
                        "mastery": from_mastery,
                        "relationship": edge["relationship"],
                    })

            if edge["from_video"] == video["id"]:
                # This video teaches concepts that are prereqs for other weak areas
                to_mastery = mastery_map.get(edge["to_name"].lower(), {}).get("score", 0)
                if to_mastery < 0.5:
                    reinforces_weak.append({
                        "concept": edge["to_name"],
                        "mastery": to_mastery,
                    })

        # Priority scoring
        # Higher = more recommended
        is_watched = video["id"] in watched_ids
        has_session = concepts_with_mastery > 0

        if not is_watched:
            # Unwatched video: recommend if it reinforces weak concepts
            priority = len(reinforces_weak) * 2 + len(video_concepts) * 0.5
            reason_parts = []
            if reinforces_weak:
                weak_names = [w["concept"] for w in reinforces_weak[:2]]
                reason_parts.append(f"reinforces weak concepts: {', '.join(weak_names)}")
            if not reason_parts:
                reason_parts.append("new content to explore")
            reason = "Watch this — " + "; ".join(reason_parts)
        elif has_session and avg_mastery < 0.6:
            # Watched but low mastery: recommend re-practice
            priority = (1 - avg_mastery) * 3
            reason = f"Re-practice — your average mastery is {int(avg_mastery*100)}%"
        else:
            # Watched and decent mastery — low priority
            priority = 0.1
            reason = "Already learned"

        recommendations.append({
            "video_id": video["id"],
            "title": video["title"],
            "topic": video["topic"],
            "is_watched": is_watched,
            "has_session": has_session,
            "avg_mastery": round(avg_mastery, 2),
            "priority": round(priority, 2),
            "reason": reason,
            "weak_prerequisites": weak_prerequisites,
            "reinforces_weak": reinforces_weak,
            "concept_count": len(video_concepts),
        })

    # Sort by priority descending
    recommendations.sort(key=lambda x: x["priority"], reverse=True)

    conn.close()
    return recommendations[:limit]


def get_global_graph(learner_id: int = 1):
    """Return full concept graph with mastery data for visualization."""
    conn = get_db()

    # Get all concepts with mastery
    concepts = conn.execute(
        """SELECT c.id, c.name, c.description, c.bloom_level, c.video_id, v.title as video_title,
                  COALESCE(lcs.mastery_score, 0.0) as mastery_score,
                  COALESCE(lcs.bloom_level_reached, 'none') as bloom_level_reached
           FROM concepts c
           JOIN videos v ON c.video_id = v.id
           LEFT JOIN learner_concept_state lcs ON lcs.concept_id = c.id AND lcs.learner_id = ?
           ORDER BY c.video_id, c.id""",
        (learner_id,),
    ).fetchall()

    # Get edges
    edges = conn.execute(
        """SELECT ce.id, ce.from_concept_id, ce.to_concept_id, ce.relationship,
                  c1.name as from_name, c2.name as to_name
           FROM concept_edges ce
           JOIN concepts c1 ON c1.id = ce.from_concept_id
           JOIN concepts c2 ON c2.id = ce.to_concept_id"""
    ).fetchall()

    nodes = [
        {
            "id": c["id"],
            "name": c["name"],
            "description": c["description"],
            "bloom_level": c["bloom_level"],
            "video_id": c["video_id"],
            "video_title": c["video_title"],
            "mastery_score": c["mastery_score"],
            "bloom_level_reached": c["bloom_level_reached"],
        }
        for c in concepts
    ]

    links = [
        {
            "source": e["from_concept_id"],
            "target": e["to_concept_id"],
            "relationship": e["relationship"],
            "from_name": e["from_name"],
            "to_name": e["to_name"],
        }
        for e in edges
    ]

    conn.close()
    return {"nodes": nodes, "links": links}
