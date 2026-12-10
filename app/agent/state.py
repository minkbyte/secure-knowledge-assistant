from typing import Annotated, TypedDict

from langgraph.graph.message import add_messages

from app.models.schemas import AskResponse, AuthContext, Citation


class AgentState(TypedDict, total=False):
    auth: AuthContext
    question: str
    retrieval_query: str
    rewritten: bool
    chunks: list[dict]
    answer: str
    citations: list[Citation]
    status: str
    response: AskResponse
    messages: Annotated[list, add_messages]