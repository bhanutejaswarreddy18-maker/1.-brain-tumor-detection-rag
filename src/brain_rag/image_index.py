"""Vector index over labelled MRI embeddings (FAISS inner-product; NumPy fallback)."""
import json
from pathlib import Path

import numpy as np


class ImageIndex:
    def __init__(self, embeddings: np.ndarray, labels: list[str], paths: list[str], finetuned: bool = False):
        self.emb = np.ascontiguousarray(embeddings, dtype="float32")
        self.labels, self.paths, self.finetuned = list(labels), list(paths), finetuned
        self._faiss = None
        try:
            import faiss

            self._faiss = faiss.IndexFlatIP(self.emb.shape[1])  # cosine == IP on unit vectors
            self._faiss.add(self.emb)
        except ImportError:
            pass

    def __len__(self) -> int:
        return len(self.labels)

    def search(self, query: np.ndarray, k: int = 7) -> list[dict]:
        q = np.ascontiguousarray(query, dtype="float32").reshape(1, -1)
        k = min(k, len(self))
        if self._faiss is not None:
            scores, ids = self._faiss.search(q, k)
            scores, ids = scores[0], ids[0]
        else:
            s = self.emb @ q[0]
            ids = np.argsort(-s)[:k]
            scores = s[ids]
        return [
            {"path": self.paths[i], "label": self.labels[i], "score": float(sc)}
            for i, sc in zip(ids, scores)
        ]

    def save(self, directory: Path) -> None:
        directory = Path(directory)
        directory.mkdir(parents=True, exist_ok=True)
        np.save(directory / "embeddings.npy", self.emb)
        meta = {"labels": self.labels, "paths": self.paths, "finetuned": self.finetuned}
        (directory / "meta.json").write_text(json.dumps(meta))

    @classmethod
    def load(cls, directory: Path) -> "ImageIndex":
        directory = Path(directory)
        if not (directory / "meta.json").exists():
            raise FileNotFoundError(f"No index in {directory}. Run scripts/build_index.py first.")
        meta = json.loads((directory / "meta.json").read_text())
        emb = np.load(directory / "embeddings.npy")
        return cls(emb, meta["labels"], meta["paths"], meta.get("finetuned", False))
