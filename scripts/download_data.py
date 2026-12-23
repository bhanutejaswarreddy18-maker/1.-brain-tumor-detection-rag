"""Download the Kaggle dataset (needs Kaggle credentials once: see README)."""
from brain_rag.data import download_dataset, find_split_dir, list_images

root = download_dataset()
for split in ("Training", "Testing"):
    items = list_images(find_split_dir(root, split))
    print(f"{split}: {len(items)} images")
print("Dataset root:", root)
