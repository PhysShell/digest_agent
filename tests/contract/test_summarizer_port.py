# tests/contract/test_summarizer_port.py
"""Test summarizer port contracts"""
import pytest
from core.ports import Summarizer

class FakeSummarizer(Summarizer):
    """Fake summarizer for testing the contract"""
    def summarize(self, text: str, max_points: int = 5) -> str:
        # Simple fake implementation
        lines = text.split('\n')[:max_points]
        return "• " + "\n• ".join(lines)

def test_summarizer_contract_basic():
    """Test basic summarizer contract"""
    s = FakeSummarizer()
    out = s.summarize("hello world", 3)
    
    assert isinstance(out, str)
    assert "•" in out or "hello" in out

def test_summarizer_contract_with_max_points():
    """Test summarizer respects max_points parameter"""
    s = FakeSummarizer()
    text = "line1\nline2\nline3\nline4\nline5"
    out = s.summarize(text, max_points=3)
    
    assert isinstance(out, str)
    # Should have at most 3 bullet points
    bullet_count = out.count("•")
    assert bullet_count <= 3

def test_summarizer_contract_empty_text():
    """Test summarizer handles empty text"""
    s = FakeSummarizer()
    out = s.summarize("", 5)
    
    assert isinstance(out, str)
    # Should return something even for empty input

def test_summarizer_contract_unicode():
    """Test summarizer handles unicode text"""
    s = FakeSummarizer()
    text = "Привет мир\nТест unicode 🚀"
    out = s.summarize(text, 2)
    
    assert isinstance(out, str)
    # Should handle unicode without crashing
