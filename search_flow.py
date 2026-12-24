from typing import TypedDict

from langgraph.graph import END, START, StateGraph

MAX_REWRITES = 1


class SearchState(TypedDict, total=False):
    original: str
    query: str
    evidence: list[dict]
    relevant: bool
    suggested_query: str
    rewrites: int
    result: dict


def route_search(state):
    # TODO(Q5): 관련 근거가 있으면 found, 유효한 새 검색어와 남은 횟수가 있으면 rewrite, 그 외 insufficient.
    # 1. 근거가 충분하면 끝
    if state["relevant"]:
        return "found"

    # 2. 새 검색어가 있고, 지금 검색어와 다르고, 횟수가 남았으면 다시 검색
    new_query = state["suggested_query"]
    if new_query and new_query != state["query"] and state["rewrites"] < MAX_REWRITES:
        return "rewrite"

    # 3. 그 외에는 근거 부족
    return "insufficient"


def build_search_graph(retrieve, review):
    def search(state):
        return {"evidence": retrieve(state["query"])}

    def assess(state):
        judgment = review(state["original"], state["query"], state["evidence"])
        return {"relevant": judgment["relevant"], "suggested_query": judgment["rewrite"].strip()}

    def rewrite(state):
        # TODO(Q5): suggested_query를 현재 query로 기록하고 rewrites를 증가시킨다.
        return {"query": state["suggested_query"], "rewrites": state["rewrites"] + 1}

    def found(state):
        return {"result": {"status": "found", "evidence": state["evidence"], "rewrites": state["rewrites"]}}

    def insufficient(state):
        return {"result": {"status": "insufficient", "evidence": [], "rewrites": state["rewrites"]}}

    graph = StateGraph(SearchState)
    graph.add_node("search", search)
    graph.add_node("assess", assess)
    graph.add_node("rewrite", rewrite)
    graph.add_node("found", found)
    graph.add_node("insufficient", insufficient)
    graph.add_edge(START, "search")
    graph.add_edge("search", "assess")
    graph.add_conditional_edges("assess", route_search, {
        "found": "found", "rewrite": "rewrite", "insufficient": "insufficient",
    })
    graph.add_edge("rewrite", "search")
    graph.add_edge("found", END)
    graph.add_edge("insufficient", END)
    return graph.compile()
