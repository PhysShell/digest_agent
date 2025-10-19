# tests/unit/test_llm_prompt.py
import pytest
from summarizer.llama_local import SYSTEM_PROMPT, USER_PROMPT

def test_system_prompt_includes_limit():
    """Test that system prompt includes the point limit"""
    p = SYSTEM_PROMPT.format(n=5)
    assert "at most 5" in p or "макс 5" in p or "max {n}" in SYSTEM_PROMPT

def test_user_prompt_interpolates_text():
    """Test that user prompt correctly interpolates text and limit"""
    text = "Привет\nМир"
    out = USER_PROMPT.format(body=text, n=3)
    assert "Привет" in out and "Мир" in out
    assert "макс 3" in out or "max 3" in out

def test_prompt_handles_empty_text():
    """Test prompt handling of empty text"""
    out = USER_PROMPT.format(body="", n=5)
    assert "---" in out  # Template structure should remain
    assert "макс 5" in out or "max 5" in out

def test_prompt_handles_special_characters():
    """Test prompt handling of special characters"""
    text = "Тест с символами: @#$%^&*()"
    out = USER_PROMPT.format(body=text, n=3)
    assert "@#$%^&*()" in out
    assert "---" in out
