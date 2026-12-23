"""
generate_diagram_and_docs.py
Creates:
1. artifacts/system_architecture_diagram.png (High-res system architecture & workflow)
2. Brain_Tumor_RAG_Project_Documentation.pdf (Updated with Diagram & Component Breakdown)
3. Brain_Tumor_RAG_Project_Documentation.docx (Updated with Diagram & Component Breakdown)
"""
import os
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches

ROOT_DIR = Path(__file__).resolve().parents[1]
ARTIFACTS_DIR = ROOT_DIR / "artifacts"
ARTIFACTS_DIR.mkdir(exist_ok=True)
DIAGRAM_PATH = ARTIFACTS_DIR / "system_architecture_diagram.png"
OUTPUT_DOCX = ROOT_DIR / "Brain_Tumor_RAG_Project_Documentation.docx"
OUTPUT_PDF = ROOT_DIR / "Brain_Tumor_RAG_Project_Documentation.pdf"


def generate_architecture_diagram(filepath):
    print(f"Creating Architecture Diagram at: {filepath}")
    fig, ax = plt.subplots(figsize=(15, 9.5), dpi=300)
    ax.set_xlim(0, 15)
    ax.set_ylim(0, 9.5)
    ax.axis("off")

    # Background canvas
    fig.patch.set_facecolor("#FFFFFF")

    # Colors
    c_m3 = "#EBF3FB"      # Member 3: Data / Soft Blue
    c_m3_b = "#1B4F72"
    c_m2 = "#EAF2F8"      # Member 2: ResNet / Steel Blue
    c_m2_b = "#2874A6"
    c_m1 = "#EAFAF1"      # Member 1: RAG / Soft Green
    c_m1_b = "#196F3D"
    c_online = "#FEF9E7"  # Online Query / Warm Yellow
    c_online_b = "#B7950B"

    # Title
    ax.text(7.5, 9.1, "Brain Tumour Dual-RAG System Architecture & End-to-End Workflow", 
            fontsize=16, fontweight="bold", ha="center", va="center", color="#1B365D")
    ax.text(7.5, 8.75, "Multi-Modal Case-Based Medical Decision Support with ResNet-50 & Grounded Text Generation", 
            fontsize=11, fontstyle="italic", ha="center", va="center", color="#555555")

    # Helper function to draw rounded boxes
    def draw_box(x, y, w, h, title, subtitle, bg_color, border_color, title_color="#1A252C", sub_color="#333333", title_size=10, sub_size=8):
        box = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.08,rounding_size=0.15",
                                    facecolor=bg_color, edgecolor=border_color, linewidth=1.5, zorder=2)
        ax.add_patch(box)
        if title:
            ax.text(x + w/2, y + h - 0.22, title, fontsize=title_size, fontweight="bold", 
                    ha="center", va="center", color=title_color, zorder=3)
        if subtitle:
            ax.text(x + w/2, y + h/2 - 0.1, subtitle, fontsize=sub_size, 
                    ha="center", va="center", color=sub_color, zorder=3, multialignment="center")
        return box

    def draw_arrow(x1, y1, x2, y2, label=None, label_pos=0.5, color="#2C3E50", style="->", rad=0.0):
        connectionstyle = f"arc3,rad={rad}" if rad != 0 else "arc3,rad=0"
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                    arrowprops=dict(arrowstyle="-|>", color=color, lw=1.8, 
                                    mutation_scale=12, connectionstyle=connectionstyle), zorder=4)
        if label:
            lx = x1 + (x2 - x1) * label_pos
            ly = y1 + (y2 - y1) * label_pos + 0.15
            ax.text(lx, ly, label, fontsize=7.5, fontweight="bold", color=color, ha="center", va="center",
                    bbox=dict(boxstyle="square,pad=0.15", facecolor="#FFFFFF", edgecolor="none", alpha=0.85), zorder=5)

    # Lane Backgrounds
    # 1. Offline Preparation Lane (Top)
    lane_offline = patches.Rectangle((0.3, 4.3), 14.4, 4.2, facecolor="#F8F9FA", edgecolor="#D5D8DC", linewidth=1.2, linestyle="--", zorder=1)
    ax.add_patch(lane_offline)
    ax.text(0.5, 8.25, "OFFLINE INDEXING & TRAINING PHASE (Executed Once)", fontsize=10, fontweight="bold", color="#7F8C8D")

    # 2. Online Inference Lane (Bottom)
    lane_online = patches.Rectangle((0.3, 0.4), 14.4, 3.7, facecolor="#FCFDFD", edgecolor="#AED6F1", linewidth=1.2, linestyle="-", zorder=1)
    ax.add_patch(lane_online)
    ax.text(0.5, 3.85, "ONLINE CLINICAL INFERENCE PIPELINE (Real-Time Sub-Second Execution)", fontsize=10, fontweight="bold", color="#2980B9")

    # --- OFFLINE BLOCKS ---
    # Box 1: Raw Dataset
    draw_box(0.6, 6.7, 2.2, 1.2, "1. Raw Dataset", "Kaggle ~7k Scans\nfigshare, SARTAJ, Br35H\n4 Classes", c_m3, c_m3_b)
    # Box 2: Margin Cropping (Skull Stripping)
    draw_box(3.2, 6.7, 2.4, 1.2, "2. Margin Cropping", "crop_margins(thresh=10)\nGrayscale Mask\nEliminate Borders", c_m3, c_m3_b)
    # Box 3: ResNet-50 Fine-Tuning
    draw_box(6.0, 6.7, 2.6, 1.2, "3. ResNet-50 Domain Adaptation", "train_encoder.py\nEarly Layer Freezing\nAdamW + CrossEntropy", c_m2, c_m2_b)
    # Box 4: Feature Extraction Head
    draw_box(9.0, 6.7, 2.4, 1.2, "4. Feature Head Surgery", "embedder.py\nm.fc = nn.Identity()\n2048-d L2 Normalization", c_m2, c_m2_b)
    # Box 5: FAISS Vector Store
    draw_box(11.8, 6.7, 2.6, 1.2, "5. Image Vector Store", "FAISS IndexFlatIP\n5,600+ Reference Vectors\nartifacts/embeddings.npy", c_m1, c_m1_b)

    # Box 6: Medical KB Markdown
    draw_box(0.6, 4.6, 2.4, 1.2, "6. Medical Knowledge Base", "Curated .md Files\nglioma, meningioma,\npituitary, notumor, general", c_m3, c_m3_b)
    # Box 7: KB Chunking & Vectorization
    draw_box(3.4, 4.6, 2.6, 1.2, "7. Text Chunk Indexing", "load_chunks(KB_DIR)\n## Section Heading Chunking\nSBERT / TF-IDF Vectorizer", c_m1, c_m1_b)

    # Arrows Offline
    draw_arrow(2.8, 7.3, 3.2, 7.3, "Raw Scans")
    draw_arrow(5.6, 7.3, 6.0, 7.3, "Cropped (224x224)")
    draw_arrow(8.6, 7.3, 9.0, 7.3, "encoder.pt")
    draw_arrow(11.4, 7.3, 11.8, 7.3, "2048-d Vectors")
    draw_arrow(3.0, 5.2, 3.4, 5.2, "Markdown")
    draw_arrow(6.0, 5.2, 6.5, 5.2, "Indexed Chunks")

    # --- ONLINE BLOCKS ---
    # Box 8: Query Scan
    draw_box(0.6, 1.8, 2.0, 1.5, "Query MRI Slice", "User Upload or Sample\nRGB / Grayscale\nPIL Image", c_online, c_online_b)
    # Box 9: Online Preprocess & Embed
    draw_box(2.9, 1.8, 2.3, 1.5, "Preprocessing & ResNet", "crop_margins()\nResize 224x224\nResNet-50 Backbone", c_m2, c_m2_b)
    # Box 10: Vector Search
    draw_box(5.5, 1.8, 2.2, 1.5, "Image RAG Search", "FAISS Search (k=7)\nCosine Similarity\nRetrieve Top-7 Scans", c_m1, c_m1_b)
    # Box 11: Softmax Vote & Uncertainty
    draw_box(8.0, 1.8, 2.3, 1.5, "Softmax Vote & Uncertainty", "w_i = exp((s_i - s_max)/T)\nClass Probabilities P(c)\nUncertainty (conf < 0.60)", c_m1, c_m1_b)
    # Box 12: Knowledge Base Search
    draw_box(10.6, 1.8, 2.1, 1.5, "Text RAG Search", "Query: '<class> symptoms...'\n+0.15 Boost to Class\nTop-4 Relevant Chunks", c_m1, c_m1_b)
    # Box 13: Grounded Report
    draw_box(13.0, 1.8, 1.7, 1.5, "Grounded LLM", "Strict Anti-Hallucination\nCitations: [KB1], [KB2]\nGemini / Claude / Offline", c_m1, c_m1_b)

    # Box 14: Interactive Streamlit Dashboard (Full Output)
    draw_box(3.0, 0.6, 10.0, 0.9, "Streamlit Clinical Dashboard (app.py)", 
             "Query Slice | Top-7 Reference Scans & Scores | Class Probabilities Bar Chart | Grounded Cited Clinical Report", 
             "#E8F8F5", "#117A65", title_size=10, sub_size=8.5)

    # Arrows Online
    draw_arrow(2.6, 2.55, 2.9, 2.55)
    draw_arrow(5.2, 2.55, 5.5, 2.55, "q in R^2048")
    # Arrow from FAISS Offline store down to Search
    draw_arrow(12.8, 6.7, 6.6, 3.3, "Index Reference", rad=-0.2, color="#1B4F72")
    draw_arrow(7.7, 2.55, 8.0, 2.55, "Top-7 Scans")
    draw_arrow(10.3, 2.55, 10.6, 2.55, "Predicted Class")
    # Arrow from Text Index offline to Text search online
    draw_arrow(4.7, 4.6, 11.2, 3.3, "Medical Chunks", rad=-0.15, color="#196F3D")
    draw_arrow(12.7, 2.55, 13.0, 2.55, "Top-4 Chunks")
    draw_arrow(13.8, 1.8, 13.0, 1.5, rad=0.2)
    draw_arrow(13.0, 1.5, 10.5, 1.5)
    draw_arrow(8.0, 1.5, 8.0, 1.5)

    # Arrow from Report & Inference into Streamlit Dashboard
    draw_arrow(8.0, 1.8, 8.0, 1.5, "Final Diagnostics")

    # Legend / Team Responsibilities
    ax.text(1.0, 8.9, "Teammate Responsibilities:", fontsize=8.5, fontweight="bold", color="#2C3E50")
    legend_patches = [
        patches.Patch(facecolor=c_m1, edgecolor=c_m1_b, label="Member 1: RAG & Web App"),
        patches.Patch(facecolor=c_m2, edgecolor=c_m2_b, label="Member 2: ResNet-50 Deep Learning"),
        patches.Patch(facecolor=c_m3, edgecolor=c_m3_b, label="Member 3: Data Preprocessing & Knowledge Base"),
    ]
    ax.legend(handles=legend_patches, loc="upper right", bbox_to_anchor=(0.98, 0.98), fontsize=8, framealpha=0.9)

    plt.tight_layout()
    plt.savefig(filepath, bbox_inches="tight", dpi=300)
    plt.close()
    print("Architecture Diagram successfully created.")


if __name__ == "__main__":
    generate_architecture_diagram(DIAGRAM_PATH)
