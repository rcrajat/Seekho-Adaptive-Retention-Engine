import os
import sys
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

# Add backend dir to path for imports
sys.path.insert(0, os.path.dirname(__file__))

load_dotenv()

from database import init_db
from seed_data import seed_videos
from routers import videos, feynman, knowledge, recommendations, reviews

app = FastAPI(
    title="Seekho Adaptive Retention Engine",
    description="AI-powered learning retention system using Feynman Technique",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(videos.router)
app.include_router(feynman.router)
app.include_router(knowledge.router)
app.include_router(recommendations.router)
app.include_router(reviews.router)


@app.on_event("startup")
def startup():
    init_db()
    seed_videos()


@app.get("/api/health")
def health():
    return {"status": "ok", "service": "Seekho Adaptive Retention Engine"}
