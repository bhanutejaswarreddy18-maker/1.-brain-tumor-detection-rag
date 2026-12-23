# 🧠 Brain Tumour Detection with RAG

A Retrieval-Augmented Generation (RAG) system for brain MRI analysis. Given an MRI slice, it
**retrieves the most similar labelled scans**, **decides the tumour type from that evidence**, **retrieves
medical background text**, and **writes a grounded, cited explanation**.

> ⚠️ **Educational research prototype. Not a medical device and not a diagnosis.**

---

## 1. Table of contents

1. [What problem this solves](#2-what-problem-this-solves)
2. [Why RAG for an image task](#3-why-rag-for-an-image-task)
3. [Dataset](#4-dataset)
4. [Architecture](#5-architecture)
5. [Project structure](#6-project-structure)
6. [How each component works](#7-how-each-component-works)
7. [Setup and usage](#8-setup-and-usage)
8. [Evaluation](#9-evaluation)
9. [Configuration](#10-configuration)
10. [Design decisions and trade-offs](#11-design-decisions-and-trade-offs)
11. [Limitations and ethics](#12-limitations-and-ethics)
12. [Roadmap](#13-roadmap)
13. [Resume bullets and interview talking points](#14-resume-bullets-and-interview-talking-points)

---

## 2. What problem this solves

Radiologists classify brain MRI findings into categories such as glioma, meningioma, pituitary
tumour, or no tumour. A plain CNN gives a label, but no *reason*. This project gives:

| Output | Source |
|---|---|
| Predicted class + confidence | Vote of the k most similar reference scans |
| "Why": the actual similar scans | Image retrieval (FAISS) |
| Medical context for that class | Text retrieval over a knowledge base |
| Readable report with citations | LLM (or offline template) grounded on retrieved context |
| "I'm not sure" flag | Low neighbour agreement → `uncertain` |

---

## 3. Why RAG for an image task

Classic RAG retrieves text for an LLM. Here RAG is applied **twice**:

1. **Image RAG (the detector).** MRI slice → embedding → nearest labelled scans. The class is decided
   by those neighbours (retrieval-based classification / case-based reasoning). Benefits:
   - **Explainable**: you can *see* the scans the decision was based on.
   - **Updatable without retraining**: add new labelled scans to the index and they are used immediately.
   - **Built-in uncertainty**: if neighbours disagree, confidence drops.
2. **Text RAG (the explainer).** The predicted class (and the neighbour evidence) forms a query over a
   curated medical knowledge base. The LLM may only use the retrieved snippets, which reduces
   hallucination and makes every statement traceable (`[KB1]`, `[KB2]`).

---

## 4. Dataset

**Brain Tumor MRI Dataset** on Kaggle: `masoudnickparvar/brain-tumor-mri-dataset`
(<https://www.kaggle.com/datasets/masoudnickparvar/brain-tumor-mri-dataset>).

- ~7,000 MRI images in **4 classes**: `glioma`, `meningioma`, `pituitary`, `notumor`.
- Combines three public sources: figshare, SARTAJ and Br35H. The author removed the SARTAJ glioma
  images (reported as mislabelled) and replaced them with figshare ones; the `notumor` images come from Br35H.
- Pre-split into `Training/` and `Testing/` folders, one sub-folder per class.
- **Image sizes vary and many have large black margins**, so this project crops margins before resizing.

```
brain-tumor-mri-dataset/
├── Training/   glioma/ meningioma/ notumor/ pituitary/
└── Testing/    glioma/ meningioma/ notumor/ pituitary/
```

**Getting it:** `scripts/download_data.py` uses `kagglehub`. You need a free Kaggle account and an API token
(see setup). Alternatively download the zip manually and set `DATASET_DIR`.

---

## 5. Architecture

### Indexing (offline, once)

```
Training MRIs ──► crop margins ──► resize 224 ──► ResNet-50 ──► 2048-d L2-normalised vector
                                                                         │
                                          labels + paths ────────────────┤
                                                                         ▼
                                                       FAISS inner-product index (artifacts/)

Knowledge base (.md) ──► split by "## section" ──► embed (SBERT or TF-IDF) ──► in-memory index
```

### Query time (online)

```
Query MRI
   │  embed
   ▼
[1] IMAGE RETRIEVAL ── top-k similar labelled scans (k=7)
   │
   ▼
[2] VOTE ── similarity-weighted class probabilities, tumour probability, uncertain flag
   │
   ▼
[3] TEXT RETRIEVAL ── query "<predicted class> brain MRI appearance symptoms diagnosis treatment"
   │                  (chunks about the predicted class get a score boost; uncertain → no boost)
   ▼
[4] GENERATION ── LLM prompt = prediction + votes + KB snippets, strict "use only context" rules
   │              (Gemini / Claude / offline template)
   ▼
Prediction · neighbour scans · probabilities · cited report
```

---

## 6. Project structure

```
brain-tumor-rag/
├── README.md                    ← this document
├── requirements.txt
├── pyproject.toml               ← makes `brain_rag` importable (pip install -e .)
├── .env.example                 ← LLM provider / keys / dataset path
├── app.py                       ← Streamlit demo
├── data/
│   └── knowledge_base/          ← curated medical markdown (editable!)
│       ├── glioma.md  meningioma.md  pituitary.md  notumor.md  general.md
├── src/brain_rag/
│   ├── config.py                ← all constants (k values, thresholds, paths)
│   ├── data.py                  ← Kaggle download, image listing, margin cropping
│   ├── embedder.py              ← ResNet-50 feature extractor (pretrained or fine-tuned)
│   ├── image_index.py           ← FAISS index (NumPy fallback), save/load
│   ├── classifier.py            ← similarity-weighted k-NN vote
│   ├── text_index.py            ← KB chunking + retrieval (SBERT or TF-IDF)
│   ├── llm.py                   ← prompt, Gemini/Claude/template report generation
│   └── pipeline.py              ← BrainTumorRAG.analyze(): wires everything together
├── scripts/
│   ├── download_data.py         ← fetch + count dataset
│   ├── train_encoder.py         ← (optional) fine-tune ResNet-50
│   ├── build_index.py           ← embed training set → artifacts/
│   ├── evaluate.py              ← metrics, k-ablation, confusion matrix
│   └── predict.py               ← CLI inference
├── tests/test_core.py           ← fast unit tests (no dataset / GPU needed)
└── artifacts/                   ← generated index, weights, evaluation outputs (git-ignored)
```

---

## 7. How each component works

### 7.1 `data.py`: preprocessing
- `normalize_label` maps folder names (`glioma_tumor`, `No Tumor`, `notumor`) to the four canonical classes.
- `crop_margins` thresholds the grayscale image and crops to the bounding box of the brain. This removes
  dataset-specific black borders that a model could otherwise latch onto.

### 7.2 `embedder.py`: the encoder
- ResNet-50 with the classification head removed → 2048-d feature per slice, **L2-normalised** so that
  inner product equals cosine similarity.
- Two modes:
  - **Pretrained (default):** ImageNet weights, no training needed. Works out of the box.
  - **Fine-tuned:** `train_encoder.py` trains the network to classify the 4 classes, then the same
    backbone is used as the embedder. Fine-tuning makes same-class scans cluster, so retrieval improves.
- The index records which mode built it; `BrainTumorRAG` refuses to run if the encoder and index
  don't match (mixing them silently gives garbage neighbours).

### 7.3 `image_index.py`: retrieval store
- `faiss.IndexFlatIP`: exact search. With ~5.7k vectors this is milliseconds; no approximate index needed.
- Stores only `embeddings.npy` + `meta.json` (labels, paths) and rebuilds the FAISS index on load.
  Falls back to NumPy if FAISS isn't installed.

### 7.4 `classifier.py`: decision from evidence
Weights each neighbour by `exp((score − best)/T)` with `T = 0.05`, sums per class, normalises:

```
probs[c] = Σ_{neighbours of class c} w_i / Σ_i w_i
predicted = argmax(probs)         confidence = probs[predicted]
tumour_probability = 1 − probs["notumor"]
```
If `confidence < 0.60`, the case is flagged **uncertain**.

### 7.5 `text_index.py`: knowledge retrieval
- Each `## section` of each markdown file is one chunk (title prepended, so a chunk
  like "Overview" still knows it is about *Meningioma*).
- Backends: Sentence-Transformers (`all-MiniLM-L6-v2`) when installed, else TF-IDF with bigrams. Both
  need no API key.
- A small boost is added to chunks about the predicted tumour type and to `general.md`
  (safety/limits), so the report always carries the disclaimer context.

### 7.6 `llm.py`: grounded generation
- Prompt rules: use only the context, no diagnosis or treatment instructions, cite `[KBn]`, mention
  uncertainty, end with a fixed disclaimer.
- Providers: `gemini` (free-tier friendly), `anthropic`, or `none` (deterministic template, fully offline).
- Any API failure falls back to the template, so the app never breaks because of a network/key problem.

### 7.7 `pipeline.py`: orchestration
`BrainTumorRAG.analyze(image)` returns a dict with `predicted`, `confidence`, `probs`,
`tumor_probability`, `uncertain`, `neighbors`, `knowledge`, `report`.

---

## 8. Setup and usage

```bash
# 1. Environment
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pip install -e .

# 2. Kaggle credentials (free): kaggle.com → Settings → Create New Token
#    Save kaggle.json to ~/.kaggle/ (or export KAGGLE_USERNAME / KAGGLE_KEY)

# 3. (optional) copy .env.example to .env and set LLM_PROVIDER + key
python scripts/download_data.py        # downloads and prints image counts

# 4. (recommended) fine-tune the encoder, GPU strongly preferred (Colab/Kaggle T4 is fine)
python scripts/train_encoder.py --epochs 5

# 5. Build the retrieval index (must be re-run after step 4)
python scripts/build_index.py

# 6. Measure performance on the held-out Testing split
python scripts/evaluate.py

# 7. Try it
python scripts/predict.py path/to/mri.jpg
streamlit run app.py
```

Skip step 4 to use the ImageNet-pretrained encoder; it works, just expect lower accuracy.

Run the unit tests (no dataset needed): `pytest tests -q`.

---

## 9. Evaluation

`scripts/evaluate.py` reports, on the `Testing/` split:

- **Accuracy for k = 1, 3, 5, 7, 11**: an ablation showing how the number of retrieved neighbours matters.
- **Per-class precision / recall / F1** (4-way).
- **Tumour-vs-no-tumour sensitivity and specificity**: for a *detection* use case, missing a tumour
  (low sensitivity) is the costly error, so this is the headline medical metric.
- **Confusion matrix** → `artifacts/confusion_matrix.png`; all numbers → `artifacts/eval_report.json`.

Record your own results here after running:

| Encoder | k | Accuracy | Sensitivity | Specificity |
|---|---|---|---|---|
| ImageNet-pretrained | 7 | _fill in_ | _fill in_ | _fill in_ |
| Fine-tuned | 7 | _fill in_ | _fill in_ | _fill in_ |

Suggested extra experiments (each is a good write-up): compare against a plain softmax classifier,
vary `VOTE_TEMPERATURE`, plot accuracy vs. confidence to choose `LOW_CONFIDENCE`, try DenseNet/ViT/CLIP
encoders, and run a Grad-CAM check on the encoder.

---

## 10. Configuration

| Setting | Where | Default | Effect |
|---|---|---|---|
| `TOP_K_IMAGES` | `config.py` | 7 | Neighbours used in the vote |
| `TOP_K_TEXT` | `config.py` | 4 | KB chunks given to the report |
| `VOTE_TEMPERATURE` | `config.py` | 0.05 | Lower → nearest neighbour dominates |
| `LOW_CONFIDENCE` | `config.py` | 0.60 | Below → flagged uncertain |
| `LLM_PROVIDER` | env | `none` | `gemini` / `anthropic` / `none` |
| `KB_BACKEND` | env | `auto` | `sbert` / `tfidf` |
| `DATASET_DIR` | env | (download) | Use a local copy of the dataset |

**Editing the knowledge base:** just edit/add `.md` files in `data/knowledge_base/` using `# Title` and
`## Section` headings. The filename stem becomes the tumour tag used for boosting. Have the content
reviewed by a clinician before any real-world use.

---

## 11. Design decisions and trade-offs

| Decision | Why | Trade-off |
|---|---|---|
| Retrieval-based classification instead of a softmax head | Explainable, updatable without retraining, natural uncertainty | Needs the whole index in memory; slightly slower than one forward pass |
| Exact `IndexFlatIP` | Dataset is small; exact results | Would switch to IVF/HNSW above ~1M vectors |
| ResNet-50 encoder | Strong, well-understood, fast on CPU | ViT/CLIP encoders may separate classes better |
| Optional fine-tuning | Biggest single accuracy lever | Needs GPU time; index must be rebuilt |
| Margin cropping | Removes border artefacts that differ by source dataset | Simple threshold can fail on very dark scans |
| Curated KB instead of web search | Controlled, auditable, offline | Small coverage; needs clinical review |
| LLM only allowed to use retrieved text | Reduces hallucination, enables citations | Reports are less "creative" by design |
| Template fallback | App works with no key / no network | Less fluent than an LLM report |
| Uncertainty flag | Safer than always giving a confident answer | Threshold needs tuning on validation data |

---

## 12. Limitations and ethics

- **Not for clinical use.** No regulatory validation, no prospective testing.
- **2D slices only.** Real diagnosis uses multiple slices, sequences and planes (3D volumes).
- **Possible data leakage.** The dataset is slice-level and merged from several sources. Slices from the same
  patient may appear in both Training and Testing, which can inflate accuracy. Report results with this caveat;
  patient-level splits are not available in this dataset.
- **Source shortcuts.** Class may correlate with source dataset (the `notumor` images come from a different source
  than the tumour classes), so a model can partly learn "which source" rather than "which disease".
- **Distribution shift.** Different scanners, sequences or orientations will degrade retrieval quality.
- **Four classes only.** Metastases, lymphoma, haemorrhage and other findings are not represented, and
  the system will force them into one of the four classes.
- **LLM reports** are constrained to retrieved text but can still be imperfect, so keep the disclaimer.
- **Privacy.** Never upload identifiable patient data to third-party LLM APIs.

---

## 13. Roadmap

- [ ] Patient-level / source-aware evaluation to quantify leakage
- [ ] Hybrid retrieval (dense + BM25) and a re-ranker for the knowledge base
- [ ] Grad-CAM overlay showing which region drove the embedding
- [ ] Multi-slice (3D volume) aggregation
- [ ] Calibration of the confidence score (temperature scaling) and abstain policy
- [ ] Larger, clinician-reviewed knowledge base with source citations (guidelines, WHO classification)
- [ ] Dockerfile + FastAPI endpoint
- [ ] Add a text-LLM "retrieval faithfulness" check (does every claim map to a `[KB]` snippet?)

---

## 14. Resume bullets and interview talking points

**Resume bullets (replace the bracketed numbers with your measured results):**
- Built a retrieval-augmented brain-MRI analysis system (ResNet-50 embeddings + FAISS) that classifies
  glioma / meningioma / pituitary / no-tumour from the k nearest labelled scans, reaching **[X]%** accuracy and
  **[Y]%** tumour-detection sensitivity on a held-out test set.
- Added a knowledge-grounded explanation layer (text retrieval + LLM with citation and abstain rules) and an
  uncertainty flag for disagreeing neighbours; shipped a Streamlit demo and unit-tested pipeline.

**Questions you should be ready for:**
1. *Why retrieval instead of just a CNN classifier?* → explainability, no retraining for new cases, built-in uncertainty.
2. *How do you know it isn't just memorising?* → held-out test split, plus the leakage caveat and the k-ablation.
3. *Why cosine / L2-normalised vectors?* → makes inner product = cosine, so `IndexFlatIP` is exact cosine search.
4. *How does it scale?* → exact search is fine to ~100k vectors; beyond that IVF/HNSW, quantisation (PQ).
5. *How do you stop the LLM hallucinating?* → context-only prompt, citations, template fallback, no diagnostic claims.
6. *What metric matters most?* → sensitivity for tumour detection, since a missed tumour is the costly error.
7. *What would you do with more time?* → patient-level split, 3D aggregation, calibration, clinician-reviewed KB.
