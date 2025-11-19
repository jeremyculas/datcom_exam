import sys
import os
import time

# Add src to path
sys.path.append(os.getcwd())

from src.rag.ingest import DocumentIngester
from src.rag.embedder import Embedder
from src.rag.vector_store import VectorStore

def ingest_corpus():
    print("Starting Full Corpus Ingestion (50MB+)...")
    
    ingester = DocumentIngester(chunk_size=1000, chunk_overlap=200)
    embedder = Embedder()
    vector_store = VectorStore()
    
    start_time = time.time()
    
    # Ingest
    print("Chunking documents...")
    chunks = ingester.ingest_directory("data/pdfs")
    print(f"Total chunks generated: {len(chunks)}")
    
    # Embed and Store
    print("Embedding and storing in batches...")
    batch_size = 500
    total_embedded = 0
    
    for i in range(0, len(chunks), batch_size):
        batch = chunks[i:i + batch_size]
        texts = [c["text"] for c in batch]
        
        embeddings = embedder.embed_batch(texts)
        vector_store.add_documents(batch, embeddings)
        
        total_embedded += len(batch)
        print(f"Processed {total_embedded}/{len(chunks)} chunks...")
    
    duration = time.time() - start_time
    print(f"\nIngestion Complete in {duration:.1f} seconds!")
    print(f"Total Documents in Store: {vector_store.get_collection_size()}")

if __name__ == "__main__":
    ingest_corpus()

