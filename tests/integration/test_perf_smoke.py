# tests/integration/test_perf_smoke.py
"""Performance smoke tests with time budgets"""
import pytest
import time
from core.ports import Summarizer, SourceConnector
from renderers.html_renderer import HtmlRenderer
from pathlib import Path

class FastFakeSummarizer(Summarizer):
    """Ultra-fast fake summarizer for performance testing"""
    def summarize(self, text: str, max_points: int = 5) -> str:
        # Simple truncation-based summarization
        lines = text.splitlines()[:max_points]
        return "• " + "\n• ".join(lines) if lines else "• No content"

class FastFakeConnector(SourceConnector):
    """Fast fake connector with predefined data"""
    def __init__(self, message_count: int = 100):
        self._messages = [f"[Chat {i}] Message {i} content" for i in range(message_count)]
    
    def get_messages(self):
        return self._messages

def test_summarize_under_budget():
    """Test that summarization completes within time budget"""
    s = FastFakeSummarizer()
    text = "x" * 4000  # 4KB of text
    
    t0 = time.perf_counter()
    result = s.summarize(text)
    dt = time.perf_counter() - t0
    
    # Should complete very quickly for fake implementation
    assert dt < 0.1, f"Summarization took {dt:.3f}s, expected < 0.1s"
    assert isinstance(result, str)
    assert len(result) > 0

def test_connector_fetch_under_budget():
    """Test that message fetching completes within time budget"""
    c = FastFakeConnector(message_count=1000)
    
    t0 = time.perf_counter()
    messages = c.get_messages()
    dt = time.perf_counter() - t0
    
    # Should complete quickly for in-memory data
    assert dt < 0.05, f"Message fetching took {dt:.3f}s, expected < 0.05s"
    assert len(messages) == 1000
    assert all(isinstance(msg, str) for msg in messages)

def test_html_render_under_budget(tmp_path: Path):
    """Test that HTML rendering completes within time budget"""
    renderer = HtmlRenderer(out_path=str(tmp_path / "perf_test.html"))
    
    # Large content for stress test
    content = "\n".join([f"• Point {i}: Some detailed explanation here" for i in range(100)])
    
    t0 = time.perf_counter()
    result_path = renderer.render(content)
    dt = time.perf_counter() - t0
    
    # HTML rendering should be very fast
    assert dt < 0.1, f"HTML rendering took {dt:.3f}s, expected < 0.1s"
    assert Path(result_path).exists()
    
    # Verify content was written
    html_content = Path(result_path).read_text(encoding="utf-8")
    assert "Point 99" in html_content  # Last item should be present

def test_full_pipeline_under_budget(tmp_path: Path):
    """Test that full pipeline completes within time budget"""
    # Setup components
    connector = FastFakeConnector(message_count=500)
    summarizer = FastFakeSummarizer()
    renderer = HtmlRenderer(out_path=str(tmp_path / "pipeline_perf.html"))
    
    t0 = time.perf_counter()
    
    # Run full pipeline
    messages = connector.get_messages()
    combined_text = "\n".join(messages)
    summary = summarizer.summarize(combined_text, max_points=10)
    output_path = renderer.render(summary)
    
    dt = time.perf_counter() - t0
    
    # Full pipeline should complete quickly with fake components
    assert dt < 0.5, f"Full pipeline took {dt:.3f}s, expected < 0.5s"
    
    # Verify results
    assert len(messages) == 500
    assert "•" in summary
    assert Path(output_path).exists()

@pytest.mark.parametrize("message_count", [10, 100, 1000])
def test_scalability_smoke(message_count: int, tmp_path: Path):
    """Test pipeline scalability with different message counts"""
    connector = FastFakeConnector(message_count=message_count)
    summarizer = FastFakeSummarizer()
    
    t0 = time.perf_counter()
    messages = connector.get_messages()
    summary = summarizer.summarize("\n".join(messages), max_points=5)
    dt = time.perf_counter() - t0
    
    # Time should scale reasonably (not exponentially)
    expected_max_time = 0.001 * message_count + 0.1  # Linear scaling + base overhead
    assert dt < expected_max_time, f"Processing {message_count} messages took {dt:.3f}s"
    
    assert len(messages) == message_count
    assert "•" in summary
