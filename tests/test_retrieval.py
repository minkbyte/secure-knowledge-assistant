from app.models.schemas import AuthContext, Team
from app.retrieval.retriever import SecureRetriever


def test_hr_retrieves_leave_policy():
    retriever = SecureRetriever()
    results = retriever.search(AuthContext(team=Team.HR), "annual leave entitlement")
    assert results
    meta = results[0]["metadata"]
    assert meta["document_id"] == "hr_policy_001"


def test_hr_cannot_retrieve_finance_doc():
    retriever = SecureRetriever()
    results = retriever.search(AuthContext(team=Team.HR), "expense reimbursement limit 500 USD")
    for r in results:
        assert r["metadata"]["team"] in {"HR", "PUBLIC"}