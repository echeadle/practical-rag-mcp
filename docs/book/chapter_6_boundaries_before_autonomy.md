# Chapter 6 – Boundaries Before Autonomy

Opacity compounded in Chapter 5 did not fail because any single component was careless. It failed because **nothing limited where opacity could flow, what it could influence, or who was responsible when outcomes went wrong**.

This chapter introduces **explicit system boundaries** as a design response—not to remove opacity, but to **contain its effects**.

Boundaries do not make systems correct. They do not make models explainable. They do not turn probabilistic behavior into deterministic behavior.

They make systems **governable**.

---

## 6.1 What Boundaries Are (and Are Not)

A boundary is a **deliberate constraint** on:

- what information may flow
- what actions may be taken
- what responsibility is assigned

Boundaries are **system-level decisions**, not model features.

They are not:

- guardrails wrapped around a black box
- post‑hoc filters applied to outputs
- safety promises about correctness

A boundary answers one question only:

> *Where is this allowed to act, and where is it not?*

Opacity may still exist inside the boundary. That is acceptable. Opacity crossing boundaries without permission is not.

---

## 6.2 Why Boundaries Follow Opacity

Chapter 5 showed that when opaque components compose, explanation collapses:

- retrieval decisions were approximate
- rankings were probabilistic
- synthesis masked upstream uncertainty

When something went wrong, the system could not answer:

- which component caused it
- which input mattered
- which assumption failed

Boundaries do not fix this.

Instead, they change the failure mode:

- from **mysterious harm**
- to **contained, attributable impact**

The goal is not insight. The goal is **control without illusion**.

---

## 6.3 Boundary Type 1: Context Boundaries

A **context boundary** limits what information is allowed to enter a model invocation.

It answers:

- Which sources may contribute?
- Which artifacts are excluded by design?
- Which inputs are forbidden regardless of usefulness?

### Example: Context Admission Gate

```python
def build_context(chunks, allowed_sources):
    admitted = []
    rejected = []

    for chunk in chunks:
        if chunk.source in allowed_sources:
            admitted.append(chunk)
        else:
            rejected.append(chunk)

    return admitted, rejected
```

Key properties:

- rejection is explicit
- rejected artifacts are logged
- the model never sees excluded data

The model may still reason opaquely **within** the context. It may not reason using information that never crossed the boundary.

Context boundaries make one thing inspectable:

> *Why was this information even eligible to matter?*

---

## 6.4 Boundary Type 2: Execution Boundaries

An **execution boundary** limits what actions a component is permitted to perform.

It answers:

- What side effects are allowed?
- Which resources may be touched?
- Which operations are impossible by construction?

### Example: Explicit Action Capability Set

```python
class ExecutionContext:
    def __init__(self, allowed_actions):
        self.allowed_actions = set(allowed_actions)

    def execute(self, action, payload):
        if action not in self.allowed_actions:
            raise PermissionError(f"Action '{action}' not permitted")

        return perform(action, payload)
```

Important:

- the model does not decide permissions
- violations fail loudly
- execution authority is separate from reasoning

The model may suggest dangerous actions. It may not perform them.

This preserves Python‑owned control flow and makes **authority explicit**.

---

## 6.5 Boundary Type 3: Responsibility Boundaries

A **responsibility boundary** defines what a component is accountable for—and what it is not.

It answers:

- What claims may this component make?
- What guarantees does it explicitly not provide?
- Where does responsibility transfer?

### Example: Responsibility Declaration

```python
RETRIEVER_RESPONSIBILITY = {
    "provides_relevant_candidates": True,
    "provides_complete_coverage": False,
    "guarantees_correctness": False
}
```

Responsibility boundaries are **documentation enforced by design**:

- components must declare scope
- downstream systems may not assume more
- failures are evaluated against declared responsibility

Opacity becomes tolerable when **expectations are bounded**.

---

## 6.6 Applying Boundaries to the Chapter 5 System

Revisiting the opaque pipeline from Chapter 5:

Before boundaries:

- any retrieved chunk could influence output
- synthesis implicitly inherited authority
- no component could be blamed or cleared

After boundaries:

- context admission is logged
- execution authority is constrained
- responsibility is partitioned

What changes:

- failures are smaller
- damage is localized
- audits become possible

What does not change:

- similarity is still approximate
- ranking is still probabilistic
- explanations are still incomplete

The system is **not more correct**. It is **less dangerous**.

---

## 6.7 The Shift in Questions

Without boundaries, developers ask:

> *Why did the model do this?*

With boundaries, they ask:

> *Where was this allowed to happen?*

This shift matters.

The first question assumes explainability. The second assumes responsibility.

Governable systems are built on the second assumption.

---

## 6.8 Boundaries Before Autonomy

Autonomy amplifies power. Opacity amplifies risk.

Without boundaries, the combination is reckless.

Boundaries do not enable autonomy directly. They make autonomy **possible without collapse**.

Before a system can plan, decide, or act independently, it must first:

- know where it may operate
- know what it may touch
- know what it is accountable for

Until those are explicit, more capability is not progress.

It is merely faster failure.

---

## Chapter Summary

- Boundaries constrain **flow, authority, and responsibility**
- They respond to opacity without pretending to solve it
- They restore governability, not explainability
- Opacity remains—but its impact is contained

Boundaries are not a safety feature. They are the **price of power**.

The next chapters build on this foundation.

Autonomy comes later.

And only because boundaries came first.

