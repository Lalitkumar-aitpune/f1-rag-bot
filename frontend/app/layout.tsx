import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "F1 RAG Bot",
  description: "Formula 1 knowledge assistant powered by retrieval-augmented generation",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
