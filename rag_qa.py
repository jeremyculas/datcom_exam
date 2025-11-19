"""
Task 3.2: High-Performance Retrieval-Augmented QA
Main entry point for the RAG QA system.
"""

import os
import sys
from pathlib import Path
from src.rag.ingest import DocumentIngester
from src.rag.embedder import Embedder
from src.rag.vector_store import VectorStore
from src.rag.qa_system import QASystem


def setup_rag_system(pdf_directory: str = "data/pdfs"):
    """
    Set up the RAG system by ingesting documents.
    
    Args:
        pdf_directory: Directory containing PDF files
    """
    print("Setting up RAG system...")
    
    # Initialize components
    ingester = DocumentIngester(chunk_size=1000, chunk_overlap=200)
    embedder = Embedder()
    vector_store = VectorStore()
    
    # Check if already populated
    if vector_store.get_collection_size() > 0:
        print(f"Vector store already contains {vector_store.get_collection_size()} chunks.")
        print("Using existing vector store.\n")
        return vector_store, embedder
    
    # Ingest documents
    print(f"\nIngesting documents from {pdf_directory}...")
    chunks = ingester.ingest_directory(pdf_directory)
    
    if not chunks:
        print("No chunks created. Please ensure PDF files are in the directory.")
        sys.exit(1)
    
    print(f"\nGenerating embeddings for {len(chunks)} chunks...")
    texts = [chunk["text"] for chunk in chunks]
    embeddings = embedder.embed_batch(texts, batch_size=100)
    
    print(f"\nStoring {len(chunks)} chunks in vector database...")
    vector_store.add_documents(chunks, embeddings)
    
    print(f"✓ RAG system ready with {vector_store.get_collection_size()} chunks\n")
    
    return vector_store, embedder


def main():
    """Main QA loop."""
    # Setup
    vector_store, embedder = setup_rag_system()
    qa_system = QASystem(vector_store, embedder)
    
    print("QA System Ready! Type 'exit' to quit.\n")
    
    while True:
        question = input("\nQuestion: ").strip()
        
        if not question:
            continue
        
        if question.lower() in ['exit', 'quit', 'q']:
            print("\nGoodbye!")
            break
        
        # Get answer
        result = qa_system.answer_question(question)
        
        print(f"\nAnswer: {result['answer']}")
        print(f"\nRetrieval time: {result['retrieval_time_ms']} ms")
        print(f"\nCitations:")
        for citation in result['citations']:
            page_info = f", Page {citation['page']}" if citation.get('page') != 'N/A' else ""
            print(f"  [{citation['id']}] {citation['source']}{page_info} (chunk {citation['chunk_id']})")


if __name__ == "__main__":
    main()
