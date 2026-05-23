"""
Embeddings utility for generating vector representations of text.
Uses Sentence-Transformers for local, free embeddings.
"""

from sentence_transformers import SentenceTransformer
from typing import List, Union
import numpy as np
import os
from dotenv import load_dotenv

load_dotenv()


class EmbeddingGenerator:
    """
    Handles text embedding generation using Sentence-Transformers.
    """
    
    def __init__(self, model_name: str = None):
        """
        Initialize the embedding generator.
        
        Args:
            model_name: Name of the sentence-transformers model.
                       Defaults to all-MiniLM-L6-v2 (384 dimensions, fast)
        """
        self.model_name = model_name or os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
        print(f"Loading embedding model: {self.model_name}")
        self.model = SentenceTransformer(self.model_name)
        self.dimension = self.model.get_sentence_embedding_dimension()
        print(f"Model loaded. Embedding dimension: {self.dimension}")
    
    def embed_text(self, text: Union[str, List[str]]) -> Union[np.ndarray, List[np.ndarray]]:
        """
        Generate embeddings for text.
        
        Args:
            text: Single string or list of strings to embed
            
        Returns:
            Numpy array of embeddings (single or batch)
        """
        if isinstance(text, str):
            return self.model.encode(text, convert_to_numpy=True)
        else:
            return self.model.encode(text, convert_to_numpy=True)
    
    def embed_query(self, query: str) -> np.ndarray:
        """
        Generate embedding for a search query.
        Optimized for retrieval tasks.
        
        Args:
            query: Search query string
            
        Returns:
            Numpy array embedding
        """
        return self.model.encode(query, convert_to_numpy=True)
    
    def embed_documents(self, documents: List[str]) -> List[np.ndarray]:
        """
        Generate embeddings for multiple documents.
        
        Args:
            documents: List of document strings
            
        Returns:
            List of numpy array embeddings
        """
        return self.model.encode(documents, convert_to_numpy=True, show_progress_bar=True)
    
    def cosine_similarity(self, emb1: np.ndarray, emb2: np.ndarray) -> float:
        """
        Calculate cosine similarity between two embeddings.
        
        Args:
            emb1: First embedding vector
            emb2: Second embedding vector
            
        Returns:
            Similarity score between 0 and 1
        """
        dot_product = np.dot(emb1, emb2)
        norm1 = np.linalg.norm(emb1)
        norm2 = np.linalg.norm(emb2)
        return dot_product / (norm1 * norm2)
    
    def find_most_similar(self, query: str, candidates: List[str], top_k: int = 5) -> List[tuple]:
        """
        Find most similar candidates to a query.
        
        Args:
            query: Query string
            candidates: List of candidate strings
            top_k: Number of top results to return
            
        Returns:
            List of (index, similarity_score, text) tuples
        """
        query_emb = self.embed_query(query)
        candidate_embs = self.embed_documents(candidates)
        
        similarities = []
        for i, cand_emb in enumerate(candidate_embs):
            sim = self.cosine_similarity(query_emb, cand_emb)
            similarities.append((i, sim, candidates[i]))
        
        # Sort by similarity (descending)
        similarities.sort(key=lambda x: x[1], reverse=True)
        
        return similarities[:top_k]


# Global instance (lazy loaded)
_embedder = None

def get_embedder() -> EmbeddingGenerator:
    """Get or create global embedder instance."""
    global _embedder
    if _embedder is None:
        _embedder = EmbeddingGenerator()
    return _embedder


if __name__ == "__main__":
    # Test the embedder
    embedder = get_embedder()
    
    # Test single embedding
    text = "Learn Python programming for beginners"
    emb = embedder.embed_text(text)
    print(f"\nEmbedding for: '{text}'")
    print(f"Shape: {emb.shape}")
    print(f"First 5 values: {emb[:5]}")
    
    # Test similarity
    query = "Python tutorial"
    candidates = [
        "Learn Python programming for beginners",
        "JavaScript crash course",
        "Python for data science",
        "How to cook pasta"
    ]
    
    print(f"\nFinding similar to: '{query}'")
    results = embedder.find_most_similar(query, candidates, top_k=3)
    for i, (idx, score, text) in enumerate(results, 1):
        print(f"{i}. [{score:.3f}] {text}")
