from functools import lru_cache
from pathlib import Path

from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS


INDEX_DIR = Path(__file__).resolve().parent / "faiss_index"
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"


@lru_cache(maxsize=1)
def _load_vectorstore() -> FAISS:
    index_file = INDEX_DIR / "index.faiss"
    metadata_file = INDEX_DIR / "index.pkl"
    if not index_file.exists() or not metadata_file.exists():
        raise RuntimeError(
            "FAISS index not found. Run this command from the backend folder first: python rag/build_index.py"
        )

    embeddings = HuggingFaceEmbeddings(
        model_name=EMBEDDING_MODEL,
        model_kwargs={"local_files_only": True},
        encode_kwargs={"normalize_embeddings": True},
    )
    return FAISS.load_local(
        str(INDEX_DIR),
        embeddings,
        allow_dangerous_deserialization=True,
    )


def retrieve(query: str, k: int = 3) -> list[dict]:
    vectorstore = _load_vectorstore()
    results = vectorstore.similarity_search_with_score(query, k=k)

    docs = []
    for document, score in results:
        metadata = dict(document.metadata)
        metadata["retrieval_score"] = round(float(score), 4)
        docs.append(metadata)
    return docs
