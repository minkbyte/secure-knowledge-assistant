from app.auth.api_key import resolve_team_from_env_api_key
from app.models.schemas import AuditOutcome
from app.services.audit_service import get_audit_service
from app.services.knowledge_service import KnowledgeService

_NOT_FOUND_SECTION = {
    "error": "not_found",
    "message": "The requested resource was not found.",
}


class MCPTools:
    def __init__(self, knowledge: KnowledgeService | None = None):
        self.knowledge = knowledge or KnowledgeService()
        self.audit = get_audit_service()

    def _auth(self):
        return resolve_team_from_env_api_key()

    def search_knowledge(self, query: str) -> dict:
        auth = self._auth()
        try:
            response = self.knowledge.search_knowledge(auth, query)
            outcome = AuditOutcome.SUCCESS if response.results else AuditOutcome.NOT_FOUND
            self.audit.log_event(team=auth.team, tool="search_knowledge", query=query, outcome=outcome)
            return response.model_dump()
        except Exception:
            self.audit.log_event(team=auth.team, tool="search_knowledge", query=query, outcome=AuditOutcome.ERROR)
            raise

    def get_document_section(self, document_id: str, section_id: str) -> dict:
        auth = self._auth()
        try:
            section = self.knowledge.get_document_section(auth, document_id, section_id)
            if section is None:
                self.audit.log_event(
                    team=auth.team,
                    tool="get_document_section",
                    query=f"{document_id}:{section_id}",
                    outcome=AuditOutcome.NOT_FOUND,
                )
                return _NOT_FOUND_SECTION
            self.audit.log_event(
                team=auth.team,
                tool="get_document_section",
                query=f"{document_id}:{section_id}",
                outcome=AuditOutcome.SUCCESS,
            )
            return section.model_dump()
        except Exception:
            self.audit.log_event(
                team=auth.team,
                tool="get_document_section",
                query=f"{document_id}:{section_id}",
                outcome=AuditOutcome.ERROR,
            )
            raise

    def list_sources(self) -> dict:
        auth = self._auth()
        try:
            response = self.knowledge.list_sources(auth)
            outcome = AuditOutcome.SUCCESS if response.sources else AuditOutcome.NOT_FOUND
            self.audit.log_event(team=auth.team, tool="list_sources", query="", outcome=outcome)
            return response.model_dump()
        except Exception:
            self.audit.log_event(team=auth.team, tool="list_sources", query="", outcome=AuditOutcome.ERROR)
            raise