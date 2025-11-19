"""Tests for Task 3.2: Retrieval-Augmented QA."""

import pytest
import numpy as np
from src.rag.ingest import DocumentIngester
from src.rag.embedder import Embedder
from src.rag.vector_store import VectorStore


class TestDocumentIngester:
    """Test document ingestion."""
    
    def test_chunk_text(self):
        """Test text chunking."""
        ingester = DocumentIngester(chunk_size=100, chunk_overlap=20)
        text = "A" * 250
        
        chunks = ingester.chunk_text(text)
        
        assert len(chunks) > 0
        assert all("text" in chunk for chunk in chunks)
        assert all("metadata" in chunk for chunk in chunks)
    
    def test_chunk_overlap(self):
        """Test chunk overlap."""
        ingester = DocumentIngester(chunk_size=100, chunk_overlap=20)
        text = "A" * 200
        
        chunks = ingester.chunk_text(text)
        
        if len(chunks) > 1:
            # Check overlap between consecutive chunks
            chunk1_end = chunks[0]["text"][-20:]
            chunk2_start = chunks[1]["text"][:20]
            assert chunk1_end == chunk2_start


class TestVectorStore:
    """Test vector store."""
    
    def test_vector_store_initialization(self):
        """Test VectorStore can be initialized."""
        store = VectorStore(collection_name="test_collection")
        assert store.collection is not None
    
    def test_add_and_search(self):
        """Test adding documents and searching."""
        store = VectorStore(collection_name="test_search")
        
        chunks = [
            {"text": "Python is a programming language", "metadata": {"doc_id": "test_doc_1", "chunk_id": 0}},
            {"text": "Rust is a systems programming language", "metadata": {"doc_id": "test_doc_1", "chunk_id": 1}}
        ]
        
        # Create dummy embeddings
        embeddings = [
            np.random.rand(384).astype(np.float32),
            np.random.rand(384).astype(np.float32)
        ]
        
        store.add_documents(chunks, embeddings)
        
        # Search with a query embedding
        query_embedding = np.random.rand(384).astype(np.float32)
        results = store.search(query_embedding, top_k=2)
        
        assert len(results) <= 2
        assert all("text" in r for r in results)
        assert all("metadata" in r for r in results)

