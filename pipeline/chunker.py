"""Step 2: split sections into overlapping, sentence-aware chunks."""
import hashlib
import json
import re
from typing import Dict, List

import config

_SENTENCE_RE = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9\"'(])")


def split_sentences(text: str) -> List[str]:
    sentences: List[str] = []
    for para in text.split("\n"):
        para = para.strip()
        if para:
            sentences.extend(s.strip() for s in _SENTENCE_RE.split(para) if s.strip())
    return sentences


def chunk_text(text: str, max_chars: int, overlap_chars: int) -> List[str]:
    """Greedily pack sentences up to max_chars; carry trailing sentences as overlap."""
    chunks: List[str] = []
    current: List[str] = []
    size = 0

    for sentence in split_sentences(text):
        # A single very long sentence is hard-split so no chunk exceeds the limit
        while len(sentence) > max_chars:
            if current:
                chunks.append(" ".join(current))
                current, size = [], 0
            chunks.append(sentence[:max_chars])
            sentence = sentence[max_chars:]

        if current and size + len(sentence) + 1 > max_chars:
            chunks.append(" ".join(current))
            # overlap: keep trailing sentences totalling <= overlap_chars
            carry: List[str] = []
            carried = 0
            for s in reversed(current):
                if carried + len(s) > overlap_chars:
                    break
                carry.insert(0, s)
                carried += len(s) + 1
            current, size = carry, carried

        current.append(sentence)
        size += len(sentence) + 1

    if current:
        tail = " ".join(current)
        # avoid emitting a final chunk that is purely overlap from the previous one
        if not chunks or tail != chunks[-1]:
            chunks.append(tail)
    return chunks


def build_chunks(sections: List[Dict], max_chars: int, overlap_chars: int) -> List[Dict]:
    out: List[Dict] = []
    for sec in sections:
        for i, body in enumerate(chunk_text(sec["text"], max_chars, overlap_chars)):
            # Prefix with title + section: improves retrieval and gives the LLM context
            text = f'{sec["title"]} - {sec["section"]}: {body}'
            raw_id = f'{sec["url"]}|{sec["section"]}|{i}'
            out.append(
                {
                    "_id": hashlib.sha1(raw_id.encode()).hexdigest()[:20],
                    "text": text,
                    "title": sec["title"],
                    "section": sec["section"],
                    "url": sec["url"],
                    "chunk_index": i,
                }
            )
    return out


def main() -> None:
    with open(config.RAW_PATH, encoding="utf-8") as f:
        sections = [json.loads(line) for line in f if line.strip()]
    chunks = build_chunks(sections, config.MAX_CHUNK_CHARS, config.CHUNK_OVERLAP_CHARS)
    with open(config.CHUNKS_PATH, "w", encoding="utf-8") as out:
        for c in chunks:
            out.write(json.dumps(c, ensure_ascii=False) + "\n")
    avg = sum(len(c["text"]) for c in chunks) // max(len(chunks), 1)
    print(f"{len(sections)} sections -> {len(chunks)} chunks (avg {avg} chars) -> {config.CHUNKS_PATH}")


if __name__ == "__main__":
    main()
