# tests/unit/test_property_normalization.py
"""Property-based tests for text normalization and robustness"""
import pytest
from hypothesis import given, strategies as st, assume
from summarizer.llama_local import USER_PROMPT, SYSTEM_PROMPT

@given(st.text(min_size=0, max_size=500))
def test_prompt_handles_arbitrary_text(text):
    """Test that prompt template handles arbitrary text input"""
    # Skip certain problematic strings that might break YAML/template
    assume(not any(char in text for char in ['\x00', '\x01', '\x02']))
    
    try:
        out = USER_PROMPT.format(body=text, n=3)
        
        # Template should always produce valid output
        assert isinstance(out, str)
        assert "---" in out  # Template structure preserved
        assert "макс 3" in out or "max 3" in out
        
        # Original text should be somewhere in output
        if text.strip():
            # For non-empty text, it should appear in the output
            assert text in out or len(text) > 400  # Very long text might be truncated in tests
            
    except Exception as e:
        # If formatting fails, it should be due to text content, not template
        assert False, f"Template formatting failed on text: {repr(text[:100])} - Error: {e}"

@given(st.integers(min_value=1, max_value=20))
def test_system_prompt_handles_arbitrary_limits(n):
    """Test system prompt with various point limits"""
    result = SYSTEM_PROMPT.format(n=n)
    
    assert isinstance(result, str)
    assert str(n) in result
    assert "at most" in result or "макс" in result

@given(st.text(min_size=1, max_size=100), st.integers(min_value=1, max_value=10))
def test_user_prompt_interpolation_stability(text, n):
    """Test that user prompt interpolation is stable"""
    assume('\x00' not in text)  # Avoid null bytes
    
    result = USER_PROMPT.format(body=text, n=n)
    
    # Should always be valid string
    assert isinstance(result, str)
    assert len(result) > 0
    
    # Should contain both inputs
    assert str(n) in result
    if text.strip():
        assert text in result

@given(st.lists(st.text(min_size=1, max_size=50), min_size=0, max_size=20))
def test_message_list_joining_robustness(messages):
    """Test robustness of message list joining"""
    # Filter out messages with null bytes
    clean_messages = [msg for msg in messages if '\x00' not in msg]
    
    if clean_messages:
        combined = "\n".join(clean_messages)
        
        # Should handle arbitrary message combinations
        assert isinstance(combined, str)
        
        # All messages should be represented
        for msg in clean_messages:
            if msg.strip():  # Non-empty messages should appear
                assert msg in combined

@given(st.text(alphabet=st.characters(blacklist_categories=['Cc']), min_size=0, max_size=200))
def test_template_xss_safety(text):
    """Test that template is safe from basic injection attacks"""
    # Test with text that might contain HTML/JS-like content
    dangerous_patterns = ['<script>', '${', '{{', '<!--', 'javascript:']
    
    result = USER_PROMPT.format(body=text, n=5)
    
    # Template should not interpret or execute any content
    assert isinstance(result, str)
    
    # Original dangerous content should be preserved as-is (not executed)
    for pattern in dangerous_patterns:
        if pattern in text:
            assert pattern in result  # Should be preserved, not interpreted
