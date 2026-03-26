from fastapi import APIRouter
from services.recommender import get_recommendations, get_global_graph, build_cross_video_edges

router = APIRouter(prefix="/api", tags=["recommendations"])


@router.get("/learner/{learner_id}/recommendations")
def recommendations(learner_id: int, limit: int = 4):
    return get_recommendations(learner_id, limit)


@router.get("/graph/global")
def global_graph(learner_id: int = 1):
    return get_global_graph(learner_id)


@router.post("/graph/build-edges")
def build_edges():
    """Build cross-video concept edges using Claude. Call after extracting concepts for multiple videos."""
    return build_cross_video_edges()
