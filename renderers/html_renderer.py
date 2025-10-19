# renderers/html_renderer.py
from __future__ import annotations
from pathlib import Path
from datetime import datetime

HTML_TEMPLATE = """<!doctype html>
<html lang="ru"><head>
<meta charset="utf-8">
<title>Digest {dt}</title>
<style>
 body{font:15px/1.5 -apple-system,BlinkMacSystemFont,Segoe UI,Roboto,Arial,sans-serif;margin:24px;color:#111}
 pre,code{white-space:pre-wrap}
 .time{color:#666;font-size:12px;margin-bottom:12px}
 .box{border:1px solid #eee;border-radius:10px;padding:16px;background:#fafafa}
 h1{color:#2c3e50;border-bottom:2px solid #3498db;padding-bottom:8px}
</style>
</head><body>
<h1>Ежедневный дайджест</h1>
<div class="time">{dt}</div>
<div class="box"><pre>{content}</pre></div>
</body></html>
"""

class HtmlRenderer:
    def __init__(self, out_path: str = "digest.html", open_after_render: bool = False):
        self.out_path = Path(out_path)
        self.open_after_render = open_after_render

    def render(self, content: str) -> str:
        """Render content to HTML file"""
        html = HTML_TEMPLATE.replace("{dt}", datetime.now().strftime("%Y-%m-%d %H:%M")) \
                            .replace("{content}", content)
        
        self.out_path.write_text(html, encoding="utf-8")
        
        if self.open_after_render:
            try:
                import webbrowser
                webbrowser.open(self.out_path.as_uri())
            except Exception:
                pass
        
        return str(self.out_path)
