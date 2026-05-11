from langgraph.graph import END, StateGraph

from graph.nodes import (
    augment_prompt,
    classify,
    direct_prompt,
    generate,
    retrieve_docs,
    route_after_classify,
)
from graph.state import CodeAssistantState


def build_graph():
    graph = StateGraph(CodeAssistantState)

    graph.add_node("classify", classify)
    graph.add_node("retrieve", retrieve_docs)
    graph.add_node("direct_prompt", direct_prompt)
    graph.add_node("augment_prompt", augment_prompt)
    graph.add_node("generate", generate)

    graph.set_entry_point("classify")
    graph.add_conditional_edges(
        "classify",
        route_after_classify,
        {
            "high_risk": "retrieve",
            "low_risk": "direct_prompt",
        },
    )
    graph.add_edge("retrieve", "augment_prompt")
    graph.add_edge("augment_prompt", "generate")
    graph.add_edge("direct_prompt", "generate")
    graph.add_edge("generate", END)

    return graph.compile()


_GRAPH = build_graph()


def run_pipeline(code: str) -> dict:
    initial_state: CodeAssistantState = {
        "raw_code": code,
        "risk_score": 0.0,
        "retrieved_docs": [],
        "prompt": "",
        "selected_model": "",
        "output": "",
        "error": None,
    }

    try:
        result = _GRAPH.invoke(initial_state)
    except RuntimeError:
        raise
    except Exception as exc:
        raise RuntimeError(f"Pipeline failed: {exc}") from exc

    risk_score = float(result.get("risk_score", 0.0))
    risk_level = "HIGH" if risk_score >= 0.5 else "LOW"

    return {
        "risk_score": risk_score,
        "risk_level": risk_level,
        "path_taken": "RAG + Gemini" if risk_level == "HIGH" else "Direct Gemini",
        "analysis": result.get("output", ""),
        "retrieved_docs": result.get("retrieved_docs", []),
    }
