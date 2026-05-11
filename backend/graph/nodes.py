import os
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI

from graph.state import CodeAssistantState
from ml.predict import predict_risk
from rag.retrieve import retrieve


BACKEND_DIR = Path(__file__).resolve().parents[1]
load_dotenv(BACKEND_DIR / ".env", override=True)

COMPLEX_MODEL = os.getenv("COMPLEX_GEMINI_MODEL", "gemini-2.5-flash")
MEDIUM_MODEL = os.getenv("MEDIUM_GEMINI_MODEL", "gemini-2.5-flash-lite")
SMALL_MODEL = os.getenv("SMALL_GEMINI_MODEL", "gemini-2.5-flash-lite")


DIRECT_REVIEW_PROMPT = ChatPromptTemplate.from_template(
    """You are a senior Python code reviewer.

Analyze the numbered Python code below.

Return the answer with these sections:
1. Bugs found with line references if possible
2. Fixed code
3. Plain-English explanation
4. Why the fix is safer or better

If there are no major bugs, say that clearly and still suggest small improvements only if useful.

Numbered code:
```python
{numbered_code}
```"""
)


RAG_REVIEW_PROMPT = ChatPromptTemplate.from_template(
    """You are a senior Python code reviewer.

The ML classifier marked this code as higher risk. Use the retrieved knowledge base context to guide your analysis, but do not invent bugs that are not supported by the code.

Retrieved RAG knowledge:
{rag_context}

Return the answer with these sections:
1. Bugs found with line references if possible
2. Fixed code
3. Plain-English explanation
4. Why the fix is safer or better

Numbered code:
```python
{numbered_code}
```"""
)


def _number_code_lines(code: str) -> str:
    return "\n".join(f"{line_no:>3}: {line}" for line_no, line in enumerate(code.splitlines(), start=1))


def _format_rag_context(docs: list[dict]) -> str:
    if not docs:
        return "No RAG documents were retrieved."

    blocks = []
    for index, doc in enumerate(docs, start=1):
        blocks.append(
            "\n".join(
                [
                    f"Document {index}",
                    f"Pattern: {doc.get('pattern', 'N/A')}",
                    f"Bug: {doc.get('bug', 'N/A')}",
                    f"Fix: {doc.get('fix', 'N/A')}",
                    f"Explanation: {doc.get('explanation', 'N/A')}",
                ]
            )
        )
    return "\n\n".join(blocks)


@lru_cache(maxsize=8)
def _get_llm(model_name: str) -> ChatGoogleGenerativeAI:
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key or api_key == "your_key_here":
        raise RuntimeError(
            "GOOGLE_API_KEY is missing. Create backend/.env from backend/.env.example and add your Gemini API key."
        )

    return ChatGoogleGenerativeAI(
        model=model_name,
        google_api_key=api_key,
        temperature=0.2,
    )


def _select_model(state: CodeAssistantState) -> str:
    code_length = len(state["raw_code"])
    risk_score = state.get("risk_score", 0.0)

    if risk_score >= 0.5 or code_length > 2500:
        return COMPLEX_MODEL
    if code_length < 250 and risk_score < 0.45:
        return SMALL_MODEL
    return MEDIUM_MODEL


def classify(state: CodeAssistantState) -> CodeAssistantState:
    score = predict_risk(state["raw_code"])
    return {"risk_score": score, "error": None}


def retrieve_docs(state: CodeAssistantState) -> CodeAssistantState:
    docs = retrieve(state["raw_code"], k=3)
    return {"retrieved_docs": docs}


def direct_prompt(state: CodeAssistantState) -> CodeAssistantState:
    prompt = DIRECT_REVIEW_PROMPT.format(numbered_code=_number_code_lines(state["raw_code"]))
    return {"prompt": prompt, "retrieved_docs": []}


def augment_prompt(state: CodeAssistantState) -> CodeAssistantState:
    prompt = RAG_REVIEW_PROMPT.format(
        rag_context=_format_rag_context(state.get("retrieved_docs", [])),
        numbered_code=_number_code_lines(state["raw_code"]),
    )
    return {"prompt": prompt}


def generate(state: CodeAssistantState) -> CodeAssistantState:
    selected_model = _select_model(state)
    fallback_models = []
    for model_name in [selected_model, MEDIUM_MODEL, COMPLEX_MODEL]:
        if model_name not in fallback_models:
            fallback_models.append(model_name)

    last_error: Exception | None = None
    for model_name in fallback_models:
        try:
            response = _get_llm(model_name).invoke(state["prompt"])
            output = response.content if hasattr(response, "content") else str(response)
            return {"selected_model": model_name, "output": output}
        except Exception as exc:
            last_error = exc
            message = str(exc).lower()
            if "not_found" in message or "not found" in message or "generatecontent" in message:
                continue
            raise

    raise RuntimeError(f"No configured Gemini model was available. Last error: {last_error}")


def route_after_classify(state: CodeAssistantState) -> str:
    return "high_risk" if state.get("risk_score", 0.0) >= 0.5 else "low_risk"
