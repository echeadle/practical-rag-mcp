import os
import re
import argparse
from llm_config import get_completion

class ImprovedRAG:
    def __init__(self, chunk_size=100, min_score=1):
        self.chunk_size = chunk_size
        self.min_score = min_score
        self.chunks = []
        # The "Noise Filter": Words that carry no semantic weight
        self.stopwords = {"a", "an", "the", "is", "of", "and", "to", "in", "it", "for", "how", "do", "i"}

    def normalize(self, text):
        """
        The 'Normalization Knob'. 
        Transforms "Refunds?" into {"refund"}.
        """
        # 1. Lowercase everything
        text = text.lower()
        # 2. Remove punctuation and split into words
        words = re.findall(r'\w+', text)
        # 3. Filter out stopwords
        return set([w for w in words if w not in self.stopwords])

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
            # Intersection finds overlap between normalized query and normalized chunk
            score = len(query_tokens.intersection(chunk_tokens))
            scored_chunks.append((score, chunk))

        # Sort by score (highest first)
        scored_chunks.sort(key=lambda x: x[0], reverse=True)
        
        winners = []
        for i, (score, chunk) in enumerate(scored_chunks[:top_k]):
            print(f"Rank {i+1} [Score: {score}] | {chunk['source']} (Chunk {chunk['index']})")
            print(f"   Tokens Found: {query_tokens.intersection(self.normalize(chunk['text']))}")
            print(f"   Raw Text: \"{chunk['text'].strip()}\"")
            print("-" * 30)
            
            if score >= self.min_score:
                winners.append(chunk)
        
        return winners

    def generate(self, query, retrieved_chunks):
        """Phase 3: Augmentation & Generation."""
        print(f"\n--- PHASE 3: AUGMENTATION & GENERATION ---")
        
        context_text = "\n\n".join([c["text"] for c in retrieved_chunks])
        if not retrieved_chunks:
            context_text = "No relevant context found."

        prompt = f"""Use the following context to answer the question.
If the answer isn't in the context, say you don't know.

CONTEXT:
{context_text}

QUESTION:
{query}
"""
        print("Sending prompt to LLM...")
        try:
            response = get_completion(prompt)
            print(f"\nLLM RESPONSE:\n{response}")
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--query", type=str, default="How do I get a refund?")
    parser.add_argument("--min-score", type=int, default=1, help="Minimum tokens required to pass the gate")
    args = parser.parse_args()

    rag = ImprovedRAG(min_score=args.min_score)
    rag.ingest("knowledge_base")
    winners = rag.retrieve(args.query)
    rag.generate(args.query, winners)
