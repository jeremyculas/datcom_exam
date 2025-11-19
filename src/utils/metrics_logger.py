"""Centralized metrics logging for the dashboard."""

import json
import os
from datetime import datetime
from typing import Dict, Any
from pathlib import Path


class MetricsLogger:
    """Log metrics for dashboard visualization."""
    
    def __init__(self, metrics_dir: str = "logs"):
        self.metrics_dir = Path(metrics_dir)
        self.metrics_dir.mkdir(exist_ok=True)
    
    def log_chat_metrics(self, metrics: Dict[str, Any]):
        """Log chat interaction metrics."""
        log_file = self.metrics_dir / "chat_metrics.json"
        self._append_to_log(log_file, {
            **metrics,
            "timestamp": datetime.now().isoformat()
        })
    
    def log_rag_metrics(self, metrics: Dict[str, Any]):
        """Log RAG retrieval metrics."""
        log_file = self.metrics_dir / "rag_metrics.json"
        self._append_to_log(log_file, {
            **metrics,
            "timestamp": datetime.now().isoformat()
        })
    
    def log_agent_metrics(self, metrics: Dict[str, Any]):
        """Log planning agent metrics."""
        log_file = self.metrics_dir / "agent_metrics.json"
        self._append_to_log(log_file, {
            **metrics,
            "timestamp": datetime.now().isoformat()
        })
    
    def log_code_assistant_metrics(self, metrics: Dict[str, Any]):
        """Log code assistant metrics."""
        log_file = self.metrics_dir / "code_assistant_metrics.json"
        self._append_to_log(log_file, {
            **metrics,
            "timestamp": datetime.now().isoformat()
        })
    
    def _append_to_log(self, log_file: Path, entry: Dict[str, Any]):
        """Append entry to JSON log file."""
        # Read existing data
        if log_file.exists():
            with open(log_file, 'r') as f:
                try:
                    data = json.load(f)
                    if not isinstance(data, list):
                        data = [data]
                except json.JSONDecodeError:
                    data = []
        else:
            data = []
        
        # Append new entry
        data.append(entry)
        
        # Write back
        with open(log_file, 'w') as f:
            json.dump(data, f, indent=2)

