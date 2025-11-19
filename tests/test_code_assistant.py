"""Tests for Task 3.4: Self-Healing Code Assistant."""

import pytest
import os
import tempfile
from src.code_assistant.assistant import CodeAssistant


class TestCodeAssistant:
    """Test code assistant."""
    
    def test_extract_code_blocks(self):
        """Test code block extraction."""
        assistant = CodeAssistant()
        
        text = "Here's some code:\n```python\ndef hello():\n    print('world')\n```"
        blocks = assistant._extract_code_blocks(text)
        
        assert len(blocks) == 1
        assert blocks[0]["language"] == "python"
        assert "def hello()" in blocks[0]["code"]
    
    def test_write_code_to_file(self):
        """Test writing code to file."""
        with tempfile.TemporaryDirectory() as tmpdir:
            assistant = CodeAssistant(work_dir=tmpdir)
            
            code = "def test():\n    return 42"
            filepath = assistant._write_code_to_file(code, "python", "test_code")
            
            assert os.path.exists(filepath)
            assert filepath.endswith(".py")
            
            with open(filepath) as f:
                assert "def test()" in f.read()

