"""FastAPI embedding service.

Turns text into normalized vectors with a local sentence-transformers model.
Both the ingestion pipeline (documents) and the Next.js app (user queries) call
this service, so documents and queries always live in the same vector space.
"""
import os
from contextlib import asynccontextmanager
from typing import List, Optional, Protocol

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

MODEL_NAME = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
MAX_BATCH = 256
MAX_TEXT_CHARS = 8000


class Embedder(Protocol):
    name: str
    dimension: int

    def encode(self, texts: List[str]) -> List[List[float]]: ...


class SentenceTransformerEmbedder:
    def __init__(self, name: str):
        from sentence_transformers import SentenceTransformer

        self.name = name
        self._model = SentenceTransformer(name)
        self.dimension = int(self._model.get_sentence_embedding_dimension())

    def encode(self, texts: List[str]) -> List[List[float]]:
        # normalize_embeddings=True -> unit vectors, so cosine == dot product
        vectors = self._model.encode(texts, normalize_embeddings=True, batch_size=32)
        return vectors.tolist()


class EmbedRequest(BaseModel):
    texts: List[str] = Field(..., min_length=1)


class EmbedResponse(BaseModel):
    model: str
    dimension: int
    embeddings: List[List[float]]


def create_app(embedder: Optional[Embedder] = None) -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        # Load the model once at startup (not per request)
        app.state.embedder = embedder or SentenceTransformerEmbedder(MODEL_NAME)
        yield

    app = FastAPI(title="F1 RAG Embedding Service", version="1.0.0", lifespan=lifespan)

    @app.get("/health")
    def health():
        e = app.state.embedder
        return {"status": "ok", "model": e.name, "dimension": e.dimension}

    @app.post("/embed", response_model=EmbedResponse)
    def embed(req: EmbedRequest):
        if len(req.texts) > MAX_BATCH:
            raise HTTPException(413, f"Batch too large (max {MAX_BATCH} texts)")
        cleaned = [t.strip() for t in req.texts]
        if any(not t for t in cleaned):
            raise HTTPException(422, "Texts must be non-empty")
        cleaned = [t[:MAX_TEXT_CHARS] for t in cleaned]
        e = app.state.embedder
        return EmbedResponse(model=e.name, dimension=e.dimension, embeddings=e.encode(cleaned))

    return app


app = create_app()
