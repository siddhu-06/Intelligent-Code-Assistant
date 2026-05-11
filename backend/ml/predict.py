import pickle
from functools import lru_cache
from pathlib import Path


MODEL_PATH = Path(__file__).resolve().parent / "model.pkl"


@lru_cache(maxsize=1)
def _load_model():
    if not MODEL_PATH.exists():
        raise RuntimeError(
            "ML model not found. Run this command from the backend folder first: python ml/train.py"
        )

    with MODEL_PATH.open("rb") as file:
        return pickle.load(file)


def predict_risk(code: str) -> float:
    """Return the probability that a code snippet is risky, from 0.0 to 1.0."""
    model = _load_model()
    probability = model.predict_proba([code])[0][1]
    return round(max(0.0, min(1.0, float(probability))), 3)
