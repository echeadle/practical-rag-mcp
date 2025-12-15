# Chapter 3 – Improving Retrieval Without Hiding It

Chapter 2 left us with an intentionally weak system.

Not broken code — broken *retrieval decisions*.

That distinction matters.

The system ran exactly as designed. It failed because the design made poor choices about **what text was allowed into context**.

In this chapter we improve retrieval — but we do it under strict constraints.

We will not jump to embeddings.
We will not introduce frameworks.
We will not bundle multiple changes together.

Every improvement is:

* small
* local
* observable
* reversible

If behavior changes, you must be able to point to **one line of code** and say: *this did it*.

That discipline is the entire point of this chapter.

---

## What “improving retrieval” actually means

Retrieval quality is not a single axis.

When developers say “the retriever got better,” they often mean several different things at once:

* fewer irrelevant chunks
* more relevant chunks
* better ranking among relevant chunks
* fewer zero-score results
* less noise in the prompt

If you change all of those at once, you learn nothing.

So in this chapter, we treat retrieval as a **control surface** with multiple independent knobs:

1. token normalization
2. scoring
3. filtering
4. ranking
5. presentation

We will adjust them **one at a time**.

---

## Baseline: freezing Chapter 2

Before touching anything, freeze the Chapter 2 behavior.

The baseline retriever:

* tokenizes by regex
* removes a tiny stopword list
* scores by raw keyword overlap
* returns top‑k chunks **even with score = 0**

This is not a bug. It is a design choice.

We keep it — and then improve against it.

All examples below assume you start from:

```
examples/chapter_02/context_only.py
```

You should copy that file into:

```
examples/chapter_03/
```

Each improvement will be shown as a *diff-sized change*, not a rewrite.

---

## Improvement 1: explicit zero-score filtering

### The problem

In Chapter 2, the retriever happily returned chunks with **no overlap at all**.

That allowed irrelevant text to enter the prompt — and sometimes dominate it.

This is not “hallucination.”

It is **context pollution**.

### The change

Add a single filter:

```python
hits = [h for h in hits if h.score > 0]
```

Apply it *after scoring* and *before slicing top‑k*.

That’s it.

### Why this matters

This change does **not** improve recall.
It does **not** fix synonym failure.

It does one thing only:

> It prevents text with zero evidence from influencing the model.

That is a control decision, not an ML trick.

### What you should observe

Run the same failing query from Chapter 2.

You will see one of two outcomes:

* fewer chunks retrieved
* sometimes **no chunks retrieved**

That is a feature.

An empty context is more honest than a polluted one.

---

## Improvement 2: deterministic tie-breaking

### The problem

When multiple chunks share the same score, Python’s sort order becomes the tiebreaker.

That means:

* ordering depends on chunk length
* ordering depends on input file order
* ranking may change when documents are added

None of those are semantic signals.

### The change

Make tie-breaking explicit:

```python
hits.sort(
    key=lambda h: (
        h.score,
        len(h.matched_terms),
        -h.chunk.start,
    ),
    reverse=True,
)
```

Now you are stating, in code:

* score matters most
* then number of matched terms
* then earlier chunks win

### Why this matters

This does not make retrieval “smarter.”

It makes it **stable**.

Stability is a prerequisite for learning anything from failures.

### What you should observe

Re-run the same query multiple times.

Ranking should now be identical every run.

If behavior changes later, it will be because **you changed something** — not because Python did.

---

## Improvement 3: token normalization (still naive)

### The problem

Keyword overlap fails even when words differ only slightly:

* refund vs refunds
* return vs returns
* policy vs policies

These are not semantic gaps — they are morphological ones.

### The change

Add a trivial normalization step:

```python
def normalize(token: str) -> str:
    if token.endswith("s") and len(token) > 3:
        return token[:-1]
    return token
```

Apply it inside `tokenize()`.

No libraries. No stemming engines. No claims of correctness.

### Why this matters

This change improves **recall** without introducing opacity.

You can explain exactly what it does in one sentence.

You can also predict where it will fail.

That is the bar.

### What you should observe

Re-run the synonym failure from Chapter 2.

You may now see:

* a previously missing chunk appear
* a non-zero score where there was none before

If the answer still fails, good.

That tells you the remaining problem is **semantic**, not morphological.

---

## Improvement 4: minimum-score thresholds

### The problem

Even after filtering zeros, weak matches still leak noise.

A single shared word may not justify inclusion.

### The change

Introduce a configurable threshold:

```python
MIN_SCORE = 2
hits = [h for h in hits if h.score >= MIN_SCORE]
```

This is not ML.

It is a policy decision.

### Why this matters

Thresholds force you to confront tradeoffs:

* higher precision
* lower recall

Those tradeoffs exist whether you acknowledge them or not.

### What you should observe

Some previously “working” queries will now fail.

That is not regression — it is **honesty**.

A system that answers less often but more defensibly is often preferable.

---

## Improvement 5: retrieval trace clarity

### The problem

Raw logs are hard to reason about.

If you can’t scan retrieval output and *see why* a chunk ranked highly, debugging slows down.

### The change

Improve logging — not logic:

```text
#1 score=3 terms=[refund, policy, return]
   doc=terms.txt chunk=terms:2

#2 score=2 terms=[refund, policy]
   doc=faq.txt chunk=faq:0
```

Same data. Better presentation.

### Why this matters

This is the difference between:

* “the retriever is bad”
* “this chunk won because of these tokens”

Only one of those statements is actionable.

---

## What we still have not fixed

After all these improvements, failures remain.

Specifically:

* true semantic mismatch
* paraphrases
* implicit answers
* long-range context

That is expected.

If keyword methods solved semantics, embeddings would not exist.

---

## Why we stop here

It may feel tempting to keep going:

* TF‑IDF
* cosine similarity
* sentence embeddings

We stop *before* those on purpose.

Because the lesson of this chapter is not *how* to retrieve better.

It is **how to change retrieval without losing causal clarity**.

Once you introduce embeddings, failure becomes harder to explain.

That does not make them bad.

It makes them powerful — and dangerous.

---

## Exercises

These exercises are diagnostic, not corrective.

1. **Threshold sensitivity**
   - Run the same query with MIN_SCORE = 1, 2, 3
   - Record when the answer disappears
   - Decide which failure mode you prefer

2. **Normalization failure**
   - Add “policies” and “policy’s” to documents
   - Observe which cases normalization helps and which it misses

3. **Ranking audit**
   - Manually compute token overlap for two chunks
   - Verify the code’s ranking matches your expectation

If your mental model and the retriever disagree, the retriever is winning — not because it’s right, but because it’s explicit.

---

## Chapter takeaway

Retrieval is not magic.

It is a series of policy decisions encoded as code.

If you cannot explain *why* a chunk was retrieved, you do not control your system.

In the next chapter, we will introduce **semantic retrieval** — but only after you understand exactly what opacity costs you.

