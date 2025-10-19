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
        """Fetch messages from Telegram chats"""
        msgs: List[str] = []
        async with self.client:
            async for d in self._iter_target_dialogs():
                try:
                    async for m in self.client.iter_messages(d.entity, limit=self.limit_per_chat):
                        # Skip empty and outgoing messages
                        if not getattr(m, "message", None):
                            continue
                        if getattr(m, "out", False):
                            continue
                        
                        # Simple normalization
                        text = m.message.strip()
                        if text:
                            msgs.append(f"[{d.name}] {text}")
                except Exception as e:
                    print(f"⚠️ Error fetching from {d.name}: {e}")
        return msgs

    def get_messages(self) -> List[str]:
        """Synchronous wrapper for fetching messages"""
        return asyncio.run(self.fetch_messages())
