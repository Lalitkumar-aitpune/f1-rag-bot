const EMBED_URL = process.env.EMBEDDING_SERVICE_URL ?? "http://localhost:8000";

/** Embed a user query with the FastAPI service (same model used at ingestion). */
export async function embedQuery(text: string): Promise<number[]> {
  const res = await fetch(`${EMBED_URL}/embed`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ texts: [text] }),
    signal: AbortSignal.timeout(15000),
  });
  if (!res.ok) {
    throw new Error(`Embedding service responded ${res.status}`);
  }
  const data = (await res.json()) as { embeddings: number[][] };
  return data.embeddings[0];
}
