"use client";

import { FormEvent, useEffect, useRef, useState } from "react";

interface Source {
  id: number;
  title: string;
  section: string;
  url: string;
  score: number;
}
interface Message {
  role: "user" | "bot";
  text: string;
  sources?: Source[];
}

const SUGGESTIONS = [
  "Who is Ayrton Senna?",
  "What does DRS do?",
  "Tell me about the Monaco circuit",
  "What are the F1 tyre compounds?",
];

export default function Home() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const endRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  async function ask(question: string) {
    const q = question.trim();
    if (!q || loading) return;
    setMessages((m) => [...m, { role: "user", text: q }]);
    setInput("");
    setLoading(true);
    try {
      const res = await fetch("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question: q }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error ?? "Request failed");
      setMessages((m) => [...m, { role: "bot", text: data.answer, sources: data.sources }]);
    } catch (e) {
      setMessages((m) => [
        ...m,
        { role: "bot", text: e instanceof Error ? e.message : "Something went wrong." },
      ]);
    } finally {
      setLoading(false);
    }
  }

  function onSubmit(e: FormEvent) {
    e.preventDefault();
    ask(input);
  }

  return (
    <main className="shell">
      <header className="header">
        <span className="flag" aria-hidden>🏁</span>
        <div>
          <h1>F1 RAG Bot</h1>
          <p>Answers grounded in retrieved Formula 1 documents</p>
        </div>
      </header>

      <section className="chat">
        {messages.length === 0 && (
          <div className="empty">
            <p>Ask me anything about Formula 1 drivers, teams, circuits or rules.</p>
            <div className="chips">
              {SUGGESTIONS.map((s) => (
                <button key={s} className="chip" onClick={() => ask(s)}>
                  {s}
                </button>
              ))}
            </div>
          </div>
        )}

        {messages.map((m, i) => (
          <div key={i} className={`msg ${m.role}`}>
            <div className="bubble">{m.text}</div>
            {m.sources && m.sources.length > 0 && (
              <details className="sources">
                <summary>{m.sources.length} sources</summary>
                <ul>
                  {m.sources.map((s) => (
                    <li key={s.id}>
                      [{s.id}]{" "}
                      <a href={s.url} target="_blank" rel="noreferrer">
                        {s.title} - {s.section}
                      </a>{" "}
                      <span className="score">similarity {s.score}</span>
                    </li>
                  ))}
                </ul>
              </details>
            )}
          </div>
        ))}

        {loading && (
          <div className="msg bot">
            <div className="bubble typing">Searching the knowledge base…</div>
          </div>
        )}
        <div ref={endRef} />
      </section>

      <form className="composer" onSubmit={onSubmit}>
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask about Formula 1…"
          maxLength={500}
          aria-label="Your question"
        />
        <button type="submit" disabled={loading || !input.trim()}>
          Ask
        </button>
      </form>
    </main>
  );
}
