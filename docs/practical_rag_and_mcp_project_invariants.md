# Practical RAG and MCP

## Project Invariants (Non‑Negotiable)

These invariants define the **structural truths** of this project.

They are not guidelines. They are constraints.

Any example, experiment, or extension that violates these invariants invalidates the project’s purpose, even if the output appears useful.

---

## Invariant 1 — Context Must Be Explicit

Every piece of information that enters a model’s context must be:

- intentionally selected
- visibly constructed
- attributable to a source or rule

No text may enter the prompt implicitly.

If context assembly cannot be explained line‑by‑line in Python, the design is invalid.

---

## Invariant 2 — Retrieval Is a Control Surface

Retrieval is not a convenience feature.

It is a **behavior‑shaping mechanism**.

Therefore:

- retrieval logic must be inspectable
- ranking and filtering must be visible
- retrieval failures must be observable

Any system that treats retrieval as “just data loading” violates this invariant.

---

## Invariant 3 — No Hidden Feedback Loops

The system must never change its future behavior automatically based on past outcomes.

Specifically forbidden:

- automatic re‑embedding
- automatic corpus expansion
- prompt mutation based on success or failure
- reinforcement via stored outputs

All adaptation must be **human‑initiated and code‑visible**.

---

## Invariant 4 — Storage May Influence Behavior, But Must Be Traceable

Unlike strict control‑loop systems, this project allows storage to influence outputs.

However:

- the influence path must be explicit
- the stored content must be inspectable
- the retrieval decision must be logged

If storage affects behavior in a way that cannot be reconstructed, the invariant is broken.

---

## Invariant 5 — Model Authority Is Never Assumed

The model is not an authority.

Retrieved documents are not authorities.

Confidence in tone does not imply correctness.

Code, comments, and documentation must never frame outputs as:

- definitive
- guaranteed
- authoritative

Any implication of authority without verification violates this invariant.

---

## Invariant 6 — Failures Must Be Preserved, Not Hidden

When the system produces a wrong, misleading, or low‑quality answer:

- the failure must remain visible
- the conditions that caused it must be inspectable
- the system must not quietly correct itself

Failures are **teaching artifacts**, not bugs to erase.

---

## Invariant 7 — Context Budgets Are Hard Limits

Context limits must be enforced deliberately.

Rules:

- truncation must be explicit
- ordering must be intentional
- overflow must be visible

If context pressure silently discards information, the invariant is violated.

---

## Invariant 8 — MCP Is a Lens, Not a Dependency

MCP concepts may guide design, but:

- no framework dependency is required
- no implicit protocol behavior is assumed
- no authority is delegated to MCP constructs

MCP exists here as a **mental model for context boundaries**, nothing more.

---

## Invariant 9 — Comparison Requires Controlled Change

When behavior differs between runs, the cause must be identifiable.

Allowed causes:

- different documents
- different chunking strategies
- different retrieval parameters
- different models or backends

If behavior changes without a clear causal modification, the system is incorrect.

---

## Invariant 10 — Explainability Beats Impressiveness

If a design choice makes the system:

- more impressive
- more fluent
- more confident

but also:

- harder to explain
- harder to audit
- harder to reason about

that design choice must be rejected.

---

## Final Test

Every addition to this project must pass this question:

> *Can a reader trace how context was constructed and why it influenced the answer?*

If the answer is no, the work does not belong here.

