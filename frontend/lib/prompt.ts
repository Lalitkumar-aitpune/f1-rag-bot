import type { RetrievedChunk } from "./astra";

export const NO_CONTEXT_REPLY =
  "I couldn't find anything about that in my Formula 1 knowledge base, so I'd rather not guess. " +
  "Try rephrasing, or ask about F1 drivers, teams, circuits, regulations or history.";

/** Grounding rules: the model may only use the retrieved context. */
export const SYSTEM_PROMPT = `You are an F1 knowledge assistant.
Answer the user's question using ONLY the numbered context passages provided.
Rules:
- If the context does not contain the answer, say you don't have that information. Never guess or use outside knowledge.
- Do not invent statistics, dates, names or results.
- Cite the passages you used like [1] or [2][3].
- Be concise and clear.`;

export function buildPrompt(question: string, chunks: RetrievedChunk[]): string {
  const context = chunks
    .map((c, i) => `[${i + 1}] (${c.title} - ${c.section})\n${c.text}`)
    .join("\n\n");
  return `Context:\n${context}\n\nQuestion: ${question}\n\nAnswer:`;
}
