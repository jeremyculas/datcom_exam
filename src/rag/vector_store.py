"""Vector storage and retrieval for RAG system."""

import os
import numpy as np
from typing import List, Dict, Tuple
import chromadb
from chromadb.config import Settings


class VectorStore:
    """Manages vector storage and retrieval using ChromaDB."""
    
    def __init__(self, collection_name: str = "rag_documents", persist_directory: str = None):
        """
        Initialize vector store.
        
        Args:
            collection_name: Name of the ChromaDB collection
            persist_directory: Directory to persist ChromaDB data
        """
        if persist_directory is None:
            persist_directory = os.path.join(
                os.path.dirname(__file__), "../../data/vector_db"
            )
        
        os.makedirs(persist_directory, exist_ok=True)
        
        self.client = chromadb.PersistentClient(
            path=persist_directory,
            settings=Settings(anonymized_telemetry=False)
        )
        
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={
                "hnsw:space": "cosine",
                "hnsw:search_ef": 100  # Lower = faster search (default is ~150)
            }
        )
    
    def add_documents(self, chunks: List[Dict], embeddings: List[np.ndarray]):
        """
        Add documents and their embeddings to the vector store.
        
        Args:
            chunks: List of chunk dictionaries with 'text' and 'metadata'
            embeddings: List of embedding vectors
        """
        # Generate unique IDs using doc_id and chunk_id from metadata
        ids = []
        for chunk in chunks:
            doc_id = chunk["metadata"].get("doc_id", "unknown")
            chunk_id = chunk["metadata"].get("chunk_id", 0)
            ids.append(f"{doc_id}_chunk_{chunk_id}")
        
        texts = [chunk["text"] for chunk in chunks]
        metadatas = [chunk["metadata"] for chunk in chunks]
        embeddings_list = [emb.tolist() for emb in embeddings]
        
        self.collection.add(
            ids=ids,
            embeddings=embeddings_list,
            documents=texts,
            metadatas=metadatas
        )
    
    def search(self, query_embedding: np.ndarray, top_k: int = 5) -> List[Dict]:
        """
        Search for similar documents.
        
        Args:
            query_embedding: Query embedding vector
            top_k: Number of results to return
            
        Returns:
            List of result dictionaries with 'text', 'metadata', and 'score'
        """
        results = self.collection.query(
            query_embeddings=[query_embedding.tolist()],
            n_results=top_k
        )
        
        formatted_results = []
        if results['ids'] and len(results['ids'][0]) > 0:
            for i in range(len(results['ids'][0])):
                formatted_results.append({
                    "text": results['documents'][0][i],
                    "metadata": results['metadatas'][0][i],
                    "score": 1 - results['distances'][0][i]  # Convert distance to similarity
                })
        
        return formatted_results
    
    def get_collection_size(self) -> int:
        """Get the number of documents in the collection."""
        return self.collection.count()

