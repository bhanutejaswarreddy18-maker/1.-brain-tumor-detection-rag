"""CLI: python scripts/predict.py path/to/mri.jpg"""
import argparse

from brain_rag.pipeline import BrainTumorRAG

ap = argparse.ArgumentParser()
ap.add_argument("image")
ap.add_argument("--no-report", action="store_true")
args = ap.parse_args()

res = BrainTumorRAG().analyze(args.image, with_report=not args.no_report)
print(f"Prediction : {res['predicted']}  (confidence {res['confidence']:.0%}, uncertain={res['uncertain']})")
print("Class votes:", {c: round(p, 3) for c, p in res["probs"].items()})
print("Neighbours :")
for n in res["neighbors"]:
    print(f"  {n['score']:.3f}  {n['label']:<11} {n['path']}")
if not args.no_report:
    print("\n" + res["report"])
