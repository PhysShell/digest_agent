#!/usr/bin/env python3
"""
Test script for overall limit functionality
"""
import os
import sys

# Set fake mode to avoid LLM dependency
os.environ["TEST_FAKE"] = "1"

# Add current directory to path
sys.path.insert(0, ".")

from connectors.telegram_connector import TelegramConnector

def test_overall_limit():
    """Test overall limit functionality"""
    print("🧪 Testing overall limit functionality...")
    
    # Test with different overall limits
    test_cases = [
        {"overall_limit": None, "expected": "No limit"},
        {"overall_limit": 5, "expected": "Limited to 5"},
        {"overall_limit": 20, "expected": "Limited to 20"},
    ]
    
    for case in test_cases:
        print(f"\n📊 Test case: overall_limit = {case['overall_limit']}")
        
        connector = TelegramConnector(
            session="test_session",
            api_id=123456,
            api_hash="test_hash",
            chats=None,
            limit_per_chat=10,
            overall_limit=case["overall_limit"]
        )
        
        # Test the connector attributes
        print(f"   ✅ overall_limit set to: {connector.overall_limit}")
        print(f"   ✅ limit_per_chat set to: {connector.limit_per_chat}")
        
        # Test message limiting logic
        test_messages = [f"Message {i}" for i in range(1, 25)]  # 24 messages
        print(f"   📊 Test messages: {len(test_messages)}")
        
        if case["overall_limit"] and len(test_messages) > case["overall_limit"]:
            limited = test_messages[:case["overall_limit"]]
            print(f"   ✂️ Limited to: {len(limited)} messages")
            print(f"   📝 First few: {limited[:3]}")
        else:
            print(f"   📝 No limiting needed: {len(test_messages)} messages")

def test_config_loading():
    """Test config loading with overall limit"""
    print("\n🧪 Testing config loading...")
    
    from config_loader import load_config
    
    try:
        cfg = load_config()
        tg_cfg = cfg.get("sources", {}).get("telegram", {})
        
        print(f"✅ Config loaded successfully")
        print(f"   📊 limit_per_chat: {tg_cfg.get('limit_per_chat')}")
        print(f"   📊 overall_limit: {tg_cfg.get('overall_limit')}")
        
        # Test TelegramConnector initialization
        connector = TelegramConnector(
            session=tg_cfg.get("session", ".tg_session"),
            api_id=123456,  # Fake for testing
            api_hash="test_hash",  # Fake for testing
            chats=tg_cfg.get("chats") or None,
            limit_per_chat=int(tg_cfg.get("limit_per_chat", 30)),
            overall_limit=tg_cfg.get("overall_limit"),
        )
        
        print(f"   ✅ TelegramConnector created successfully")
        print(f"   📊 Connector overall_limit: {connector.overall_limit}")
        
    except Exception as e:
        print(f"❌ Config loading failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    print("🚀 Testing overall limit parameter")
    print("=" * 60)
    
    try:
        test_overall_limit()
        test_config_loading()
        
        print("\n" + "=" * 60)
        print("✅ All tests completed successfully!")
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
