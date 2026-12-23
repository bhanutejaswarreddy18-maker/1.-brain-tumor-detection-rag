"""(Optional) Fine-tune ResNet-50 on the training split so embeddings separate tumour types better.

After training, re-run scripts/build_index.py so the index uses the new encoder.
Usage: python scripts/train_encoder.py --epochs 5
"""
import argparse
import random

import torch
import torch.nn as nn
from PIL import Image
from torch.utils.data import DataLoader, Dataset
from torchvision import transforms
from tqdm import tqdm

from brain_rag.config import ARTIFACTS_DIR, CLASSES, ENCODER_WEIGHTS, IMG_SIZE
from brain_rag.data import crop_margins, download_dataset, find_split_dir, list_images
from brain_rag.embedder import MEAN, STD, build_resnet, eval_transform


class MRIDataset(Dataset):
    def __init__(self, items, tf):
        self.items, self.tf = items, tf

    def __len__(self):
        return len(self.items)

    def __getitem__(self, i):
        path, label = self.items[i]
        img = crop_margins(Image.open(path).convert("RGB"))
        return self.tf(img), CLASSES.index(label)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--epochs", type=int, default=3)
    ap.add_argument("--batch-size", type=int, default=32)
    ap.add_argument("--lr", type=float, default=1e-4)
    ap.add_argument("--freeze-early", action="store_true", default=not torch.cuda.is_available())
    args = ap.parse_args()


    items = list_images(find_split_dir(download_dataset(), "Training"))
    random.Random(42).shuffle(items)
    n_val = int(0.1 * len(items))
    val_items, train_items = items[:n_val], items[n_val:]

    train_tf = transforms.Compose([
        transforms.Resize((IMG_SIZE, IMG_SIZE)), transforms.RandomHorizontalFlip(),
        transforms.RandomRotation(10), transforms.ColorJitter(0.2, 0.2),
        transforms.ToTensor(), transforms.Normalize(MEAN, STD),
    ])
    import os

    num_workers = 0 if os.name == "nt" else 2
    train_dl = DataLoader(MRIDataset(train_items, train_tf), args.batch_size, shuffle=True, num_workers=num_workers)
    val_dl = DataLoader(MRIDataset(val_items, eval_transform()), args.batch_size, num_workers=num_workers)

    device = "cuda" if torch.cuda.is_available() else "cpu"
    model = build_resnet(num_classes=len(CLASSES), pretrained=True).to(device)

    # Freeze early layers on CPU for dramatically faster training
    if args.freeze_early:
        print("Freezing early layers (conv1..layer3); training layer4 + fc head...")
        for name, param in model.named_parameters():
            if not (name.startswith("layer4") or name.startswith("fc")):
                param.requires_grad = False

    trainable_params = [p for p in model.parameters() if p.requires_grad]
    opt = torch.optim.AdamW(trainable_params, lr=args.lr, weight_decay=1e-4)
    loss_fn, best = nn.CrossEntropyLoss(), 0.0
    ARTIFACTS_DIR.mkdir(exist_ok=True)


    for epoch in range(1, args.epochs + 1):
        model.train()
        for x, y in tqdm(train_dl, desc=f"epoch {epoch}/{args.epochs}"):
            x, y = x.to(device), y.to(device)
            opt.zero_grad()
            loss_fn(model(x), y).backward()
            opt.step()
        model.eval()
        correct = 0
        with torch.no_grad():
            for x, y in val_dl:
                correct += (model(x.to(device)).argmax(1).cpu() == y).sum().item()
        acc = correct / len(val_items)
        print(f"epoch {epoch}: val acc {acc:.4f}")
        if acc > best:
            best = acc
            torch.save(model.state_dict(), ENCODER_WEIGHTS)
    print(f"Best val acc {best:.4f}; saved to {ENCODER_WEIGHTS}")


if __name__ == "__main__":
    main()
