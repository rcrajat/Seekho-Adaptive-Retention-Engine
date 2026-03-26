from pydantic import BaseModel
from typing import Optional


class VideoOut(BaseModel):
    id: int
    title: str
    topic: str
    youtube_id: Optional[str] = None
    transcript: str
    concept_graph_json: Optional[str] = None
    has_concepts: bool = False
    watched: bool = False


class ConceptOut(BaseModel):
    id: int
    video_id: int
    name: str
    description: str
    bloom_level: str
    key_points: list[str] = []


class FeynmanStartRequest(BaseModel):
    learner_id: int = 1
    video_id: int


class FeynmanRespondRequest(BaseModel):
    session_id: int
    learner_message: str


class FeynmanTurn(BaseModel):
    role: str  # "ai" or "learner"
    message: str
    concept: Optional[str] = None
    score: Optional[float] = None
    guidance_given: bool = False


class FeynmanSessionOut(BaseModel):
    id: int
    learner_id: int
    video_id: int
    status: str
    current_concept: Optional[str] = None
    turns: list[dict]
    concept_scores: dict
    ai_message: Optional[str] = None


class ConceptScore(BaseModel):
    concept_name: str
    mastery_score: float
    bloom_level: str
    gaps: list[str] = []
    guidance_given: bool = False


class WatchVideoRequest(BaseModel):
    learner_id: int = 1
    video_id: int
