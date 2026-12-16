from chunker import build_chunks, chunk_text, split_sentences

LONG = " ".join(f"Sentence number {i} talks about Formula One racing history." for i in range(60))


def test_split_sentences():
    assert split_sentences("Senna won in 1988. Prost won in 1989! Who won in 1990?") == [
        "Senna won in 1988.", "Prost won in 1989!", "Who won in 1990?",
    ]


def test_chunks_respect_max_size():
    chunks = chunk_text(LONG, max_chars=300, overlap_chars=60)
    assert len(chunks) > 1
    assert all(len(c) <= 300 for c in chunks)


def test_chunks_overlap():
    chunks = chunk_text(LONG, max_chars=300, overlap_chars=80)
    for a, b in zip(chunks, chunks[1:]):
        last_sentence = split_sentences(a)[-1]
        assert last_sentence in b  # trailing sentence of one chunk starts the next


def test_no_content_lost():
    chunks = chunk_text(LONG, max_chars=300, overlap_chars=60)
    joined = " ".join(chunks)
    for i in range(60):
        assert f"Sentence number {i} " in joined


def test_oversized_sentence_is_hard_split():
    chunks = chunk_text("A" * 2500, max_chars=1000, overlap_chars=100)
    assert [len(c) for c in chunks] == [1000, 1000, 500]


def test_build_chunks_metadata_and_stable_ids():
    sec = [{"title": "Monza", "section": "History", "url": "http://x/Monza", "text": LONG}]
    a = build_chunks(sec, 300, 60)
    b = build_chunks(sec, 300, 60)
    assert [c["_id"] for c in a] == [c["_id"] for c in b]      # deterministic
    assert len({c["_id"] for c in a}) == len(a)                 # unique
    assert a[0]["text"].startswith("Monza - History: ")
    assert a[0]["url"] == "http://x/Monza"
