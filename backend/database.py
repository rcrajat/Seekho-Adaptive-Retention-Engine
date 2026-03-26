import sqlite3
import json
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "seekho.db")


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def init_db():
    conn = get_db()
    cursor = conn.cursor()

    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS videos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            topic TEXT NOT NULL,
            youtube_id TEXT,
            transcript TEXT NOT NULL,
            concept_graph_json TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS concepts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            video_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            description TEXT NOT NULL,
            bloom_level TEXT DEFAULT 'remember',
            key_points_json TEXT,
            FOREIGN KEY (video_id) REFERENCES videos(id)
        );

        CREATE TABLE IF NOT EXISTS concept_edges (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            from_concept_id INTEGER NOT NULL,
            to_concept_id INTEGER NOT NULL,
            relationship TEXT DEFAULT 'prerequisite',
            FOREIGN KEY (from_concept_id) REFERENCES concepts(id),
            FOREIGN KEY (to_concept_id) REFERENCES concepts(id)
        );

        CREATE TABLE IF NOT EXISTS learners (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS learner_concept_state (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            learner_id INTEGER NOT NULL,
            concept_id INTEGER NOT NULL,
            mastery_score REAL DEFAULT 0.0,
            bloom_level_reached TEXT DEFAULT 'none',
            stability REAL DEFAULT 1.0,
            difficulty REAL DEFAULT 0.5,
            last_review TIMESTAMP,
            next_review TIMESTAMP,
            FOREIGN KEY (learner_id) REFERENCES learners(id),
            FOREIGN KEY (concept_id) REFERENCES concepts(id),
            UNIQUE(learner_id, concept_id)
        );

        CREATE TABLE IF NOT EXISTS feynman_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            learner_id INTEGER NOT NULL,
            video_id INTEGER NOT NULL,
            status TEXT DEFAULT 'active',
            current_concept_index INTEGER DEFAULT 0,
            turns_json TEXT DEFAULT '[]',
            concept_scores_json TEXT DEFAULT '{}',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            completed_at TIMESTAMP,
            FOREIGN KEY (learner_id) REFERENCES learners(id),
            FOREIGN KEY (video_id) REFERENCES videos(id)
        );

        CREATE TABLE IF NOT EXISTS watch_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            learner_id INTEGER NOT NULL,
            video_id INTEGER NOT NULL,
            completed BOOLEAN DEFAULT 0,
            watched_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (learner_id) REFERENCES learners(id),
            FOREIGN KEY (video_id) REFERENCES videos(id)
        );

        CREATE TABLE IF NOT EXISTS interventions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            learner_id INTEGER NOT NULL,
            concept_id INTEGER NOT NULL,
            scheduled_at TIMESTAMP NOT NULL,
            type TEXT NOT NULL,
            content_json TEXT,
            status TEXT DEFAULT 'pending',
            response_text TEXT,
            score REAL,
            completed_at TIMESTAMP,
            FOREIGN KEY (learner_id) REFERENCES learners(id),
            FOREIGN KEY (concept_id) REFERENCES concepts(id)
        );
    """)

    # Create default learner if not exists
    existing = cursor.execute("SELECT id FROM learners WHERE id = 1").fetchone()
    if not existing:
        cursor.execute("INSERT INTO learners (name) VALUES (?)", ("Demo Learner",))

    conn.commit()
    conn.close()
