import os

import pytest

from app.mcp.tools import MCPTools


def test_mcp_search_knowledge_hr(monkeypatch):
    monkeypatch.setenv("SKA_API_KEY", "test-hr-key")
    tools = MCPTools()
    result = tools.search_knowledge("annual leave entitlement")
    assert result["results"]
    assert result["results"][0]["document_id"] == "hr_policy_001"


def test_mcp_finance_hidden_from_hr(monkeypatch):
    monkeypatch.setenv("SKA_API_KEY", "test-hr-key")
    tools = MCPTools()
    result = tools.get_document_section("finance_expense_001", "section_2")
    assert result.get("error") == "not_found"