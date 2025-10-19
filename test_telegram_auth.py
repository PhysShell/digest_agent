#!/usr/bin/env python3
"""
Test script for Telegram authentication and chat access
"""
import asyncio
import os
from telethon import TelegramClient
from config_loader import load_config

async def main():
    """Test Telegram authentication and list chats"""
    try:
        # Load config with environment variables
        cfg = load_config()
        tg_cfg = cfg["sources"]["telegram"]
        
        api_id = tg_cfg["api_id"]
        api_hash = tg_cfg["api_hash"]
        session_file = tg_cfg["session"]
        
        print(f"🔐 Using API ID: {api_id}")
        print(f"🔐 Using API Hash: {api_hash[:8]}...")
        print(f"📁 Session file: {session_file}")
        print()
        
        async with TelegramClient(session_file, api_id, api_hash) as client:
            # Test authentication
            print("🔑 Authenticating...")
            me = await client.get_me()
            print(f"✅ Logged in as: {me.first_name} ({me.username or 'no username'})")
            print(f"📱 Phone: {me.phone}")
            print()

            # List all dialogs
            print("📋 Your dialogs:")
            dialog_count = 0
            async for dialog in client.iter_dialogs():
                dialog_count += 1
                dialog_type = "User" if dialog.is_user else "Group" if dialog.is_group else "Channel"
                print(f"  {dialog_count:2d}. {dialog.name} | ID: {dialog.id} | Type: {dialog_type}")
                
                # Limit to first 20 dialogs for readability
                if dialog_count >= 20:
                    print(f"  ... (showing first 20 dialogs)")
                    break
            
            print(f"\n📊 Total dialogs found: {dialog_count}")
            
            # Test reading messages from first dialog
            print("\n💬 Testing message reading from first dialog:")
            dialogs = await client.get_dialogs(limit=1)
            if dialogs:
                dialog = dialogs[0]
                print(f"📝 Reading from: {dialog.name}")
                
                message_count = 0
                async for msg in client.iter_messages(dialog.entity, limit=5):
                    if msg.text:  # Only show messages with text
                        message_count += 1
                        sender = "You" if msg.out else f"User {msg.sender_id}"
                        print(f"  [{msg.date:%H:%M}] {sender}: {msg.text[:100]}{'...' if len(msg.text) > 100 else ''}")
                
                if message_count == 0:
                    print("  (No text messages found in last 5 messages)")
            else:
                print("  (No dialogs found)")
                
    except Exception as e:
        print(f"❌ Error: {e}")
        print("\n💡 Troubleshooting:")
        print("  1. Check your TG_API_ID and TG_API_HASH in .env file")
        print("  2. Make sure you have internet connection")
        print("  3. Verify credentials at https://my.telegram.org")
        return False
    
    print("\n🎉 Telegram authentication test completed successfully!")
    return True

if __name__ == "__main__":
    print("🧪 Testing Telegram Authentication")
    print("=" * 50)
    
    # Check if we're in fake mode
    if os.getenv("TEST_FAKE") == "1":
        print("⚠️  TEST_FAKE mode detected - skipping real Telegram test")
        print("💡 Run without TEST_FAKE=1 to test real Telegram connection")
        exit(0)
    
    success = asyncio.run(main())
    exit(0 if success else 1)
