#!/usr/bin/env python3
"""Generate sample metrics for dashboard testing."""

import json
import random
from datetime import datetime, timedelta
from pathlib import Path
from src.utils.metrics_logger import MetricsLogger

def generate_sample_metrics():
    """Generate sample metrics for all components."""
    
    logger = MetricsLogger()
    
    print("Generating sample metrics for dashboard...")
    print("=" * 70)
    
    # Generate chat metrics
    print("\n📊 Generating chat metrics...")
    base_time = datetime.now() - timedelta(hours=24)
    
    for i in range(20):
        timestamp = base_time + timedelta(hours=i * 1.2)
        logger.log_chat_metrics({
            "latency_ms": random.randint(800, 2000),
            "cost": random.uniform(0.001, 0.01),
            "prompt_tokens": random.randint(100, 500),
            "completion_tokens": random.randint(50, 300),
            "total_tokens": random.randint(150, 800),
            "timestamp": timestamp.isoformat()
        })
    print(f"  ✓ Generated 20 chat interaction metrics")
    
    # Generate RAG metrics
    print("\n📊 Generating RAG metrics...")
    for i in range(30):
        timestamp = base_time + timedelta(hours=i * 0.8)
        logger.log_rag_metrics({
            "retrieval_time_ms": random.randint(150, 350),
            "accuracy": random.uniform(0.7, 0.95),
            "num_results": 5,
            "timestamp": timestamp.isoformat()
        })
    print(f"  ✓ Generated 30 RAG query metrics")
    
    # Generate agent metrics
    print("\n📊 Generating agent metrics...")
    for i in range(15):
        timestamp = base_time + timedelta(hours=i * 1.6)
        success = random.random() > 0.2  # 80% success rate
        logger.log_agent_metrics({
            "success": success,
            "iterations": random.randint(2, 5),
            "tool_calls": random.randint(4, 8),
            "timestamp": timestamp.isoformat()
        })
    print(f"  ✓ Generated 15 agent planning metrics")
    
    # Generate code assistant metrics
    print("\n📊 Generating code assistant metrics...")
    for i in range(12):
        timestamp = base_time + timedelta(hours=i * 2)
        success = random.random() > 0.3  # 70% success rate
        attempts = 1 if success and random.random() > 0.3 else random.randint(2, 3)
        logger.log_code_assistant_metrics({
            "success": success,
            "attempts": attempts,
            "language": random.choice(["python", "rust", "javascript"]),
            "timestamp": timestamp.isoformat()
        })
    print(f"  ✓ Generated 12 code assistant task metrics")
    
    print("\n" + "=" * 70)
    print("✅ Sample metrics generated successfully!")
    print("\nMetrics saved to:")
    print("  - logs/chat_metrics.json")
    print("  - logs/rag_metrics.json")
    print("  - logs/agent_metrics.json")
    print("  - logs/code_assistant_metrics.json")
    print("\n💡 Run the dashboard to view metrics:")
    print("   streamlit run dashboard.py")


if __name__ == "__main__":
    generate_sample_metrics()

