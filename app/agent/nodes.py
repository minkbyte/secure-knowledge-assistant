from app.agent.prompts import REFUSAL_MESSAGE
from app.agent.state import AgentState
from app.models.schemas import AskResponse, AuthContext, Citation
from app.retrieval.retriever import SecureRetriever
from app.services.llm_service import LLMService, REFUSAL_TEXT


class AgentNodes:
    def __init__(
        self,
        retriever: SecureRetriever | None = None,
        llm: LLMService | None = None,
    ):
        self.retriever = retriever or SecureRetriever()
        self.llm = llm or LLMService()

    def analyze_question(self, state: AgentState) -> AgentState:
        question = state["question"].strip()
        return {
            **state,
            "retrieval_query": question,
            "rewritten": False,
            "chunks": [],
        }

    def search_knowledge(self, state: AgentState) -> AgentState:
        auth: AuthContext = state["auth"]
        query = state.get("retrieval_query") or state["question"]
        chunks = self.retriever.search(auth, query)
        return {**state, "chunks": chunks}

    def check_relevance(self, state: AgentState) -> AgentState:
        relevant = self.llm.check_relevance(state["question"], state.get("chunks", []))
        status = "relevant" if relevant else "irrelevant"
        return {**state, "status": status}

    def rewrite_query(self, state: AgentState) -> AgentState:
        new_query = self.llm.rewrite_query(state["question"], state.get("chunks", []))
        return {**state, "retrieval_query": new_query, "rewritten": True}

    def generate_answer(self, state: AgentState) -> AgentState:
        chunks = state.get("chunks", [])
        parsed = self.llm.generate_json_answer(state["question"], chunks)
        if parsed.get("status") == "not_found":
            return {
                **state,
                "answer": REFUSAL_MESSAGE,
                "citations": [],
                "status": "not_found",
            }
        indexes = parsed.get("citation_indexes") or [1]
        citations: list[Citation] = []
        for idx in indexes:
            if idx < 1 or idx > len(chunks):
                continue
            meta = chunks[idx - 1].get("metadata") or {}
            citations.append(
                Citation(
                    document_name=meta.get("document_name", ""),
                    document_id=meta.get("document_id", ""),
                    section_id=meta.get("section_id", ""),
                    section_title=meta.get("section_title", ""),
                    page_number=meta.get("page_number"),
                    version=meta.get("version", "1.0"),
                )
            )
        answer = parsed.get("answer") or REFUSAL_MESSAGE
        return {**state, "answer": answer, "citations": citations, "status": "answered"}

    def validate_citations(self, state: AgentState) -> AgentState:
        if state.get("status") == "not_found":
            response = AskResponse(status="not_found", answer=REFUSAL_MESSAGE, citations=[])
            return {**state, "response": response}

        chunks = state.get("chunks", [])
        valid_keys = {
            (
                (c.get("metadata") or {}).get("document_id"),
                (c.get("metadata") or {}).get("section_id"),
            )
            for c in chunks
        }
        citations = state.get("citations", [])
        filtered = [
            c
            for c in citations
            if (c.document_id, c.section_id) in valid_keys
        ]
        if not filtered or not state.get("answer") or state["answer"] == REFUSAL_TEXT:
            response = AskResponse(status="not_found", answer=REFUSAL_MESSAGE, citations=[])
            return {**state, "response": response, "status": "not_found"}

        response = AskResponse(status="answered", answer=state["answer"], citations=filtered)
        return {**state, "citations": filtered, "response": response, "status": "answered"}

    def refuse_answer(self, state: AgentState) -> AgentState:
        response = AskResponse(status="not_found", answer=REFUSAL_MESSAGE, citations=[])
        return {**state, "response": response, "status": "not_found", "answer": REFUSAL_MESSAGE, "citations": []}