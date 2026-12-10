from langgraph.graph import END, START, StateGraph

from app.agent.nodes import AgentNodes
from app.agent.state import AgentState


def _route_after_relevance(state: AgentState) -> str:
    if state.get("status") == "relevant":
        return "generate_answer"
    if state.get("rewritten"):
        return "refuse_answer"
    return "rewrite_query"


def _route_after_rewrite_search(state: AgentState) -> str:
    if state.get("status") == "relevant":
        return "generate_answer"
    return "refuse_answer"


def build_agent_graph(nodes: AgentNodes | None = None):
    nodes = nodes or AgentNodes()
    graph = StateGraph(AgentState)

    graph.add_node("analyze_question", nodes.analyze_question)
    graph.add_node("search_knowledge", nodes.search_knowledge)
    graph.add_node("check_relevance", nodes.check_relevance)
    graph.add_node("rewrite_query", nodes.rewrite_query)
    graph.add_node("search_again", nodes.search_knowledge)
    graph.add_node("check_results_again", nodes.check_relevance)
    graph.add_node("generate_answer", nodes.generate_answer)
    graph.add_node("validate_citations", nodes.validate_citations)
    graph.add_node("refuse_answer", nodes.refuse_answer)

    graph.add_edge(START, "analyze_question")
    graph.add_edge("analyze_question", "search_knowledge")
    graph.add_edge("search_knowledge", "check_relevance")
    graph.add_conditional_edges("check_relevance", _route_after_relevance)
    graph.add_edge("rewrite_query", "search_again")
    graph.add_edge("search_again", "check_results_again")
    graph.add_conditional_edges("check_results_again", _route_after_rewrite_search)
    graph.add_edge("generate_answer", "validate_citations")
    graph.add_edge("validate_citations", END)
    graph.add_edge("refuse_answer", END)

    return graph.compile()


def run_agent(question: str, auth, nodes: AgentNodes | None = None):
    app = build_agent_graph(nodes)
    result = app.invoke({"question": question, "auth": auth})
    if result.get("response"):
        return result["response"]
    from app.agent.prompts import REFUSAL_MESSAGE
    from app.models.schemas import AskResponse

    return AskResponse(status="not_found", answer=REFUSAL_MESSAGE, citations=[])