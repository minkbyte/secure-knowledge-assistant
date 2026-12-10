from fastapi import APIRouter, Depends

from app.agent.graph import run_agent
from app.api.dependencies import get_auth_context
from app.models.schemas import AskRequest, AskResponse, AuditOutcome, AuthContext
from app.services.audit_service import get_audit_service

router = APIRouter(tags=["ask"])


@router.post("/ask", response_model=AskResponse)
def ask_question(
    body: AskRequest,
    auth: AuthContext = Depends(get_auth_context),
) -> AskResponse:
    audit = get_audit_service()
    try:
        response = run_agent(body.question, auth)
        outcome = AuditOutcome.SUCCESS if response.status == "answered" else AuditOutcome.NOT_FOUND
        audit.log_event(team=auth.team, tool="POST /ask", query=body.question, outcome=outcome)
        return response
    except Exception:
        audit.log_event(team=auth.team, tool="POST /ask", query=body.question, outcome=AuditOutcome.ERROR)
        raise