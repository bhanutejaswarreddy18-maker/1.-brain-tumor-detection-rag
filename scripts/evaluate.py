"""Evaluate retrieval-based detection on the held-out Testing split."""
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from sklearn.metrics import ConfusionMatrixDisplay, classification_report, confusion_matrix

from brain_rag.classifier import knn_vote
from brain_rag.config import ARTIFACTS_DIR, CLASSES, ENCODER_WEIGHTS, TOP_K_IMAGES
from brain_rag.data import download_dataset, find_split_dir, list_images
from brain_rag.embedder import ImageEmbedder
from brain_rag.image_index import ImageIndex

index = ImageIndex.load(ARTIFACTS_DIR)
embedder = ImageEmbedder(ENCODER_WEIGHTS)
assert index.finetuned == embedder.finetuned, "Index/encoder mismatch - re-run build_index.py"

items = list_images(find_split_dir(download_dataset(), "Testing"))
paths, y_true = [p for p, _ in items], [l for _, l in items]
emb = embedder.embed_images(paths, progress=True)

report = {}
for k in (1, 3, 5, 7, 11):  # ablation: how many neighbours to retrieve
    y_pred = [knn_vote(index.search(v, k))["predicted"] for v in emb]
    acc = float(np.mean(np.array(y_pred) == np.array(y_true)))
    report[f"k={k}"] = acc
    print(f"k={k:>2}  accuracy={acc:.4f}")

y_pred = [knn_vote(index.search(v, TOP_K_IMAGES))["predicted"] for v in emb]
print(f"\nDetailed report for k={TOP_K_IMAGES}")
print(classification_report(y_true, y_pred, labels=CLASSES, digits=4))

# Tumour-vs-no-tumour screening view (what matters most for "detection")
t = np.array([l != "notumor" for l in y_true]); p = np.array([l != "notumor" for l in y_pred])
sens, spec = (t & p).sum() / t.sum(), (~t & ~p).sum() / (~t).sum()
print(f"Tumour detection: sensitivity={sens:.4f} specificity={spec:.4f}")

cm = confusion_matrix(y_true, y_pred, labels=CLASSES)
ConfusionMatrixDisplay(cm, display_labels=CLASSES).plot(cmap="Blues", xticks_rotation=30)
plt.tight_layout(); plt.savefig(ARTIFACTS_DIR / "confusion_matrix.png", dpi=150)

report.update({"k_used": TOP_K_IMAGES, "sensitivity": float(sens), "specificity": float(spec),
               "encoder": "fine-tuned" if embedder.finetuned else "imagenet"})
(ARTIFACTS_DIR / "eval_report.json").write_text(json.dumps(report, indent=2))
print("Saved eval_report.json and confusion_matrix.png to", ARTIFACTS_DIR)
