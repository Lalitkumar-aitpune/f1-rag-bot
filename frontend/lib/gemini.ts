import { GoogleGenAI } from "@google/genai";

let client: GoogleGenAI | null = null;

export async function generateAnswer(systemInstruction: string, prompt: string): Promise<string> {
  const apiKey = process.env.GEMINI_API_KEY;
  if (!apiKey) throw new Error("GEMINI_API_KEY is not set");
  client ??= new GoogleGenAI({ apiKey });

  const response = await client.models.generateContent({
    model: process.env.GEMINI_MODEL ?? "gemini-2.5-flash",
    contents: prompt,
    config: {
      systemInstruction,
      temperature: 0.2, // low temperature -> stay close to the retrieved context
    },
  });
  return response.text?.trim() || "Sorry, I couldn't generate an answer. Please try again.";
}
