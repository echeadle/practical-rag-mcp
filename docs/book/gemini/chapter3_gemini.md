#Chapter 3 – Improving Retrieval Without Hiding ItIn Chapter 2, we built a system that failed on "literalism." It ran exactly as designed, but its design was too rigid to be useful. It couldn't see that "Refunds" and "refund?" were essentially the same word.

In this chapter, we improve retrieval by turning the **Normalization Knob**.

However, we will not jump to "black box" AI solutions yet. Every improvement we make must be **Observable** (visible in the Trace) and **Causal** (linked to a specific line of code). If the system gets smarter, you must be able to prove why.

---

##The Normalization PipelineWhen a human reads "How do I get a refund?", they instinctively ignore the word "a" and know that "refund?" is just the word "refund." To make our retriever do the same, we introduce a **Normalization Pipeline**:

1. **Lowercasing:** "Policy" becomes "policy."
2. **Punctuation Stripping:** "refund?" becomes "refund."
3. **Stopword Filtering:** "the," "a," and "is" are discarded so they don't create "Noise Matches" (where a chunk wins just because it has the word "the" five times).
4. **Stemming:** "refunds" becomes "refund" so that plurals match singular queries.

---

##1. The Implementation: `improved_rag.py`This version of the script introduces a `normalize()` method. We continue to use our interchangeable `llm_config.py` from Chapter 2, keeping the LLM choice (OpenAI or Anthropic) separate from our RAG logic.

```python
import os
import re
import argparse
from llm_config import get_completion

class ImprovedRAG:
    def __init__(self, chunk_size=100, min_score=1):
        self.chunk_size = chunk_size
        self.min_score = min_score
        self.chunks = []
        # The Noise Filter: Common words that hijack keyword scores
        self.stopwords = {"a", "an", "the", "is", "of", "and", "to", "in", "it", "for", "how", "do", "i"}

    def normalize(self, text):
        """
        The 'Normalization Knob' + A simple 'Stemming' rule.
        Transforms "Refunds?" into {"refund"}.
        """
        text = text.lower()
        # Remove punctuation and split into words
        words = re.findall(r'\w+', text)
        
        normalized_words = []
        for w in words:
            if w in self.stopwords:
                continue
            
            # THE STEMMING RULE: 
            # Strip 's' to find the root. Without this, "refund" != "refunds".
            if w.endswith('s') and len(w) > 3: w = w[:-1]
            if w.endswith('es') and len(w) > 4: w = w[:-2]
            if w.endswith('ed') and len(w) > 4: w = w[:-2]
            
            normalized_words.append(w)
            
        return set(normalized_words)

    def ingest(self, directory):
        """Phase 1: Ingestion (Still crude character-count for observation)"""
        print(f"--- PHASE 1: INGESTING FROM {directory} ---")
        if not os.path.exists(directory):
            os.makedirs(directory)
            with open(f"{directory}/policy.txt", "w") as f:
                f.write("Our return policy allows for items to be brought back within thirty days. ")
                f.write("Refunds are available if the product is unopened and you have a receipt.")

        for filename in os.listdir(directory):
            if filename.endswith(".txt"):
                with open(os.path.join(directory, filename), 'r') as f:
                    content = f.read()
                    for i in range(0, len(content), self.chunk_size):
                        self.chunks.append({
                            "source": filename,
                            "index": i // self.chunk_size,
                            "text": content[i:i + self.chunk_size]
                        })
        print(f"Created {len(self.chunks)} chunks.\n")

    def retrieve(self, query, top_k=2):
        """Phase 2: The Improved Retrieval Trace."""
        print(f"--- PHASE 2: THE IMPROVED RETRIEVAL TRACE ---")
        query_tokens = self.normalize(query)
        print(f"Normalized Query Tokens: {query_tokens}")
        
        scored_chunks = []
        for chunk in self.chunks:
            chunk_tokens = self.normalize(chunk["text"])
            # Intersection finds overlap between normalized words
            score = len(query_tokens.intersection(chunk_tokens))
            scored_chunks.append((score, chunk))

        scored_chunks.sort(key=lambda x: x[0], reverse=True)
        
        winners = []
        for i, (score, chunk) in enumerate(scored_chunks[:top_k]):
            print(f"Rank {i+1} [Score: {score}] | {chunk['source']} (Chunk {chunk['index']})")
            # Trace exactly which tokens caused the match
            print(f"   Tokens Found: {query_tokens.intersection(self.normalize(chunk['text']))}")
            print(f"   Raw Text: \"{chunk['text'].strip()}\"")
            print("-" * 30)
            
            if score >= self.min_score:
                winners.append(chunk)
        
        return winners

    def generate(self, query, retrieved_chunks):
        """Phase 3: Augmentation & Generation."""
        print(f"\n--- PHASE 3: AUGMENTATION & GENERATION ---")
        context_text = "\n\n".join([c["text"] for c in retrieved_chunks]) or "No relevant context found."

        prompt = f"Use the context to answer.\\n\\nCONTEXT:\\n{context_text}\\n\\nQUESTION:\\n{query}"
        print("Sending prompt to LLM...")
        response = get_completion(prompt)
        print(f"\nLLM RESPONSE:\n{response}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--query", type=str, default="How do I get a refund?")
    parser.add_argument("--min-score", type=int, default=1)
    args = parser.parse_args()

    rag = ImprovedRAG(min_score=args.min_score)
    rag.ingest("knowledge_base")
    winners = rag.retrieve(args.query)
    rag.generate(args.query, winners)

```

---

##2. Observations: The Stemming WinWhen we run this code, our **Retrieval Trace** finally shows a successful connection.

In Chapter 2, "Refunds" (plural) and "refund" (singular) were different. Now, because of our crude stemming rule (`if w.endswith('s'): w = w[:-1]`), both are reduced to the token `refund`.

**The Trace confirms the victory:**
`Rank 1 [Score: 1] | Tokens Found: {'refund'}`

The "gate" opens, the LLM sees the text about refunds, and it provides the correct answer. We have improved the system using nothing but simple Python logic.

---

##3. The Structural Limit: "Money Back" vs. "Refund"We have pushed keyword retrieval as far as it can go, but a massive wall remains: **Semantics.**

Try running the script with this query:
`python improved_rag.py --query "What is the money back policy?"`

**The Trace will show Score: 0.**
**Why?** Because the document uses the word "Refund," but the user used "Money back."

No amount of lowercasing, punctuation stripping, or suffix removal can bridge the gap between two different words that mean the same thing. This is the "Semantic Gap."

##Exercises1. **The "Noise" Audit:** Add a document that repeats the word "policy" 100 times. Does it still outrank the "truth" document? (Note: It shouldn't, unless your query also uses the word "policy").
2. **Threshold Sensitivity:** Run the query with `--min-score 2`. Notice how the system admits "I don't know" rather than guessing. This is **Context Discipline**.
3. **Stemming Failure:** Add the word "Batteries" to a document. Query "Battery." Does our simple `[:-1]` rule handle the `ies` -> `y` transformation? (Spoiler: No).

---

##Chapter TakeawayRetrieval is not magic; it is a series of policy decisions encoded as code. By adding normalization and stemming, we made the system smarter while maintaining **Causal Clarity**.

If keyword methods could solve the "Money back" vs. "Refund" problem, we wouldn't need fancy AI. But they can't. To solve that, we must move from matching **letters** to matching **meaning**.

In the next chapter, we introduce **Semantic Retrieval (Embeddings)**—but we will bring our Trace philosophy with us so we don't get lost in the math.
