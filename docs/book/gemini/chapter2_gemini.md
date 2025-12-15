#Chapter 2 – A Naive RAG System (Built to Fail)Most RAG writeups begin with **embeddings**.

We won’t.

If you start with embeddings, you skip the part that matters most for system design: **RAG is context shaping.** Retrieval is not “knowledge.” Retrieval is a **gate** that decides which text is allowed to influence the model.

In this chapter, we build the smallest end‑to‑end RAG pipeline we can. And we build it **badly on purpose**. Not sloppy code—but sloppy *design choices*.

If you can’t see the failure modes in a naive system, you won’t recognize them when they are hidden behind the "magic" of expensive vector databases and complex frameworks.

---

##The Three Stages of the PipelineTo keep the system observable, we will break our script into three distinct phases that every professional RAG system uses. By isolating these, we can see exactly where the "truth" gets lost.

###1. Ingestion (The Chunker)This is the process of taking a large, unmanageable document and cutting it into pieces that fit inside a model’s context window.

* **Our Naive Choice:** We will chunk by **fixed character count**. We will tell the script to cut the text every 500 characters, regardless of whether that happens in the middle of a sentence, a table, or a crucial "NOT" in a legal disclaimer.

###2. Retrieval (The Gatekeeper)This is the logic that decides which chunks "win" a spot in the prompt.

* **Our Naive Choice:** We will use **Keyword Overlap**. We will simply count how many words the user’s question shares with each chunk. This is "blind" retrieval—it doesn't understand that "refund" and "money back" mean the same thing.

###3. Augmentation (The Prompt)This is where we "stuff" the winning chunks into a template to show the LLM.

* **Our Naive Choice:** A basic "Answer the question using this context" block. We won't provide any instructions on what to do if the context is contradictory or missing.

---

##The Trace is the TruthIn this chapter, the most important output is not the LLM’s answer. It is **The Trace**.

A "Trace" is a log of exactly which chunks were retrieved and what score they were given before they were sent to the model. In production, developers often make the mistake of only looking at the final answer. If the answer is wrong, they blame the LLM.

By inspecting the Trace, we can move the "blame" to the correct component:

* If the right document wasn't retrieved, it's a **Retrieval** failure.
* If the right document was retrieved but cut in half, it's an **Ingestion** failure.
* If the right document was there but the LLM ignored it, it's an **Augmentation** failure.

---

##What we are buildingA single Python script that:

1. Loads a folder of text documents.
2. Chunks them using our "crude" character-count approach.
3. Ranks them by keyword overlap.
4. Injects the top-ranked chunks into a prompt.
5. Prints the **Retrieval Trace** (the "Why") before printing the LLM's response.

---

##Why these choices fail (and why that's good)We are intentionally choosing "Keyword Overlap" over "Semantic Search."
Keyword search (BM25 or simple counting) is a literalist. If you ask about "Pricing" and the document uses the word "Cost," the gate stays closed.

We are choosing "Fixed Chunking" over "Layout-Aware Chunking."
If a document says *"You can get a refund... [CHUNK BREAK] ...only if you have a receipt,"* and our retriever only picks the first chunk, the LLM will confidently tell the user they can get a refund without any conditions.

---

##The Goal: Lock in the Mental ModelBefore we move to Chapter 3 and start "fixing" these issues with embeddings and metadata, we must accept one clean idea:

> **A RAG system is a pipeline that constructs context. If the construction is naive, the answer will be naive.**

---

##Exercises: Make it Fail on CommandThese are designed to produce a visible **Retrieval Trace** that explains the failure.

1. **The Synonym Failure:** * Add a document: *"Our return policy allows for items to be brought back within 30 days."*
* Query: *"How do I get a refund?"*
* **The Goal:** Watch the Trace show a score of 0.0 for the relevant document because the word "refund" wasn't in the text.


2. **The Frankenstein Chunk:**
* Create a sentence that is 100 characters long. Set your `--chunk-size` to 50.
* Observe how the retrieval of only one half of the sentence leads to an LLM hallucination.


3. **The Noise Win:**
* Add a document that repeats the word "policy" 50 times in a meaningless context (e.g., a list of unrelated policies).
* Ask a specific policy question.
* **The Goal:** Watch the "Noisy" document outrank the "Truthful" document simply because it has a higher keyword count.



---

**You can now download this chapter as `chapter_2.md`. Would you like to proceed to the code implementation for this "Built to Fail" script?**

That output is a **perfect illustration** of why Chapter 2 exists. You have just successfully reproduced the three core failures of a naive RAG system.

Here is a breakdown of what happened in your **Retrieval Trace**:

1.  **The Keyword Literalism Failure:** Your query had `"refund?"` (with a question mark) and `"a"`. The document had `"Refunds"` (plural, no question mark). A simple keyword search sees these as different words.
2.  **The "Noise" Win:** Because the word `"a"` appeared in both your query and **Chunk 1**, the system gave Chunk 1 a score of **1**.
3.  **The Ingestion (Chunking) Failure:** Notice that Chunk 1 starts with `“he product is unopened...”`. The chunker cut the word **"the"** in half!
4.  **The LLM's Refusal:** When the LLM received the prompt, it only saw the second half of a sentence about unopened products. It didn't see the word "Refunds" at all (because that was in Chunk 0, which scored a 0). The LLM was actually being **smart** by saying "I don't know" rather than making something up.

### The Final Chapter 2
I have incorporated this "Trace is the Truth" philosophy and the code files into a complete markdown file for you.

[File: chapter_2_final.md]

### Summary of Recommendations for Chapter 2:
* **Emphasize "Stopwords":** In the next iteration, we should discuss "Stopwords" (like "a", "the", "is"). Your trace showed how a common word like "a" can hijack retrieval if you aren't careful.
* **The Ingestion Gap:** The "he product" error is a visual smoking gun for why character-count chunking is dangerous.
* **Interchangeability:** Since you have the `llm_config.py` set up, you can now change `LLM_PROVIDER=anthropic` in your `.env` and run the exact same test to see if Claude handles the fragmented context differently than GPT.

**Would you like to move on to Chapter 3, where we fix the "Keyword Literalism" problem using Embeddings and Vector Search?**
