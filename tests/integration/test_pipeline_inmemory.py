# tests/integration/test_pipeline_inmemory.py
"""Integration tests with fake adapters"""
import pytest
from pathlib import Path
from core.ports import SourceConnector, Summarizer
from renderers.html_renderer import HtmlRenderer

class FakeConnector(SourceConnector):
    def get_messages(self): 
        return ["[Chat A] привет мир", "[Chat B] новости технологий"]

class EchoSummarizer(Summarizer):
    def summarize(self, text: str, max_points: int = 5) -> str:
        # Simple echo summarizer: take first few lines as bullet points
        lines = text.splitlines()[:max_points]
        return "• " + "\n• ".join(lines)

def test_pipeline_basic_flow(tmp_path: Path):
    """Test basic pipeline flow with fake components"""
    # Setup components
    connector = FakeConnector()
    summarizer = EchoSummarizer()
    renderer = HtmlRenderer(out_path=str(tmp_path / "digest.html"))
    
    # Run pipeline
    msgs = connector.get_messages()
    assert len(msgs) == 2
    assert "Chat A" in msgs[0]
    assert "Chat B" in msgs[1]
    
    # Generate summary
    summary = summarizer.summarize("\n".join(msgs), max_points=3)
    assert "Chat A" in summary
    assert "Chat B" in summary
    assert "•" in summary
    
    # Render output
    out_path = renderer.render(summary)
    html = Path(out_path).read_text(encoding="utf-8")
    assert "Chat A" in html and "Chat B" in html
    assert "Ежедневный дайджест" in html

def test_pipeline_empty_messages(tmp_path: Path):
    """Test pipeline handles empty message list"""
    class EmptyConnector(SourceConnector):
        def get_messages(self): 
            return []
    
    connector = EmptyConnector()
    summarizer = EchoSummarizer()
    renderer = HtmlRenderer(out_path=str(tmp_path / "empty_digest.html"))
    
    msgs = connector.get_messages()
    assert len(msgs) == 0
    
    summary = summarizer.summarize("", max_points=5)
    out_path = renderer.render(summary)
    
    # Should still create a valid HTML file
    assert Path(out_path).exists()
    html = Path(out_path).read_text(encoding="utf-8")
    assert "Ежедневный дайджест" in html

def test_pipeline_large_message_set(tmp_path: Path):
    """Test pipeline with large message set"""
    class LargeConnector(SourceConnector):
        def get_messages(self):
            return [f"[Chat {i}] Message {i}" for i in range(100)]
    
    connector = LargeConnector()
    summarizer = EchoSummarizer()
    renderer = HtmlRenderer(out_path=str(tmp_path / "large_digest.html"))
    
    msgs = connector.get_messages()
    assert len(msgs) == 100
    
    # Should handle large input and limit output
    summary = summarizer.summarize("\n".join(msgs), max_points=5)
    bullet_count = summary.count("•")
    assert bullet_count <= 5
    
    out_path = renderer.render(summary)
    html = Path(out_path).read_text(encoding="utf-8")
    assert "Chat 0" in html  # First message should be included
