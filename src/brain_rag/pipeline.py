"""End-to-end RAG pipeline: image -> similar scans -> vote -> knowledge retrieval -> report."""
from pathlib import Path

from PIL import Image

from .classifier import knn_vote
from .config import (ARTIFACTS_DIR, ENCODER_WEIGHTS, KB_DIR, LLM_PROVIDER, LOW_CONFIDENCE,
                     TOP_K_IMAGES, TOP_K_TEXT)
from .embedder import ImageEmbedder
from .image_index import ImageIndex
from .llm import generate_report
from .text_index import KnowledgeBase, load_chunks


class BrainTumorRAG:
    def __init__(self, artifacts_dir: Path = ARTIFACTS_DIR, kb_dir: Path = KB_DIR,
                 llm_provider: str = LLM_PROVIDER):
        self.index = ImageIndex.load(artifacts_dir)
        self.embedder = ImageEmbedder(ENCODER_WEIGHTS)
        if self.index.finetuned != self.embedder.finetuned:
            raise RuntimeError(
                "Index and encoder mismatch (index built with "
                f"{'fine-tuned' if self.index.finetuned else 'pretrained'} encoder). "
                "Re-run scripts/build_index.py."
            )
        self.kb = KnowledgeBase(load_chunks(kb_dir))
        self.llm_provider = llm_provider

    def analyze(self, image: str | Path | Image.Image, with_report: bool = True) -> dict:
        query_vec = self.embedder.embed_images([image])[0]
        neighbors = self.index.search(query_vec, TOP_K_IMAGES)           # RETRIEVE similar scans
        result = knn_vote(neighbors)                                     # decide from evidence
        result["neighbors"] = neighbors
        result["uncertain"] = result["confidence"] < LOW_CONFIDENCE

        prefer = None if result["uncertain"] else result["predicted"]
        query = f"{result['predicted']} brain MRI appearance symptoms diagnosis treatment"
        result["knowledge"] = self.kb.search(query, TOP_K_TEXT, prefer=prefer)  # RETRIEVE knowledge
        if with_report:                                                  # GENERATE grounded report
            result["report"] = generate_report(result, result["knowledge"], self.llm_provider)
        return result
