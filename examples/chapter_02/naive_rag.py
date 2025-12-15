import os
import argparse
from llm_config import get_completion

class NaiveRAG:
    def __init__(self, chunk_size=100):
        self.chunk_size = chunk_size
        self.chunks = []

    def ingest(self, directory):
        """Phase 1: Ingestion (The Chunker)"""
        print(f"\n--- PHASE 1: INGESTING FROM {directory} ---")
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
        print(f"Created {len(self.chunks)} chunks.")

    def retrieve(self, query, top_k=2):
        """Phase 2: The Retrieval Trace"""
        print(f"\n--- PHASE 2: THE RETRIEVAL TRACE ---")
        query_words = set(query.lower().split())
        scored_chunks = []

        for chunk in self.chunks:
            chunk_words = set(chunk["text"].lower().split())
            score = len(query_words.intersection(chunk_words))
            scored_chunks.append((score, chunk))

        scored_chunks.sort(key=lambda x: x[0], reverse=True)
        winners = scored_chunks[:top_k]
        
        for i, (score, chunk) in enumerate(winners):
            print(f"Rank {i+1} [Score: {score}] | {chunk['source']} (Chunk {chunk['index']})")
            print(f"   Context: \"{chunk['text'].strip()}\"")
            print("-" * 30)
        
        return [chunk for score, chunk in winners if score > 0]

    def generate(self, query, retrieved_chunks):
        """Phase 3: Augmentation & Generation"""
        print(f"\n--- PHASE 3: AUGMENTATION & GENERATION ---")
        context_text = "\n\n".join([c["text"] for c in retrieved_chunks]) or "No relevant context found."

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
            print(f"Error calling LLM: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--query", type=str, default="How do I get a refund?")
    parser.add_argument("--chunk-size", type=int, default=100)
    args = parser.parse_args()

    rag = NaiveRAG(chunk_size=args.chunk_size)
    rag.ingest("knowledge_base")
    winners = rag.retrieve(args.query)
    rag.generate(args.query, winners)
