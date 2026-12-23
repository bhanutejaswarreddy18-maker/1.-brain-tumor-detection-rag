"""Knowledge base retrieval: split markdown files into chunks, embed, search.

Backends: sentence-transformers (dense) if installed, else TF-IDF (no downloads needed).
"""
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from .config import KB_BACKEND


@dataclass
class Chunk:
    text: str
    source: str   # file name
    tumor: str    # glioma | meningioma | pituitary | notumor | general
    heading: str

    @property
    def id(self) -> str:
        return f"{self.source}#{self.heading}"


def load_chunks(kb_dir: Path) -> list[Chunk]:
    """One chunk per '## section' of every markdown file; the title is prepended for context."""
    chunks = []
    for md in sorted(Path(kb_dir).glob("*.md")):
        title, heading, buf = md.stem, None, []

        def flush():
            body = " ".join(" ".join(buf).split())
            if heading and body:
                chunks.append(Chunk(f"{title.title()} - {heading}. {body}", md.name, md.stem, heading))

        for line in md.read_text(encoding="utf-8").splitlines():
            if line.startswith("# "):
                title = line[2:].strip()
            elif line.startswith("## "):
                flush()
                heading, buf = line[3:].strip(), []
            else:
                buf.append(line.strip())
        flush()
    return chunks


class KnowledgeBase:
    def __init__(self, chunks: list[Chunk], backend: str = KB_BACKEND):
        if not chunks:
            raise ValueError("Knowledge base is empty")
        self.chunks = chunks
        texts = [c.text for c in chunks]
        self.backend = self._pick_backend(backend)
        if self.backend == "sbert":
            from sentence_transformers import SentenceTransformer

            self._model = SentenceTransformer("all-MiniLM-L6-v2")
            self._mat = self._model.encode(texts, normalize_embeddings=True)
        else:
            from sklearn.feature_extraction.text import TfidfVectorizer

            self._vec = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), sublinear_tf=True)
            self._mat = self._vec.fit_transform(texts)

    @staticmethod
    def _pick_backend(requested: str) -> str:
        if requested in ("sbert", "auto"):
            try:
                import sentence_transformers  # noqa: F401

                return "sbert"
            except ImportError:
                if requested == "sbert":
                    raise
        return "tfidf"

    def _scores(self, query: str) -> np.ndarray:
        if self.backend == "sbert":
            q = self._model.encode([query], normalize_embeddings=True)[0]
            return self._mat @ q
        return (self._mat @ self._vec.transform([query]).T).toarray().ravel()

    def search(self, query: str, k: int = 4, prefer: str | None = None, boost: float = 0.15) -> list[dict]:
        """Top-k chunks. Chunks about the `prefer`red tumour type (or 'general') get a score boost."""
        scores = self._scores(query).astype("float64")
        if prefer:
            for i, c in enumerate(self.chunks):
                if c.tumor in (prefer, "general"):
                    scores[i] += boost
        order = np.argsort(-scores)[:k]
        return [{"id": self.chunks[i].id, "text": self.chunks[i].text, "score": float(scores[i]),
                 "source": self.chunks[i].source} for i in order]
