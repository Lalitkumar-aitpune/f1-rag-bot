import hashlib
import math

from fastapi.testclient import TestClient

from main import create_app


class FakeEmbedder:
    """Deterministic 8-dim unit vectors, so tests don't download a model."""

    name = "fake"
    dimension = 8

    def encode(self, texts):
        out = []
        for t in texts:
            digest = hashlib.sha256(t.encode()).digest()[: self.dimension]
            vec = [b - 127.5 for b in digest]
            norm = math.sqrt(sum(v * v for v in vec))
            out.append([v / norm for v in vec])
        return out


def client():
    return TestClient(create_app(embedder=FakeEmbedder()))


def test_health():
    with client() as c:
        r = c.get("/health")
        assert r.status_code == 200
        assert r.json() == {"status": "ok", "model": "fake", "dimension": 8}


def test_embed_returns_unit_vectors():
    with client() as c:
        r = c.post("/embed", json={"texts": ["Who won in 2021?", "What is DRS?"]})
        assert r.status_code == 200
        body = r.json()
        assert len(body["embeddings"]) == 2
        for v in body["embeddings"]:
            assert len(v) == body["dimension"]
            assert abs(sum(x * x for x in v) - 1) < 1e-6


def test_embed_is_deterministic():
    with client() as c:
        a = c.post("/embed", json={"texts": ["Monaco"]}).json()["embeddings"][0]
        b = c.post("/embed", json={"texts": ["Monaco"]}).json()["embeddings"][0]
        assert a == b


def test_rejects_empty_and_oversized_batches():
    with client() as c:
        assert c.post("/embed", json={"texts": []}).status_code == 422
        assert c.post("/embed", json={"texts": ["  "]}).status_code == 422
        assert c.post("/embed", json={"texts": ["x"] * 257}).status_code == 413
