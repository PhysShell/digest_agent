# tests/conftest.py
import pytest
from pathlib import Path
import tempfile
import os

@pytest.fixture
def tmp_models_dir(tmp_path: Path):
    """Create a temporary models directory"""
    p = tmp_path / "models"
    p.mkdir()
    return p

@pytest.fixture
def sample_messages():
    """Sample messages for testing"""
    return [
        "[TechNews] Вышел Python 3.13 с улучшенным GIL",
        "[DevChannel] Telegram готовит новое API для ботов",
        "[LocalNews] В Казахстане открыт дата-центр Google Cloud"
    ]

@pytest.fixture
def sample_telegram_data():
    """Sample Telegram data for testing"""
    return """[TechNews] Вышел Python 3.13 с улучшенным GIL
[DevChannel] Telegram готовит новое API для ботов  
[LocalNews] В Казахстане открыт дата-центр Google Cloud
[General] Обсуждение новых технологий AI"""

@pytest.fixture
def temp_config(tmp_path: Path):
    """Create a temporary config file for testing"""
    config_content = """
sources:
  telegram:
    enabled: true
    api_id: 123456
    api_hash: "test_hash"
    session: ".test_session"
    limit_per_chat: 5

llm:
  mode: local
  model_path: "FAKE_MODEL"
  max_points: 3
  context: 128

output:
  path: "test_digest.html"
  open_after_render: false
"""
    config_file = tmp_path / "config.yaml"
    config_file.write_text(config_content.strip(), encoding="utf-8")
    return str(config_file)
