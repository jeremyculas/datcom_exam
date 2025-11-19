"""QA system with retrieval and citation."""

import time
from typing import List, Dict
from openai import OpenAI
from src.chat.config import OPENAI_BASE_URL, OPENAI_API_KEY, MODEL_NAME
from src.rag.embedder import Embedder
from src.rag.vector_store import VectorStore
from src.utils.metrics_logger import MetricsLogger


class QASystem:
    """Retrieval-augmented QA system with citations."""
    
    def __init__(self, vector_store: VectorStore, embedder: Embedder):
        """
        Initialize QA system.
        
        Args:
            vector_store: VectorStore instance
            embedder: Embedder instance
        """
        self.vector_store = vector_store
        self.embedder = embedder
        self.client = OpenAI(
            base_url=OPENAI_BASE_URL,
            api_key=OPENAI_API_KEY
        )
        self.metrics_logger = MetricsLogger()
    
    def answer_question(self, question: str, top_k: int = 5) -> Dict:
        """
        Answer a question using RAG with citations.
        
        Args:
            question: User's question
            top_k: Number of retrieved chunks to use
            
        Returns:
            Dictionary with 'answer', 'citations', and 'retrieval_time_ms'
        """
        # Retrieve relevant chunks
        retrieval_start = time.time()
        query_embedding = self.embedder.embed_text(question)
        retrieved_chunks = self.vector_store.search(query_embedding, top_k=top_k)
        retrieval_time_ms = int((time.time() - retrieval_start) * 1000)
        
        # Build context with citations
        context_parts = []
        citations = []
        
        for i, chunk in enumerate(retrieved_chunks):
            citation_id = i + 1
            source = chunk['metadata'].get('filename', 'Unknown')
            page = chunk['metadata'].get('page', 'N/A')
            chunk_id = chunk['metadata'].get('chunk_id', 'N/A')
            
            # Include page info in context for LLM
            context_parts.append(f"[{citation_id}] (Source: {source}, Page: {page}) {chunk['text']}")
            
            citations.append({
                "id": citation_id,
                "source": source,
                "page": page,
                "chunk_id": chunk_id,
                "text": chunk['text'][:200] + "..." if len(chunk['text']) > 200 else chunk['text']
            })
        
        context = "\n\n".join(context_parts)
        
        # Generate answer with citations
        prompt = f"""Answer the following question using the provided context. 
Include inline citations using [1], [2], etc. to reference the sources.

Context:
{context}

Question: {question}

Answer:"""
        
        response = self.client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {"role": "system", "content": "You are a helpful assistant that provides accurate answers with citations."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7
        )
        
        answer = response.choices[0].message.content
        
        # Log metrics for dashboard
        self.metrics_logger.log_rag_metrics({
            "retrieval_time_ms": retrieval_time_ms,
            "num_results": len(citations)
        })
        
        return {
            "answer": answer,
            "citations": citations,
            "retrieval_time_ms": retrieval_time_ms
        }
