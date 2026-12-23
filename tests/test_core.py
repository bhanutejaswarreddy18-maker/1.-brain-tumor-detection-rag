"""Fast tests that need neither the dataset nor torch."""
import numpy as np
from PIL import Image

from brain_rag.classifier import knn_vote
from brain_rag.config import KB_DIR
from brain_rag.data import crop_margins, normalize_label
from brain_rag.image_index import ImageIndex
from brain_rag.llm import generate_report
from brain_rag.text_index import KnowledgeBase, load_chunks


def test_normalize_label():
    assert normalize_label("glioma_tumor") == "glioma"
    assert normalize_label("No Tumor") == "notumor"
    assert normalize_label("notumor") == "notumor"
    assert normalize_label("pituitary") == "pituitary"


def test_crop_margins():
    arr = np.zeros((100, 100), dtype="uint8")
    arr[20:80, 30:70] = 200
    out = crop_margins(Image.fromarray(arr))
    assert out.size == (40, 60)


def test_index_search_returns_nearest(tmp_path):
    rng = np.random.default_rng(0)
    emb = rng.normal(size=(50, 16)).astype("float32")
    emb /= np.linalg.norm(emb, axis=1, keepdims=True)
    labels = ["glioma"] * 25 + ["notumor"] * 25
    idx = ImageIndex(emb, labels, [f"{i}.jpg" for i in range(50)])
    hits = idx.search(emb[3], k=3)
    assert hits[0]["path"] == "3.jpg" and hits[0]["score"] > 0.99
    idx.save(tmp_path)
    assert len(ImageIndex.load(tmp_path)) == 50


def test_knn_vote_prefers_close_neighbours():
    nb = [{"label": "glioma", "score": 0.95}, {"label": "notumor", "score": 0.60},
          {"label": "notumor", "score": 0.58}]
    r = knn_vote(nb)
    assert r["predicted"] == "glioma" and 0 < r["tumor_probability"] <= 1
    assert abs(sum(r["probs"].values()) - 1) < 1e-9


def test_knowledge_base_retrieval_prefers_tumour_type():
    kb = KnowledgeBase(load_chunks(KB_DIR), backend="tfidf")
    hits = kb.search("dural tail extra-axial well-circumscribed enhancing mass", k=2, prefer="meningioma")
    assert hits[0]["source"] == "meningioma.md"


def test_report_template_includes_disclaimer():
    res = {"predicted": "glioma", "confidence": 0.8, "tumor_probability": 0.9, "uncertain": False,
           "probs": {"glioma": 0.8}, "neighbors": [1]}
    text = generate_report(res, [{"text": "x", "id": "a"}], provider="none")
    assert "not a medical diagnosis" in text.lower() or "not a medical" in text.lower()
