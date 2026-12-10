from app.models.schemas import (
    AuthContext,
    DocumentSectionResponse,
    ListSourcesResponse,
    SearchKnowledgeResponse,
    SearchResult,
    SourceInfo,
)
from app.retrieval.retriever import SecureRetriever


class KnowledgeService:
    def __init__(self, retriever: SecureRetriever | None = None):
        self.retriever = retriever or SecureRetriever()

    def search_knowledge(self, auth: AuthContext, query: str) -> SearchKnowledgeResponse:
        rows = self.retriever.search(auth, query)
        results = [
            SearchResult(
                document_name=(r.get("metadata") or {}).get("document_name", ""),
                document_id=(r.get("metadata") or {}).get("document_id", ""),
                section_id=(r.get("metadata") or {}).get("section_id", ""),
                section_title=(r.get("metadata") or {}).get("section_title", ""),
                content=r.get("content", ""),
                page_number=(r.get("metadata") or {}).get("page_number"),
                relevance_score=float(r.get("rerank_score", r.get("score", 0))),
            )
            for r in rows
        ]
        return SearchKnowledgeResponse(results=results)

    def get_document_section(
        self, auth: AuthContext, document_id: str, section_id: str
    ) -> DocumentSectionResponse | None:
        row = self.retriever.get_section(auth, document_id, section_id)
        if row is None:
            return None
        return DocumentSectionResponse(
            document_name=row["document_name"],
            section_title=row["section_title"],
            content=row["content"],
            version=row["version"],
            page_number=row.get("page_number"),
        )

    def list_sources(self, auth: AuthContext) -> ListSourcesResponse:
        rows = self.retriever.list_sources(auth)
        sources = [
            SourceInfo(
                document_id=r["document_id"],
                document_name=r["document_name"],
                document_type=r.get("document_type", "policy"),
                version=r.get("version", "1.0"),
                effective_date=r.get("effective_date", ""),
            )
            for r in rows
        ]
        return ListSourcesResponse(sources=sources)