"""Central configuration. Everything tunable lives here or in environment variables."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data"
KB_DIR = DATA_DIR / "knowledge_base"
ARTIFACTS_DIR = ROOT / "artifacts"
ENCODER_WEIGHTS = ARTIFACTS_DIR / "encoder.pt"

KAGGLE_DATASET = "masoudnickparvar/brain-tumor-mri-dataset"
CLASSES = ["glioma", "meningioma", "notumor", "pituitary"]

IMG_SIZE = 224
TOP_K_IMAGES = 7          # neighbours retrieved from the MRI index
TOP_K_TEXT = 4            # knowledge-base chunks retrieved for the report
VOTE_TEMPERATURE = 0.05   # lower = closest neighbours dominate the vote
LOW_CONFIDENCE = 0.60     # below this the case is flagged "uncertain"

LLM_PROVIDER = os.getenv("LLM_PROVIDER", "none").lower()
KB_BACKEND = os.getenv("KB_BACKEND", "auto").lower()
