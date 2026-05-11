from typing import Any, TypedDict


class CodeAssistantState(TypedDict, total=False):
    raw_code: str
    risk_score: float
    retrieved_docs: list[dict[str, Any]]
    prompt: str
    selected_model: str
    output: str
    error: str | None
