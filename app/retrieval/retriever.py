from app.auth.authorization import chroma_where_filter, team_can_access_document
from app.config.settings import get_settings
from app.embeddings.embedding_service import get_embedding_service
from app.retrieval.reranker import get_reranker
from app.retrieval.vector_store import VectorStore
from app.models.schemas import AuthContext, Team


class SecureRetriever:
    def __init__(
        self,
        vector_store: VectorStore | None = None,
    ):
        self.settings = get_settings()
        self.vector_store = vector_store or VectorStore()
        self.embeddings = get_embedding_service()
        self.reranker = get_reranker()

    def search(self, auth: AuthContext, query: str) -> list[dict]:
        where = chroma_where_filter(auth.team)
        query_vec = self.embeddings.embed_query(query)
        raw = self.vector_store.query(
            query_embedding=query_vec,
            where=where,
            n_results=self.settings.retrieval_top_k,
        )
        filtered = [
            r
            for r in raw
            if team_can_access_document(auth.team, (r.get("metadata") or {}).get("team", ""))
        ]
        threshold = self.settings.relevance_threshold
        pre_rank = [r for r in filtered if r.get("score", 0) >= threshold]
        if not pre_rank and filtered:
            pre_rank = filtered[: max(3, self.settings.rerank_top_k)]
        return self.reranker.rerank(query, pre_rank, self.settings.rerank_top_k)

    def get_section(self, auth: AuthContext, document_id: str, section_id: str) -> dict | None:
        # First check document exists for team via list — prevents existence leak for wrong team
        meta_for_doc = self._get_document_meta_if_allowed(auth, document_id)
        if meta_for_doc is None:
            return None
        where = chroma_where_filter(auth.team)
        chunks = self.vector_store.get_chunk_ids_for_section(document_id, section_id, where)
        if not chunks:
            return None
        content = "\n\n".join(c["content"] for c in chunks)
        meta = chunks[0]["metadata"]
        return {
            "document_name": meta.get("document_name", ""),
            "section_title": meta.get("section_title", ""),
            "content": content,
            "version": meta.get("version", "1.0"),
            "page_number": meta.get("page_number"),
            "document_id": document_id,
            "section_id": section_id,
        }

    def list_sources(self, auth: AuthContext) -> list[dict]:
        where = chroma_where_filter(auth.team)
        docs = self.vector_store.list_documents(where)
        sources: list[dict] = []
        for meta in docs:
            if not team_can_access_document(auth.team, meta.get("team", "")):
                continue
            sources.append(
                {
                    "document_id": meta.get("document_id"),
                    "document_name": meta.get("document_name"),
                    "document_type": meta.get("document_type", "policy"),
                    "version": meta.get("version", "1.0"),
                    "effective_date": meta.get("effective_date", ""),
                }
            )
        sources.sort(key=lambda s: s.get("document_name", ""))
        return sources

    def _get_document_meta_if_allowed(self, auth: AuthContext, document_id: str) -> dict | None:
        where = chroma_where_filter(auth.team)
        docs = self.vector_store.list_documents(where)
        for meta in docs:
            if meta.get("document_id") == document_id:
                if team_can_access_document(auth.team, meta.get("team", "")):
                    return meta
        return None