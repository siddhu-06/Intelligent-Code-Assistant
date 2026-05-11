import json
from pathlib import Path

from langchain_core.documents import Document
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS


BACKEND_DIR = Path(__file__).resolve().parents[1]
DATA_PATH = BACKEND_DIR / "data" / "bug_examples.json"
INDEX_DIR = Path(__file__).resolve().parent / "faiss_index"
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"


def _load_bug_examples() -> list[dict]:
    if not DATA_PATH.exists():
        raise RuntimeError(f"Bug knowledge file not found: {DATA_PATH}")

    with DATA_PATH.open("r", encoding="utf-8") as file:
        return json.load(file)


def build_index() -> None:
    examples = _load_bug_examples()
    documents = []

    for example in examples:
        content = (
            f"Pattern: {example['pattern']}\n"
            f"Bug: {example['bug']}\n"
            f"Fix: {example['fix']}\n"
            f"Explanation: {example['explanation']}"
        )
        documents.append(Document(page_content=content, metadata=example))

    embeddings = HuggingFaceEmbeddings(
        model_name=EMBEDDING_MODEL,
        encode_kwargs={"normalize_embeddings": True},
    )
    vectorstore = FAISS.from_documents(documents, embeddings)
    vectorstore.save_local(str(INDEX_DIR))

    print(f"FAISS index built and saved to {INDEX_DIR}")


if __name__ == "__main__":
    build_index()
