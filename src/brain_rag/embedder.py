"""Image encoder: MRI slice -> L2-normalised feature vector (ResNet-50 backbone).

If artifacts/encoder.pt exists (produced by scripts/train_encoder.py) the fine-tuned
backbone is used, otherwise the ImageNet-pretrained one.
"""
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
from PIL import Image
from torchvision import models, transforms
from tqdm import tqdm

from .config import CLASSES, IMG_SIZE
from .data import crop_margins

MEAN, STD = [0.485, 0.456, 0.406], [0.229, 0.224, 0.225]


def build_resnet(num_classes: int | None = None, pretrained: bool = True) -> nn.Module:
    """ResNet-50; head is a classifier if num_classes is given, else Identity (features)."""
    weights = models.ResNet50_Weights.IMAGENET1K_V2 if pretrained else None
    m = models.resnet50(weights=weights)
    m.fc = nn.Linear(m.fc.in_features, num_classes) if num_classes else nn.Identity()
    return m


def eval_transform() -> transforms.Compose:
    return transforms.Compose(
        [transforms.Resize((IMG_SIZE, IMG_SIZE)), transforms.ToTensor(), transforms.Normalize(MEAN, STD)]
    )


def l2_normalize(x: np.ndarray) -> np.ndarray:
    return x / (np.linalg.norm(x, axis=1, keepdims=True) + 1e-12)


class ImageEmbedder:
    dim = 2048

    def __init__(self, weights_path: str | Path | None = None, device: str | None = None):
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self.finetuned = bool(weights_path and Path(weights_path).exists())
        if self.finetuned:
            model = build_resnet(num_classes=len(CLASSES), pretrained=False)
            model.load_state_dict(torch.load(weights_path, map_location="cpu"))
            model.fc = nn.Identity()
        else:
            model = build_resnet(pretrained=True)
        self.model = model.eval().to(self.device)
        self.tf = eval_transform()

    def _prepare(self, src) -> torch.Tensor:
        img = src if isinstance(src, Image.Image) else Image.open(src)
        return self.tf(crop_margins(img.convert("RGB")))

    @torch.no_grad()
    def embed_images(self, sources: list, batch_size: int = 32, progress: bool = False) -> np.ndarray:
        """sources: file paths or PIL images -> (N, 2048) float32, L2-normalised."""
        out = []
        rng = range(0, len(sources), batch_size)
        for i in tqdm(rng, disable=not progress, desc="Embedding"):
            batch = torch.stack([self._prepare(s) for s in sources[i : i + batch_size]]).to(self.device)
            out.append(self.model(batch).cpu().numpy())
        return l2_normalize(np.vstack(out).astype("float32"))
