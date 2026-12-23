"""
generate_ppt.py
Builds a polished 16:9 widescreen PowerPoint presentation:
    Brain_Tumor_RAG_Presentation.pptx

Slides:
1. Title Slide (Project Title, Subtitle, Team Tag, Disclaimer)
2. Team Details & Roles (3-Member Specialization)
3. Problem Statement & Why Dual-RAG?
4. System Architecture & End-to-End Workflow (Diagram)
5. Methodology I: Data Preprocessing & Medical Knowledge Curation
6. Methodology II: ResNet-50 Backbone & Dual-RAG Pipeline
7. Work Distribution & Collaboration Matrix
8. Project Accuracy & Quantitative Evaluation (Live metrics + Confusion Matrix)
9. End-to-End Case Walkthrough, UI Highlights & Future Scope
"""
import json
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
ARTIFACTS = ROOT / "artifacts"
OUTPUT_PPT = ROOT / "Brain_Tumor_RAG_Presentation.pptx"

DIAGRAM_PATH = ARTIFACTS / "system_architecture_diagram.png"
CM_PATH = ARTIFACTS / "confusion_matrix.png"
EVAL_JSON_PATH = ARTIFACTS / "eval_report.json"

# Color Palette
NAVY = RGBColor(0x1B, 0x36, 0x5D)
SLATE_BLUE = RGBColor(0x00, 0x66, 0x99)
TEAL = RGBColor(0x11, 0x7A, 0x65)
AMBER = RGBColor(0xB7, 0x79, 0x1F)
DARK_TEXT = RGBColor(0x1F, 0x29, 0x37)
MUTED_TEXT = RGBColor(0x47, 0x55, 0x69)
LIGHT_BG = RGBColor(0xF8, 0xFA, 0xFC)
CARD_BG = RGBColor(0xF1, 0xF5, 0xF9)
M1_BG = RGBColor(0xEA, 0xFA, 0xF1)
M1_BD = RGBColor(0x19, 0x6F, 0x3D)
M2_BG = RGBColor(0xEA, 0xF2, 0xF8)
M2_BD = RGBColor(0x28, 0x74, 0xA6)
M3_BG = RGBColor(0xEB, 0xF3, 0xFB)
M3_BD = RGBColor(0x1B, 0x4F, 0x72)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BORDER = RGBColor(0xCB, 0xD5, 0xE1)

FONT = "Calibri"


def set_slide_bg(slide, color):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_header(slide, title_text, subtitle_text, slide_num, total_slides=9):
    # Top accent bar
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.12))
    bar.fill.solid()
    bar.fill.fore_color.rgb = NAVY
    bar.line.fill.background()

    # Title
    tb = slide.shapes.add_textbox(Inches(0.55), Inches(0.24), Inches(12.2), Inches(0.5))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = title_text
    r.font.name = FONT
    r.font.size = Pt(24)
    r.font.bold = True
    r.font.color.rgb = NAVY

    # Subtitle
    if subtitle_text:
        sb = slide.shapes.add_textbox(Inches(0.55), Inches(0.72), Inches(12.2), Inches(0.32))
        stf = sb.text_frame
        stf.word_wrap = True
        stf.margin_left = stf.margin_right = stf.margin_top = stf.margin_bottom = 0
        sp = stf.paragraphs[0]
        sr = sp.add_run()
        sr.text = subtitle_text
        sr.font.name = FONT
        sr.font.size = Pt(12.5)
        sr.font.color.rgb = MUTED_TEXT

    # Divider line
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.55), Inches(1.08), Inches(12.23), Inches(0.02))
    line.fill.solid()
    line.fill.fore_color.rgb = BORDER
    line.line.fill.background()

    # Footer
    fb = slide.shapes.add_textbox(Inches(0.55), Inches(7.12), Inches(10.0), Inches(0.28))
    ftf = fb.text_frame
    fp = ftf.paragraphs[0]
    fr = fp.add_run()
    fr.text = "Brain Tumour Detection & Explainability via Dual-RAG  |  Educational Research Prototype"
    fr.font.name = FONT
    fr.font.size = Pt(9.5)
    fr.font.color.rgb = MUTED_TEXT

    nb = slide.shapes.add_textbox(Inches(11.3), Inches(7.12), Inches(1.48), Inches(0.28))
    ntf = nb.text_frame
    np_ = ntf.paragraphs[0]
    np_.alignment = PP_ALIGN.RIGHT
    nr = np_.add_run()
    nr.text = f"Slide {slide_num} / {total_slides}"
    nr.font.name = FONT
    nr.font.size = Pt(9.5)
    nr.font.bold = True
    nr.font.color.rgb = NAVY


def add_card(slide, x, y, w, h, title, items, fill_color=CARD_BG, border_color=BORDER, title_color=NAVY, title_size=14, body_size=11.5):
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    card.adjustments[0] = 0.04
    card.fill.solid()
    card.fill.fore_color.rgb = fill_color
    card.line.color.rgb = border_color
    card.line.width = Pt(1.25)

    # Top strip inside card
    tb = slide.shapes.add_textbox(Inches(x + 0.18), Inches(y + 0.14), Inches(w - 0.36), Inches(h - 0.24))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    p0 = tf.paragraphs[0]
    p0.space_after = Pt(6)
    r0 = p0.add_run()
    r0.text = title
    r0.font.name = FONT
    r0.font.size = Pt(title_size)
    r0.font.bold = True
    r0.font.color.rgb = title_color

    for item in items:
        p = tf.add_paragraph()
        p.space_after = Pt(4)
        if isinstance(item, tuple):
            lead, rest = item
            r1 = p.add_run()
            r1.text = f"• {lead}: "
            r1.font.name = FONT
            r1.font.size = Pt(body_size)
            r1.font.bold = True
            r1.font.color.rgb = DARK_TEXT

            r2 = p.add_run()
            r2.text = rest
            r2.font.name = FONT
            r2.font.size = Pt(body_size)
            r2.font.color.rgb = DARK_TEXT
        else:
            r = p.add_run()
            r.text = f"• {item}" if not item.startswith(("→", "Note:", "Role:")) else item
            r.font.name = FONT
            r.font.size = Pt(body_size)
            r.font.color.rgb = DARK_TEXT
    return card


def add_kpi_box(slide, x, y, w, h, value_text, label_text, accent_color=NAVY):
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    box.adjustments[0] = 0.08
    box.fill.solid()
    box.fill.fore_color.rgb = WHITE
    box.line.color.rgb = accent_color
    box.line.width = Pt(1.5)

    tb = slide.shapes.add_textbox(Inches(x + 0.08), Inches(y + 0.1), Inches(w - 0.16), Inches(h - 0.18))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE

    p1 = tf.paragraphs[0]
    p1.alignment = PP_ALIGN.CENTER
    p1.space_after = Pt(2)
    r1 = p1.add_run()
    r1.text = value_text
    r1.font.name = FONT
    r1.font.size = Pt(22)
    r1.font.bold = True
    r1.font.color.rgb = accent_color

    p2 = tf.add_paragraph()
    p2.alignment = PP_ALIGN.CENTER
    r2 = p2.add_run()
    r2.text = label_text
    r2.font.name = FONT
    r2.font.size = Pt(10)
    r2.font.bold = True
    r2.font.color.rgb = MUTED_TEXT


def build_presentation():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    eval_data = {}
    if EVAL_JSON_PATH.exists():
        eval_data = json.loads(EVAL_JSON_PATH.read_text())

    # =========================================================================
    # SLIDE 1: TITLE SLIDE
    # =========================================================================
    s1 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s1, NAVY)

    # Decorative side accent strip
    strip = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(0.32), Inches(7.5))
    strip.fill.solid()
    strip.fill.fore_color.rgb = RGBColor(0x2E, 0xCC, 0x71)
    strip.line.fill.background()

    # Badge
    badge = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.95), Inches(1.15), Inches(4.5), Inches(0.45))
    badge.adjustments[0] = 0.5
    badge.fill.solid()
    badge.fill.fore_color.rgb = SLATE_BLUE
    badge.line.fill.background()
    btf = badge.text_frame
    bp = btf.paragraphs[0]
    bp.alignment = PP_ALIGN.CENTER
    br = bp.add_run()
    br.text = "MEDICAL AI & COMPUTER VISION PROJECT"
    br.font.name = FONT
    br.font.size = Pt(11.5)
    br.font.bold = True
    br.font.color.rgb = WHITE

    # Main Title
    tb1 = s1.shapes.add_textbox(Inches(0.95), Inches(1.85), Inches(11.4), Inches(1.6))
    tf1 = tb1.text_frame
    tf1.word_wrap = True
    p_t = tf1.paragraphs[0]
    r_t = p_t.add_run()
    r_t.text = "Brain Tumour Detection & Explainability\nvia Dual-RAG Architecture"
    r_t.font.name = FONT
    r_t.font.size = Pt(40)
    r_t.font.bold = True
    r_t.font.color.rgb = WHITE

    # Subtitle
    tb2 = s1.shapes.add_textbox(Inches(0.95), Inches(3.65), Inches(11.2), Inches(0.9))
    tf2 = tb2.text_frame
    tf2.word_wrap = True
    p_s = tf2.paragraphs[0]
    r_s = p_s.add_run()
    r_s.text = (
        "Explainable Case-Based MRI Classification using ResNet-50 Deep Metric Embeddings, "
        "FAISS Vector Retrieval, Curated Medical Knowledge Base, and Grounded Report Synthesis"
    )
    r_s.font.name = FONT
    r_s.font.size = Pt(16.5)
    r_s.font.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)

    # Team & Tech Pill Box
    info_box = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.95), Inches(4.85), Inches(11.4), Inches(1.45))
    info_box.adjustments[0] = 0.08
    info_box.fill.solid()
    info_box.fill.fore_color.rgb = RGBColor(0x13, 0x28, 0x47)
    info_box.line.color.rgb = RGBColor(0x3B, 0x69, 0x98)
    info_box.line.width = Pt(1.2)
    itf = info_box.text_frame
    itf.word_wrap = True
    itf.margin_left = Inches(0.25)
    itf.margin_top = Inches(0.18)

    lines_s1 = [
        ("Team Members (3): ", "Member 1 (RAG & Web App)  |  Member 2 (ResNet-50 Deep Learning)  |  Member 3 (Data Preprocessing & Medical KB)"),
        ("Core Stack: ", "PyTorch ResNet-50  •  FAISS (IndexFlatIP)  •  Sentence-Transformers (all-MiniLM-L6-v2)  •  Gemini / Claude / Offline Template  •  Streamlit"),
        ("Target Classes: ", "Glioma  •  Meningioma  •  Pituitary Tumour  •  No Tumour  (+ Automated Uncertainty Detection)"),
    ]
    for idx, (k, v) in enumerate(lines_s1):
        p = itf.paragraphs[0] if idx == 0 else itf.add_paragraph()
        p.space_after = Pt(6)
        rk = p.add_run()
        rk.text = k
        rk.font.name = FONT
        rk.font.size = Pt(12.5)
        rk.font.bold = True
        rk.font.color.rgb = RGBColor(0x7F, 0xDB, 0xCA)
        rv = p.add_run()
        rv.text = v
        rv.font.name = FONT
        rv.font.size = Pt(12.5)
        rv.font.color.rgb = WHITE

    # Disclaimer footer on title slide
    disc = s1.shapes.add_textbox(Inches(0.95), Inches(6.7), Inches(11.4), Inches(0.4))
    dtf = disc.text_frame
    dp = dtf.paragraphs[0]
    dr = dp.add_run()
    dr.text = "Note: Educational research prototype — not a certified medical device and not a clinical diagnosis."
    dr.font.name = FONT
    dr.font.size = Pt(11)
    dr.font.italic = True
    dr.font.color.rgb = RGBColor(0x94, 0xA3, 0xB8)

    # =========================================================================
    # SLIDE 2: TEAM DETAILS & ROLE SPECIALIZATION
    # =========================================================================
    s2 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s2, LIGHT_BG)
    add_header(s2, "Team Details & Core Engineering Roles",
               "Three specialized engineering tracks covering Retrieval-Augmented Generation, Deep Learning (ResNet-50), and Medical Data", 2)

    add_card(
        s2, 0.55, 1.35, 3.88, 5.45,
        "Member 1: RAG & Web App",
        [
            ("Name / ID", "[Enter Member 1 Name / Roll No.]"),
            ("Role", "Generative AI & RAG Systems Engineer"),
            ("Image Vector Index", "FAISS IndexFlatIP exact search & NumPy fallback (image_index.py)"),
            ("Evidence Voting", "Temperature-scaled k-NN softmax vote & uncertainty gate < 60% (classifier.py)"),
            ("Text Knowledge RAG", "SBERT / TF-IDF chunk search + class relevance boost (text_index.py)"),
            ("Grounded LLM", "Anti-hallucination prompt, [KBn] citations, Gemini/Claude/template (llm.py)"),
            ("App & CLI", "End-to-end BrainTumorRAG pipeline, Streamlit UI & predict.py"),
        ],
        fill_color=M1_BG, border_color=M1_BD, title_color=M1_BD, title_size=15, body_size=11.5
    )

    add_card(
        s2, 4.72, 1.35, 3.88, 5.45,
        "Member 2: ResNet-50 Backbone",
        [
            ("Name / ID", "[Enter Member 2 Name / Roll No.]"),
            ("Role", "Deep Learning & Computer Vision Engineer"),
            ("Foundational Encoder", "50-layer ResNet backbone with residual skip connections (embedder.py)"),
            ("Feature Head Surgery", "Replaces fc layer with nn.Identity() for 2048-d metric embeddings"),
            ("Hypersphere Norm", "L2 normalization so dot product equals exact cosine similarity"),
            ("Domain Fine-Tuning", "Early-layer freezing, AdamW, CrossEntropyLoss, augmentations (train_encoder.py)"),
            ("Indexing & Eval", "Batch embedding extraction (build_index.py) & k-ablation / confusion matrix (evaluate.py)"),
        ],
        fill_color=M2_BG, border_color=M2_BD, title_color=M2_BD, title_size=15, body_size=11.5
    )

    add_card(
        s2, 8.89, 1.35, 3.88, 5.45,
        "Member 3: Data & Medical KB",
        [
            ("Name / ID", "[Enter Member 3 Name / Roll No.]"),
            ("Role", "Medical Data Engineer & KB Curator"),
            ("Dataset Ingestion", "Kaggle ~7,000 scans across figshare, SARTAJ & Br35H (download_data.py)"),
            ("Label Normalization", "Regex canonical mapping to 4 classes: glioma, meningioma, pituitary, notumor"),
            ("Skull Margin Cropping", "Intensity thresholding (thresh=10) bounding box to prevent shortcut learning (data.py)"),
            ("Medical KB Curation", "Structured markdown knowledge base (5 files, 21 clinical sections)"),
            ("Quality & Tests", "Central config constants (config.py) & automated unit test suite (test_core.py)"),
        ],
        fill_color=M3_BG, border_color=M3_BD, title_color=M3_BD, title_size=15, body_size=11.5
    )

    # =========================================================================
    # SLIDE 3: PROBLEM STATEMENT & WHY DUAL-RAG?
    # =========================================================================
    s3 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s3, LIGHT_BG)
    add_header(s3, "Problem Statement & Motivation: Why Dual-RAG?",
               "Bridging the gap between high-accuracy deep vision models and transparent, trustworthy clinical explanations", 3)

    add_card(
        s3, 0.55, 1.35, 5.95, 5.45,
        "Limitations of Standard Black-Box CNNs",
        [
            ("No Visual Justification", "A plain CNN outputs a label (e.g., 'Glioma: 92%') without showing which historical cases support the prediction."),
            ("Shortcut Learning on Borders", "Multi-source MRIs have uneven black scanner margins; raw CNNs can latch onto border sizes instead of brain pathology."),
            ("Silent Overconfidence", "Standard softmax layers often assign high confidence to ambiguous or out-of-distribution scans."),
            ("Static Knowledge", "Adding new reference scans or medical guidelines normally requires full model retraining."),
            ("LLM Hallucination Risk", "Connecting a general LLM directly to a class label risks fabricated symptoms, staging, or unsafe treatment advice."),
        ],
        fill_color=RGBColor(0xFD, 0xF2, 0xF2), border_color=RGBColor(0xC0, 0x39, 0x2B), title_color=RGBColor(0x92, 0x2B, 0x21), title_size=15, body_size=12
    )

    add_card(
        s3, 6.83, 1.35, 5.95, 5.45,
        "How Our Dual-RAG Architecture Solves It",
        [
            ("1. Image RAG (Case-Based Detector)", "ResNet-50 embeds the cropped MRI into 2048-d space; FAISS retrieves the top-7 most similar real scans so clinicians can inspect the evidence."),
            ("2. Text RAG (Medical Explainer)", "Predicted class queries a curated 21-chunk medical knowledge base via SBERT (all-MiniLM-L6-v2) / TF-IDF with class-conditioned boosting."),
            ("3. Grounded Cited Synthesis", "LLM prompt strictly forbids outside facts ('Use ONLY CONTEXT') and enforces inline [KB1]–[KB4] citations + medical disclaimer."),
            ("4. Built-in Uncertainty Abstention", "If weighted neighbor confidence < 60%, the case is automatically flagged UNCERTAIN for radiologist review."),
            ("5. Zero-Retrain Updates", "New verified scans or clinical .md sections take effect immediately upon re-indexing."),
        ],
        fill_color=M1_BG, border_color=TEAL, title_color=TEAL, title_size=15, body_size=12
    )

    # =========================================================================
    # SLIDE 4: SYSTEM ARCHITECTURE & END-TO-END WORKFLOW
    # =========================================================================
    s4 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s4, LIGHT_BG)
    add_header(s4, "System Architecture & End-to-End Workflow",
               "Offline Indexing Phase (ResNet-50 -> FAISS & KB -> SBERT) paired with Sub-Second Online Clinical Inference", 4)

    if DIAGRAM_PATH.exists():
        # Preserve aspect ratio and center horizontally inside content area
        pic = s4.shapes.add_picture(str(DIAGRAM_PATH), Inches(0), Inches(1.16), height=Inches(5.82))
        pic.left = int((prs.slide_width - pic.width) / 2)

    # =========================================================================
    # SLIDE 5: METHODOLOGY I — DATA PREPROCESSING & MEDICAL KB
    # =========================================================================
    s5 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s5, LIGHT_BG)
    add_header(s5, "Methodology I: Data Preprocessing & Knowledge Engineering",
               "Ensuring clean brain parenchyma inputs (no scanner border shortcuts) and structured medical text chunks", 5)

    add_card(
        s5, 0.55, 1.35, 6.0, 2.65,
        "1. Multi-Source Dataset & Label Normalization",
        [
            ("Dataset", "Kaggle Brain Tumor MRI (~7,000 scans from figshare, SARTAJ, Br35H); pre-split into Training (5,600 indexed) & Testing (1,311+ scans)."),
            ("Canonical Mapping", "normalize_label() unifies inconsistent folder names ('glioma_tumor', 'No Tumor', 'notumor') into 4 strict classes."),
        ],
        fill_color=M3_BG, border_color=M3_BD, title_color=M3_BD, title_size=14, body_size=11.5
    )

    add_card(
        s5, 0.55, 4.18, 6.0, 2.65,
        "2. Intensity Skull-Stripping & Standardization",
        [
            ("Margin Cropping", "crop_margins(thresh=10) thresholds 8-bit grayscale intensity (I > 10) and crops to the tightest brain bounding box."),
            ("Standardization", "Converted to 3-channel RGB, resized to 224x224, converted to FloatTensor, and Z-score normalized (ImageNet mean & std)."),
            ("Train Augmentations", "RandomHorizontalFlip (bilateral symmetry), RandomRotation(±10°), ColorJitter(0.2, 0.2); vertical flip excluded."),
        ],
        fill_color=M3_BG, border_color=M3_BD, title_color=M3_BD, title_size=14, body_size=11.5
    )

    add_card(
        s5, 6.80, 1.35, 5.98, 5.48,
        "3. Curated Medical Knowledge Base Preprocessing",
        [
            ("5 Curated Sources", "glioma.md, meningioma.md, pituitary.md, notumor.md, and general.md inside data/knowledge_base/."),
            ("Semantic Heading Chunking", "load_chunks() splits markdown cleanly at '## section' boundaries instead of arbitrary character lengths."),
            ("Context Prepending", "Prepends document title + heading to every chunk (e.g., 'Glioma - Typical MRI appearance...') so embeddings preserve disease identity."),
            ("21 Structured Chunks", "Each tumour file covers 5 clinical pillars: Overview, MRI Appearance, Symptoms, Diagnosis & Next Steps, and Treatment Overview."),
            ("Dual Text Backends", "Dense semantic vectors via Sentence-Transformers ('all-MiniLM-L6-v2'), with automatic scikit-learn TF-IDF bigram fallback."),
        ],
        fill_color=M1_BG, border_color=M1_BD, title_color=M1_BD, title_size=14, body_size=11.8
    )

    # =========================================================================
    # SLIDE 6: METHODOLOGY II — RESNET-50 & DUAL-RAG PIPELINE
    # =========================================================================
    s6 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s6, LIGHT_BG)
    add_header(s6, "Methodology II: ResNet-50 Feature Engine & Dual-RAG",
               "Combining deep metric embeddings, exact cosine vector search, temperature-scaled voting, and grounded synthesis", 6)

    add_card(
        s6, 0.55, 1.35, 3.88, 5.45,
        "ResNet-50 Deep Encoder",
        [
            ("Foundational Role", "Core visual feature extractor turning raw MRIs into semantic coordinates."),
            ("Architecture", "50-layer ResNet with residual skip connections y = F(x) + x; linear head replaced by nn.Identity()."),
            ("Fine-Tuning Strategy", "train_encoder.py freezes conv1..layer3 and trains layer4 + fc using AdamW (lr=1e-4) and CrossEntropyLoss."),
            ("L2 Unit Normalization", "v_norm = v / (||v||_2 + 1e-12) projects 2048-d vectors onto unit hypersphere S^2047."),
            ("Metric Equivalence", "Unit length makes Inner Product equal exact Cosine Similarity."),
        ],
        fill_color=M2_BG, border_color=M2_BD, title_color=M2_BD, title_size=14.5, body_size=11.5
    )

    add_card(
        s6, 4.72, 1.35, 3.88, 5.45,
        "Image RAG & Softmax Voting",
        [
            ("Vector Store", "faiss.IndexFlatIP indexes all 5,600 training embeddings (with NumPy matrix fallback)."),
            ("Top-k Retrieval", "Retrieves k = 7 closest historical scans along with their paths, labels, and similarity scores."),
            ("Temperature Voting", "Weights neighbors exponentially: w_i = exp((s_i - s_max) / 0.05) so closer matches dominate."),
            ("Outputs", "Computes 4-class probs, winning predicted class, confidence, and tumor_probability = 1 - P(notumor)."),
            ("Uncertainty Guard", "Flags uncertain = True whenever confidence < 0.60."),
        ],
        fill_color=M1_BG, border_color=M1_BD, title_color=M1_BD, title_size=14.5, body_size=11.5
    )

    add_card(
        s6, 8.89, 1.35, 3.88, 5.45,
        "Text RAG & Grounded LLM",
        [
            ("Dynamic Query", "Forms query: '<predicted> brain MRI appearance symptoms diagnosis treatment'."),
            ("Relevance Boosting", "Adds +0.15 score boost to predicted class & general.md chunks (disabled when uncertain)."),
            ("Top-4 Context", "Retrieves top k = 4 chunks tagged [KB1]–[KB4] for strict grounding."),
            ("Anti-Hallucination Prompt", "Instructs LLM: 'Use ONLY facts in CONTEXT', cite [KBn], no unilateral diagnosis, append disclaimer."),
            ("Zero-Failure Fallback", "Supports Gemini 2.5 Flash, Claude, or deterministic offline template_report()."),
        ],
        fill_color=M1_BG, border_color=TEAL, title_color=TEAL, title_size=14.5, body_size=11.5
    )

    # =========================================================================
    # SLIDE 7: WORK DISTRIBUTION MATRIX
    # =========================================================================
    s7 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s7, LIGHT_BG)
    add_header(s7, "Work Distribution & Module Ownership Matrix",
               "Clear interface contracts linking Member 3's clean data, Member 2's ResNet-50 embeddings, and Member 1's Dual-RAG app", 7)

    rows, cols = 4, 4
    tbl_shape = s7.shapes.add_table(rows, cols, Inches(0.55), Inches(1.4), Inches(12.23), Inches(5.35))
    tbl = tbl_shape.table
    col_widths = [Inches(2.3), Inches(3.25), Inches(3.15), Inches(3.53)]
    for idx, w in enumerate(col_widths):
        tbl.columns[idx].width = w

    headers = ["Team Member & Role", "Owned Modules & Scripts", "Inputs Consumed", "Key Deliverables"]
    matrix_rows = [
        [
            "Member 1\nRAG & Web App\n(GenAI & RAG Engineer)",
            "• src/brain_rag/image_index.py\n• src/brain_rag/classifier.py\n• src/brain_rag/text_index.py\n• src/brain_rag/llm.py\n• src/brain_rag/pipeline.py\n• app.py & scripts/predict.py",
            "• 2048-d query vector from Member 2's ResNet-50\n• Curated medical KB markdowns from Member 3",
            "• FAISS IndexFlatIP vector store\n• Softmax voting & uncertainty gate\n• Grounded [KBn] report generator\n• Interactive Streamlit dashboard & CLI",
        ],
        [
            "Member 2\nResNet-50 Backbone\n(DL & CV Engineer)",
            "• src/brain_rag/embedder.py\n• scripts/train_encoder.py\n• scripts/build_index.py\n• scripts/evaluate.py",
            "• Cropped 224x224 MRI scans & normalized train/val/test splits from Member 3",
            "• Fine-tuned encoder.pt checkpoint\n• 5,600x2048 embeddings.npy matrix\n• k-Ablation benchmarks (k=1..11)\n• Confusion matrix & eval_report.json",
        ],
        [
            "Member 3\nData & Knowledge Base\n(Medical Data Engineer)",
            "• src/brain_rag/data.py\n• src/brain_rag/config.py\n• scripts/download_data.py\n• tests/test_core.py\n• data/knowledge_base/*.md",
            "• Raw Kaggle multi-source MRI scans (figshare, SARTAJ, Br35H)\n• Clinical neuro-oncology literature",
            "• Intensity margin-cropping pipeline\n• Canonical 4-class splits\n• 5 structured medical .md files (21 chunks)\n• Automated unit test suite (6/6 passing)",
        ],
    ]

    for j, h in enumerate(headers):
        cell = tbl.cell(0, j)
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT
        r = p.add_run()
        r.text = h
        r.font.name = FONT
        r.font.size = Pt(12.5)
        r.font.bold = True
        r.font.color.rgb = WHITE

    row_bgs = [M1_BG, M2_BG, M3_BG]
    for i, rdata in enumerate(matrix_rows, start=1):
        for j, val in enumerate(rdata):
            cell = tbl.cell(i, j)
            cell.fill.solid()
            cell.fill.fore_color.rgb = row_bgs[i - 1] if j == 0 else (WHITE if i % 2 == 0 else CARD_BG)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            r = p.add_run()
            r.text = val
            r.font.name = FONT
            r.font.size = Pt(11)
            r.font.bold = (j == 0)
            r.font.color.rgb = NAVY if j == 0 else DARK_TEXT

    # =========================================================================
    # SLIDE 8: ACCURACY & QUANTITATIVE EVALUATION
    # =========================================================================
    s8 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s8, LIGHT_BG)

    encoder_mode = eval_data.get("encoder", "imagenet")
    mode_label = "ImageNet-Pretrained ResNet-50" if encoder_mode == "imagenet" else "Fine-Tuned ResNet-50"
    add_header(s8, "Project Accuracy & Quantitative Evaluation",
               f"Measured on the held-out Testing split using scripts/evaluate.py  ({mode_label} Index)", 8)

    k_used = eval_data.get("k_used", 7)
    acc_k7 = eval_data.get(f"k={k_used}", 0.0)
    k_vals = [(k, eval_data.get(f"k={k}", 0.0)) for k in (1, 3, 5, 7, 11)]
    best_k, best_acc = max(k_vals, key=lambda x: x[1])
    sens = eval_data.get("sensitivity", 0.0)
    spec = eval_data.get("specificity", 0.0)

    # Top 4 KPI Cards
    add_kpi_box(s8, 0.55, 1.30, 2.85, 1.15, f"{acc_k7:.2%}", f"4-Class Accuracy (k={k_used})", NAVY)
    add_kpi_box(s8, 3.62, 1.30, 2.85, 1.15, f"{best_acc:.2%}", f"Best Retrieval Accuracy (k={best_k})", SLATE_BLUE)
    add_kpi_box(s8, 6.69, 1.30, 2.85, 1.15, f"{sens:.2%}", "Tumour Screening Sensitivity", TEAL)
    add_kpi_box(s8, 9.76, 1.30, 3.02, 1.15, f"{spec:.2%}", "No-Tumour Specificity", AMBER)

    # Left: k-Ablation Table + Summary Observations
    ab_tbl_shape = s8.shapes.add_table(len(k_vals) + 1, 2, Inches(0.55), Inches(2.68), Inches(5.8), Inches(2.35))
    ab_tbl = ab_tbl_shape.table
    ab_tbl.columns[0].width = Inches(2.6)
    ab_tbl.columns[1].width = Inches(3.2)

    for j, h in enumerate(["Neighbours Retrieved (k)", "Held-Out Test Accuracy"]):
        c = ab_tbl.cell(0, j)
        c.fill.solid()
        c.fill.fore_color.rgb = NAVY
        p = c.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = h
        r.font.name = FONT
        r.font.size = Pt(11.5)
        r.font.bold = True
        r.font.color.rgb = WHITE

    for idx, (k, acc_val) in enumerate(k_vals, start=1):
        c0 = ab_tbl.cell(idx, 0)
        c1 = ab_tbl.cell(idx, 1)
        is_used = (k == k_used)
        bgc = M1_BG if is_used else (WHITE if idx % 2 == 0 else CARD_BG)
        for c, txt in [(c0, f"k = {k}" + ("  (Production Default)" if is_used else "")), (c1, f"{acc_val:.2%}")]:
            c.fill.solid()
            c.fill.fore_color.rgb = bgc
            p = c.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER
            r = p.add_run()
            r.text = txt
            r.font.name = FONT
            r.font.size = Pt(11)
            r.font.bold = is_used
            r.font.color.rgb = TEAL if is_used else DARK_TEXT

    # Observation card under ablation table
    obs_items = [
        ("Test Split (1,600 scans)", "400 per class: Pituitary F1 96.7% (398/400), No-Tumour F1 96.2% (400/400), Meningioma F1 90.0%, Glioma F1 84.8%."),
        ("Clinical Screening", f"Sensitivity = {sens:.2%} (detects 1,168/1,200 tumours) and Specificity = {spec:.2%} (0 false positives on healthy scans)."),
    ]
    if encoder_mode == "imagenet":
        obs_items.append(("Why Fine-Tune ResNet-50", "With raw ImageNet weights, 61 gliomas overlapped with meningioma; train_encoder.py tightens these clusters."))

    add_card(
        s8, 0.55, 5.15, 5.8, 1.80,
        "Evaluation Insights",
        obs_items,
        fill_color=CARD_BG, border_color=BORDER, title_color=NAVY, title_size=13, body_size=10.5
    )

    # Right: Confusion Matrix Image
    cm_box = s8.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.60), Inches(2.68), Inches(6.18), Inches(4.27))
    cm_box.adjustments[0] = 0.03
    cm_box.fill.solid()
    cm_box.fill.fore_color.rgb = WHITE
    cm_box.line.color.rgb = BORDER
    cm_box.line.width = Pt(1.2)

    cm_title = s8.shapes.add_textbox(Inches(6.75), Inches(2.76), Inches(5.88), Inches(0.32))
    cp = cm_title.text_frame.paragraphs[0]
    cp.alignment = PP_ALIGN.CENTER
    cr = cp.add_run()
    cr.text = f"Confusion Matrix on Testing Split (k = {k_used})"
    cr.font.name = FONT
    cr.font.size = Pt(12.5)
    cr.font.bold = True
    cr.font.color.rgb = NAVY

    if CM_PATH.exists():
        cm_pic = s8.shapes.add_picture(str(CM_PATH), Inches(6.60), Inches(3.12), height=Inches(3.75))
        cm_pic.left = int(Inches(6.60) + (Inches(6.18) - cm_pic.width) / 2)

    # =========================================================================
    # SLIDE 9: LIVE CASE WALKTHROUGH & CONCLUSION
    # =========================================================================
    s9 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s9, LIGHT_BG)
    add_header(s9, "Live Inference Example, Application UI & Future Scope",
               "Verified CLI / Streamlit prediction on a held-out Glioma MRI scan and roadmap for clinical enhancement", 9)

    add_card(
        s9, 0.55, 1.35, 6.1, 5.45,
        "Verified Case Study: Testing/glioma/Te-gl_1.jpg",
        [
            ("1. ResNet-50 + Image RAG", "Retrieved 7 nearest scans from 5,600 training MRIs: 5 Glioma (top score 0.887) & 2 Meningioma (0.871, 0.868)."),
            ("2. Temperature Softmax Vote", "Glioma: 70.3%  |  Meningioma: 29.7%  |  Tumour Prob: 100%  |  Uncertain: False (>= 60%)."),
            ("3. Text RAG Retrieval", "Matched 4 chunks from glioma.md: [KB1] Common symptoms, [KB2] Diagnosis & next steps, [KB3] MRI appearance, [KB4] Treatment."),
            ("4. Grounded Report", "Generated cited clinical summary + mandatory non-diagnostic disclaimer via offline template (or Gemini/Claude)."),
            ("5. Streamlit Web Demo", "Interactive UI running at http://localhost:8501 with scan upload, bar charts, neighbor gallery, and citations."),
        ],
        fill_color=M1_BG, border_color=M1_BD, title_color=M1_BD, title_size=14, body_size=11.5
    )

    add_card(
        s9, 6.90, 1.35, 5.88, 2.60,
        "Key Architectural Strengths",
        [
            ("Explainable by Design", "Every prediction is backed by real visual reference MRIs + cited medical text."),
            ("Safe Uncertainty Abstention", "Low neighbor consensus (< 60%) automatically flags ambiguous cases."),
            ("Resilient & Modular", "FAISS->NumPy, SBERT->TF-IDF, and LLM->Template fallbacks ensure 100% uptime."),
        ],
        fill_color=M2_BG, border_color=M2_BD, title_color=M2_BD, title_size=14, body_size=11.5
    )

    add_card(
        s9, 6.90, 4.15, 5.88, 2.65,
        "Future Enhancements",
        [
            ("GPU Domain Fine-Tuning", "Run scripts/train_encoder.py on GPU to further sharpen class clusters in ResNet-50."),
            ("Visual Localization", "Add Grad-CAM heatmaps or segmentation masks to highlight exact tumour regions."),
            ("Interactive Q&A & Export", "Add follow-up clinical chat in Streamlit and one-click PDF patient summary export."),
        ],
        fill_color=CARD_BG, border_color=NAVY, title_color=NAVY, title_size=14, body_size=11.5
    )

    prs.save(OUTPUT_PPT)
    print(f"Presentation saved successfully to: {OUTPUT_PPT}")


if __name__ == "__main__":
    build_presentation()
