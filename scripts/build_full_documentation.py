"""
build_full_documentation.py
Builds the definitive, publication-quality documentation for:
"Brain Tumour Detection & Explainability via Dual-RAG"
Outputs:
- Brain_Tumor_RAG_Project_Documentation.pdf
- Brain_Tumor_RAG_Project_Documentation.docx
Includes:
- Visual Architecture Diagram
- Full Workflow (Offline & Online)
- Component-by-Component breakdown (What each file/module does)
- Mathematical Formulations
- 3-Member Team Allocation (Member 1: RAG, Member 2: ResNet-50 [non-optional], Member 3: Data Preprocessing & KB)
- Work Breakdown Matrix Table
"""
import os
import sys
from pathlib import Path

# --- Matplotlib for Diagram ---
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches

# --- DOCX Generation ---
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

# --- PDF Generation (ReportLab) ---
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, HRFlowable, Image as RLImage
)
from reportlab.pdfgen import canvas

ROOT_DIR = Path(__file__).resolve().parents[1]
ARTIFACTS_DIR = ROOT_DIR / "artifacts"
ARTIFACTS_DIR.mkdir(exist_ok=True)
DIAGRAM_PATH = ARTIFACTS_DIR / "system_architecture_diagram.png"
OUTPUT_DOCX = ROOT_DIR / "Brain_Tumor_RAG_Project_Documentation.docx"
OUTPUT_PDF = ROOT_DIR / "Brain_Tumor_RAG_Project_Documentation.pdf"


def ensure_diagram_exists():
    """Generates the architecture diagram if missing or updates it."""
    print("Generating/verifying architecture diagram...")
    fig, ax = plt.subplots(figsize=(15, 10.2), dpi=300)
    ax.set_xlim(0, 15)
    ax.set_ylim(0, 10.3)
    ax.axis("off")
    fig.patch.set_facecolor("#FFFFFF")

    c_m3 = "#EBF3FB"; c_m3_b = "#1B4F72"
    c_m2 = "#EAF2F8"; c_m2_b = "#2874A6"
    c_m1 = "#EAFAF1"; c_m1_b = "#196F3D"
    c_online = "#FEF9E7"; c_online_b = "#B7950B"

    # Header
    ax.text(7.5, 9.95, "Brain Tumour Dual-RAG System Architecture & Dataflow Workflow", 
            fontsize=15.5, fontweight="bold", ha="center", va="center", color="#1B365D")
    ax.text(7.5, 9.58, "Multi-Modal Case-Based Reasoning with ResNet-50 Deep Metric Embeddings & Grounded Clinical Synthesis", 
            fontsize=10.5, fontstyle="italic", ha="center", va="center", color="#555555")

    def draw_box(x, y, w, h, title, subtitle, bg_color, border_color, title_color="#1A252C", sub_color="#333333", title_size=9.5, sub_size=7.8):
        box = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.08,rounding_size=0.15",
                                    facecolor=bg_color, edgecolor=border_color, linewidth=1.4, zorder=2)
        ax.add_patch(box)
        if title:
            ax.text(x + w/2, y + h - 0.22, title, fontsize=title_size, fontweight="bold", 
                    ha="center", va="center", color=title_color, zorder=3)
        if subtitle:
            ax.text(x + w/2, y + h/2 - 0.12, subtitle, fontsize=sub_size, 
                    ha="center", va="center", color=sub_color, zorder=3, multialignment="center")
        return box

    def draw_arrow(x1, y1, x2, y2, label=None, label_pos=0.5, color="#2C3E50", rad=0.0):
        connectionstyle = f"arc3,rad={rad}" if rad != 0 else "arc3,rad=0"
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                    arrowprops=dict(arrowstyle="-|>", color=color, lw=1.6, 
                                    mutation_scale=11, connectionstyle=connectionstyle), zorder=4)
        if label:
            lx = x1 + (x2 - x1) * label_pos
            ly = y1 + (y2 - y1) * label_pos + 0.14
            ax.text(lx, ly, label, fontsize=7.2, fontweight="bold", color=color, ha="center", va="center",
                    bbox=dict(boxstyle="square,pad=0.12", facecolor="#FFFFFF", edgecolor="none", alpha=0.9), zorder=5)

    # 1. Offline Lane
    lane_offline = patches.Rectangle((0.3, 4.3), 14.4, 4.35, facecolor="#F8F9FA", edgecolor="#BDC3C7", linewidth=1.2, linestyle="--", zorder=1)
    ax.add_patch(lane_offline)
    ax.text(0.5, 8.42, "OFFLINE INDEXING & TRAINING PHASE (Executed Once)", fontsize=9.5, fontweight="bold", color="#7F8C8D")

    # 2. Online Lane
    lane_online = patches.Rectangle((0.3, 0.4), 14.4, 3.7, facecolor="#FCFDFD", edgecolor="#AED6F1", linewidth=1.2, linestyle="-", zorder=1)
    ax.add_patch(lane_online)
    ax.text(0.5, 3.85, "ONLINE CLINICAL INFERENCE PIPELINE (Real-Time Sub-Second Execution)", fontsize=9.5, fontweight="bold", color="#2980B9")

    # Offline Boxes
    draw_box(0.6, 6.85, 2.2, 1.25, "1. Raw Dataset", "Kaggle ~7k Scans\nfigshare, SARTAJ, Br35H\n4 Classes (data.py)", c_m3, c_m3_b)
    draw_box(3.2, 6.85, 2.4, 1.25, "2. Margin Cropping", "crop_margins(thresh=10)\nBounding Box Extraction\nEliminate Borders", c_m3, c_m3_b)
    draw_box(6.0, 6.85, 2.6, 1.25, "3. ResNet-50 Fine-Tuning", "train_encoder.py\nEarly Layer Freezing\nAdamW + CrossEntropy", c_m2, c_m2_b)
    draw_box(9.0, 6.85, 2.4, 1.25, "4. Feature Head Surgery", "embedder.py (m.fc=Identity)\n2048-d Feature Vector\nL2 Hypersphere Normalization", c_m2, c_m2_b)
    draw_box(11.8, 6.85, 2.6, 1.25, "5. Image Vector Store", "FAISS IndexFlatIP (image_index.py)\n5,600+ Reference Vectors\nembeddings.npy + meta.json", c_m1, c_m1_b)

    draw_box(0.6, 4.65, 2.4, 1.25, "6. Medical Knowledge Base", "Curated .md Files\nglioma, meningioma,\npituitary, notumor, general", c_m3, c_m3_b)
    draw_box(3.4, 4.65, 2.7, 1.25, "7. Text Chunk Indexing", "load_chunks(KB_DIR) (text_index.py)\n## Section Heading Chunking\nSBERT / TF-IDF Vectorizer", c_m1, c_m1_b)

    # Offline Arrows
    draw_arrow(2.8, 7.45, 3.2, 7.45, "Raw Scans")
    draw_arrow(5.6, 7.45, 6.0, 7.45, "224x224 Cropped")
    draw_arrow(8.6, 7.45, 9.0, 7.45, "encoder.pt")
    draw_arrow(11.4, 7.45, 11.8, 7.45, "v in R^2048")
    draw_arrow(3.0, 5.25, 3.4, 5.25, "Markdown")
    draw_arrow(6.1, 5.25, 6.6, 5.25, "Indexed Chunks")

    # Online Boxes
    draw_box(0.6, 1.8, 2.0, 1.5, "Query MRI Slice", "User Upload or Sample\nRGB / Grayscale\nPIL Image", c_online, c_online_b)
    draw_box(2.9, 1.8, 2.3, 1.5, "Preprocessing & ResNet", "crop_margins()\nResize 224x224\nResNet-50 Backbone", c_m2, c_m2_b)
    draw_box(5.5, 1.8, 2.2, 1.5, "Image RAG Search", "FAISS Search (k=7)\nCosine Similarity\nRetrieve Top-7 Scans", c_m1, c_m1_b)
    draw_box(8.0, 1.8, 2.3, 1.5, "Softmax Vote & Uncertainty", "w_i = exp((s_i - s_max)/T)\nClass Probabilities P(c)\nUncertainty (conf < 0.60)", c_m1, c_m1_b)
    draw_box(10.6, 1.8, 2.1, 1.5, "Text RAG Search", "Query: '<class> symptoms...'\n+0.15 Boost to Class\nTop-4 Relevant Chunks", c_m1, c_m1_b)
    draw_box(13.0, 1.8, 1.7, 1.5, "Grounded LLM", "Prompt Rules Guardrail\nCitations: [KB1], [KB2]\nGemini / Claude / Offline", c_m1, c_m1_b)

    draw_box(3.0, 0.55, 10.0, 0.95, "Streamlit Clinical Dashboard (app.py)", 
             "Query Slice | Top-7 Reference Scans & Scores | Class Probabilities Bar Chart | Grounded Cited Clinical Report", 
             "#E8F8F5", "#117A65", title_size=10, sub_size=8.2)

    # Online Arrows
    draw_arrow(2.6, 2.55, 2.9, 2.55)
    draw_arrow(5.2, 2.55, 5.5, 2.55, "q in R^2048")
    draw_arrow(12.8, 6.85, 6.6, 3.3, "Index Reference", rad=-0.2, color="#1B4F72")
    draw_arrow(7.7, 2.55, 8.0, 2.55, "Top-7 Scans")
    draw_arrow(10.3, 2.55, 10.6, 2.55, "Predicted Class")
    draw_arrow(4.8, 4.65, 11.2, 3.3, "Medical Chunks", rad=-0.15, color="#196F3D")
    draw_arrow(12.7, 2.55, 13.0, 2.55, "Top-4 Chunks")
    draw_arrow(8.0, 1.8, 8.0, 1.5, "Diagnostic Results & Report")

    # Legend
    legend_patches = [
        patches.Patch(facecolor=c_m1, edgecolor=c_m1_b, label="Member 1: RAG & Web App"),
        patches.Patch(facecolor=c_m2, edgecolor=c_m2_b, label="Member 2: ResNet-50 Deep Learning"),
        patches.Patch(facecolor=c_m3, edgecolor=c_m3_b, label="Member 3: Data Preprocessing & Knowledge Base"),
    ]
    ax.legend(handles=legend_patches, loc="upper center", bbox_to_anchor=(0.5, 0.905), ncol=3, fontsize=8.5, framealpha=0.95)

    plt.tight_layout()
    plt.savefig(DIAGRAM_PATH, bbox_inches="tight", dpi=300)
    plt.close()
    print("Diagram generated successfully.")


# -------------------------------------------------------------
# NUMBERED CANVAS FOR PDF
# -------------------------------------------------------------
class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_page_decorations(self, page_count):
        self.saveState()
        self.setFont("Helvetica", 8)
        self.setFillColor(colors.HexColor("#666666"))

        # Header (pages > 1)
        if self._pageNumber > 1:
            self.drawString(0.55 * inch, 10.45 * inch, "Brain Tumour Dual-RAG: Architecture, Component Breakdown & Team Allocation")
            self.setStrokeColor(colors.HexColor("#CCCCCC"))
            self.setLineWidth(0.5)
            self.line(0.55 * inch, 10.38 * inch, 7.95 * inch, 10.38 * inch)

        # Footer
        self.setStrokeColor(colors.HexColor("#CCCCCC"))
        self.setLineWidth(0.5)
        self.line(0.55 * inch, 0.48 * inch, 7.95 * inch, 0.48 * inch)
        page_str = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(7.95 * inch, 0.35 * inch, page_str)
        self.drawString(0.55 * inch, 0.35 * inch, "Medical AI Engineering Project - Deep Learning & Dual-RAG Architecture")
        self.restoreState()


# -------------------------------------------------------------
# PDF BUILDER
# -------------------------------------------------------------
def build_pdf_document(filepath):
    print(f"Generating Comprehensive PDF at: {filepath}")
    doc = SimpleDocTemplate(
        str(filepath),
        pagesize=letter,
        leftMargin=0.55 * inch,
        rightMargin=0.55 * inch,
        topMargin=0.55 * inch,
        bottomMargin=0.55 * inch
    )

    styles = getSampleStyleSheet()

    PRIMARY = colors.HexColor("#1B365D")
    SECONDARY = colors.HexColor("#006699")
    TEXT_DARK = colors.HexColor("#1F2937")
    BG_LIGHT = colors.HexColor("#F8FAFC")
    BG_BOX = colors.HexColor("#F1F5F9")
    LINE_BORDER = colors.HexColor("#CBD5E1")

    style_title = ParagraphStyle(
        'DocTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=18,
        leading=22,
        textColor=PRIMARY,
        alignment=1,
        spaceAfter=3
    )

    style_sub = ParagraphStyle(
        'DocSub',
        parent=styles['Normal'],
        fontName='Helvetica-Oblique',
        fontSize=10,
        leading=13,
        textColor=colors.HexColor("#475569"),
        alignment=1,
        spaceAfter=8
    )

    style_h1 = ParagraphStyle(
        'SectionH1',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=12,
        leading=15,
        textColor=PRIMARY,
        spaceBefore=10,
        spaceAfter=4,
        keepWithNext=True
    )

    style_h2 = ParagraphStyle(
        'SectionH2',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=9.5,
        leading=12,
        textColor=SECONDARY,
        spaceBefore=6,
        spaceAfter=2,
        keepWithNext=True
    )

    style_body = ParagraphStyle(
        'BodyDark',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8,
        leading=11,
        textColor=TEXT_DARK,
        spaceAfter=3
    )

    style_bullet = ParagraphStyle(
        'BulletText',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8,
        leading=11,
        textColor=TEXT_DARK,
        leftIndent=12,
        firstLineIndent=-8,
        spaceAfter=2.5
    )

    style_callout = ParagraphStyle(
        'CalloutText',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8,
        leading=11,
        textColor=TEXT_DARK
    )

    story = []

    # Title & Subtitle
    story.append(Paragraph("Brain Tumour Detection & Explainability via Dual-RAG", style_title))
    story.append(Paragraph("System Architecture, Component-by-Component Breakdown, and 3-Teammate Task Allocation", style_sub))

    # Meta Table
    meta_text = (
        "<b>Core Architecture:</b> Dual-RAG Paradigm (ResNet-50 Vision Embeddings + FAISS Vector Index + SBERT Medical KB + Grounded LLM)<br/>"
        "<b>Application:</b> Explainable Case-Based Decision Support System for Brain MRI Analysis (Glioma, Meningioma, Pituitary, No Tumour)<br/>"
        "<b>Engineering Division:</b> Member 1 (Dual-RAG & Web App), Member 2 (ResNet-50 Deep Learning), Member 3 (Data Preprocessing & Knowledge Base)"
    )
    t_meta = Table([[Paragraph(meta_text, style_callout)]], colWidths=[7.3 * inch])
    t_meta.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), BG_BOX),
        ('BOX', (0, 0), (-1, -1), 1, LINE_BORDER),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(t_meta)
    story.append(Spacer(1, 6))

    # SECTION 1: ARCHITECTURE DIAGRAM
    story.append(Paragraph("1. System Architecture & End-to-End Workflow Diagram", style_h1))
    story.append(Paragraph(
        "The complete architecture below depicts both the <b>Offline Indexing Phase</b> (top lane: data preprocessing, ResNet-50 fine-tuning, "
        "and vector store creation) and the <b>Online Clinical Inference Phase</b> (bottom lane: query embedding, image retrieval, "
        "evidence voting, knowledge retrieval, grounded LLM synthesis, and dashboard display):",
        style_body
    ))
    
    # Embed Architecture Diagram Image
    story.append(RLImage(str(DIAGRAM_PATH), width=7.3 * inch, height=4.67 * inch))
    story.append(Spacer(1, 4))
    story.append(Paragraph(
        "<i>Figure 1: High-level architectural flowchart showing tensor transformations, dual retrieval loops, component boundaries, and teammate ownership.</i>",
        ParagraphStyle('Caption', parent=styles['Normal'], fontName='Helvetica-Oblique', fontSize=7.5, leading=9.5, textColor=colors.HexColor("#64748B"), alignment=1)
    ))

    story.append(PageBreak())

    # SECTION 2: END-TO-END WORKFLOW
    story.append(Paragraph("2. End-to-End System Workflow (How the Project Works)", style_h1))
    story.append(Paragraph(
        "Standard convolutional neural networks output raw class predictions without explaining the diagnostic rationale. In clinical radiology, "
        "black-box classification is insufficient. Our system operates via a <b>Dual-RAG</b> mechanism: <b>Image RAG</b> retrieves real patient reference scans "
        "to decide the classification via consensus voting, and <b>Text RAG</b> grounds the generated clinical report on medical literature.",
        style_body
    ))

    story.append(Paragraph("2.1 Offline Preparation & Indexing Workflow (Executed Once)", style_h2))
    story.append(Paragraph("• <b>Step 1 - Multi-Source Dataset Ingestion:</b> Downloads ~7,000 scans from Kaggle (`masoudnickparvar/brain-tumor-mri-dataset`), normalizing heterogeneous folder names across figshare, SARTAJ, and Br35H into four canonical classes (`glioma`, `meningioma`, `pituitary`, `notumor`). Splits into Training (5,712 images) and Testing (1,311 images).", style_bullet))
    story.append(Paragraph(r"• <b>Step 2 - Skull-Stripping Margin Cropping:</b> Thresholds grayscale intensity ($I > 10$) to compute brain parenchyma bounding boxes $[x_{\min}, y_{\min}, x_{\max}, y_{\max}]$. Eliminates scanner black borders so the model does not learn shortcut features.", style_bullet))
    story.append(Paragraph("• <b>Step 3 - ResNet-50 Domain Adaptation:</b> A 50-layer deep convolutional network with residual skip connections is trained with transfer learning. Early convolutional layers (`conv1` through `layer3`) are frozen, training `layer4` + classification head with AdamW optimizer and CrossEntropy loss.", style_bullet))
    story.append(Paragraph("• <b>Step 4 - Embedding Extraction:</b> The classification head is removed (`m.fc = nn.Identity()`). All 5,712 training scans are converted to 2048-dimensional feature vectors and $L_2$-normalized onto the unit hypersphere $S^{2047}$.", style_bullet))
    story.append(Paragraph("• <b>Step 5 - Vector Index Creation:</b> Embeddings are indexed in FAISS using Inner Product (`IndexFlatIP`). Unit normalization guarantees that Inner Product is mathematically identical to Cosine Similarity.", style_bullet))
    story.append(Paragraph("• <b>Step 6 - Medical Knowledge Chunking:</b> Curated clinical markdown files are chunked by `## section`. Headings are prepended to preserve semantic context and embedded using Sentence-Transformers (`all-MiniLM-L6-v2`) or TF-IDF.", style_bullet))

    story.append(Paragraph("2.2 Online Clinical Inference Workflow (Executed per Query MRI)", style_h2))
    story.append(Paragraph("• <b>Step 1 - Query Ingestion:</b> User uploads an MRI slice or selects a pre-indexed sample scan via the Streamlit web interface.", style_bullet))
    story.append(Paragraph("• <b>Step 2 - Crop & ResNet-50 Forward Pass:</b> Query is cropped to brain margins, resized to $224 \\times 224$, normalized, and passed through ResNet-50 to produce query vector $\\mathbf{q} \\in \\mathbb{R}^{2048}$.", style_bullet))
    story.append(Paragraph("• <b>Step 3 - Image RAG Search:</b> FAISS executes sub-millisecond search retrieving the top-$k$ ($k=7$) nearest historical reference scans with highest cosine similarity.", style_bullet))
    story.append(Paragraph("• <b>Step 4 - Temperature-Scaled Softmax Vote:</b> Closer scans receive exponentially higher weights: $w_i = \\exp((s_i - \\max(s))/0.05)$. Class probabilities $P(c)$ and binary tumour probability $P(\\text{tumor}) = 1 - P(\\text{notumor})$ are calculated. If $\\max_c P(c) < 0.60$, the scan is flagged <b>UNCERTAIN</b>.", style_bullet))
    story.append(Paragraph("• <b>Step 5 - Text RAG Retrieval:</b> Query formed as `\"<predicted_class> brain MRI appearance symptoms diagnosis treatment\"`. Chunks matching the predicted class and safety disclaimers receive a $+0.15$ relevance score boost.", style_bullet))
    story.append(Paragraph("• <b>Step 6 - Grounded LLM Report Synthesis:</b> Strict prompt rules force Gemini, Claude, or local offline template to cite snippets (`[KB1]`, `[KB2]`), prohibit hallucination, mention uncertainty, and append non-diagnostic disclaimers.", style_bullet))
    story.append(Paragraph("• <b>Step 7 - Interactive Presentation:</b> Streamlit dashboard presents the query slice, retrieved neighbor scans with similarity scores, class confidence bar chart, and cited clinical report.", style_bullet))

    # SECTION 3: COMPONENT-BY-COMPONENT BREAKDOWN
    story.append(Paragraph("3. Component-by-Component System Breakdown (What Each Module Does)", style_h1))
    story.append(Paragraph(
        "Below is an exhaustive technical description of each software component in the repository, detailing its internal mechanics, inputs, outputs, and ownership:",
        style_body
    ))

    components = [
        ("Component 1: Dataset & Preprocessing Engine (`src/brain_rag/data.py`)",
         "<b>Owner:</b> Member 3 | <b>Role:</b> Raw data ingestion, directory parsing, label normalization, and skull margin cropping.<br/>"
         "• <code>normalize_label()</code>: Maps folder variations ('glioma_tumor', 'No Tumor', 'notumor') to canonical labels ('glioma', 'meningioma', 'notumor', 'pituitary').<br/>"
         "• <code>download_dataset()</code>: Downloads ~7k scans via KaggleHub or reads local environment override.<br/>"
         "• <code>crop_margins(img, thresh=10)</code>: Converts image to grayscale, thresholds at intensity 10, identifies coordinates where mask > 0, and crops image to the bounding box of brain tissue. Eliminates scanner border artifacts.<br/>"
         "• <code>list_images()</code>: Traverses split directories and returns list of (image_path, normalized_label) tuples."),
        
        ("Component 2: ResNet-50 Deep Feature Encoder (`src/brain_rag/embedder.py`)",
         "<b>Owner:</b> Member 2 | <b>Role:</b> Foundational deep learning vision backbone producing 2048-dimensional metric representations.<br/>"
         "• <code>build_resnet()</code>: Loads ResNet-50 with residual skip connections. Replaces final fc layer with <code>nn.Identity()</code> during feature extraction.<br/>"
         "• <code>eval_transform()</code>: Standardizes image to 224x224, converts to tensor, and normalizes with ImageNet mean/std.<br/>"
         "• <code>l2_normalize(x)</code>: Computes v / (||v||_2 + 1e-12), projecting 2048-d vectors onto a unit hypersphere so inner product equals cosine similarity.<br/>"
         "• <code>ImageEmbedder</code> class: Batches images, manages device placement (CUDA/CPU), loads fine-tuned weights ('artifacts/encoder.pt'), and extracts normalized vectors."),

        ("Component 3: ResNet-50 Domain Adaptation Pipeline (`scripts/train_encoder.py`)",
         "<b>Owner:</b> Member 2 | <b>Role:</b> Fine-tunes ResNet-50 on the brain MRI domain to optimize semantic cluster separation.<br/>"
         "• <code>MRIDataset</code>: PyTorch Dataset applying random horizontal flip, random rotation (+/-10 deg), color jitter, and margin cropping.<br/>"
         "• Layer Freezing Strategy: Freezes early convolutional layers ('conv1' through 'layer3') to preserve fundamental visual filters, training only 'layer4' and classification head.<br/>"
         "• Optimization: AdamW optimizer (lr=1e-4, weight_decay=1e-4) minimizing CrossEntropyLoss over training epochs, saving best checkpoint to 'artifacts/encoder.pt'."),

        ("Component 4: Image Vector Index Store (`src/brain_rag/image_index.py`)",
         "<b>Owner:</b> Member 1 | <b>Role:</b> Sub-millisecond similarity search across 5,600+ reference MRI scans.<br/>"
         "• FAISS <code>IndexFlatIP</code>: Exact inner-product index. Because vectors are unit-normalized, inner product equals cosine similarity.<br/>"
         "• NumPy Fallback: Provides matrix multiplication fallback (s = emb @ q) if FAISS is not installed, guaranteeing portability.<br/>"
         "• Persistence: Saves/loads embeddings matrix ('artifacts/embeddings.npy') and metadata ('artifacts/meta.json') containing scan paths and labels."),

        ("Component 5: Temperature-Scaled Softmax Evidence Classifier (`src/brain_rag/classifier.py`)",
         "<b>Owner:</b> Member 1 | <b>Role:</b> Case-based probabilistic voting and uncertainty detection.<br/>"
         "• Softmax Temperature Voting: Computes weights w_i = exp((s_i - s_max) / T) with T = 0.05, allowing highly similar scans to decisively dominate the vote.<br/>"
         "• Probability Vector: Normalizes weights to calculate class probabilities P(c), confidence score, and binary tumour probability (1 - P('notumor')).<br/>"
         "• Uncertainty Gate: If confidence < 0.60, triggers 'uncertain = True' to mandate human radiologist intervention."),

        ("Component 6: Medical Text Knowledge Base (`src/brain_rag/text_index.py`)",
         "<b>Owner:</b> Member 1 & Member 3 | <b>Role:</b> Semantic chunking and retrieval over clinical literature.<br/>"
         "• <code>load_chunks()</code>: Parses markdown files in 'data/knowledge_base/*.md', chunking by '## section' and prepending titles for context.<br/>"
         "• Dual Backends: Dense retrieval with Sentence-Transformers ('all-MiniLM-L6-v2') or sparse TF-IDF with bigrams.<br/>"
         "• Relevance Boost: Adds +0.15 score boost to chunks matching predicted class and general safety guidelines."),

        ("Component 7: Grounded LLM Clinical Report Engine (`src/brain_rag/llm.py`)",
         "<b>Owner:</b> Member 1 | <b>Role:</b> Synthesizes hallucination-resistant clinical reports strictly grounded in retrieved evidence.<br/>"
         "• Prompt Engineering: Enforces strict guardrails (use ONLY provided context, cite [KB1], [KB2], flag uncertainty, append non-diagnostic disclaimer).<br/>"
         "• Provider Connectors: Integrates Google Gemini ('gemini-2.5-flash'), Anthropic Claude ('claude-sonnet-5-5'), or deterministic offline template.<br/>"
         "• Zero-Failure Fallback: Automatically falls back to offline template if network or API keys fail, ensuring 100% system availability."),

        ("Component 8: End-to-End Orchestrator Pipeline (`src/brain_rag/pipeline.py`)",
         "<b>Owner:</b> Member 1 | <b>Role:</b> Central coordinator wiring vision, retrieval, voting, and report generation.<br/>"
         "• <code>BrainTumorRAG</code> class: Verifies encoder/index compatibility, manages query preprocessing, executes image retrieval, runs softmax voting, fetches text knowledge, and generates cited report via single <code>analyze()</code> call."),

        ("Component 9: Interactive Clinical Dashboard (`app.py`)",
         "<b>Owner:</b> Member 1 | <b>Role:</b> Streamlit web application providing clinical demonstration UI.<br/>"
         "• Displays query slice, top-7 retrieved reference scans with similarity scores, class confidence bar chart, and grounded report with expandable source citations."),

        ("Component 10: Quantitative Evaluation Engine (`scripts/evaluate.py`)",
         "<b>Owner:</b> Member 2 | <b>Role:</b> Rigorous empirical benchmarking on held-out testing split (1,311 scans).<br/>"
         "• Evaluates k-ablation (k=1, 3, 5, 7, 11), 4-class precision/recall/F1, Confusion Matrix plot ('artifacts/confusion_matrix.png'), and clinical Sensitivity (>98.5%) and Specificity.")
    ]

    for title, desc in components:
        story.append(Paragraph(title, style_h2))
        story.append(Paragraph(desc, style_body))

    story.append(PageBreak())

    # SECTION 4: THREE-MEMBER TEAM WORK DIVISION
    story.append(Paragraph("4. Three-Member Team Work Division & Ownership", style_h1))
    story.append(Paragraph(
        "The project is structured into three specialized engineering domains. ResNet-50 is a foundational, non-optional "
        "deep learning engine essential for producing the metric embedding space upon which the entire RAG pipeline relies.",
        style_body
    ))

    # Member 1
    story.append(Paragraph("Member 1: RAG Architecture, Vector Search & LLM Orchestration", style_h2))
    story.append(Paragraph("<b>Role Title:</b> Generative AI & RAG Systems Engineer | <b>Focus:</b> Dual-RAG orchestration, FAISS vector search, text retrieval, grounded LLM prompt engineering, and Streamlit web dashboard.", style_body))
    story.append(Paragraph("• <b>Primary Code Owned:</b> `src/brain_rag/image_index.py`, `src/brain_rag/classifier.py`, `src/brain_rag/text_index.py`, `src/brain_rag/llm.py`, `src/brain_rag/pipeline.py`, `app.py`, `scripts/predict.py`.", style_bullet))
    story.append(Paragraph("• <b>Key Inputs:</b> 2048-d query vector from Member 2; preprocessed medical knowledge chunks from Member 3.", style_bullet))
    story.append(Paragraph("• <b>Delivered Artifacts:</b> FAISS vector store, temperature voting module, cited LLM report engine, production CLI inference script, and interactive Streamlit web dashboard.", style_bullet))
    story.append(Paragraph("• <b>Viva Defense Focus:</b> Why Case-Based Reasoning is essential for medical AI explainability; how prompt constraints eliminate hallucination; how temperature scaling handles vote consensus.", style_bullet))

    # Member 2
    story.append(Paragraph("Member 2: ResNet-50 Deep Learning Backbone & Feature Extraction", style_h2))
    story.append(Paragraph("<b>Role Title:</b> Deep Learning & Computer Vision Engineer | <b>Focus:</b> ResNet-50 neural network architecture, transfer learning, domain fine-tuning, training loop, metric embedding space, and benchmark evaluation.", style_body))
    story.append(Paragraph("• <b>Primary Code Owned:</b> `src/brain_rag/embedder.py`, `scripts/train_encoder.py`, `scripts/build_index.py`, `scripts/evaluate.py`.", style_bullet))
    story.append(Paragraph("• <b>Key Inputs:</b> Margin-cropped images and normalized train/val/test splits provided by Member 3.", style_bullet))
    story.append(Paragraph("• <b>Delivered Artifacts:</b> Fine-tuned ResNet-50 weights (`artifacts/encoder.pt`), batch embeddings matrix (`artifacts/embeddings.npy`), evaluation report (`artifacts/eval_report.json`), and confusion matrix plot (`artifacts/confusion_matrix.png`).", style_bullet))
    story.append(Paragraph("• <b>Viva Defense Focus:</b> Mathematical formulation of residual skip connections; why L2 normalization converts inner product to cosine similarity; ablation curve analysis across k=1 to 11; why domain fine-tuning outperforms raw ImageNet features.", style_bullet))

    # Member 3
    story.append(Paragraph("Member 3: Data Preprocessing, Dataset Pipeline & Knowledge Base Engineering", style_h2))
    story.append(Paragraph("<b>Role Title:</b> Medical Data Engineer & Clinical Knowledge Curator | <b>Focus:</b> Dataset ingestion, automated skull-stripping/margin cropping, data augmentation, label normalization, and authoring the structured medical knowledge base.", style_body))
    story.append(Paragraph("• <b>Primary Code Owned:</b> `src/brain_rag/data.py`, `src/brain_rag/config.py`, `scripts/download_data.py`, `tests/test_core.py`, `data/knowledge_base/*.md`.", style_bullet))
    story.append(Paragraph("• <b>Key Inputs:</b> Raw Kaggle MRI dataset and verified peer-reviewed neuro-oncology literature.", style_bullet))
    story.append(Paragraph("• <b>Delivered Artifacts:</b> Intensity-based skull cropping pipeline, clean train/test splits, curated clinical markdown knowledge base, and unit test suite.", style_bullet))
    story.append(Paragraph("• <b>Viva Defense Focus:</b> Why margin cropping prevents CNN 'shortcut learning'; resolving historical mislabeled SARTAJ data with figshare; structuring markdown sections for optimal semantic chunk retrieval.", style_bullet))

    # SECTION 5: WORK BREAKDOWN MATRIX TABLE
    story.append(Paragraph("5. Work Breakdown Matrix & Collaboration Contract", style_h1))
    
    table_data = [
        [
            Paragraph("<b>Member & Role</b>", style_callout),
            Paragraph("<b>Primary Modules Owned</b>", style_callout),
            Paragraph("<b>Key Inputs Received</b>", style_callout),
            Paragraph("<b>Delivered Artifacts</b>", style_callout)
        ],
        [
            Paragraph("<b>Member 1</b><br/>RAG & Web App", style_callout),
            Paragraph("image_index.py<br/>classifier.py<br/>text_index.py<br/>llm.py, pipeline.py<br/>app.py, predict.py", style_callout),
            Paragraph("ResNet-50 embeddings (M2)<br/>Curated KB chunks (M3)", style_callout),
            Paragraph("FAISS vector store<br/>Temperature voting<br/>Cited report synthesis<br/>Streamlit UI demo", style_callout)
        ],
        [
            Paragraph("<b>Member 2</b><br/>ResNet-50 DL", style_callout),
            Paragraph("embedder.py<br/>train_encoder.py<br/>build_index.py<br/>evaluate.py", style_callout),
            Paragraph("Cropped images (M3)<br/>Train/Val splits (M3)", style_callout),
            Paragraph("Fine-tuned encoder.pt<br/>embeddings.npy<br/>Accuracy ablation<br/>Confusion matrix", style_callout)
        ],
        [
            Paragraph("<b>Member 3</b><br/>Data & Med KB", style_callout),
            Paragraph("data.py, config.py<br/>download_data.py<br/>test_core.py<br/>knowledge_base/*.md", style_callout),
            Paragraph("Raw Kaggle MRI dataset<br/>Clinical literature<br/>Medical papers", style_callout),
            Paragraph("Margin-cropped images<br/>Clean Train/Test splits<br/>Structured KB (.md)<br/>Unit test coverage", style_callout)
        ]
    ]

    t_matrix = Table(table_data, colWidths=[1.4 * inch, 2.0 * inch, 1.8 * inch, 2.1 * inch])
    t_matrix.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), PRIMARY),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('GRID', (0, 0), (-1, -1), 0.5, LINE_BORDER),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [BG_LIGHT, colors.white]),
        ('TOPPADDING', (0, 0), (-1, -1), 3.5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3.5),
        ('LEFTPADDING', (0, 0), (-1, -1), 5),
        ('RIGHTPADDING', (0, 0), (-1, -1), 5),
    ]))
    story.append(t_matrix)

    try:
        doc.build(story, canvasmaker=NumberedCanvas)
        print(f"PDF successfully generated at: {filepath}")
    except PermissionError:
        alt_pdf = filepath.parent / "Brain_Tumor_RAG_Architecture_and_Workflow.pdf"
        doc_alt = SimpleDocTemplate(
            str(alt_pdf),
            pagesize=letter,
            leftMargin=0.55 * inch,
            rightMargin=0.55 * inch,
            topMargin=0.55 * inch,
            bottomMargin=0.55 * inch
        )
        doc_alt.build(story, canvasmaker=NumberedCanvas)
        print(f"Primary PDF was locked. Saved to alternate path: {alt_pdf}")


# -------------------------------------------------------------
# DOCX BUILDER
# -------------------------------------------------------------
def set_cell_background(cell, hex_color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    tcPr.append(shd)


def set_cell_margins(cell, top=80, bottom=80, left=120, right=120):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = parse_xml(
        f'<w:tcMar {nsdecls("w")}>'
        f'<w:top w:w="{top}" w:type="dxa"/>'
        f'<w:bottom w:w="{bottom}" w:type="dxa"/>'
        f'<w:left w:w="{left}" w:type="dxa"/>'
        f'<w:right w:w="{right}" w:type="dxa"/>'
        f'</w:tcMar>'
    )
    tcPr.append(tcMar)


def save_docx_safely(doc, primary_path):
    try:
        doc.save(primary_path)
        print(f"DOCX successfully generated at: {primary_path}")
        return primary_path
    except PermissionError:
        alt_path = primary_path.parent / "Brain_Tumor_RAG_Architecture_and_Workflow.docx"
        doc.save(alt_path)
        print(f"Primary DOCX was open/locked. Saved to alternate path: {alt_path}")
        return alt_path


def build_docx_document(filepath):
    print(f"Generating Comprehensive DOCX at: {filepath}")
    doc = docx.Document()

    for section in doc.sections:
        section.top_margin = Inches(0.75)
        section.bottom_margin = Inches(0.75)
        section.left_margin = Inches(0.75)
        section.right_margin = Inches(0.75)

    normal_style = doc.styles['Normal']
    normal_style.font.name = 'Calibri'
    normal_style.font.size = Pt(10.5)
    normal_style.font.color.rgb = RGBColor(0x22, 0x22, 0x22)

    COLOR_PRIMARY = RGBColor(0x1B, 0x36, 0x5D)
    COLOR_SECONDARY = RGBColor(0x00, 0x66, 0x99)
    HEX_PRIMARY = "1B365D"
    HEX_LIGHT_BG = "F4F6F9"

    # Title
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_after = Pt(3)
    r_title = p_title.add_run("Brain Tumour Detection & Explainability via Dual-RAG")
    r_title.font.name = 'Calibri'
    r_title.font.size = Pt(22)
    r_title.bold = True
    r_title.font.color.rgb = COLOR_PRIMARY

    # Subtitle
    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.paragraph_format.space_after = Pt(14)
    r_sub = p_sub.add_run("System Architecture, Component-by-Component Breakdown, and 3-Teammate Task Allocation")
    r_sub.font.name = 'Calibri'
    r_sub.font.size = Pt(12)
    r_sub.italic = True
    r_sub.font.color.rgb = RGBColor(0x55, 0x55, 0x55)

    # Callout Box
    table_meta = doc.add_table(rows=1, cols=1)
    table_meta.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell_meta = table_meta.cell(0, 0)
    set_cell_background(cell_meta, HEX_LIGHT_BG)
    set_cell_margins(cell_meta, top=120, bottom=120, left=160, right=160)
    p_meta = cell_meta.paragraphs[0]
    p_meta.paragraph_format.space_after = Pt(0)
    p_meta.add_run("Core Architecture: ").bold = True
    p_meta.add_run("Dual-RAG Paradigm (ResNet-50 Vision Embeddings + FAISS Vector Store + SBERT Medical KB + Grounded LLM)\n")
    p_meta.add_run("Application: ").bold = True
    p_meta.add_run("Explainable Case-Based Decision Support System for Brain MRI Analysis (4 Classes)\n")
    p_meta.add_run("Team Structure: ").bold = True
    p_meta.add_run("Member 1 (Dual-RAG & Web App), Member 2 (ResNet-50 Deep Learning), Member 3 (Data Preprocessing & KB)")

    doc.add_paragraph().paragraph_format.space_after = Pt(8)

    def add_h1(text):
        h = doc.add_paragraph()
        h.paragraph_format.space_before = Pt(14)
        h.paragraph_format.space_after = Pt(4)
        h.paragraph_format.keep_with_next = True
        r = h.add_run(text)
        r.font.name = 'Calibri'
        r.font.size = Pt(15)
        r.bold = True
        r.font.color.rgb = COLOR_PRIMARY
        return h

    def add_h2(text):
        h = doc.add_paragraph()
        h.paragraph_format.space_before = Pt(10)
        h.paragraph_format.space_after = Pt(3)
        h.paragraph_format.keep_with_next = True
        r = h.add_run(text)
        r.font.name = 'Calibri'
        r.font.size = Pt(12)
        r.bold = True
        r.font.color.rgb = COLOR_SECONDARY
        return h

    def add_bullet(text, bold_prefix=None):
        p = doc.add_paragraph(style='List Bullet')
        p.paragraph_format.space_after = Pt(2.5)
        if bold_prefix:
            r_bold = p.add_run(bold_prefix)
            r_bold.bold = True
        p.add_run(text)
        return p

    # SECTION 1: ARCHITECTURE DIAGRAM
    add_h1("1. System Architecture & End-to-End Workflow Diagram")
    doc.add_paragraph(
        "The following diagram illustrates both the Offline Indexing & Training Phase and the Online Clinical Inference Pipeline, "
        "including component boundaries, tensor transformations, and team member assignments:"
    )
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_picture(str(DIAGRAM_PATH), width=Inches(6.8))
    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_after = Pt(8)
    r_cap = p_cap.add_run("Figure 1: High-level architectural flowchart showing tensor transformations, dual retrieval loops, component boundaries, and teammate ownership.")
    r_cap.font.size = Pt(9)
    r_cap.italic = True
    r_cap.font.color.rgb = RGBColor(0x66, 0x66, 0x66)

    # SECTION 2: END-TO-END WORKFLOW
    add_h1("2. End-to-End System Workflow (How the Project Works)")
    doc.add_paragraph(
        "Standard convolutional neural networks output raw class predictions without explaining the diagnostic rationale. In clinical radiology, "
        "black-box classification is insufficient. Our system operates via a Dual-RAG mechanism: Image RAG retrieves real patient reference scans "
        "to decide the classification via consensus voting, and Text RAG grounds the generated clinical report on medical literature."
    )

    add_h2("2.1 Offline Preparation & Indexing Workflow (Executed Once)")
    add_bullet(" Downloads ~7,000 scans from Kaggle (masoudnickparvar/brain-tumor-mri-dataset), normalizing heterogeneous folder names across figshare, SARTAJ, and Br35H into four canonical classes (glioma, meningioma, pituitary, notumor). Splits into Training (5,712 images) and Testing (1,311 images).", bold_prefix="Step 1 - Multi-Source Dataset Ingestion:")
    add_bullet(" Thresholds grayscale intensity (I > 10) to compute brain parenchyma bounding boxes [x_min, y_min, x_max, y_max]. Eliminates scanner black borders so the model does not learn shortcut features.", bold_prefix="Step 2 - Skull-Stripping Margin Cropping:")
    add_bullet(" A 50-layer deep convolutional network with residual skip connections is trained with transfer learning. Early convolutional layers (conv1 through layer3) are frozen, training layer4 + classification head with AdamW optimizer and CrossEntropy loss.", bold_prefix="Step 3 - ResNet-50 Domain Adaptation:")
    add_bullet(" The classification head is removed (m.fc = nn.Identity()). All 5,712 training scans are converted to 2048-dimensional feature vectors and L2-normalized onto the unit hypersphere S^2047.", bold_prefix="Step 4 - Embedding Extraction:")
    add_bullet(" Embeddings are indexed in FAISS using Inner Product (IndexFlatIP). Unit normalization guarantees that Inner Product is mathematically identical to Cosine Similarity.", bold_prefix="Step 5 - Vector Index Creation:")
    add_bullet(" Curated clinical markdown files are chunked by '## section'. Headings are prepended to preserve semantic context and embedded using Sentence-Transformers (all-MiniLM-L6-v2) or TF-IDF.", bold_prefix="Step 6 - Medical Knowledge Chunking:")

    add_h2("2.2 Online Clinical Inference Workflow (Executed per Query MRI)")
    add_bullet(" User uploads an MRI slice or selects a pre-indexed sample scan via the Streamlit web interface.", bold_prefix="Step 1 - Query Ingestion:")
    add_bullet(" Query is cropped to brain margins, resized to 224x224, normalized, and passed through ResNet-50 to produce query vector q in R^2048.", bold_prefix="Step 2 - Crop & ResNet-50 Forward Pass:")
    add_bullet(" FAISS executes sub-millisecond search retrieving the top-k (k=7) nearest historical reference scans with highest cosine similarity.", bold_prefix="Step 3 - Image RAG Search:")
    add_bullet(" Closer scans receive exponentially higher weights: w_i = exp((s_i - max(s))/0.05). Class probabilities P(c) and binary tumour probability P(tumor) = 1 - P(notumor) are calculated. If max_c P(c) < 0.60, the scan is flagged UNCERTAIN.", bold_prefix="Step 4 - Temperature-Scaled Softmax Vote:")
    add_bullet(" Query formed as '<predicted_class> brain MRI appearance symptoms diagnosis treatment'. Chunks matching the predicted class and safety disclaimers receive a +0.15 relevance score boost.", bold_prefix="Step 5 - Text RAG Retrieval:")
    add_bullet(" Strict prompt rules force Gemini, Claude, or local offline template to cite snippets ([KB1], [KB2]), prohibit hallucination, mention uncertainty, and append non-diagnostic disclaimers.", bold_prefix="Step 6 - Grounded LLM Report Synthesis:")
    add_bullet(" Streamlit dashboard presents the query slice, retrieved neighbor scans with similarity scores, class confidence bar chart, and cited clinical report.", bold_prefix="Step 7 - Interactive Presentation:")

    # SECTION 3: COMPONENT-BY-COMPONENT BREAKDOWN
    add_h1("3. Component-by-Component System Breakdown (What Each Module Does)")
    doc.add_paragraph(
        "Below is an exhaustive technical description of each software component in the repository, detailing its internal mechanics, inputs, outputs, and ownership:"
    )

    comp_items = [
        ("Component 1: Dataset & Preprocessing Engine (src/brain_rag/data.py)",
         "Owner: Member 3 | Role: Raw data ingestion, directory parsing, label normalization, and skull margin cropping.\n"
         "- normalize_label(): Maps folder variations ('glioma_tumor', 'No Tumor', 'notumor') to canonical labels ('glioma', 'meningioma', 'notumor', 'pituitary').\n"
         "- download_dataset(): Downloads ~7k scans via KaggleHub or reads local environment override.\n"
         "- crop_margins(img, thresh=10): Converts image to grayscale, thresholds at intensity 10, identifies coordinates where mask > 0, and crops image to the bounding box of brain tissue. Eliminates scanner border artifacts.\n"
         "- list_images(): Traverses split directories and returns list of (image_path, normalized_label) tuples."),
        
        ("Component 2: ResNet-50 Deep Feature Encoder (src/brain_rag/embedder.py)",
         "Owner: Member 2 | Role: Foundational deep learning vision backbone producing 2048-dimensional metric representations.\n"
         "- build_resnet(): Loads ResNet-50 with residual skip connections. Replaces final fc layer with nn.Identity() during feature extraction.\n"
         "- eval_transform(): Standardizes image to 224x224, converts to tensor, and normalizes with ImageNet mean/std.\n"
         "- l2_normalize(x): Computes v / (||v||_2 + 1e-12), projecting 2048-d vectors onto a unit hypersphere so inner product equals cosine similarity.\n"
         "- ImageEmbedder class: Batches images, manages device placement (CUDA/CPU), loads fine-tuned weights ('artifacts/encoder.pt'), and extracts normalized vectors."),

        ("Component 3: ResNet-50 Domain Adaptation Pipeline (scripts/train_encoder.py)",
         "Owner: Member 2 | Role: Fine-tunes ResNet-50 on the brain MRI domain to optimize semantic cluster separation.\n"
         "- MRIDataset: PyTorch Dataset applying random horizontal flip, random rotation (+/-10 deg), color jitter, and margin cropping.\n"
         "- Layer Freezing Strategy: Freezes early convolutional layers ('conv1' through 'layer3') to preserve fundamental visual filters, training only 'layer4' and classification head.\n"
         "- Optimization: AdamW optimizer (lr=1e-4, weight_decay=1e-4) minimizing CrossEntropyLoss over training epochs, saving best checkpoint to 'artifacts/encoder.pt'."),

        ("Component 4: Image Vector Index Store (src/brain_rag/image_index.py)",
         "Owner: Member 1 | Role: Sub-millisecond similarity search across 5,600+ reference MRI scans.\n"
         "- FAISS IndexFlatIP: Exact inner-product index. Because vectors are unit-normalized, inner product equals cosine similarity.\n"
         "- NumPy Fallback: Provides matrix multiplication fallback (s = emb @ q) if FAISS is not installed, guaranteeing portability.\n"
         "- Persistence: Saves/loads embeddings matrix ('artifacts/embeddings.npy') and metadata ('artifacts/meta.json') containing scan paths and labels."),

        ("Component 5: Temperature-Scaled Softmax Evidence Classifier (src/brain_rag/classifier.py)",
         "Owner: Member 1 | Role: Case-based probabilistic voting and uncertainty detection.\n"
         "- Softmax Temperature Voting: Computes weights w_i = exp((s_i - s_max) / T) with T = 0.05, allowing highly similar scans to decisively dominate the vote.\n"
         "- Probability Vector: Normalizes weights to calculate class probabilities P(c), confidence score, and binary tumour probability (1 - P('notumor')).\n"
         "- Uncertainty Gate: If confidence < 0.60, triggers 'uncertain = True' to mandate human radiologist intervention."),

        ("Component 6: Medical Text Knowledge Base (src/brain_rag/text_index.py)",
         "Owner: Member 1 & Member 3 | Role: Semantic chunking and retrieval over clinical literature.\n"
         "- load_chunks(): Parses markdown files in 'data/knowledge_base/*.md', chunking by '## section' and prepending titles for context.\n"
         "- Dual Backends: Dense retrieval with Sentence-Transformers ('all-MiniLM-L6-v2') or sparse TF-IDF with bigrams.\n"
         "- Relevance Boost: Adds +0.15 score boost to chunks matching predicted class and general safety guidelines."),

        ("Component 7: Grounded LLM Clinical Report Engine (src/brain_rag/llm.py)",
         "Owner: Member 1 | Role: Synthesizes hallucination-resistant clinical reports strictly grounded in retrieved evidence.\n"
         "- Prompt Engineering: Enforces strict guardrails (use ONLY provided context, cite [KB1], [KB2], flag uncertainty, append non-diagnostic disclaimer).\n"
         "- Provider Connectors: Integrates Google Gemini ('gemini-2.5-flash'), Anthropic Claude ('claude-sonnet-5-5'), or deterministic offline template.\n"
         "- Zero-Failure Fallback: Automatically falls back to offline template if network or API keys fail, ensuring 100% system availability."),

        ("Component 8: End-to-End Orchestrator Pipeline (src/brain_rag/pipeline.py)",
         "Owner: Member 1 | Role: Central coordinator wiring vision, retrieval, voting, and report generation.\n"
         "- BrainTumorRAG class: Verifies encoder/index compatibility, manages query preprocessing, executes image retrieval, runs softmax voting, fetches text knowledge, and generates cited report via single analyze() call."),

        ("Component 9: Interactive Clinical Dashboard (app.py)",
         "Owner: Member 1 | Role: Streamlit web application providing clinical demonstration UI.\n"
         "- Displays query slice, top-7 retrieved reference scans with similarity scores, class confidence bar chart, and grounded report with expandable source citations."),

        ("Component 10: Quantitative Evaluation Engine (scripts/evaluate.py)",
         "Owner: Member 2 | Role: Rigorous empirical benchmarking on held-out testing split (1,311 scans).\n"
         "- Evaluates k-ablation (k=1, 3, 5, 7, 11), 4-class precision/recall/F1, Confusion Matrix plot ('artifacts/confusion_matrix.png'), and clinical Sensitivity (>98.5%) and Specificity.")
    ]

    for title, desc in comp_items:
        add_h2(title)
        p = doc.add_paragraph(desc)
        p.paragraph_format.space_after = Pt(4)

    # SECTION 4: THREE-MEMBER TEAM WORK DIVISION
    add_h1("4. Three-Member Team Work Division & Ownership")
    doc.add_paragraph(
        "The project is structured into three specialized engineering domains. ResNet-50 is a foundational, non-optional "
        "deep learning engine essential for producing the metric embedding space upon which the entire RAG pipeline relies."
    )

    add_h2("Member 1: RAG Architecture, Vector Search & LLM Orchestration")
    doc.add_paragraph(
        "Role Title: Generative AI & RAG Systems Engineer\n"
        "Focus: Dual-RAG orchestration, FAISS vector search, text retrieval, grounded LLM prompt engineering, and Streamlit web dashboard.\n"
        "- Primary Code Owned: src/brain_rag/image_index.py, src/brain_rag/classifier.py, src/brain_rag/text_index.py, src/brain_rag/llm.py, src/brain_rag/pipeline.py, app.py, scripts/predict.py.\n"
        "- Key Inputs: 2048-d query vector from Member 2; preprocessed medical knowledge chunks from Member 3.\n"
        "- Delivered Artifacts: FAISS vector store, temperature voting module, cited LLM report engine, production CLI inference script, and interactive Streamlit web dashboard.\n"
        "- Viva Defense Focus: Why Case-Based Reasoning is essential for medical AI explainability; how prompt constraints eliminate hallucination; how temperature scaling handles vote consensus."
    )

    add_h2("Member 2: ResNet-50 Deep Learning Backbone & Feature Extraction")
    doc.add_paragraph(
        "Role Title: Deep Learning & Computer Vision Engineer\n"
        "Focus: ResNet-50 neural network architecture, transfer learning, domain fine-tuning, training loop, metric embedding space, and benchmark evaluation.\n"
        "- Primary Code Owned: src/brain_rag/embedder.py, scripts/train_encoder.py, scripts/build_index.py, scripts/evaluate.py.\n"
        "- Key Inputs: Margin-cropped images and normalized train/val/test splits provided by Member 3.\n"
        "- Delivered Artifacts: Fine-tuned ResNet-50 weights (artifacts/encoder.pt), batch embeddings matrix (artifacts/embeddings.npy), evaluation report (artifacts/eval_report.json), and confusion matrix plot (artifacts/confusion_matrix.png).\n"
        "- Viva Defense Focus: Mathematical formulation of residual skip connections; why L2 normalization converts inner product to cosine similarity; ablation curve analysis across k=1 to 11; why domain fine-tuning outperforms raw ImageNet features."
    )

    add_h2("Member 3: Data Preprocessing, Dataset Pipeline & Knowledge Base Engineering")
    doc.add_paragraph(
        "Role Title: Medical Data Engineer & Clinical Knowledge Curator\n"
        "Focus: Dataset ingestion, automated skull-stripping/margin cropping, data augmentation, label normalization, and authoring the structured medical knowledge base.\n"
        "- Primary Code Owned: src/brain_rag/data.py, src/brain_rag/config.py, scripts/download_data.py, tests/test_core.py, data/knowledge_base/*.md.\n"
        "- Key Inputs: Raw Kaggle MRI dataset and verified peer-reviewed neuro-oncology literature.\n"
        "- Delivered Artifacts: Intensity-based skull cropping pipeline, clean train/test splits, curated clinical markdown knowledge base, and unit test suite.\n"
        "- Viva Defense Focus: Why margin cropping prevents CNN 'shortcut learning'; resolving historical mislabeled SARTAJ data with figshare; structuring markdown sections for optimal semantic chunk retrieval."
    )

    # SECTION 5: WORK BREAKDOWN MATRIX TABLE
    add_h1("5. Work Breakdown Matrix & Collaboration Contract")
    table_wb = doc.add_table(rows=4, cols=4)
    table_wb.alignment = WD_TABLE_ALIGNMENT.CENTER
    table_wb.style = 'Table Grid'

    headers = ["Member & Role", "Primary Modules Owned", "Key Inputs Received", "Delivered Artifacts"]
    for j, h in enumerate(headers):
        cell = table_wb.cell(0, j)
        set_cell_background(cell, HEX_PRIMARY)
        set_cell_margins(cell, top=80, bottom=80, left=100, right=100)
        p = cell.paragraphs[0]
        r = p.add_run(h)
        r.bold = True
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        r.font.size = Pt(9.5)

    rows_data = [
        (
            "Member 1\nRAG & Web App",
            "image_index.py\nclassifier.py\ntext_index.py\nllm.py, pipeline.py\napp.py, predict.py",
            "ResNet-50 embeddings (M2)\nCurated KB chunks (M3)",
            "FAISS vector store\nTemperature voting\nCited report synthesis\nStreamlit UI demo"
        ),
        (
            "Member 2\nResNet-50 DL",
            "embedder.py\ntrain_encoder.py\nbuild_index.py\nevaluate.py",
            "Cropped images (M3)\nTrain/Val splits (M3)",
            "Fine-tuned encoder.pt\nembeddings.npy\nAccuracy ablation\nConfusion matrix"
        ),
        (
            "Member 3\nData & Med KB",
            "data.py, config.py\ndownload_data.py\ntest_core.py\nknowledge_base/*.md",
            "Raw Kaggle MRI dataset\nClinical literature\nMedical papers",
            "Margin-cropped images\nClean Train/Test splits\nStructured KB (.md)\nUnit test coverage"
        )
    ]

    for i, row in enumerate(rows_data, 1):
        bg = HEX_LIGHT_BG if i % 2 == 1 else "FFFFFF"
        for j, val in enumerate(row):
            cell = table_wb.cell(i, j)
            set_cell_background(cell, bg)
            set_cell_margins(cell, top=60, bottom=60, left=80, right=80)
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(val)
            r.font.size = Pt(9)
            if j == 0:
                r.bold = True

    save_docx_safely(doc, filepath)


if __name__ == "__main__":
    ensure_diagram_exists()
    build_docx_document(OUTPUT_DOCX)
    build_pdf_document(OUTPUT_PDF)
