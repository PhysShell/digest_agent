# core/ports.py
from typing import Protocol, List

class SourceConnector(Protocol):
    """Protocol for data source connectors"""
    def get_messages(self) -> List[str]: ...

class Summarizer(Protocol):
    """Protocol for text summarization services"""
    def summarize(self, text: str, max_points: int = 5) -> str: ...

class Renderer(Protocol):
    """Protocol for output rendering"""
    def render(self, content: str) -> str: ...
