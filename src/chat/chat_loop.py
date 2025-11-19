"""Chat loop with streaming and cost telemetry."""

import time
from typing import List, Dict
from openai import OpenAI
from src.chat.config import (
    OPENAI_BASE_URL,
    OPENAI_API_KEY,
    MODEL_NAME,
    PROMPT_TOKEN_COST_PER_1K,
    COMPLETION_TOKEN_COST_PER_1K
)
from src.chat.message_store import MessageStore
from src.utils.metrics_logger import MetricsLogger


class ChatLoop:
    """Handles chat interactions with streaming and metrics."""
    
    def __init__(self, message_store: MessageStore):
        """
        Initialize chat loop.
        
        Args:
            message_store: MessageStore instance for persistence
        """
        self.message_store = message_store
        self.client = OpenAI(
            base_url=OPENAI_BASE_URL,
            api_key=OPENAI_API_KEY
        )
        self.metrics_logger = MetricsLogger()
    
    async def process_message(self, user_message: str):
        """
        Process a user message with streaming response.
        
        Args:
            user_message: User's input message
        """
        # Add user message to store
        self.message_store.add_message("user", user_message)
        
        # Get conversation history
        messages = self.message_store.get_messages()
        
        # Start timing
        start_time = time.time()
        
        # Stream response
        print("\nAssistant: ", end="", flush=True)
        full_response = ""
        
        try:
            stream = self.client.chat.completions.create(
                model=MODEL_NAME,
                messages=messages,
                stream=True
            )
            
            for chunk in stream:
                if chunk.choices[0].delta.content is not None:
                    content = chunk.choices[0].delta.content
                    print(content, end="", flush=True)
                    full_response += content
            
            print()  # New line after streaming
            
            # Calculate metrics
            end_time = time.time()
            latency_ms = int((end_time - start_time) * 1000)
            
            # Get token usage from response (may need to make a separate call)
            # Note: Streaming responses don't include usage in chunks
            # Estimate tokens (rough approximation: 1 token ≈ 0.75 words)
            prompt_tokens = int(sum(len(msg["content"].split()) * 1.3 for msg in messages))
            completion_tokens = int(len(full_response.split()) * 1.3)
            
            # Calculate cost
            prompt_cost = (prompt_tokens / 1000) * PROMPT_TOKEN_COST_PER_1K
            completion_cost = (completion_tokens / 1000) * COMPLETION_TOKEN_COST_PER_1K
            total_cost = prompt_cost + completion_cost
            
            # Display metrics
            print(f"[stats] prompt={int(prompt_tokens)} completion={int(completion_tokens)} "
                  f"cost=${total_cost:.6f} latency={latency_ms} ms")
            
            # Log metrics for dashboard
            self.metrics_logger.log_chat_metrics({
                "latency_ms": latency_ms,
                "cost": total_cost,
                "prompt_tokens": prompt_tokens,
                "completion_tokens": completion_tokens,
                "total_tokens": prompt_tokens + completion_tokens
            })
            
            # Add assistant response to store
            self.message_store.add_message("assistant", full_response)
            
        except Exception as e:
            print(f"\nError: {e}")
            raise

