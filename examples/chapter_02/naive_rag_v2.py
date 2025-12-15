import os
import re
import argparse
from llm_config import get_completion

class ImprovedRAG:
    def __init__(self, chunk_size=100):
        self.chunk_size = chunk_size
        self.chunks = []
        # Basic stopword list to prevent "Noise Wins"
        self.stopwords = {"a", "the", "is", "of", "and", "to", "in"}

    def normalize(self, text):
        """The 'Normalization Knob': Cleans text for better matching."""
        # Lowercase and remove non-alphanumeric chars
        text = text.lower()
        words = re.findall(r'\w+', text)
        # Filter out stopwords
        return set([w for w in words if w not in self.stopwords])

    def ingest(self, directory):
        """Phase 1: Ingestion remains character-based (for now)."""
        # ... (same as Chapter 2)
        print(f"Ingested {len(self.chunks)} chunks.")

    def retrieve(self, query, top_k=2):
        """Phase 2: Improved Retrieval Trace."""
        print(f"\n--- PHASE 2: THE IMPROVED RETRIEVAL TRACE ---")
        query_tokens = self.normalize(query)
        print(f"Normalized Query: {query_tokens}")
        
        scored_chunks = []
        for chunk in self.chunks:
            chunk_tokens = self.normalize(chunk["text"])
            score = len(query_tokens.intersection(chunk_tokens))
            scored_chunks.append((score, chunk))

        scored_chunks.sort(key=lambda x: x[0], reverse=True)
        winners = scored_chunks[:top_k]
        
        for i, (score, chunk) in enumerate(winners):
            print(f"Rank {i+1} [Score: {score}] | {chunk['source']} (Chunk {chunk['index']})")
            print(f"   Context: \"{chunk['text'].strip()}\"")
            print("-" * 30)
        
        return [chunk for score, chunk in winners if score > 0]

    def generate(self, query, retrieved_chunks):
        """Phase 3: Augmentation & Generation."""
        # ... (same as Chapter 2, calling get_completion):wq
