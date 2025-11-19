"""Embedding generation for RAG system."""

from typing import List
import numpy as np
from chromadb.utils import embedding_functions


class Embedder:
    """Handles text embedding generation using ChromaDB's default embedder (Sentence Transformers)."""
    
    def __init__(self, model: str = "all-MiniLM-L6-v2"):
        """
        Initialize embedder.
        
        Args:
            model: Embedding model name (default is handled by Chroma)
        """
        # Use Chroma's default embedding function (ONNX MiniLM)
        self.embedding_fn = embedding_functions.DefaultEmbeddingFunction()
    
    def embed_text(self, text: str) -> np.ndarray:
        """
        Generate embedding for a single text.
        
        Args:
            text: Text to embed
            
        Returns:
            Embedding vector as numpy array
        """
        embeddings = self.embedding_fn([text])
        return np.array(embeddings[0])
    
    def embed_batch(self, texts: List[str], batch_size: int = 100) -> List[np.ndarray]:
        """
        Generate embeddings for a batch of texts.
        
        Args:
            texts: List of texts to embed
            batch_size: Number of texts to process at once
            
        Returns:
            List of embedding vectors
        """
        embeddings = []
        
        # Process in batches
        for i in range(0, len(texts), batch_size):
            batch = texts[i:i + batch_size]
            batch_embeddings = self.embedding_fn(batch)
            embeddings.extend([np.array(emb) for emb in batch_embeddings])
        
        return embeddings
