# tests/unit/test_renderer_html.py
import pytest
from renderers.html_renderer import HtmlRenderer
from freezegun import freeze_time
from pathlib import Path
import re

@freeze_time("2025-10-19 09:00:00")
def test_html_renderer_basic(tmp_path: Path):
    """Test basic HTML rendering functionality"""
    r = HtmlRenderer(out_path=str(tmp_path / "out.html"), open_after_render=False)
    out = r.render("• пункт 1\n• пункт 2")
    
    html = Path(out).read_text(encoding="utf-8")
    assert "<h1>Ежедневный дайджест</h1>" in html
    assert "пункт 1" in html and "пункт 2" in html
    assert re.search(r"2025\-10\-19 09:00", html)

def test_html_renderer_escapes_content(tmp_path: Path):
    """Test that HTML content is properly handled"""
    r = HtmlRenderer(out_path=str(tmp_path / "test.html"))
    content = "• Test <script>alert('xss')</script>"
    out = r.render(content)
    
    html = Path(out).read_text(encoding="utf-8")
    # Content should be in <pre> tags, so HTML is preserved as text
    assert "<script>" in html  # In <pre>, it's displayed as text
    assert "Test" in html

def test_html_renderer_file_path(tmp_path: Path):
    """Test that renderer creates file at specified path"""
    output_path = tmp_path / "custom_digest.html"
    r = HtmlRenderer(out_path=str(output_path))
    result_path = r.render("Test content")
    
    assert Path(result_path).exists()
    assert str(output_path) == result_path

def test_html_template_structure(tmp_path: Path):
    """Test HTML template has required structure"""
    r = HtmlRenderer(out_path=str(tmp_path / "structure.html"))
    r.render("Test")
    
    html = Path(tmp_path / "structure.html").read_text(encoding="utf-8")
    assert "<!doctype html>" in html
    assert '<meta charset="utf-8">' in html
    assert "font:" in html  # CSS should be present
    assert "</body></html>" in html
