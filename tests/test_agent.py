from app.agent.graph import run_agent
from app.models.schemas import AuthContext, Team


def test_agent_answers_with_citation():
    response = run_agent("What is the annual leave entitlement?", AuthContext(team=Team.HR))
    assert response.status == "answered"
    assert response.citations
    assert response.citations[0].document_id == "hr_policy_001"