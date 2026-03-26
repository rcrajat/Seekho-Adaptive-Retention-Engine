# Seekho Adaptive Retention Engine

An AI-powered learning retention system that uses the **Feynman Technique**, **Spaced Repetition**, **Concept Knowledge Graphs**, **RAG-grounded evaluation**, and **MCP-based Email Notifications** to help learners truly understand — not just watch — educational videos.

## The Problem

Seekho users consume short educational videos quickly, but forget key concepts soon after watching. There's no mechanism to verify understanding, correct misconceptions, schedule reviews at the right time, or guide what to learn next.

## Our Solution

Instead of passive quizzes, we make the learner **teach an AI intern** what they just learned. The AI detects gaps, provides guidance, tracks mastery across concepts, schedules spaced-repetition reviews, and sends email reminders at the optimal forgetting-curve interval.

### Four AI Systems Working as One

```
Watch Video
    |
    v
Knowledge Graph extracts concepts + prerequisites
    |
    v
RAG indexes transcript into vector store (ChromaDB)
    |
    v
Feynman Engine: "Teach me what you just learned"
    |
    v
RAG retrieves relevant transcript chunks as ground truth
    |
    v
AI scores understanding per concept (Bloom's level)
    |
    v
If score < 50%: AI teaches the correct concept with guidance
    |
    v
Scores flow back into Knowledge Graph (mastery 0 → 1)
    |
    v
Spaced Repetition schedules reviews using FSRS algorithm
    |
    v
MCP Email Server sends review challenge + session summary emails
    |
    v
Learner receives email → clicks link → completes review challenge
    |
    v
Gap analysis recommends next video → cycle repeats
```

| Layer | Role | How |
|-------|------|-----|
| **Feynman Engine** | Primary interaction | AI acts as confused intern, learner teaches it. Scores completeness, accuracy, Bloom's level. Provides guidance when score < 50%. |
| **RAG Pipeline** | Ground truth | Transcripts chunked + embedded (all-MiniLM-L6-v2). On each learner response, retrieves 4 most relevant transcript excerpts. Claude evaluates against actual video content, not abstract summaries. |
| **Knowledge Graph** | Intelligence backbone | Concepts extracted per video with prerequisites. Cross-video edges built by Claude. Mastery tracked per concept node (0-1). Powers gap-analysis recommendations. |
| **Spaced Repetition + Email** | Long-term retention | After each session, FSRS algorithm schedules review interventions. MCP email server sends styled HTML review challenges and session summaries via Gmail SMTP. |

## Tech Stack

- **Backend:** Python, FastAPI, SQLite
- **AI:** Claude API (Sonnet) for concept extraction, Feynman dialogue, scoring, guidance, and intervention generation
- **RAG:** ChromaDB + sentence-transformers (all-MiniLM-L6-v2) for transcript retrieval
- **Email:** Gmail SMTP (SSL) with MCP (Model Context Protocol) for email microservice architecture
- **Frontend:** React 18, Vite, react-force-graph-2d for knowledge graph visualization

## Architecture

```
+------------------------------------------------------------------+
|                        React Frontend                             |
|  +----------+  +--------------+  +------------+  +----------+   |
|  |  Video   |  |  Feynman     |  | Dashboard  |  |  Review  |   |
|  |  Library  |  |  Chat UI     |  | + Graph    |  |  Page    |   |
|  +----------+  +--------------+  +------------+  +----------+   |
+----------------------------+------------------------------------+
                              | REST API
+----------------------------+------------------------------------+
|                        FastAPI Backend                           |
|  +--------------+  +-----------+  +----------+  +----------+   |
|  | Concept      |  | Feynman   |  | Review   |  | Recommend|   |
|  | Graph Engine |  | Engine    |  | Engine   |  | Engine   |   |
|  +------+-------+  +-----+-----+  +----+-----+  +----+-----+   |
|         |                |              |              |         |
|    +----+----+     +-----+-----+  +----+-----+   +----+----+   |
|    | Claude  |     | RAG       |  | FSRS     |   | Gap     |   |
|    | API     |     | Pipeline  |  | Scheduler|   | Analysis|   |
|    +---------+     +-----+-----+  +----------+   +---------+   |
|                          |                                       |
|                    +-----+-----+                                 |
|                    | ChromaDB  |                                 |
|                    | (Vectors) |                                 |
|                    +-----------+                                 |
|                                                                  |
|              +-------------+                                     |
|              |   SQLite    |                                     |
|              +-------------+                                     |
+----------------------------+------------------------------------+
                              | MCP stdio (subprocess)
+----------------------------+------------------------------------+
|                   MCP Email Server                               |
|              mcp_email_server.py                                 |
|   Tools: send_review_email, send_session_summary_email           |
|                      |                                           |
|              Gmail SMTP (port 465 SSL)                           |
+------------------------------------------------------------------+
```

## MCP Email Architecture

Email is implemented as a proper **MCP (Model Context Protocol) microservice**, not a simple function call. This demonstrates real MCP client-server architecture:

```
FastAPI backend (email_service.py)         mcp_email_server.py
        |                                          |
        |  spawns subprocess via stdio             |
        +----------------------------------------->|
        |                                          |
        |  MCP initialize handshake                |
        |<---------------------------------------->|
        |                                          |
        |  call_tool("send_review_email", {...})   |
        +----------------------------------------->|
        |                                          |  Gmail SMTP
        |                                          +------------>
        |  SUCCESS / ERROR result                  |
        |<-----------------------------------------+
```

**Two MCP tools exposed:**
- `send_review_email` — styled HTML email with concept challenge question, review link button, and spaced-repetition framing
- `send_session_summary_email` — session completion summary with per-concept mastery scores

## Spaced Repetition System

After a Feynman session completes, the system automatically schedules review interventions using the **FSRS (Free Spaced Repetition Scheduler)** algorithm:

1. Each concept gets a review scheduled based on its mastery score
2. Low-mastery concepts are reviewed sooner (hours); high-mastery later (days)
3. A review challenge is immediately generated and emailed
4. The learner clicks the link in the email, answers the challenge, and gets scored
5. Mastery score updates and the next review is rescheduled

**Email types sent:**
| Email | Trigger | Content |
|-------|---------|---------|
| Session Summary | Feynman session completes | Overall mastery %, per-concept scores |
| Review Challenge | Session ends / review due | Challenge question, hint, review link button |

## How RAG Is Used (Not Cosmetic)

RAG is not a bolted-on feature. It solves a specific problem:

**Without RAG:** Claude evaluates learner answers against a short list of pre-extracted key_points. Guidance is generated from Claude's general knowledge, which may differ from what the video actually taught.

**With RAG:** When a learner responds, their answer + concept name are embedded and used to retrieve the 4 most relevant transcript chunks from ChromaDB. These chunks are passed to Claude as "ground truth" context. Scoring checks against what the video actually said. Guidance references specific video content.

This prevents hallucination in guidance and makes scoring more accurate.

## Demo Flow

1. Open the app, see 4 business/marketing video cards
2. Click a video, read the transcript, click **"Mark as Watched"**
3. Click **"Start Feynman Session"** (extracts concepts + indexes transcript into ChromaDB)
4. AI intern asks you to explain concepts — teach it what you learned
5. After each answer: see Score Card (mastery %, Bloom's level, gaps)
6. If score < 50%: AI provides guidance grounded in video content, then re-probes
7. Session completes → **session summary email** sent to configured inbox
8. Spaced repetition reviews scheduled → **review challenge email** sent immediately
9. Dashboard shows: Knowledge Graph (colored by mastery), Recommendations, Mastery bars
10. Recommendations suggest next video based on weak concepts
11. Click the review link in the email → answer the challenge → mastery updates

## Setup

### Prerequisites
- Python 3.10+
- Node.js 18+
- Anthropic API key
- Gmail account with an [App Password](https://myaccount.google.com/apppasswords) (2FA must be enabled)

### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Create a `.env` file in the `backend/` directory:
```env
ANTHROPIC_API_KEY=sk-ant-...
GMAIL_ADDRESS=your-gmail@gmail.com
GMAIL_APP_PASSWORD=xxxx-xxxx-xxxx-xxxx
NOTIFICATION_EMAIL=recipient@example.com
APP_URL=http://localhost:5173
```

```bash
uvicorn main:app --port 8000 --reload
```

### Frontend
```bash
cd frontend
npm install --legacy-peer-deps
npm run dev
```

Open http://localhost:5173/

> **Note:** `GMAIL_APP_PASSWORD` must be a Gmail App Password, not your regular Gmail password. Generate one at myaccount.google.com → Security → App Passwords.

## Key Metrics Tracked

| Metric | How Measured | Shows |
|--------|-------------|-------|
| Concept Mastery Score | Feynman session scoring (0-1) | Understanding depth |
| Bloom's Level Reached | AI assessment per concept | Learning progression |
| Knowledge Graph Coverage | % of concept nodes with mastery > 0.5 | Breadth of learning |
| Guidance Rate | % of concepts where guidance was needed | Retention gaps |
| Review Completion Rate | Reviews completed vs scheduled | Long-term retention effort |
| Session Completion | Videos watched + sessions completed | Engagement |

## Scalability: POC vs Production

In this POC, we assume all videos are related (4 business/marketing videos with natural prerequisite chains). In a production system with 10,000+ videos across diverse topics, the following changes would be required:

### 1. Topic Clustering
Videos must be grouped into domains (Marketing, Programming, Finance, etc.). Concept graphs should be built **within clusters**, not globally. A marketing concept should never link to a Python concept. This can be done by:
- Embedding video titles + transcripts and clustering with k-means/HDBSCAN
- Or using Claude to classify videos into predefined topic taxonomies

### 2. User Interest Profiling
With thousands of videos, "recommend the foundational video" is meaningless without knowing what the user wants to learn. The system needs:
- Onboarding: "What topics interest you?" selection
- Implicit inference: after 2-3 videos, detect the user's topic cluster
- Interest vectors that evolve as the user explores new domains

### 3. Scalable Cross-Video Edge Building
Currently, all concepts are sent to Claude in one prompt to identify prerequisites. At scale (50,000+ concepts), this is impossible. Instead:
- Use **vector similarity** between concept embeddings to find candidate relationships (fast, O(n log n) with ANN)
- Only send nearby/similar concepts to Claude for confirmation (expensive but targeted)
- Build edges incrementally — when a new video is added, only find edges to existing nearby concepts

### 4. Concept Deduplication
The same concept (e.g., "SEO Basics") may appear across 50 different videos. The system needs:
- Semantic deduplication: embed concept names + descriptions, cluster near-duplicates
- Merge into canonical concept nodes linked to multiple videos
- This dramatically reduces graph complexity and improves recommendation accuracy

### 5. Collaborative Filtering
Beyond concept-graph-based recommendations, add behavioral signals:
- "Users who improved on Concept X after watching Video Y also benefited from Video Z"
- Blend content-based (concept graph) + collaborative (user behavior) signals
- Requires a larger user base to be effective (cold start for the system itself)

### 6. Async Processing
Concept extraction, transcript indexing, edge building, and email sending should move to background job queues (Celery/Redis) instead of blocking API calls. Users shouldn't wait 10+ seconds for Claude to extract concepts.

### What Scales Well Already
- **Feynman Engine**: Only needs current video's transcript + concepts. No cross-video dependency.
- **RAG Pipeline**: ChromaDB + vector search scales to millions of documents. Filter by video_id keeps queries fast.
- **Scoring + Guidance**: Per-concept, per-session. No global state needed.
- **Mastery Tracking**: Simple per-learner, per-concept rows in database. Standard DB scaling.
- **MCP Email Server**: Stateless subprocess — can be replaced with any email provider without touching application logic.
- **Spaced Repetition**: FSRS is per-learner, per-concept. Trivially parallelizable.

## Project Structure

```
seekho-retention-engine/
├── backend/
│   ├── main.py                      # FastAPI app + CORS + router registration
│   ├── database.py                  # SQLite setup + schema
│   ├── models.py                    # Pydantic request/response schemas
│   ├── seed_data.py                 # 4 video transcripts (seeded on startup)
│   ├── mcp_email_server.py          # MCP server: Gmail SMTP email tools
│   ├── routers/
│   │   ├── videos.py                # Video CRUD + concept extraction trigger
│   │   ├── feynman.py               # Feynman session: start, respond, complete
│   │   ├── reviews.py               # Spaced repetition: due reviews, challenges
│   │   ├── knowledge.py             # Learner knowledge state + dashboard data
│   │   └── recommendations.py       # Gap-analysis recommendations + graph edges
│   ├── services/
│   │   ├── concept_extractor.py     # Claude: transcript → concept graph
│   │   ├── feynman_engine.py        # Claude: teach-back dialogue + scoring
│   │   ├── rag.py                   # ChromaDB: chunk, embed, retrieve
│   │   ├── recommender.py           # Gap analysis + cross-video edges
│   │   ├── forgetting_curve.py      # FSRS spaced repetition scheduling
│   │   ├── intervention_gen.py      # Claude: generate + score review challenges
│   │   └── email_service.py         # MCP client: spawns mcp_email_server subprocess
│   └── prompts/
│       ├── concept_extraction.py    # Prompt: transcript → concept JSON
│       ├── feynman_dialogue.py      # Prompt: Feynman follow-up + scoring
│       └── intervention.py          # Prompt: review challenge generation + scoring
├── frontend/
│   ├── src/
│   │   ├── App.jsx                  # Router + NavBar
│   │   ├── pages/
│   │   │   ├── Home.jsx             # Video library + recommendations
│   │   │   ├── VideoWatch.jsx       # Transcript viewer + start session
│   │   │   ├── FeynmanChat.jsx      # Chat UI + score cards + guidance
│   │   │   ├── ReviewPage.jsx       # Spaced repetition challenge UI
│   │   │   └── Dashboard.jsx        # Knowledge graph + mastery + sessions
│   │   ├── components/
│   │   │   ├── KnowledgeGraph.jsx   # Force-directed graph visualization
│   │   │   └── RecommendationList.jsx # Ranked video recommendations
│   │   └── api/
│   │       └── client.js            # Axios API wrapper for all endpoints
│   └── vite.config.js
└── README.md
```
