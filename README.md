# F1 RAG Bot - AI-Powered Formula 1 Knowledge Assistant

A domain-specific **Retrieval-Augmented Generation (RAG)** chatbot for Formula 1. It retrieves relevant passages from a vector database and asks an LLM to answer **only from that retrieved context**, which reduces hallucinations and makes every answer traceable to a source.

**Stack:** Next.js (TypeScript) · FastAPI · Astra DB (vector search) · Gemini API · sentence-transformers

## Architecture

```
                 +--------------------------- INGESTION (offline) ---------------------------+
                 |  Wikipedia  -->  scrape.py  -->  chunker.py  -->  ingest.py                |
                 |  (HTML)        sections        overlapping       embed + upsert            |
                 +-------------------------------------|-------------------|-----------------+
                                                       |                   |
                                                       v                   v
 +-----------+   question   +-------------------+   /embed   +--------------------+
 |  Browser  | -----------> |  Next.js          | ---------> |  FastAPI           |
 |  (chat UI)|              |  /api/chat route  |            |  embedding service |
 +-----------+ <----------- |                   | <--------- |  (MiniLM, 384-d)   |
     answer + sources       +---+-----------+---+  vector    +--------------------+
                                |           |
                     vector     |           |  prompt = rules + top-k context + question
                     search     v           v
                      +--------------+   +--------------+
                      |  Astra DB    |   |  Gemini API  |
                      |  (cosine)    |   |  (generate)  |
                      +--------------+   +--------------+
```

**Query flow**
1. The user asks a question in the Next.js chat UI.
2. The API route sends it to the FastAPI service, which returns a normalized embedding.
3. Astra DB returns the top-k most similar chunks (cosine similarity).
4. Chunks below a similarity threshold are dropped. If none remain, the bot says it doesn't know and **never calls the LLM**.
5. Otherwise Gemini receives a strict prompt: answer only from the numbered context, cite `[n]`, and admit when the answer isn't there.
6. The UI shows the answer plus clickable sources with similarity scores.

## How hallucinations are reduced

- A **system prompt** restricts the model to the provided context and forbids outside knowledge.
- A **similarity threshold** (`MIN_SIMILARITY`) refuses questions with no relevant retrieved context.
- A **low temperature** (0.2) keeps generation close to the source text.
- **Numbered citations** and a visible sources list make answers verifiable.

## Project structure

```
embedding-service/   FastAPI service: POST /embed, GET /health
pipeline/            scrape.py -> chunker.py -> ingest.py (+ tests)
frontend/            Next.js app: chat UI + /api/chat RAG route
data/                intermediate files (git-ignored)
```

## Setup

**Prerequisites:** Node.js 18+, Python 3.10+, a free [Astra DB](https://astra.datastax.com) account, and a free [Gemini API key](https://aistudio.google.com/apikey).

### 1. Create an Astra DB database
Create a **Serverless (Vector)** database. From its page, copy the **API Endpoint** and generate an **Application Token**. The collection is created automatically by the ingestion script.

### 2. Configure environment
```bash
cp .env.example .env                       # used by the ingestion pipeline
cp frontend/.env.example frontend/.env.local   # used by Next.js (add Astra + Gemini keys)
```

### 3. Start the embedding service
```bash
cd embedding-service
python -m venv .venv && source .venv/bin/activate    # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --port 8000
```
The first start downloads the embedding model (~90 MB). Check http://localhost:8000/health.

### 4. Build the knowledge base (new terminal)
```bash
cd pipeline
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python scrape.py     # download + clean articles  -> data/raw_sections.jsonl
python chunker.py    # split into chunks          -> data/chunks.jsonl
python ingest.py     # embed + index into Astra DB
```
Edit `ARTICLES` in `pipeline/config.py` to add more topics. Re-running `ingest.py` rebuilds the collection.

### 5. Run the app (new terminal)
```bash
cd frontend
npm install
npm run dev
```
Open http://localhost:3000.

## Tests

```bash
cd embedding-service && pytest     # API contract (uses a fake embedder, no model download)
cd pipeline && pytest              # scraping + chunking logic
cd frontend && npm run typecheck
```

## Configuration

| Variable | Default | Purpose |
| --- | --- | --- |
| `GEMINI_MODEL` | `gemini-2.5-flash` | Gemini model used for generation |
| `TOP_K` | `5` | Chunks retrieved per question |
| `MIN_SIMILARITY` | `0.65` | Minimum similarity to count as relevant. Astra scales cosine similarity to 0-1, where 0.5 means unrelated. Tune it for your data. |
| `EMBEDDING_MODEL` | `all-MiniLM-L6-v2` | Embedding model (if you change it, re-run ingestion) |

## Data & licensing

Knowledge is scraped from Wikipedia (text under CC BY-SA 4.0). The scraper identifies itself with a User-Agent and rate-limits requests; set your own contact in `pipeline/config.py`. Each answer links back to its source article.

## Possible improvements

Streaming responses, conversation memory, hybrid (keyword + vector) search, reranking, and an automated retrieval-quality evaluation set.

## License

MIT
