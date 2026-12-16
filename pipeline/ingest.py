"""Step 3: embed chunks via the FastAPI service and index them in Astra DB."""
import json
import os
import sys
from typing import List

import requests
from dotenv import load_dotenv

import config

load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))

EMBED_URL = os.getenv("EMBEDDING_SERVICE_URL", "http://localhost:8000")
BATCH = 64


def embed(texts: List[str]) -> List[List[float]]:
    r = requests.post(f"{EMBED_URL}/embed", json={"texts": texts}, timeout=120)
    r.raise_for_status()
    return r.json()["embeddings"]


def main() -> None:
    for var in ("ASTRA_DB_API_ENDPOINT", "ASTRA_DB_APPLICATION_TOKEN"):
        if not os.getenv(var):
            sys.exit(f"Missing environment variable: {var} (see .env.example)")
    name = os.getenv("ASTRA_DB_COLLECTION", "f1_knowledge")

    with open(config.CHUNKS_PATH, encoding="utf-8") as f:
        chunks = [json.loads(line) for line in f if line.strip()]
    if not chunks:
        sys.exit("No chunks found. Run scrape.py and chunk.py first.")

    health = requests.get(f"{EMBED_URL}/health", timeout=10).json()
    dim = health["dimension"]
    print(f"Embedding service: {health['model']} ({dim} dims)")

    from astrapy import DataAPIClient

    db = DataAPIClient(os.environ["ASTRA_DB_APPLICATION_TOKEN"]).get_database(
        os.environ["ASTRA_DB_API_ENDPOINT"]
    )
    # Rebuild from scratch so re-running ingestion is idempotent (no duplicates)
    if name in db.list_collection_names():
        print(f"Dropping existing collection '{name}'")
        db.drop_collection(name)
    # Vector collection using cosine similarity; dimension comes from the embedding model
    collection = db.create_collection(
        name, definition={"vector": {"dimension": dim, "metric": "cosine"}}
    )

    inserted = 0
    for i in range(0, len(chunks), BATCH):
        batch = chunks[i : i + BATCH]
        vectors = embed([c["text"] for c in batch])
        docs = [{**c, "$vector": v} for c, v in zip(batch, vectors)]
        collection.insert_many(docs, ordered=False)
        inserted += len(docs)
        print(f"  indexed {inserted}/{len(chunks)}")
    print(f"\nDone. {inserted} chunks indexed in '{name}' (cosine, {dim} dims).")


if __name__ == "__main__":
    main()
