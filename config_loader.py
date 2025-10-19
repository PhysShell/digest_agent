# config_loader.py
from __future__ import annotations
import os
import yaml
from pathlib import Path
from typing import Any, Dict

# Optional: small schema validation without extra deps
REQUIRED_KEYS = [
    ("sources", "telegram", "enabled"),
    ("sources", "telegram", "api_id"),
    ("sources", "telegram", "api_hash"),
    ("sources", "telegram", "session"),
    ("llm", "model_path"),
]

def _get(d: Dict[str, Any], *path: str, default=None):
    """Helper to safely get nested dict values"""
    cur = d
    for p in path:
        if not isinstance(cur, dict) or p not in cur:
            return default
        cur = cur[p]
    return cur

def load_config(path: str | Path = "config.yaml") -> Dict[str, Any]:
    """
    Load configuration from YAML with environment variable overlay.
    Environment variables take precedence over YAML values.
    """
    # 1) Read YAML (your committed defaults)
    try:
        with open(path, "r", encoding="utf-8") as f:
            cfg = yaml.safe_load(f) or {}
    except FileNotFoundError:
        print(f"⚠️  Config file {path} not found, using defaults")
        cfg = {}

    # 2) Overlay secrets coming from the environment (direnv already exported them)
    tg = cfg.setdefault("sources", {}).setdefault("telegram", {})

    api_id_env = os.environ.get("TG_API_ID")
    api_hash_env = os.environ.get("TG_API_HASH")
    session_env = os.environ.get("TG_SESSION")

    if api_id_env:   # env overrides YAML; cast to int
        tg["api_id"] = int(api_id_env)
    if api_hash_env:
        tg["api_hash"] = api_hash_env
    if session_env:
        tg["session"] = session_env

    # 3) Post-process / normalize
    # Make session path absolute (avoids surprises with working directory)
    session = tg.get("session", ".tg_session")
    tg["session"] = str(Path(session).expanduser().resolve())

    # 4) Apply other environment overrides
    llm = cfg.setdefault("llm", {})
    
    # Model path override
    model_path_env = os.environ.get("LLM_MODEL_PATH")
    if model_path_env:
        llm["model_path"] = model_path_env
    
    # Performance tuning from environment
    omp_threads = os.environ.get("OMP_NUM_THREADS")
    openblas_threads = os.environ.get("OPENBLAS_NUM_THREADS")
    if omp_threads or openblas_threads:
        llm["performance"] = {
            "omp_threads": int(omp_threads) if omp_threads else None,
            "openblas_threads": int(openblas_threads) if openblas_threads else None,
        }

    # 5) Validate minimally
    errors = []
    for path_keys in REQUIRED_KEYS:
        if _get(cfg, *path_keys) in (None, "", []):
            errors.append(".".join(path_keys))
    if errors:
        raise RuntimeError(
            "Missing required config keys after env overlay: " + ", ".join(errors)
        )

    # 6) Optional: numeric safety for api_id coming from YAML
    try:
        tg["api_id"] = int(tg["api_id"])
    except Exception as exc:
        raise RuntimeError("sources.telegram.api_id must be an integer") from exc

    return cfg

def mask_secrets(cfg: Dict[str, Any]) -> Dict[str, Any]:
    """Return a copy of config with secrets masked for logging"""
    import copy
    masked = copy.deepcopy(cfg)
    
    tg = masked.get("sources", {}).get("telegram", {})
    if "api_hash" in tg:
        tg["api_hash"] = "****"
    
    return masked
