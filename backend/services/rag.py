"""RAG service: chunk transcripts, embed with sentence-transformers, store in ChromaDB."""

import chromadb
import os
from chromadb.utils import embedding_functions

CHROMA_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "chroma_db")

_client = None
_embedding_fn = None


def _get_client():
    global _client
    if _client is None:
        _client = chromadb.PersistentClient(path=CHROMA_PATH)
    return _client


def _get_embedding_fn():
    global _embedding_fn
    if _embedding_fn is None:
        _embedding_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
            model_name="all-MiniLM-L6-v2"
        )
    return _embedding_fn


def _get_collection():
    client = _get_client()
    return client.get_or_create_collection(
        name="video_transcripts",
        metadata={"hnsw:space": "cosine"},
        embedding_function=_get_embedding_fn(),
    )


def chunk_transcript(transcript: str, chunk_size: int = 200, overlap: int = 50) -> list[str]:
    """Split transcript into overlapping word-based chunks."""
    words = transcript.split()
    chunks = []
    start = 0

    while start < len(words):
        end = start + chunk_size
        chunk = " ".join(words[start:end])
        if chunk.strip():
            chunks.append(chunk.strip())
        start += chunk_size - overlap

    return chunks


def index_video_transcript(video_id: int, title: str, topic: str, transcript: str):
    """Chunk and embed a video's transcript into ChromaDB."""
    collection = _get_collection()

    # Check if already indexed
    existing = collection.get(where={"video_id": video_id})
    if existing and len(existing["ids"]) > 0:
        return {"status": "already_indexed", "chunk_count": len(existing["ids"])}

    chunks = chunk_transcript(transcript)

    ids = [f"v{video_id}_c{i}" for i in range(len(chunks))]
    metadatas = [
        {"video_id": video_id, "title": title, "topic": topic, "chunk_index": i}
        for i in range(len(chunks))
    ]

    collection.add(
        ids=ids,
        documents=chunks,
        metadatas=metadatas,
    )

    return {"status": "indexed", "chunk_count": len(chunks)}


def retrieve_relevant_chunks(
    query: str,
    video_id: int | None = None,
    n_results: int = 5,
) -> list[dict]:
    """Retrieve the most relevant transcript chunks for a query."""
    collection = _get_collection()

    where_filter = {"video_id": video_id} if video_id else None

    results = collection.query(
        query_texts=[query],
        n_results=n_results,
        where=where_filter,
    )

    chunks = []
    if results and results["documents"]:
        for i, doc in enumerate(results["documents"][0]):
            chunks.append({
                "text": doc,
                "metadata": results["metadatas"][0][i] if results["metadatas"] else {},
                "distance": results["distances"][0][i] if results["distances"] else 0,
            })

    return chunks


def retrieve_for_concept(
    concept_name: str,
    concept_description: str,
    learner_message: str,
    video_id: int,
    n_results: int = 4,
) -> str:
    """Retrieve relevant transcript context for evaluating a learner's response."""
    query = f"{concept_name}: {concept_description}. Learner explanation: {learner_message}"

    chunks = retrieve_relevant_chunks(query, video_id=video_id, n_results=n_results)

    if not chunks:
        return ""

    context_parts = []
    for i, chunk in enumerate(chunks):
        context_parts.append(f"[Transcript excerpt {i+1}]: {chunk['text']}")

    return "\n\n".join(context_parts)
