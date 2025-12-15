# Chapter 2 – A Naive RAG System (Built to Fail)

Most RAG writeups begin with **embeddings**.

We won’t.

If you start with embeddings, you skip the part that matters most for system design: **RAG is context shaping.** Retrieval is not “knowledge.” Retrieval is a **gate** that decides which text is allowed to influence the model.

So in this chapter we build the smallest end‑to‑end RAG pipeline we can.

And we build it **badly on purpose**.

Not sloppy code—sloppy *design choices*.

Because if you can’t see the failure modes in a naive system, you won’t recognize them when they’re hidden behind fancier tooling.

## What we are building

A single Python script that:

1. loads a small folder of text documents
2. chunks them using an intentionally crude approach
3. retrieves chunks using a trivial baseline
4. injects retrieved chunks into a prompt
5. asks an LLM a question
6. prints **exactly what it retrieved** and why

Then we run a query that fails in a way you can reproduce.

## What we are not building (yet)

This chapter does **not** try to be a good RAG system.

No embeddings.
No vector database.
No re-ranking.
No evaluation harness.
No “fixes.”

This is a controlled burn.

## The naive design choices (intentional)

We will make three choices that are common in first attempts at RAG:

1. **Chunking by fixed character count** (breaks semantics)
2. **Retrieval by keyword overlap** (fails on synonyms, phrasing, and ambiguity)
3. **Stuffing retrieved chunks into a single prompt** (forces truncation and injects noise)

These are easy to implement, easy to observe, and easy to break.

## Repository placement

Put this script in:

```
examples/chapter_02/context_only.py
```

You already have that file path in your repo. In Chapter 3 we’ll add retrieval variants, but Chapter 2 stays minimal.

## The end‑to‑end script

Below is a runnable script. It uses `python-dotenv` so secrets are never hard-coded.

**Assumptions**

- You have a folder of `.txt` files at `data/sample_documents/`
- You have an OpenAI API key in your environment as `OPENAI_API_KEY`

If you don’t want any API calls, set `DRY_RUN=1` and the script will stop after printing the assembled prompt.

```python
"""Chapter 2: A naive RAG system (built to fail).

Goals:
- Everything is explicit: loading, chunking, retrieval, context injection.
- Retrieval decisions are printed so failures are inspectable.
- Failure modes are demonstrated and *not* fixed.

Run:
  uv run python examples/chapter_02/context_only.py --question "..."

Environment:
  OPENAI_API_KEY=...   (required unless DRY_RUN=1)
  DRY_RUN=1           (optional; skip API call)
"""

from __future__ import annotations

import argparse
import os
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List, Tuple

from dotenv import load_dotenv


# ---------------------------
# Data structures
# ---------------------------


@dataclass(frozen=True)
class Document:
    doc_id: str
    path: Path
    text: str


@dataclass(frozen=True)
class Chunk:
    chunk_id: str
    doc_id: str
    start: int
    end: int
    text: str


@dataclass(frozen=True)
class RetrievalHit:
    chunk: Chunk
    score: int
    matched_terms: Tuple[str, ...]


# ---------------------------
# Loading
# ---------------------------


def load_text_documents(root: Path) -> List[Document]:
    if not root.exists() or not root.is_dir():
        raise FileNotFoundError(f"Document folder not found: {root}")

    docs: List[Document] = []
    for p in sorted(root.rglob("*.txt")):
        text = p.read_text(encoding="utf-8", errors="replace")
        docs.append(Document(doc_id=p.stem, path=p, text=text))

    if not docs:
        raise FileNotFoundError(f"No .txt files found under: {root}")

    return docs


# ---------------------------
# Chunking (naive on purpose)
# ---------------------------


def chunk_by_fixed_chars(doc: Document, chunk_size: int = 600, overlap: int = 80) -> List[Chunk]:
    """Naive chunking that ignores sentence boundaries and meaning."""

    if chunk_size <= 0:
        raise ValueError("chunk_size must be > 0")
    if overlap < 0:
        raise ValueError("overlap must be >= 0")
    if overlap >= chunk_size:
        raise ValueError("overlap must be < chunk_size")

    chunks: List[Chunk] = []
    step = chunk_size - overlap
    text = doc.text

    i = 0
    n = len(text)
    idx = 0
    while i < n:
        start = i
        end = min(i + chunk_size, n)
        chunk_text = text[start:end]
        chunks.append(
            Chunk(
                chunk_id=f"{doc.doc_id}:{idx}",
                doc_id=doc.doc_id,
                start=start,
                end=end,
                text=chunk_text,
            )
        )
        idx += 1
        i += step

    return chunks


def build_corpus(docs: Iterable[Document], chunk_size: int, overlap: int) -> List[Chunk]:
    corpus: List[Chunk] = []
    for d in docs:
        corpus.extend(chunk_by_fixed_chars(d, chunk_size=chunk_size, overlap=overlap))
    return corpus


# ---------------------------
# Retrieval (trivial baseline)
# ---------------------------


_STOPWORDS = {
    # tiny list on purpose: it will behave badly
    "the",
    "a",
    "an",
    "and",
    "or",
    "to",
    "of",
    "in",
    "on",
    "for",
    "is",
    "are",
    "was",
    "were",
    "be",
    "with",
}


def tokenize(text: str) -> List[str]:
    # Lowercase, keep only simple word chars.
    tokens = re.findall(r"[a-zA-Z0-9]+", text.lower())
    return [t for t in tokens if t and t not in _STOPWORDS]


def keyword_overlap_retrieval(chunks: List[Chunk], question: str, k: int = 4) -> List[RetrievalHit]:
    """Score each chunk by count of shared tokens with the question.

    This baseline is intentionally weak:
    - no stemming
    - no synonyms
    - no phrase matching
    - no weighting
    """

    q_terms = tokenize(question)
    q_set = set(q_terms)

    hits: List[RetrievalHit] = []
    for ch in chunks:
        c_terms = tokenize(ch.text)
        c_set = set(c_terms)
        matched = tuple(sorted(q_set.intersection(c_set)))
        score = len(matched)
        hits.append(RetrievalHit(chunk=ch, score=score, matched_terms=matched))

    hits.sort(key=lambda h: (h.score, len(h.chunk.text)), reverse=True)

    # Naive: returns top-k even if score is 0.
    return hits[:k]


# ---------------------------
# Prompt assembly
# ---------------------------


def format_retrieved_context(hits: List[RetrievalHit]) -> str:
    parts: List[str] = []
    for h in hits:
        parts.append(
            "\n".join(
                [
                    f"[chunk_id={h.chunk.chunk_id} score={h.score} matched={list(h.matched_terms)}]",
                    h.chunk.text.strip(),
                ]
            )
        )
    return "\n\n---\n\n".join(parts)


def build_prompt(question: str, retrieved_context: str) -> str:
    # Intentionally simple stuffing prompt.
    return (
        "You are a careful assistant. Use ONLY the provided context. "
        "If the answer is not contained in the context, say 'I don't know'.\n\n"
        "CONTEXT:\n"
        f"{retrieved_context}\n\n"
        "QUESTION:\n"
        f"{question}\n\n"
        "ANSWER:\n"
    )


# ---------------------------
# LLM call (kept tiny, visible)
# ---------------------------


def call_openai(prompt: str) -> str:
    """Minimal API call. If you swap providers later, keep this boundary."""

    # Local import so DRY_RUN users don't need the dependency.
    from openai import OpenAI

    client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])

    # We use a chat model, but still treat the prompt as a single injected context.
    resp = client.chat.completions.create(
        model=os.environ.get("OPENAI_MODEL", "gpt-4.1-mini"),
        messages=[
            {"role": "system", "content": "Answer strictly from the provided context."},
            {"role": "user", "content": prompt},
        ],
        temperature=0,
    )

    return resp.choices[0].message.content or ""


# ---------------------------
# Main
# ---------------------------


def main() -> int:
    load_dotenv()

    parser = argparse.ArgumentParser(description="Chapter 2 naive RAG (built to fail)")
    parser.add_argument(
        "--docs",
        type=str,
        default="data/sample_documents",
        help="Folder containing .txt files",
    )
    parser.add_argument(
        "--question",
        type=str,
        default="What is the refund policy?",
        help="Question to ask",
    )
    parser.add_argument("--chunk-size", type=int, default=600)
    parser.add_argument("--overlap", type=int, default=80)
    parser.add_argument("--top-k", type=int, default=4)
    args = parser.parse_args()

    docs_root = Path(args.docs)
    docs = load_text_documents(docs_root)
    chunks = build_corpus(docs, chunk_size=args.chunk_size, overlap=args.overlap)

    print(f"Loaded {len(docs)} documents")
    print(f"Built {len(chunks)} chunks (chunk_size={args.chunk_size}, overlap={args.overlap})")

    hits = keyword_overlap_retrieval(chunks, args.question, k=args.top_k)

    print("\n=== RETRIEVAL DECISIONS (NAIVE) ===")
    for rank, h in enumerate(hits, start=1):
        preview = re.sub(r"\s+", " ", h.chunk.text.strip())[:120]
        print(
            f"#{rank} chunk_id={h.chunk.chunk_id} score={h.score} matched={list(h.matched_terms)} preview={preview!r}"
        )

    retrieved_context = format_retrieved_context(hits)
    prompt = build_prompt(args.question, retrieved_context)

    dry = os.environ.get("DRY_RUN", "0") == "1"
    if dry:
        print("\n=== DRY_RUN=1: PROMPT ASSEMBLY (NO API CALL) ===")
        print(prompt)
        return 0

    if "OPENAI_API_KEY" not in os.environ:
        raise RuntimeError("OPENAI_API_KEY is required unless DRY_RUN=1")

    answer = call_openai(prompt)

    print("\n=== MODEL ANSWER ===")
    print(answer)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

## Running it

From repo root:

```bash
# install deps (once)
uv sync

# run without calling an API (inspect prompt + retrieval)
DRY_RUN=1 uv run python examples/chapter_02/context_only.py --question "What is the refund policy?"

# run with an API call
uv run python examples/chapter_02/context_only.py --question "What is the refund policy?"
```

## The failure mode (reproducible)

This system fails even when the answer exists.

Here’s a common way to make it happen:

1. Put the true answer in a document using phrasing that does **not** share tokens with the question.
2. Ask the question using different wording.

Example setup:

- In a document, write: “**Returns are accepted within thirty days of purchase.**”
- Ask: “**What is the refund policy?**”

Our retriever is token overlap. It will look for chunks that share words like `refund` and `policy`.

But the document uses `returns`, `accepted`, `thirty`, `days`.

So the correct chunk receives a score of **0**, and may lose to irrelevant chunks that happen to include `policy` in some other context.

If the top‑k results contain **no answer**, the model has two options:

- comply: say “I don’t know”
- fail: guess anyway

Either outcome is useful.

If it says “I don’t know,” you learned retrieval is the bottleneck.

If it guesses, you learned an equally important lesson:

> Context injection does not force truth.
>
> It only influences the probability distribution.

And because we print retrieval decisions, you can point to the exact moment the system went off the rails.

## Why we are not fixing it (yet)

You might be tempted to add:

- stemming
- synonym lists
- better stopwords
- “only return chunks with score > 0”
- embeddings

All of those are plausible improvements.

But improvements are not the point of this chapter.

The point is to lock in one clean idea:

**A RAG system is a pipeline that constructs context.**

If the construction is naive, the answer will be naive.

In the next chapters we will keep the system observable while improving each part—one at a time—so you can attribute behavior changes to specific design decisions.

## Exercises

These are not “make it better” exercises. They are “make it fail on command” exercises.

1. **Synonym failure**
   - Add a sentence to one document: “Returns are accepted within thirty days of purchase.”
   - Ask: “What is the refund policy?”
   - Observe whether the correct chunk appears in the top‑k. If not, the failure is retrieval.

2. **Chunk boundary failure**
   - Add an answer that spans a boundary:
     - line 1: “Refunds are available if the product is unopened”
     - line 2: “and requested within 30 days.”
   - Lower `--chunk-size` so the split happens between those lines.
   - Ask the question and observe whether any single chunk contains the full answer.

3. **Noise wins**
   - Add lots of irrelevant uses of the word “policy” in an unrelated document.
   - Ask a policy question.
   - Watch keyword overlap rank the noisy chunk above the truthful one.

Each exercise should produce a visible retrieval trace that explains the failure.

That trace is the real deliverable of Chapter 2.

