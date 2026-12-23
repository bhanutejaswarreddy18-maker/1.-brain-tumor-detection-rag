"""Dataset helpers: download from Kaggle, enumerate images, crop black margins."""
import os
import re
from pathlib import Path

import numpy as np
from PIL import Image

from .config import CLASSES, KAGGLE_DATASET

IMAGE_EXT = {".jpg", ".jpeg", ".png", ".bmp"}


def normalize_label(folder_name: str) -> str:
    """'glioma_tumor' / 'No Tumor' / 'notumor' -> canonical class name."""
    name = re.sub(r"[^a-z]", "", folder_name.lower())
    if name in {"notumor", "no"}:
        return "notumor"
    return name.replace("tumor", "")


def download_dataset() -> Path:
    """Download (and cache) the Kaggle dataset; returns its root directory."""
    override = os.getenv("DATASET_DIR")
    if override:
        return Path(override)
    import kagglehub  # imported lazily so tests don't need it

    return Path(kagglehub.dataset_download(KAGGLE_DATASET))


def find_split_dir(root: Path, split: str) -> Path:
    """Locate 'Training' or 'Testing' anywhere under root (case-insensitive)."""
    for p in [root, *root.rglob("*")]:
        if p.is_dir() and p.name.lower() == split.lower():
            return p
    raise FileNotFoundError(f"Could not find a '{split}' folder under {root}")


def list_images(split_dir: Path) -> list[tuple[str, str]]:
    """Return [(image_path, label)] for every image under split_dir/<class>/."""
    items = []
    for class_dir in sorted(p for p in Path(split_dir).iterdir() if p.is_dir()):
        label = normalize_label(class_dir.name)
        if label not in CLASSES:
            continue
        for f in sorted(class_dir.iterdir()):
            if f.suffix.lower() in IMAGE_EXT:
                items.append((str(f), label))
    return items


def crop_margins(img: Image.Image, thresh: int = 10) -> Image.Image:
    """Remove the black border around the brain (image sizes/margins vary a lot)."""
    arr = np.asarray(img.convert("L"))
    mask = arr > thresh
    if not mask.any():
        return img
    ys, xs = np.where(mask)
    return img.crop((int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1))
