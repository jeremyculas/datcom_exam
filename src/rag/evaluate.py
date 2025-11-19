"""Evaluation script for RAG retrieval accuracy."""

import json
import time
from pathlib import Path
from typing import List, Dict
from src.rag.embedder import Embedder
from src.rag.vector_store import VectorStore


class RAGEvaluator:
    """Evaluates retrieval accuracy of the RAG system."""
    
    def __init__(self, vector_store: VectorStore, embedder: Embedder):
        """
        Initialize evaluator.
        
        Args:
            vector_store: VectorStore instance
            embedder: Embedder instance
        """
        self.vector_store = vector_store
        self.embedder = embedder
    
    def evaluate_retrieval(self, questions: List[Dict], top_k: int = 5) -> Dict:
        """
        Evaluate retrieval accuracy on a set of questions.
        
        Args:
            questions: List of dicts with 'question', 'expected_sources', 'expected_chunks'
            top_k: Number of top results to check
            
        Returns:
            Dictionary with accuracy metrics
        """
        correct_retrievals = 0
        total_questions = len(questions)
        retrieval_times = []
        
        for i, qa_pair in enumerate(questions, 1):
            question = qa_pair['question']
            expected_sources = set(qa_pair.get('expected_sources', []))
            expected_chunks = set(qa_pair.get('expected_chunks', []))
            
            # Retrieve
            start_time = time.time()
            query_embedding = self.embedder.embed_text(question)
            retrieved = self.vector_store.search(query_embedding, top_k=top_k)
            retrieval_time = (time.time() - start_time) * 1000
            retrieval_times.append(retrieval_time)
            
            # Check if any expected sources/chunks are in top results
            retrieved_sources = {r['metadata'].get('filename', '') for r in retrieved}
            retrieved_chunks = {r['metadata'].get('chunk_id', -1) for r in retrieved}
            
            # Consider correct if at least one expected source/chunk is retrieved
            is_correct = (
                bool(expected_sources & retrieved_sources) or
                bool(expected_chunks & retrieved_chunks) or
                len(expected_sources) == 0  # If no expected sources specified, skip check
            )
            
            if is_correct:
                correct_retrievals += 1
            
            print(f"Q{i}/{total_questions}: {'✓' if is_correct else '✗'} "
                  f"(retrieval: {retrieval_time:.1f}ms)")
        
        accuracy = correct_retrievals / total_questions if total_questions > 0 else 0
        avg_retrieval_time = sum(retrieval_times) / len(retrieval_times) if retrieval_times else 0
        
        return {
            "total_questions": total_questions,
            "correct_retrievals": correct_retrievals,
            "accuracy": accuracy,
            "top_k": top_k,
            "avg_retrieval_time_ms": avg_retrieval_time,
            "median_retrieval_time_ms": sorted(retrieval_times)[len(retrieval_times) // 2] if retrieval_times else 0
        }


def load_questions(file_path: str) -> List[Dict]:
    """
    Load questions from JSON file.
    
    Args:
        file_path: Path to JSON file with questions
        
    Returns:
        List of question dictionaries
    """
    with open(file_path, 'r') as f:
        return json.load(f)


if __name__ == "__main__":
    # Example usage - create questions.json with your test questions
    questions_path = Path(__file__).parent.parent.parent / "data" / "questions.json"
    
    if not questions_path.exists():
        print(f"Please create {questions_path} with your test questions.")
        print("Format: [{'question': '...', 'expected_sources': [...], 'expected_chunks': [...]}, ...]")
        exit(1)
    
    questions = load_questions(str(questions_path))
    
    # Initialize components
    vector_store = VectorStore()
    embedder = Embedder()
    evaluator = RAGEvaluator(vector_store, embedder)
    
    # Evaluate
    print(f"Evaluating on {len(questions)} questions...\n")
    results = evaluator.evaluate_retrieval(questions, top_k=5)
    
    print("\n" + "="*50)
    print("EVALUATION RESULTS")
    print("="*50)
    print(f"Total Questions: {results['total_questions']}")
    print(f"Correct Retrievals: {results['correct_retrievals']}")
    print(f"Accuracy: {results['accuracy']:.2%}")
    print(f"Top-K: {results['top_k']}")
    print(f"Avg Retrieval Time: {results['avg_retrieval_time_ms']:.1f} ms")
    print(f"Median Retrieval Time: {results['median_retrieval_time_ms']:.1f} ms")
    print("="*50)

