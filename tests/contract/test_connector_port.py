# tests/contract/test_connector_port.py
"""Test connector port contracts"""
import pytest
from typing import List
from core.ports import SourceConnector

class FakeConnector(SourceConnector):
    """Fake connector for testing the contract"""
    def __init__(self, payload: List[str]): 
        self._payload = payload
    
    def get_messages(self) -> List[str]: 
        return self._payload

def test_connector_contract_basic():
    """Test that connector returns list of strings"""
    c = FakeConnector(["message a", "message b"])
    msgs = c.get_messages()
    
    assert isinstance(msgs, list)
    assert all(isinstance(x, str) for x in msgs)
    assert len(msgs) == 2

def test_connector_contract_empty():
    """Test connector with empty data"""
    c = FakeConnector([])
    msgs = c.get_messages()
    
    assert isinstance(msgs, list)
    assert len(msgs) == 0

def test_connector_contract_unicode():
    """Test connector handles unicode strings"""
    unicode_msgs = ["Привет мир", "🚀 Тест", "Ñoël"]
    c = FakeConnector(unicode_msgs)
    msgs = c.get_messages()
    
    assert all(isinstance(x, str) for x in msgs)
    assert "Привет мир" in msgs
    assert "🚀 Тест" in msgs
