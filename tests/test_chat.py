"""Tests for Task 3.1: Conversational Core."""

import pytest
import os
import tempfile
from src.chat.message_store import MessageStore
from src.chat.chat_loop import ChatLoop


class TestMessageStore:
    """Test MessageStore functionality."""
    
    def test_in_memory_store(self):
        """Test in-memory message storage."""
        store = MessageStore(max_messages=5, use_db=False)
        
        store.add_message("user", "Hello")
        store.add_message("assistant", "Hi there!")
        
        messages = store.get_messages()
        assert len(messages) == 2
        assert messages[0]["role"] == "user"
        assert messages[0]["content"] == "Hello"
    
    def test_max_messages(self):
        """Test max messages limit."""
        store = MessageStore(max_messages=3, use_db=False)
        
        for i in range(5):
            store.add_message("user", f"Message {i}")
        
        messages = store.get_messages()
        assert len(messages) == 3
        assert messages[0]["content"] == "Message 2"  # Oldest kept
    
    def test_db_store(self):
        """Test SQLite message storage."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            # Use custom db_path to avoid affecting production DB
            store = MessageStore(max_messages=5, use_db=True, db_path=db_path)
            
            store.add_message("user", "Test message")
            messages = store.get_messages()
            
            assert len(messages) == 1
            assert messages[0]["content"] == "Test message"
            
            store.close()


class TestChatLoop:
    """Test ChatLoop functionality."""
    
    def test_chat_loop_initialization(self):
        """Test ChatLoop can be initialized."""
        store = MessageStore(max_messages=10, use_db=False)
        chat_loop = ChatLoop(message_store=store)
        
        assert chat_loop.message_store == store
        assert chat_loop.client is not None
