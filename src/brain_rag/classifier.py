"""Retrieval-based classification: similarity-weighted vote over retrieved neighbours."""
import numpy as np

from .config import CLASSES, VOTE_TEMPERATURE


def knn_vote(neighbors: list[dict], temperature: float = VOTE_TEMPERATURE) -> dict:
    """Closer (more similar) scans get exponentially more say in the vote."""
    scores = np.array([n["score"] for n in neighbors], dtype="float64")
    weights = np.exp((scores - scores.max()) / temperature)
    probs = {c: 0.0 for c in CLASSES}
    for n, w in zip(neighbors, weights):
        probs[n["label"]] = probs.get(n["label"], 0.0) + float(w)
    total = sum(probs.values())
    probs = {c: v / total for c, v in probs.items()}
    predicted = max(probs, key=probs.get)
    return {
        "predicted": predicted,
        "confidence": probs[predicted],
        "probs": probs,
        "tumor_probability": 1.0 - probs.get("notumor", 0.0),
    }
