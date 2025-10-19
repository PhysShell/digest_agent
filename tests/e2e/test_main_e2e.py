# tests/e2e/test_main_e2e.py
"""End-to-end tests for main.py"""
import pytest
import os
import subprocess
import sys
from pathlib import Path

@pytest.mark.e2e
def test_main_e2e_with_fake_mode(tmp_path: Path, monkeypatch):
    """Test main.py in fake mode (no real Telegram/LLM)"""
    # Create temporary config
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
    
    # Change to project directory and run with fake mode
    project_root = Path(__file__).parents[2]  # Go up from tests/e2e/
    
    env = os.environ.copy()
    env["TEST_FAKE"] = "1"
    
    # Run main.py
    result = subprocess.run(
        [sys.executable, "main.py"], 
        cwd=str(project_root),
        env=env,
        capture_output=True,
        text=True,
        timeout=30
    )
    
    # Check exit code and output
    if result.returncode != 0:
        print(f"STDOUT: {result.stdout}")
        print(f"STDERR: {result.stderr}")
    assert result.returncode == 0, f"main.py failed: {result.stderr}"
    
    # Check that digest was created
    digest_files = list(project_root.glob("*.html"))
    assert len(digest_files) > 0, "No HTML digest file was created"
    
    # Verify content
    digest_file = digest_files[0]
    html_content = digest_file.read_text(encoding="utf-8")
    assert "Ежедневный дайджест" in html_content
    assert "TestChat" in html_content or "Тестовое сообщение" in html_content

@pytest.mark.e2e  
def test_main_handles_missing_config():
    """Test main.py handles missing config gracefully"""
    project_root = Path(__file__).parents[2]
    
    # Backup existing config if present
    config_path = project_root / "config.yaml"
    backup_path = project_root / "config.yaml.backup"
    
    config_existed = config_path.exists()
    if config_existed:
        config_path.rename(backup_path)
    
    try:
        env = os.environ.copy()
        env["TEST_FAKE"] = "1"  # Use fake mode to avoid dependency issues
        
        result = subprocess.run(
            [sys.executable, "main.py"],
            cwd=str(project_root),
            env=env,
            capture_output=True,
            text=True,
            timeout=15
        )
        
        # Should handle missing config gracefully
        # (may succeed with defaults or show warning)
        output = result.stdout + result.stderr
        assert "Config file" in output or result.returncode == 0
        
    finally:
        # Restore backup if it existed
        if config_existed and backup_path.exists():
            backup_path.rename(config_path)

@pytest.mark.e2e
def test_main_validates_telegram_config(tmp_path: Path):
    """Test main.py validates Telegram configuration"""
    # Create config with missing API credentials
    config_content = """
sources:
  telegram:
    enabled: true
    # Missing api_id and api_hash

llm:
  mode: local
  model_path: "FAKE_MODEL"

output:
  path: "test_digest.html"
"""
    
    config_file = tmp_path / "config.yaml"
    config_file.write_text(config_content.strip(), encoding="utf-8")
    
    project_root = Path(__file__).parents[2]
    
    # Copy config to project root temporarily
    temp_config = project_root / "temp_test_config.yaml"
    temp_config.write_text(config_content.strip(), encoding="utf-8")
    
    try:
        result = subprocess.run(
            [sys.executable, "-c", f"""
import sys
sys.path.insert(0, '.')
from main import load_config, main
import os
os.chdir('{project_root}')
# Override config loading to use our test config
def test_load_config(path='config.yaml'):
    if path == 'config.yaml':
        path = 'temp_test_config.yaml'
    import yaml
    from pathlib import Path
    return yaml.safe_load(Path(path).read_text()) or {{}}

import main
main.load_config = test_load_config
main.main()
"""],
            cwd=str(project_root),
            capture_output=True,
            text=True,
            timeout=15
        )
        
        output = result.stdout + result.stderr
        assert "API credentials not configured" in output or "api_id" in output
        
    finally:
        if temp_config.exists():
            temp_config.unlink()
