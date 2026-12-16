import { NextRequest, NextResponse } from "next/server";
import { embedQuery } from "@/lib/embed";
import { retrieve } from "@/lib/astra";
import { generateAnswer } from "@/lib/gemini";
import { buildPrompt, NO_CONTEXT_REPLY, SYSTEM_PROMPT } from "@/lib/prompt";

export const runtime = "nodejs";

const MIN_SIMILARITY = Number(process.env.MIN_SIMILARITY ?? 0.65);
const MAX_QUESTION_CHARS = 500;

export async function POST(req: NextRequest) {
  let body: unknown;
  try {
    body = await req.json();
  } catch {
    return NextResponse.json({ error: "Invalid JSON body" }, { status: 400 });
  }

  const raw = (body as { question?: unknown })?.question;
  const question = typeof raw === "string" ? raw.trim() : "";
  if (!question || question.length > MAX_QUESTION_CHARS) {
    return NextResponse.json(
      { error: `Question must be 1-${MAX_QUESTION_CHARS} characters` },
      { status: 400 }
    );
  }

  try {
    // 1) embed query  2) vector search in Astra DB
    const hits = await retrieve(await embedQuery(question));
    const relevant = hits.filter((h) => h.score >= MIN_SIMILARITY);

    // Nothing relevant retrieved -> refuse instead of letting the LLM improvise
    if (relevant.length === 0) {
      return NextResponse.json({ answer: NO_CONTEXT_REPLY, sources: [] });
    }

    // 3) generate an answer constrained to the retrieved context
    const answer = await generateAnswer(SYSTEM_PROMPT, buildPrompt(question, relevant));
    return NextResponse.json({
      answer,
      sources: relevant.map((c, i) => ({
        id: i + 1,
        title: c.title,
        section: c.section,
        url: c.url,
        score: Number(c.score.toFixed(3)),
      })),
    });
  } catch (err) {
    console.error("[chat] error:", err);
    return NextResponse.json(
      { error: "Something went wrong while answering. Check the server logs." },
      { status: 502 }
    );
  }
}
