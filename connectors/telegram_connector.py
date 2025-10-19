# connectors/telegram_connector.py
from __future__ import annotations
from dataclasses import dataclass
from typing import List, Optional, Union
import asyncio
from telethon import TelegramClient
from telethon.tl.types import InputPeerChannel, PeerChannel, PeerUser, PeerChat

@dataclass
class TelegramConnector:
    session: str
    api_id: int
    api_hash: str
    chats: Optional[List[Union[int, str]]] = None
    limit_per_chat: int = 30
    overall_limit: Optional[int] = None

    def __post_init__(self):
        self.client = TelegramClient(self.session, self.api_id, self.api_hash)

    async def _iter_target_dialogs(self):
        """Iterate over target dialogs based on configuration"""
        async for d in self.client.iter_dialogs():
            # Filter target dialogs
            if self.chats:
                name_or_id = getattr(d.entity, 'username', None) or d.id
                if name_or_id not in self.chats and d.id not in self.chats:
                    continue
            yield d

    async def fetch_messages(self) -> List[str]:
        """Fetch unread messages from Telegram channels only"""
        msgs: List[str] = []
        async with self.client:
            async for d in self._iter_target_dialogs():
                try:
                    # Only process channels with unread messages
                    if not hasattr(d.entity, 'broadcast') or not d.entity.broadcast:
                        continue  # Skip non-channels
                    
                    if d.unread_count <= 0:
                        continue  # Skip channels with no unread messages
                    
                    print(f"📬 {d.name} — {d.unread_count} unread messages")
                    
                    # Fetch unread messages (limit to unread_count or our limit, whichever is smaller)
                    limit = min(d.unread_count, self.limit_per_chat)
                    
                    # Apply overall limit if we're getting close to it
                    if self.overall_limit and len(msgs) >= self.overall_limit:
                        print(f"📊 Overall limit reached ({self.overall_limit}), stopping message collection")
                        break
                    
                    remaining_limit = self.overall_limit - len(msgs) if self.overall_limit else None
                    if remaining_limit is not None and remaining_limit <= 0:
                        break
                    
                    # Adjust limit for this chat based on remaining overall limit
                    if remaining_limit is not None:
                        limit = min(limit, remaining_limit)
                    
                    async for m in self.client.iter_messages(d.entity, limit=limit):
                        # Skip empty and outgoing messages
                        if not getattr(m, "message", None):
                            continue
                        if getattr(m, "out", False):
                            continue
                        
                        # Simple normalization
                        text = m.message.strip()
                        if text:
                            # Add timestamp for better context
                            timestamp = m.date.strftime("%H:%M") if m.date else "??:??"
                            msgs.append(f"[{d.name} {timestamp}] {text}")
                            
                            # Check overall limit after each message
                            if self.overall_limit and len(msgs) >= self.overall_limit:
                                print(f"📊 Overall limit reached ({self.overall_limit}), stopping message collection")
                                return msgs
                            
                except Exception as e:
                    print(f"⚠️ Error fetching from {d.name}: {e}")
        return msgs

    def get_messages(self) -> List[str]:
        """Synchronous wrapper for fetching messages"""
        return asyncio.run(self.fetch_messages())
