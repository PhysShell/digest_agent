# main.py
from __future__ import annotations
import sys
import os
from pathlib import Path

from config_loader import load_config, mask_secrets
from connectors.telegram_connector import TelegramConnector
from summarizer.llama_local import LocalSummarizer
from renderers.html_renderer import HtmlRenderer

# Test mode support for E2E testing
USE_FAKE = os.getenv("TEST_FAKE") == "1"

if USE_FAKE:
    class _FakeTelegram:
        def __init__(self, *args, **kwargs): 
            pass
        def get_messages(self):
            return ["[TestChat A] Привет, это тестовое сообщение", "[TestChat B] Новости о технологиях"]
    
    class _FakeSummarizer:
        def __init__(self, *args, **kwargs): 
            pass
        def summarize(self, text, max_points=5): 
            return "• Тестовое сообщение получено\n• Новости о технологиях обработаны"

def print_performance_info():
    """Print performance tuning information"""
    omp = os.getenv("OMP_NUM_THREADS")
    openblas = os.getenv("OPENBLAS_NUM_THREADS")
    if omp or openblas:
        print(f"⚡ Performance: OMP_NUM_THREADS={omp}, OPENBLAS_NUM_THREADS={openblas}")

def main():
    """Main entry point for the digest agent"""
    cfg = load_config()
    print_performance_info()
    
    # Print config info (with secrets masked)
    masked_cfg = mask_secrets(cfg)
    tg_masked = masked_cfg.get("sources", {}).get("telegram", {})
    print(f"📱 Telegram: api_id={tg_masked.get('api_id')}, api_hash={tg_masked.get('api_hash', '****')}")

    # 1) Data sources: Telegram (minimum for PoC)
    tg_cfg = cfg.get("sources", {}).get("telegram", {})
    
    if not tg_cfg.get("enabled", True):
        print("Telegram connector is disabled")
        return
    
    # Use fake or real telegram connector
    telegram_cls = _FakeTelegram if USE_FAKE else TelegramConnector
    
    if USE_FAKE:
        telegram = telegram_cls()
    else:
        if not tg_cfg.get("api_id") or not tg_cfg.get("api_hash"):
            print("❌ Telegram API credentials not configured")
            print("💡 Set TG_API_ID and TG_API_HASH environment variables")
            print("   Get them from https://my.telegram.org") 
            print("   Put them in .env file (copy from .env.template)")
            return
        
        telegram = telegram_cls(
            session=tg_cfg.get("session", ".tg_session"),
            api_id=int(tg_cfg["api_id"]),
            api_hash=str(tg_cfg["api_hash"]),
            chats=tg_cfg.get("chats") or None,
            limit_per_chat=int(tg_cfg.get("limit_per_chat", 30)),
            overall_limit=tg_cfg.get("overall_limit"),
        )
    
    print("📱 Fetching messages from Telegram...")
    msgs = telegram.get_messages()
    
    if not msgs:
        print("ℹ️ No new messages found (or no access to chats).")
        return

    # Apply overall limit if configured
    overall_limit = tg_cfg.get("overall_limit")
    if overall_limit and len(msgs) > overall_limit:
        print(f"📊 Limiting messages: {len(msgs)} → {overall_limit} (overall_limit)")
        msgs = msgs[:overall_limit]

    print(f"📥 Processing {len(msgs)} messages")

    # 2) LLM summarizer (local)
    llm_cfg = cfg.get("llm", {})
    
    # Use fake or real summarizer
    summarizer_cls = _FakeSummarizer if USE_FAKE else LocalSummarizer
    
    if USE_FAKE:
        summarizer = summarizer_cls()
    else:
        summarizer = summarizer_cls(
            model_path=llm_cfg.get("model_path", "models/qwen2.5-3b-instruct-q4_k_m.gguf"),
            n_ctx=int(llm_cfg.get("context", 4096)),
        )
    
    print("🧠 Generating summary...")
    summary = summarizer.summarize(
        "\n".join(msgs), 
        max_points=int(llm_cfg.get("max_points", 5))
    )

    # 3) Render output
    out_cfg = cfg.get("output", {})
    renderer = HtmlRenderer(
        out_path=out_cfg.get("path", "digest.html"),
        open_after_render=bool(out_cfg.get("open_after_render", False)),
    )
    
    print("📄 Rendering digest...")
    out_path = renderer.render(summary)
    print(f"✅ Digest saved to: {out_path}")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n🛑 Interrupted by user")
        sys.exit(130)
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)
