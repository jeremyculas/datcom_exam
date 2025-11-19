"""Message storage for chat history (last N messages)."""

from typing import List, Dict
from collections import deque
import sqlite3
import os
from datetime import datetime


class MessageStore:
    """Stores the last N messages in memory or SQLite."""
    
    def __init__(self, max_messages: int = 10, use_db: bool = True, db_path: str = None):
        """
        Initialize message store.
        
        Args:
            max_messages: Maximum number of messages to keep
            use_db: If True, use SQLite; otherwise use in-memory deque
            db_path: Optional custom path for SQLite database
        """
        self.max_messages = max_messages
        self.use_db = use_db
        
        if use_db:
            if db_path is None:
                db_path = os.path.join(os.path.dirname(__file__), "../../data/chat_history.db")
            
            os.makedirs(os.path.dirname(db_path), exist_ok=True)
            self.conn = sqlite3.connect(db_path, check_same_thread=False)
            self._init_db()
        else:
            self.messages = deque(maxlen=max_messages)
    
    def _init_db(self):
        """Initialize SQLite database schema."""
        cursor = self.conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                timestamp TEXT NOT NULL
            )
        """)
        self.conn.commit()
    
    def add_message(self, role: str, content: str):
        """
        Add a message to the store.
        
        Args:
            role: 'user' or 'assistant'
            content: Message content
        """
        if self.use_db:
            cursor = self.conn.cursor()
            cursor.execute("""
                INSERT INTO messages (role, content, timestamp)
                VALUES (?, ?, ?)
            """, (role, content, datetime.now().isoformat()))
            self.conn.commit()
            
            # Keep only last N messages
            cursor.execute("""
                DELETE FROM messages
                WHERE id NOT IN (
                    SELECT id FROM messages
                    ORDER BY id DESC
                    LIMIT ?
                )
            """, (self.max_messages,))
            self.conn.commit()
        else:
            self.messages.append({
                "role": role,
                "content": content,
                "timestamp": datetime.now().isoformat()
            })
    
    def get_messages(self) -> List[Dict[str, str]]:
        """
        Get all stored messages in OpenAI chat format.
        
        Returns:
            List of message dicts with 'role' and 'content' keys
        """
        if self.use_db:
            cursor = self.conn.cursor()
            cursor.execute("""
                SELECT role, content FROM messages
                ORDER BY id ASC
            """)
            rows = cursor.fetchall()
            return [{"role": row[0], "content": row[1]} for row in rows]
        else:
            return list(self.messages)
    
    def clear(self):
        """Clear all messages."""
        if self.use_db:
            cursor = self.conn.cursor()
            cursor.execute("DELETE FROM messages")
            self.conn.commit()
        else:
            self.messages.clear()
    
    def close(self):
        """Close database connection if using DB."""
        if self.use_db:
            self.conn.close()
