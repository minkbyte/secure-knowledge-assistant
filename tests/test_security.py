from fastapi.testclient import TestClient

from app.main import create_app
from app.models.schemas import AuthContext, Team
from app.services.knowledge_service import KnowledgeService


def test_api_missing_key():
    client = TestClient(create_app())
    resp = client.post("/ask", json={"question": "annual leave"})
    assert resp.status_code == 401


def test_get_finance_section_hidden_from_hr():
    svc = KnowledgeService()
    section = svc.get_document_section(
        AuthContext(team=Team.HR),
        "finance_expense_001",
        "section_2",
    )
    assert section is None


def test_list_sources_hr_excludes_finance():
    svc = KnowledgeService()
    sources = svc.list_sources(AuthContext(team=Team.HR))
    ids = {s.document_id for s in sources.sources}
    assert "finance_expense_001" not in ids
    assert "company_holiday_policy" in ids