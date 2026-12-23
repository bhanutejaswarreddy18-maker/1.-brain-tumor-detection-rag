"""Embed every Training image and save the retrieval index to artifacts/."""
from brain_rag.config import ARTIFACTS_DIR, ENCODER_WEIGHTS
from brain_rag.data import download_dataset, find_split_dir, list_images
from brain_rag.embedder import ImageEmbedder
from brain_rag.image_index import ImageIndex

root = download_dataset()
items = list_images(find_split_dir(root, "Training"))
paths, labels = [p for p, _ in items], [l for _, l in items]
print(f"Indexing {len(items)} training images ...")

embedder = ImageEmbedder(ENCODER_WEIGHTS)
print("Encoder:", "fine-tuned" if embedder.finetuned else "ImageNet-pretrained", "| device:", embedder.device)
emb = embedder.embed_images(paths, progress=True)
ImageIndex(emb, labels, paths, finetuned=embedder.finetuned).save(ARTIFACTS_DIR)
print("Saved index to", ARTIFACTS_DIR)
