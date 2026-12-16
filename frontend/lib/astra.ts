import { DataAPIClient } from "@datastax/astra-db-ts";

export interface RetrievedChunk {
  text: string;
  title: string;
  section: string;
  url: string;
  score: number;
}

let collectionPromise: ReturnType<typeof connect> | null = null;

function connect() {
  const endpoint = process.env.ASTRA_DB_API_ENDPOINT;
  const token = process.env.ASTRA_DB_APPLICATION_TOKEN;
  if (!endpoint || !token) {
    throw new Error("ASTRA_DB_API_ENDPOINT and ASTRA_DB_APPLICATION_TOKEN must be set");
  }
  const db = new DataAPIClient(token).db(endpoint);
  return db.collection(process.env.ASTRA_DB_COLLECTION ?? "f1_knowledge");
}

/** Vector search: top-k nearest chunks by cosine similarity. */
export async function retrieve(vector: number[]): Promise<RetrievedChunk[]> {
  collectionPromise ??= connect();
  const collection = await collectionPromise;
  const limit = Number(process.env.TOP_K ?? 5);

  const docs = await collection
    .find({}, { sort: { $vector: vector }, limit, includeSimilarity: true })
    .toArray();

  return docs.map((d) => ({
    text: String(d.text),
    title: String(d.title),
    section: String(d.section),
    url: String(d.url),
    score: Number(d.$similarity ?? 0),
  }));
}
