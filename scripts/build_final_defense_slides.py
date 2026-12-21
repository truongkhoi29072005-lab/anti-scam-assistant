"""Build Official Final Defense Presentation (CMP436 — 7-Minute HUTECH Part B & C Format)
synchronized 100% with the 52-page report `CMP436_LeTruongKhoi_NguyenQuangTrung.pdf`.

Outputs strictly inside `docs/final_defense/`:
  - `assets/UseCase_Final.png`               (copied from report Figure 3.1)
  - `assets/C1_System_Context_HTTP.png`      (copied from report Figure 3.2 — Local HTTP)
  - `assets/C2_Container_HTTP.png`           (copied from report Figure 3.3 — Local HTTP)
  - `assets/C3_Component_Engine.png`         (copied from report Figure 3.4 — Hybrid Engine C3)
  - `assets/ERD_Final.png`                   (copied from report Figure 3.5 — PostgreSQL ERD)
  - `assets/chart_final_benchmarks.png`      (300 DPI Precision/Recall/F1 chart matching Table 3.5:
                                              TEST_C iterative, test_v2 iterative, TEST_B BLIND holdout)
  - `AntiScam_Final_Defense_LeTruongKhoi.pptx` (16:9, 14 main slides + Slide 15 Appendix Q&A ERD)

SAFETY: Read-only on all existing project folders; writes ONLY to `docs/final_defense/`.
Does NOT read `.env` or modify any app/db/model/dataset/test/week6..week15 files.
"""

from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
import shutil

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
from matplotlib.patches import FancyBboxPatch
import numpy as np
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = PROJECT_ROOT / "docs" / "final_defense"
ASSETS_DIR = OUT_DIR / "assets"
OUT_PPTX = OUT_DIR / "AntiScam_Final_Defense_LeTruongKhoi.pptx"

# Canonical report diagram sources (read-only)
SRC_DIAGRAMS = {
    "UseCase_Final.png": PROJECT_ROOT / "docs" / "week12_submission" / "assets" / "UseCase_Week12.png",
    "C1_System_Context_HTTP.png": PROJECT_ROOT / "docs" / "week15_submission" / "diagrams" / "C1_System_Context.png",
    "C2_Container_HTTP.png": PROJECT_ROOT / "docs" / "week15_submission" / "diagrams" / "C2_Container.png",
    "C3_Component_Engine.png": PROJECT_ROOT / "docs" / "week15_submission" / "diagrams" / "C3_Component_Hybrid_Engine.png",
    "ERD_Final.png": PROJECT_ROOT / "docs" / "week6_diagrams" / "ERD_Preliminary.png",
}

FONT_NAME = "Segoe UI"
plt.rcParams["font.family"] = FONT_NAME

# HUTECH Handbook Clean Light Palette
HEX_NAVY = "#13315C"
HEX_BLUE = "#2563EB"
HEX_TEAL = "#0E7490"
HEX_GOLD = "#F0A500"
HEX_GOLD_BG = "#FFF6E2"
HEX_BLUE_BG = "#EFF6FF"
HEX_DARK = "#222B3A"
HEX_MUTED = "#526075"
HEX_BG = "#F5F7FB"
HEX_BORDER = "#D6DFEB"
HEX_GREEN = "#15803D"

C_NAVY = RGBColor(0x13, 0x31, 0x5C)
C_BLUE = RGBColor(0x25, 0x63, 0xEB)
C_TEAL = RGBColor(0x0E, 0x74, 0x90)
C_GOLD = RGBColor(0xF0, 0xA5, 0x00)
C_GOLD_DARK = RGBColor(0x9A, 0x4A, 0x05)
C_GOLD_BG = RGBColor(0xFF, 0xF6, 0xE2)
C_BLUE_BG = RGBColor(0xEF, 0xF6, 0xFF)
C_DARK = RGBColor(0x22, 0x2B, 0x3A)
C_MUTED = RGBColor(0x52, 0x60, 0x75)
C_BG = RGBColor(0xF5, 0xF7, 0xFB)
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
C_BORDER = RGBColor(0xD6, 0xDF, 0xEB)
C_GREEN = RGBColor(0x15, 0x80, 0x3D)

FOOTER_TEXT = "Anti-Scam Assistant  |  Le Truong Khoi (2380614604)  |  CMP436 – HUTECH"


# ==========================================================================
# 1. SYNC CANONICAL REPORT DIAGRAMS (READ-ONLY COPY)
# ==========================================================================
def sync_report_diagrams() -> dict[str, Path]:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    synced: dict[str, Path] = {}
    for dst_name, src_path in SRC_DIAGRAMS.items():
        if not src_path.exists():
            raise FileNotFoundError(f"Missing canonical report figure: {src_path}")
        dst_path = ASSETS_DIR / dst_name
        shutil.copy2(src_path, dst_path)
        synced[dst_name] = dst_path
        print(f"[OK] Synced {dst_name} <- {src_path.relative_to(PROJECT_ROOT)} ({dst_path.stat().st_size:,} bytes)")
    return synced


# ==========================================================================
# 2. GENERATE 300 DPI BENCHMARK CHART (EXACT TABLE 3.5 NUMBERS)
# ==========================================================================
def build_final_benchmark_chart() -> Path:
    """Plot Precision, Recall, and F1-score (%) across all 3 Table 3.5 groups:
    1) TEST_C (n=50, iterative): Hybrid v1 -> ML v2 -> Anti-Evasion v2.2
    2) test_v2 (n=384, iterative): Hybrid v1 -> Hybrid v2 (OR) -> Anti-Evasion v2.2
    3) TEST_B (n=178, BLIND holdout): Anti-Evasion v2.2 (Prec 99.2%, Rec 84.3%, F1 91.1%, 1 FP / 32 normal)
    """
    # Exact values from Report Table 3.5 (rounded to 1 decimal for clean chart display)
    test_c_labels = ["Hybrid v1", "ML v2 Only", "Anti-Evasion v2.2"]
    test_c_prec = [59.46, 100.00, 100.00]
    test_c_rec = [62.86, 80.00, 94.29]
    test_c_f1 = [61.11, 88.89, 97.06]

    test_v2_labels = ["Hybrid v1", "Hybrid v2 (OR)", "Anti-Evasion v2.2"]
    test_v2_prec = [24.28, 48.06, 90.74]
    test_v2_rec = [65.05, 96.12, 95.15]
    test_v2_f1 = [35.36, 64.08, 92.89]

    test_b_vals = [99.19, 84.25, 91.11]  # Prec, Rec, F1 (only 1 FP / 32 normal)

    fig = plt.figure(figsize=(8.4, 7.8), dpi=300)
    fig.patch.set_facecolor("#FFFFFF")
    gs = GridSpec(3, 1, height_ratios=[1.0, 1.0, 0.96], hspace=0.48, top=0.885, bottom=0.05, left=0.09, right=0.98)

    bar_w = 0.24

    def fmt1(v: float) -> str:
        return f"{Decimal(str(v)).quantize(Decimal('0.1'), rounding=ROUND_HALF_UP)}%"

    def style_ax(ax, title: str, title_color: str = HEX_NAVY):
        ax.set_facecolor("#FFFFFF")
        ax.set_title(title, fontsize=12.4, fontweight="bold", color=title_color, pad=10, loc="left")
        ax.set_ylim(0, 118)
        ax.set_yticks([0, 25, 50, 75, 100])
        ax.set_yticklabels(["0%", "25%", "50%", "75%", "100%"], fontsize=9.8, color=HEX_MUTED)
        ax.grid(axis="y", linestyle="--", linewidth=0.75, color="#CBD5E1", alpha=0.85, zorder=1)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_color("#CBD5E1")
        ax.spines["bottom"].set_color("#94A3B8")

    def plot_grouped(ax, labels, precs, recs, f1s, title: str):
        x = np.arange(len(labels))
        b1 = ax.bar(x - bar_w, precs, bar_w, label="Precision (%)", color=HEX_NAVY, edgecolor="none", zorder=3)
        b2 = ax.bar(x, recs, bar_w, label="Recall (%)", color=HEX_BLUE, edgecolor="none", zorder=3)
        b3 = ax.bar(x + bar_w, f1s, bar_w, label="F1-score (%)", color=HEX_GOLD, edgecolor="none", zorder=3)

        for bars, is_f1 in [(b1, False), (b2, False), (b3, True)]:
            for idx_b, bar in enumerate(bars):
                h = bar.get_height()
                highlight = is_f1 and idx_b == len(labels) - 1
                ax.text(
                    bar.get_x() + bar.get_width() / 2.0,
                    h + 2.2,
                    fmt1(h),
                    ha="center",
                    va="bottom",
                    fontsize=10.2 if highlight else (9.6 if is_f1 else 9.2),
                    fontweight="bold" if is_f1 else "semibold",
                    color=HEX_NAVY if is_f1 else HEX_DARK,
                )

        style_ax(ax, title)
        ax.set_xticks(x)
        ax.set_xticklabels(labels, fontsize=10.8, fontweight="bold", color=HEX_DARK)
        return b1, b2, b3

    # Panel 1: TEST_C (n=50, iterative)
    ax1 = fig.add_subplot(gs[0])
    plot_grouped(
        ax1,
        test_c_labels,
        test_c_prec,
        test_c_rec,
        test_c_f1,
        "1. TEST_C (n = 50, Iterative Benchmark)  ·  v2.2: 0 FP, 1.62 ms",
    )

    # Panel 2: test_v2 (n=384, iterative)
    ax2 = fig.add_subplot(gs[1])
    plot_grouped(
        ax2,
        test_v2_labels,
        test_v2_prec,
        test_v2_rec,
        test_v2_f1,
        "2. test_v2 (n = 384, Iterative Split)  ·  v2.2: 10 FP / 5 FN, 1.75 ms",
    )

    # Panel 3: TEST_B (n=178, Untouched BLIND Holdout) — Column bars + Callout Card
    ax3 = fig.add_subplot(gs[2])
    bx = np.array([0.0, 0.95, 1.90])
    b_colors = [HEX_NAVY, HEX_BLUE, HEX_GOLD]
    b_labels = ["Precision", "Recall", "F1-score"]
    bars_b = ax3.bar(bx, test_b_vals, width=0.58, color=b_colors, edgecolor="none", zorder=3)
    for idx_b, bar in enumerate(bars_b):
        h = bar.get_height()
        ax3.text(
            bar.get_x() + bar.get_width() / 2.0,
            h + 2.5,
            fmt1(h),
            ha="center",
            va="bottom",
            fontsize=11.0,
            fontweight="bold",
            color=HEX_NAVY if idx_b in (0, 2) else HEX_BLUE,
        )

    style_ax(
        ax3,
        "3. TEST_B (n = 178, Untouched BLIND Holdout)  ·  Frozen Anti-Evasion v2.2",
        title_color="#9A4A05",
    )
    ax3.set_facecolor("#FFFDF7")
    ax3.set_xlim(-0.55, 4.35)
    ax3.set_xticks(bx)
    ax3.set_xticklabels(b_labels, fontsize=10.8, fontweight="bold", color=HEX_DARK)

    # Right-side callout summary box inside Panel 3
    card = FancyBboxPatch(
        (2.48, 12),
        1.78,
        92,
        boxstyle="round,pad=0.0,rounding_size=0.08",
        facecolor=HEX_GOLD_BG,
        edgecolor=HEX_GOLD,
        linewidth=1.8,
        zorder=4,
    )
    ax3.add_patch(card)
    ax3.text(3.37, 88, "BLIND HOLDOUT PROOF", ha="center", va="center", fontsize=9.8, fontweight="bold", color="#9A4A05", zorder=5)
    ax3.text(3.37, 66, "Only 1 FP / 32 normal", ha="center", va="center", fontsize=10.6, fontweight="bold", color=HEX_NAVY, zorder=5)
    ax3.text(3.37, 46, "123 TP · 31 TN · 23 FN", ha="center", va="center", fontsize=9.8, fontweight="semibold", color=HEX_DARK, zorder=5)
    ax3.text(3.37, 26, "Avg Latency: 2.18 ms", ha="center", va="center", fontsize=9.8, fontweight="semibold", color=HEX_MUTED, zorder=5)

    handles, labels = ax1.get_legend_handles_labels()
    fig.legend(
        handles,
        labels,
        loc="upper center",
        bbox_to_anchor=(0.52, 0.985),
        ncol=3,
        frameon=False,
        fontsize=11.4,
    )

    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    out = ASSETS_DIR / "chart_final_benchmarks.png"
    fig.savefig(out, dpi=300, bbox_inches="tight", pad_inches=0.10, facecolor="#FFFFFF")
    plt.close(fig)
    print(f"[OK] Generated {out} ({out.stat().st_size:,} bytes)")
    return out


# ==========================================================================
# 3. PPTX LAYOUT HELPERS (16:9, HUTECH PART B: TITLE >= 28pt, BODY >= 20pt)
# ==========================================================================
def set_slide_bg(slide, color: RGBColor):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(
    slide,
    x: float,
    y: float,
    w: float,
    h: float,
    fill_rgb: RGBColor,
    line_rgb: RGBColor | None = None,
    line_pt: float = 1.0,
    rounded: bool = False,
    radius: float = 0.06,
):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    if rounded:
        try:
            shp.adjustments[0] = radius
        except Exception:
            pass
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill_rgb
    if line_rgb is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = line_rgb
        shp.line.width = Pt(line_pt)
    return shp


def add_textbox(
    slide,
    x: float,
    y: float,
    w: float,
    h: float,
    text: str,
    size_pt: float,
    bold: bool = False,
    color: RGBColor = C_DARK,
    align=PP_ALIGN.LEFT,
    valign=MSO_ANCHOR.TOP,
    line_spacing: float = 1.15,
):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    tf.margin_top = Inches(0.03)
    tf.margin_bottom = Inches(0.03)
    lines = text.split("\n")
    for idx, line in enumerate(lines):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_spacing
        r = p.add_run()
        r.text = line
        r.font.name = FONT_NAME
        r.font.size = Pt(size_pt)
        r.font.bold = bold
        r.font.color.rgb = color
    return tb


def add_bullets(
    slide,
    x: float,
    y: float,
    w: float,
    h: float,
    items: list[tuple[str, str]],
    size_pt: float = 20.0,
    space_after_pt: float = 12.0,
    line_spacing: float = 1.18,
    bullet_color: RGBColor = C_GOLD,
):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    tf.margin_top = Inches(0.03)
    tf.margin_bottom = Inches(0.03)

    for idx, (lead, body) in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after_pt if idx < len(items) - 1 else 0)
        p.line_spacing = line_spacing

        r_dot = p.add_run()
        r_dot.text = "▸ "
        r_dot.font.name = FONT_NAME
        r_dot.font.size = Pt(size_pt)
        r_dot.font.bold = True
        r_dot.font.color.rgb = bullet_color

        if lead:
            r_lead = p.add_run()
            r_lead.text = lead
            r_lead.font.name = FONT_NAME
            r_lead.font.size = Pt(size_pt)
            r_lead.font.bold = True
            r_lead.font.color.rgb = C_NAVY

        if body:
            r_b = p.add_run()
            r_b.text = body
            r_b.font.name = FONT_NAME
            r_b.font.size = Pt(size_pt)
            r_b.font.color.rgb = C_DARK
    return tb


def add_header_footer(
    slide,
    title: str,
    tag: str,
    page_label: str,
    title_size_pt: float = 28.5,
):
    set_slide_bg(slide, C_BG)
    # Top Navy + Gold accent bars
    add_rect(slide, 0, 0, 13.333, 0.11, C_NAVY)
    add_rect(slide, 0, 0.11, 2.50, 0.05, C_GOLD)

    # White header banner
    add_rect(slide, 0, 0.16, 13.333, 1.02, C_WHITE)
    add_rect(slide, 0, 1.18, 13.333, 0.02, C_BORDER)

    # Title >= 28pt
    add_textbox(
        slide,
        0.55,
        0.26,
        9.85,
        0.82,
        title,
        size_pt=title_size_pt,
        bold=True,
        color=C_NAVY,
        valign=MSO_ANCHOR.MIDDLE,
    )

    # Right Pill Tag
    pill = add_rect(slide, 10.50, 0.40, 2.28, 0.50, C_BLUE_BG, line_rgb=C_BORDER, line_pt=1.0, rounded=True, radius=0.18)
    tf = pill.text_frame
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = tag
    r.font.name = FONT_NAME
    r.font.size = Pt(14)
    r.font.bold = True
    r.font.color.rgb = C_NAVY

    # Consistent HUTECH Footer
    add_rect(slide, 0.55, 6.99, 12.23, 0.015, C_BORDER)
    add_textbox(
        slide,
        0.55,
        7.05,
        9.90,
        0.34,
        FOOTER_TEXT,
        size_pt=12.5,
        color=C_MUTED,
    )
    add_textbox(
        slide,
        10.75,
        7.05,
        2.03,
        0.34,
        page_label,
        size_pt=13,
        bold=True,
        color=C_NAVY,
        align=PP_ALIGN.RIGHT,
    )


def add_picture_fitted(slide, img_path: Path, box_x: float, box_y: float, box_w: float, box_h: float):
    with Image.open(img_path) as im:
        iw, ih = im.size
    ratio = iw / ih
    box_ratio = box_w / box_h
    if ratio > box_ratio:
        w = box_w
        h = box_w / ratio
    else:
        h = box_h
        w = box_h * ratio
    x = box_x + (box_w - w) / 2.0
    y = box_y + (box_h - h) / 2.0
    slide.shapes.add_picture(str(img_path), Inches(x), Inches(y), width=Inches(w), height=Inches(h))


def set_notes(slide, text: str):
    slide.notes_slide.notes_text_frame.text = text


# ==========================================================================
# 4. BUILD 15-SLIDE OFFICIAL FINAL DEFENSE PRESENTATION
# ==========================================================================
def build_pptx(diagrams: dict[str, Path], chart_png: Path) -> Path:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # ------------------------------------------------------------------
    # SLIDE 1 — TITLE SLIDE (0:00 – 0:15 | 15s)
    # ------------------------------------------------------------------
    s1 = prs.slides.add_slide(blank)
    set_slide_bg(s1, C_NAVY)
    add_rect(s1, 0, 0, 0.36, 7.5, C_GOLD)
    add_rect(s1, 0.36, 5.56, 12.973, 0.04, C_GOLD)

    add_textbox(
        s1,
        0.92,
        0.72,
        11.6,
        0.48,
        "HO CHI MINH CITY UNIVERSITY OF TECHNOLOGY (HUTECH)  ·  FACULTY OF IT",
        size_pt=15.5,
        bold=True,
        color=RGBColor(0xFD, 0xE6, 0x8A),
    )
    add_textbox(s1, 0.92, 1.44, 11.6, 1.05, "ANTI-SCAM ASSISTANT", size_pt=46, bold=True, color=C_WHITE)
    add_textbox(
        s1,
        0.92,
        2.56,
        11.7,
        1.25,
        "A Hybrid Vietnamese Scam Message Detection, Anonymized Reporting,\nand Verified Phone Lookup System",
        size_pt=24.5,
        color=RGBColor(0xDB, 0xEA, 0xFE),
        line_spacing=1.22,
    )

    badge1 = add_rect(
        s1,
        0.92,
        4.18,
        8.60,
        0.66,
        RGBColor(0x1E, 0x40, 0xAF),
        line_rgb=RGBColor(0x60, 0xA5, 0xFA),
        line_pt=1.2,
        rounded=True,
        radius=0.14,
    )
    tf1 = badge1.text_frame
    tf1.vertical_anchor = MSO_ANCHOR.MIDDLE
    p1 = tf1.paragraphs[0]
    p1.alignment = PP_ALIGN.CENTER
    r1 = p1.add_run()
    r1.text = "Final Defense Presentation (7 Minutes)  ·  Specialized Project (CMP436)"
    r1.font.name = FONT_NAME
    r1.font.size = Pt(16)
    r1.font.bold = True
    r1.font.color.rgb = C_WHITE

    add_textbox(
        s1,
        0.92,
        5.84,
        6.10,
        1.15,
        "Student: Le Truong Khoi\nID: 2380614604  ·  Class: 23DTHQA3",
        size_pt=20,
        bold=True,
        color=C_WHITE,
        line_spacing=1.28,
    )
    add_textbox(
        s1,
        6.80,
        5.84,
        5.90,
        1.15,
        "Supervisor: Dr. Nguyen Quang Trung\nHUTECH  ·  December 2026",
        size_pt=20,
        color=RGBColor(0xE2, 0xE8, 0xF0),
        align=PP_ALIGN.RIGHT,
        line_spacing=1.28,
    )
    set_notes(
        s1,
        "[0:00 – 0:15 | 15s]\n"
        "Good morning, Committee members and Dr. Nguyen Quang Trung. I am Le Truong Khoi from Class 23DTHQA3. "
        "Today I present Anti-Scam Assistant—a standalone Vietnamese scam detection, anonymized reporting, "
        "and moderated phone lookup prototype engineered with explainable hybrid NLP and strict privacy-by-design.",
    )

    # ------------------------------------------------------------------
    # SLIDE 2 — PROBLEM STATEMENT & VALUE PROPOSITION (0:15 – 0:45 | 30s)
    # ------------------------------------------------------------------
    s2 = prs.slides.add_slide(blank)
    add_header_footer(s2, "Problem Statement & Value Proposition", "01 · Problem", "2 / 14")

    # 4 NCA 2024 KPI cards (Numbers 26pt bold, labels 20pt)
    kpis = [
        ("VND 18,900B", "~USD 744M lost", C_NAVY),
        ("1 in 220", "Users hit (0.45%)", C_BLUE),
        ("62.08%", "Bank / Police fake", C_GOLD),
        ("45.69%", "Formally reported", C_TEAL),
    ]
    for idx, (val, desc, bar_col) in enumerate(kpis):
        kx = 0.55 + idx * 3.11
        add_rect(s2, kx, 1.36, 2.90, 1.30, C_WHITE, line_rgb=C_BORDER, line_pt=1.2, rounded=True)
        add_rect(s2, kx, 1.36, 2.90, 0.11, bar_col)
        add_textbox(s2, kx + 0.10, 1.52, 2.70, 0.52, val, size_pt=26, bold=True, color=C_NAVY, align=PP_ALIGN.CENTER)
        add_textbox(s2, kx + 0.08, 2.08, 2.74, 0.48, desc, size_pt=20, color=C_DARK, align=PP_ALIGN.CENTER)

    # Evasion & False-Positive Challenge Card
    add_rect(s2, 0.55, 2.82, 12.23, 2.28, C_WHITE, line_rgb=C_BORDER, line_pt=1.2, rounded=True)
    add_textbox(
        s2,
        0.82,
        2.94,
        11.70,
        0.44,
        "Adversarial Evasion & Alert Fatigue (NCA 2024 Context)",
        size_pt=21,
        bold=True,
        color=C_NAVY,
    )
    add_bullets(
        s2,
        0.82,
        3.44,
        11.70,
        1.56,
        [
            ("Obfuscation: ", "Accentless text, split tokens (O.T.P, v_c_b), leetspeak (kh0a), bare/defanged domains (vneid-xacminh[.]xyz)."),
            ("Keyword Overlap: ", "Real bank OTPs & police notices share terms, risking false alarms."),
        ],
        size_pt=20,
        space_after_pt=8,
        line_spacing=1.14,
    )

    # Value Proposition Gold Box
    add_rect(s2, 0.55, 5.26, 12.23, 1.56, C_GOLD_BG, line_rgb=C_GOLD, line_pt=2.2, rounded=True)
    add_textbox(s2, 0.82, 5.38, 11.70, 0.34, "VALUE PROPOSITION", size_pt=14.5, bold=True, color=C_GOLD_DARK)
    add_textbox(
        s2,
        0.82,
        5.74,
        11.70,
        0.96,
        "\"Real-time Vietnamese scam detection and moderated phone lookup\nwith explainable warnings and strict privacy-by-design.\"",
        size_pt=21.5,
        bold=True,
        color=C_NAVY,
        line_spacing=1.18,
    )
    set_notes(
        s2,
        "[0:15 – 0:45 | 30s]\n"
        "Vietnam's 2024 NCA survey quantified VND 18,900 billion—roughly USD 744 million—in online scam losses, "
        "affecting 1 in 220 smartphone users, with 62.08% encountering bank or police impersonation while only 45.69% formally report. "
        "Technically, scammers evade filters using accentless text, split tokens like O.T.P or v_c_b, leetspeak kh0a, and defanged domains, "
        "while genuine bank OTPs trigger false alarms in keyword engines. Our value proposition delivers real-time Vietnamese detection "
        "and moderated phone lookup with explainable warnings and privacy-by-design.",
    )

    # ------------------------------------------------------------------
    # SLIDE 3 — TARGET USERS & CORE PAIN POINTS (0:45 – 1:05 | 20s)
    # ------------------------------------------------------------------
    s3 = prs.slides.add_slide(blank)
    add_header_footer(s3, "Target Users & Core Pain Points", "02 · Users", "3 / 14")

    add_rect(s3, 0.55, 1.44, 12.23, 0.86, C_BLUE_BG, line_rgb=C_BLUE, line_pt=1.2, rounded=True)
    add_textbox(
        s3,
        0.82,
        1.54,
        11.70,
        0.64,
        "Target Users: Citizens receiving suspicious SMS, Zalo & Messenger texts",
        size_pt=21,
        bold=True,
        color=C_NAVY,
        valign=MSO_ANCHOR.MIDDLE,
    )

    pains = [
        ("01", "Disguised Scams & Urgency", "Urgent bank/VNeID threats and spoofed domains exploit panic within minutes.", C_NAVY),
        ("02", "Privacy Risk of External Tools", "Users hesitate to paste banking texts or phone numbers into cloud services.", C_GOLD),
        ("03", "Unmoderated Lists & Defamation", "Crowdsourced blacklists without review spread noise and false accusations.", C_BLUE),
    ]
    for idx, (num, head, desc, bar_col) in enumerate(pains):
        cx = 0.55 + idx * 4.18
        add_rect(s3, cx, 2.60, 3.86, 4.18, C_WHITE, line_rgb=C_BORDER, line_pt=1.3, rounded=True)
        add_rect(s3, cx, 2.60, 3.86, 0.14, bar_col)
        add_textbox(s3, cx + 0.24, 2.90, 1.30, 0.72, num, size_pt=34, bold=True, color=C_GOLD)
        add_textbox(s3, cx + 0.24, 3.70, 3.38, 0.96, head, size_pt=22, bold=True, color=C_NAVY, line_spacing=1.15)
        add_textbox(s3, cx + 0.24, 4.76, 3.38, 1.80, desc, size_pt=20, color=C_DARK, line_spacing=1.22)

    set_notes(
        s3,
        "[0:45 – 1:05 | 20s]\n"
        "Our target users are everyday Vietnamese citizens receiving suspicious SMS, Zalo, and Messenger messages. "
        "They confront three operational pain points: disguised social engineering under artificial urgency, "
        "data-leakage anxiety when pasting private messages into third-party tools, and unmoderated community lists that risk false defamation.",
    )

    # ------------------------------------------------------------------
    # SLIDE 4 — EXISTING SOLUTIONS & RESEARCH GAP (1:05 – 1:30 | 25s)
    # ------------------------------------------------------------------
    s4 = prs.slides.add_slide(blank)
    add_header_footer(s4, "Existing Solutions & Research Gap", "03 · Survey", "4 / 14")

    solutions = [
        ("Zalo & Messenger", "Ecosystem-Locked", "Closed inside each app; cannot inspect SMS or explain Vietnamese tactics."),
        ("ChongLuaDao / Truecaller", "URL & Caller-ID Focus", "Strong on links & caller tags, but lacks VN anti-evasion text NLP."),
        ("External Cloud AI APIs", "Off-Premise Processing", "Sends raw personal messages and phone numbers to third-party clouds."),
    ]
    for idx, (title, sub, limit) in enumerate(solutions):
        cx = 0.55 + idx * 4.18
        add_rect(s4, cx, 1.48, 3.86, 3.74, C_WHITE, line_rgb=C_BORDER, line_pt=1.2, rounded=True)
        add_rect(s4, cx, 1.48, 3.86, 0.74, C_NAVY)
        add_textbox(
            s4,
            cx + 0.10,
            1.56,
            3.66,
            0.58,
            title,
            size_pt=20,
            bold=True,
            color=C_WHITE,
            align=PP_ALIGN.CENTER,
            valign=MSO_ANCHOR.MIDDLE,
        )
        add_textbox(s4, cx + 0.22, 2.38, 3.42, 0.50, sub, size_pt=20, bold=True, color=C_BLUE)
        add_textbox(s4, cx + 0.22, 3.00, 3.42, 2.06, limit, size_pt=20, color=C_DARK, line_spacing=1.22)

    add_rect(s4, 0.55, 5.44, 12.23, 1.38, C_GOLD_BG, line_rgb=C_GOLD, line_pt=2.0, rounded=True)
    add_textbox(
        s4,
        0.82,
        5.58,
        11.70,
        1.10,
        "Research Gap (Table 2.1): Need a channel-agnostic, local privacy-first assistant\ncombining Vietnamese anti-evasion NLP, tactic XAI, and moderated phone lookup.",
        size_pt=20.5,
        bold=True,
        color=C_NAVY,
        valign=MSO_ANCHOR.MIDDLE,
        line_spacing=1.20,
    )
    set_notes(
        s4,
        "[1:05 – 1:30 | 25s]\n"
        "As summarized in Table 2.1, existing defenses leave a clear architectural gap. Zalo and Facebook Messenger remain "
        "ecosystem-locked with brief warning banners; ChongLuaDao and Truecaller focus on URLs or caller IDs rather than obfuscated "
        "Vietnamese free text; and cloud AI APIs expose raw PII off-premise. Anti-Scam Assistant closes this gap locally.",
    )

    # ------------------------------------------------------------------
    # SLIDE 5 — PROPOSED SOLUTION: THREE ENGINEERING PILLARS (1:30 – 2:00 | 30s)
    # ------------------------------------------------------------------
    s5 = prs.slides.add_slide(blank)
    add_header_footer(s5, "Proposed Solution — Three Engineering Pillars", "04 · Solution", "5 / 14")

    pillars = [
        (
            "1. Hybrid Engine v2.2",
            C_NAVY,
            [
                ("Rules + Domains: ", "Deobfuscation, bare domains & 4 threat clusters."),
                ("ML v2 Classifier: ", "TF-IDF char_wb (2–5) + Calibrated LinearSVC @ 0.35."),
                ("Explainable XAI: ", "Score, spoofed links, tactics & safe advice."),
            ],
        ),
        (
            "2. Privacy-by-Design",
            C_BLUE,
            [
                ("Local Prototype: ", "Standalone on 127.0.0.1:5000; zero external AI."),
                ("Anonymization: ", "SHA-256 text_hash + auto <PHONE> masking."),
                ("Phone Indexing: ", "Keyed HMAC-SHA256 digests for lookup."),
            ],
        ),
        (
            "3. Admin Moderation",
            C_TEAL,
            [
                ("Review Workflow: ", "Authenticated /admin Approve / Reject queue."),
                ("Anti-Spam Guard: ", "Duplicate text_hash blocked (HTTP 409)."),
                ("Verified Lookup: ", "Public query counts approved reports only."),
            ],
        ),
    ]
    for idx, (head, hcol, blts) in enumerate(pillars):
        cx = 0.55 + idx * 4.18
        add_rect(s5, cx, 1.46, 3.86, 5.34, C_WHITE, line_rgb=C_BORDER, line_pt=1.3, rounded=True)
        add_rect(s5, cx, 1.46, 3.86, 0.74, hcol)
        add_textbox(
            s5,
            cx + 0.14,
            1.54,
            3.58,
            0.58,
            head,
            size_pt=20,
            bold=True,
            color=C_WHITE,
            align=PP_ALIGN.CENTER,
            valign=MSO_ANCHOR.MIDDLE,
        )
        add_bullets(s5, cx + 0.18, 2.34, 3.52, 4.30, blts, size_pt=20, space_after_pt=12, line_spacing=1.15)

    set_notes(
        s5,
        "[1:30 – 2:00 | 30s]\n"
        "Our system rests on three engineering pillars. First, Hybrid Anti-Evasion v2.2 fuses deobfuscation, spoofed-domain checks, "
        "four behavioral rule clusters, and TF-IDF char_wb 2–5 with Calibrated LinearSVC at threshold 0.35 for explainable verdicts. "
        "Second, Privacy-by-Design runs locally using SHA-256 hashing, <PHONE> masking, and keyed HMAC-SHA256 phone lookup. "
        "Third, mandatory /admin moderation with HTTP 409 duplicate blocking prevents unverified defamation.",
    )

    # ------------------------------------------------------------------
    # SLIDE 6 (⭐) — SYSTEM USE CASES (2:00 – 2:25 | 25s)
    # ------------------------------------------------------------------
    s6 = prs.slides.add_slide(blank)
    add_header_footer(s6, "System Use Cases — 2 Actors & 4 Live Demo Flows", "⭐ Use Case", "6 / 14")
    add_rect(s6, 0.55, 1.38, 12.23, 5.48, C_WHITE, line_rgb=C_BORDER, line_pt=1.2, rounded=True)
    add_picture_fitted(s6, diagrams["UseCase_Final.png"], 0.70, 1.48, 11.93, 5.28)
    set_notes(
        s6,
        "[2:00 – 2:25 | 25s]\n"
        "Before stepping into the live demonstration, Figure 3.1 summarizes our System Use Cases across two actors—"
        "End User and Administrator—and eight implemented functions. The four gold-bordered ovals define our exact Live Demo Scope: "
        "Analyze Scam Message, Submit Anonymized Report, Review / Approve Reports, and Look Up Verified Phone.",
    )

    # ------------------------------------------------------------------
    # SLIDE 7 (⭐) — ARCHITECTURE C1: SYSTEM CONTEXT (LOCAL HTTP) (2:25 – 2:45 | 20s)
    # ------------------------------------------------------------------
    s7 = prs.slides.add_slide(blank)
    add_header_footer(s7, "Architecture C1 — System Context (Local HTTP)", "⭐ C4 · C1", "7 / 14")
    add_rect(s7, 0.55, 1.38, 12.23, 5.48, C_WHITE, line_rgb=C_BORDER, line_pt=1.2, rounded=True)
    add_picture_fitted(s7, diagrams["C1_System_Context_HTTP.png"], 0.70, 1.46, 11.93, 4.90)
    add_rect(s7, 1.45, 6.40, 10.43, 0.38, C_BLUE_BG, line_rgb=C_BORDER, line_pt=0.9, rounded=True, radius=0.20)
    add_textbox(
        s7,
        1.55,
        6.42,
        10.23,
        0.34,
        "Standalone Local Prototype on http://127.0.0.1:5000  ·  [HTTP] Local Transport  ·  Zero External AI Calls",
        size_pt=14,
        bold=True,
        color=C_NAVY,
        align=PP_ALIGN.CENTER,
        valign=MSO_ANCHOR.MIDDLE,
    )
    set_notes(
        s7,
        "[2:25 – 2:45 | 20s]\n"
        "At C1 System Context level—matching Figure 3.2—Anti-Scam Assistant runs honestly as a standalone local HTTP prototype "
        "on 127.0.0.1:5000 with zero outbound calls to external AI services. In production, TLS/HTTPS termination via a reverse proxy "
        "such as Nginx is required, which we explicitly scope in Future Work.",
    )

    # ------------------------------------------------------------------
    # SLIDE 8 (⭐) — ARCHITECTURE C2: CONTAINER DIAGRAM (LOCAL HTTP) (2:45 – 3:10 | 25s)
    # ------------------------------------------------------------------
    s8 = prs.slides.add_slide(blank)
    add_header_footer(s8, "Architecture C2 — Container Diagram (Local HTTP)", "⭐ C4 · C2", "8 / 14")
    add_rect(s8, 0.55, 1.38, 12.23, 5.48, C_WHITE, line_rgb=C_BORDER, line_pt=1.2, rounded=True)
    add_picture_fitted(s8, diagrams["C2_Container_HTTP.png"], 0.70, 1.46, 11.93, 5.32)
    set_notes(
        s8,
        "[2:45 – 3:10 | 25s]\n"
        "Zooming into C2—Figure 3.3—the prototype comprises four flat containers: a Web Frontend in HTML/CSS/JS communicating via "
        "JSON over local HTTP with the Python Flask Backend on 127.0.0.1:5000. The backend invokes the Hybrid Anti-Scam Engine "
        "in-process via Python calls for low latency, and persists anonymized records to PostgreSQL through parameterized psycopg2 SQL.",
    )

    # ------------------------------------------------------------------
    # SLIDE 9 (⭐) — ARCHITECTURE C3: HYBRID ANTI-SCAM ENGINE (3:10 – 3:45 | 35s)
    # ------------------------------------------------------------------
    s9 = prs.slides.add_slide(blank)
    add_header_footer(s9, "Architecture C3 — Hybrid Anti-Scam Engine", "⭐ C4 · C3", "9 / 14", title_size_pt=28.5)
    add_rect(s9, 0.55, 1.38, 12.23, 5.48, C_WHITE, line_rgb=C_BORDER, line_pt=1.2, rounded=True)
    add_picture_fitted(s9, diagrams["C3_Component_Engine.png"], 0.68, 1.44, 11.97, 4.86)
    add_rect(s9, 0.78, 6.36, 11.77, 0.42, C_GOLD_BG, line_rgb=C_GOLD, line_pt=1.2, rounded=True, radius=0.20)
    add_textbox(
        s9,
        0.86,
        6.38,
        11.61,
        0.38,
        "Parallel Fusion: Rules stop zero-day templates & protect OTPs  ·  ML v2 (@ 0.35) generalizes paraphrases (~1.7 ms)",
        size_pt=13.5,
        bold=True,
        color=C_NAVY,
        align=PP_ALIGN.CENTER,
        valign=MSO_ANCHOR.MIDDLE,
    )
    set_notes(
        s9,
        "[3:10 – 3:45 | 35s — KEY TECHNICAL HIGHLIGHT]\n"
        "Figure 3.4 zooms inside the Hybrid Anti-Scam Engine. Raw text first enters the Anti-Evasion Text Normalizer, which applies "
        "Unicode NFC, strips zero-width characters, merges split tokens while preserving URL spans, and produces an ASCII mirror. "
        "Four specialized components then evaluate in parallel: Domain Spoofing Detector against an official Vietnamese whitelist, "
        "negation-aware Safe-Context Guard to protect real bank OTPs, 4-cluster Behavioral Rule Scorer for 6 scam classes, and "
        "Calibrated ML v2 at threshold 0.35. Finally, the Decision Aggregator fuses all signals into an explainable JSON verdict—giving "
        "us deterministic precision on new templates plus statistical generalization at ~1.7 ms on CPU.",
    )

    # ------------------------------------------------------------------
    # SLIDE 10 — LIVE DEMO WALKTHROUGH (3:45 – 5:45 | 2:00)
    # ------------------------------------------------------------------
    s10 = prs.slides.add_slide(blank)
    add_header_footer(s10, "Live Demo — 5 Scenarios / 4 Core Flows", "05 · Demo (2:00)", "10 / 14", title_size_pt=28.5)

    demo_steps = [
        (
            "STEP 1",
            "Analyze Message (3 Cases)",
            "Real bank OTP (SAFE 10/100) → Fake Police/VNeID (vneid-xacminh.xyz, DANGER 95/100) → Split evasion (O.T.P, vcb-xacthuc[.]top).",
        ),
        (
            "STEP 2",
            "Submit Anonymized Report",
            "Submit scam with phone → auto-masked to <PHONE> (pending) + duplicate blocked with HTTP 409.",
        ),
        (
            "STEP 3",
            "Admin Moderation (/admin)",
            "Salted auth (HttpOnly cookie) → inspect KPIs & approve pending BIDV report to approved.",
        ),
        (
            "STEP 4",
            "Verified Phone Lookup",
            "Pending returns 0 reports → after approval triggers verified Banking Scam alert via HMAC-SHA256.",
        ),
    ]
    for idx, (tag, title, desc) in enumerate(demo_steps):
        row = idx // 2
        col = idx % 2
        cx = 0.55 + col * 6.26
        cy = 1.44 + row * 2.74
        add_rect(s10, cx, cy, 5.96, 2.54, C_WHITE, line_rgb=C_GOLD, line_pt=2.0, rounded=True)

        badge = add_rect(s10, cx + 0.22, cy + 0.22, 1.32, 0.44, C_GOLD, rounded=True, radius=0.18)
        btf = badge.text_frame
        btf.vertical_anchor = MSO_ANCHOR.MIDDLE
        bp = btf.paragraphs[0]
        bp.alignment = PP_ALIGN.CENTER
        br = bp.add_run()
        br.text = tag
        br.font.name = FONT_NAME
        br.font.size = Pt(14)
        br.font.bold = True
        br.font.color.rgb = C_WHITE

        add_textbox(s10, cx + 1.66, cy + 0.20, 4.14, 0.50, title, size_pt=21, bold=True, color=C_NAVY, valign=MSO_ANCHOR.MIDDLE)
        add_textbox(s10, cx + 0.22, cy + 0.80, 5.52, 1.60, desc, size_pt=20, color=C_DARK, line_spacing=1.18)

    set_notes(
        s10,
        "[3:45 – 5:45 | 2:00 LIVE DEMO ON http://127.0.0.1:5000]\n"
        "- Step 1 (40s): Paste legitimate bank OTP -> SAFE (10/100) via Safe-Context Guard. Paste fake Police/VNeID with vneid-xacminh.xyz -> DANGER (95/100) with spoofed domain & tactics. Paste split-char evasion (n g a n  h a n g, v_c_b, kh0a, O.T.P, vcb-xacthuc[.]top) -> DANGER (95/100).\n"
        "- Step 2 (30s): Open Report tab, submit VNPost scam with phone 0905 718 264 -> HTTP 201, phone masked to <PHONE>, status=pending. Resubmit -> HTTP 409 duplicate guard.\n"
        "- Step 3 (25s): Switch to /admin (HttpOnly session), inspect KPI bar, approve pending BIDV report (0974 815 293).\n"
        "- Step 4 (25s): Back in Phone Lookup tab, show 0974 815 293 jumped from 0 approved reports before moderation to 1 verified Banking Scam alert via HMAC-SHA256.",
    )

    # ------------------------------------------------------------------
    # SLIDE 11 — TECHNOLOGY STACK & OWASP SECURITY HARDENING (5:45 – 6:10 | 25s)
    # ------------------------------------------------------------------
    s11 = prs.slides.add_slide(blank)
    add_header_footer(s11, "Technology Stack & OWASP Security Hardening", "06 · Security", "11 / 14")

    # Left Card: Tech Stack
    add_rect(s11, 0.55, 1.44, 5.65, 5.38, C_WHITE, line_rgb=C_BORDER, line_pt=1.3, rounded=True)
    add_rect(s11, 0.55, 1.44, 5.65, 0.68, C_NAVY)
    add_textbox(
        s11,
        0.75,
        1.52,
        5.25,
        0.52,
        "Implemented Technology Stack",
        size_pt=20.5,
        bold=True,
        color=C_WHITE,
        valign=MSO_ANCHOR.MIDDLE,
    )
    add_bullets(
        s11,
        0.75,
        2.28,
        5.25,
        4.40,
        [
            ("Backend: ", "Python 3.14 / Flask (127.0.0.1:5000, debug=False)."),
            ("NLP & ML: ", "Scikit-learn 1.8 (TF-IDF char_wb + LinearSVC)."),
            ("Database: ", "PostgreSQL 16 (psycopg2 parameterized %s)."),
            ("Frontend: ", "HTML5, CSS3, Vanilla JS (escapeHtml())."),
        ],
        size_pt=20,
        space_after_pt=14,
        line_spacing=1.18,
    )

    # Right Card: 5 OWASP Hardening Layers
    add_rect(s11, 6.45, 1.44, 6.33, 5.38, C_WHITE, line_rgb=C_BORDER, line_pt=1.3, rounded=True)
    add_rect(s11, 6.45, 1.44, 6.33, 0.68, C_BLUE)
    add_textbox(
        s11,
        6.65,
        1.52,
        5.93,
        0.52,
        "5 OWASP Security Hardening Layers",
        size_pt=20.5,
        bold=True,
        color=C_WHITE,
        valign=MSO_ANCHOR.MIDDLE,
    )
    add_bullets(
        s11,
        6.65,
        2.22,
        5.93,
        4.48,
        [
            ("Admin Auth: ", "Salted Werkzeug hash + HttpOnly / SameSite=Lax."),
            ("PII Privacy: ", "<PHONE> mask + keyed HMAC-SHA256 phone lookup."),
            ("Rate Limit: ", "Per-IP sliding window (30/min & 10/min → 429)."),
            ("Headers: ", "X-Content-Type-Options: nosniff, X-Frame: DENY."),
            ("Scope API: ", "Explicit HTTP 501 on /scan-url & /scan-file."),
        ],
        size_pt=20,
        space_after_pt=8,
        line_spacing=1.12,
    )
    set_notes(
        s11,
        "[5:45 – 6:10 | 25s]\n"
        "The stack pairs Python 3.14 Flask with debug=False, Scikit-learn 1.8, PostgreSQL 16 with parameterized psycopg2 queries, "
        "and escapeHtml() XSS protection on the frontend. Five verified OWASP layers harden the runtime: salted Werkzeug admin auth "
        "with HttpOnly/SameSite=Lax cookies, <PHONE> masking with keyed HMAC-SHA256, per-IP sliding-window rate limits returning HTTP 429, "
        "HTTP security headers nosniff and DENY, and explicit HTTP 501 signaling on unimplemented URL and file endpoints.",
    )

    # ------------------------------------------------------------------
    # SLIDE 12 — EXPERIMENTAL RESULTS, BLIND HOLDOUT & LIMITATIONS (6:10 – 6:40 | 30s)
    # ------------------------------------------------------------------
    s12 = prs.slides.add_slide(blank)
    add_header_footer(s12, "Results, Blind Holdout & Honest Limitations", "07 · Results", "12 / 14")

    # Top-Left: Verified Benchmarks Card
    add_rect(s12, 0.55, 1.38, 6.18, 3.04, C_WHITE, line_rgb=C_BORDER, line_pt=1.3, rounded=True)
    add_rect(s12, 0.55, 1.38, 6.18, 0.56, C_GREEN)
    add_textbox(
        s12,
        0.74,
        1.43,
        5.80,
        0.46,
        "Verified Benchmarks — Table 3.5 (v2.2)",
        size_pt=20,
        bold=True,
        color=C_WHITE,
        valign=MSO_ANCHOR.MIDDLE,
    )
    add_bullets(
        s12,
        0.72,
        2.02,
        5.86,
        2.32,
        [
            ("Tests: ", "23/23 PASS (+ 6/6 anti-evasion)."),
            ("TEST_C (n=50): ", "F1 97.06% · 0 FP · 1.62 ms."),
            ("test_v2 (n=384): ", "F1 92.89% · 10 FP / 5 FN."),
            ("TEST_B (BLIND, n=178): ", "Prec 99.19%, Rec 84.25%, F1 91.11% (1 FP)."),
        ],
        size_pt=20,
        space_after_pt=5,
        line_spacing=1.10,
    )

    # Bottom-Left: Honest Limitations Card
    add_rect(s12, 0.55, 4.56, 6.18, 2.30, C_GOLD_BG, line_rgb=C_GOLD, line_pt=1.8, rounded=True)
    add_textbox(s12, 0.74, 4.66, 5.80, 0.40, "Honest Engineering Limitations", size_pt=20, bold=True, color=C_GOLD_DARK)
    add_bullets(
        s12,
        0.72,
        5.12,
        5.86,
        1.64,
        [
            ("Crypto & Scope: ", "Unkeyed SHA-256 text_hash; local HTTP; no OCR / 501."),
            ("Blind Recall: ", "Link-free conversational scams drop TEST_B to 84.25%."),
        ],
        size_pt=20,
        space_after_pt=8,
        line_spacing=1.14,
        bullet_color=C_GOLD_DARK,
    )

    # Right Card: 300 DPI Benchmark Chart
    add_rect(s12, 6.88, 1.38, 5.90, 5.48, C_WHITE, line_rgb=C_BORDER, line_pt=1.3, rounded=True)
    add_picture_fitted(s12, chart_png, 6.98, 1.46, 5.70, 5.32)

    set_notes(
        s12,
        "[6:10 – 6:40 | 30s]\n"
        "All 23 automated system tests and 6 anti-evasion unit tests passed. Because TEST_C and test_v2 were consulted iteratively—reaching "
        "97.06% and 92.89% F1—we evaluated the frozen v2.2 engine on a strictly untouched social-media blind holdout, TEST_B (n=178). "
        "It maintained 99.19% precision with only 1 false positive out of 32 normal messages and 91.11% F1 at 2.18 ms. "
        "Candidly, four limitations remain: unkeyed SHA-256 dictionary risk on short text_hash values, local HTTP deployment, "
        "recall dropping to 84.25% on link-free conversational scams, and no OCR yet with HTTP 501 on URL/file scan.",
    )

    # ------------------------------------------------------------------
    # SLIDE 13 — PRIORITIZED FUTURE WORK (5 ENGINEERING STEPS) (6:40 – 6:52 | 12s)
    # ------------------------------------------------------------------
    s13 = prs.slides.add_slide(blank)
    add_header_footer(s13, "Prioritized Future Work — 5 Engineering Steps", "08 · Roadmap", "13 / 14")

    roadmap_steps = [
        ("01", C_GOLD, "Migrate text_hash → Keyed HMAC-SHA256: ", "Add server secret (TEXT_HMAC_SECRET) to block short-text dictionary attacks."),
        ("02", C_NAVY, "Expand Blind Corpus & Hard Negatives: ", "Add freshly annotated e-wallet, gaming & courier Hard Negatives."),
        ("03", C_BLUE, "PhoBERT / Local LLM 2nd-Stage Verifier: ", "Deep semantic check for borderline, link-free conversational scams."),
        ("04", C_TEAL, "Production Security Hardening: ", "Deploy Nginx HTTPS/TLS + Gunicorn, CSRF tokens & Redis throttling."),
        ("05", C_NAVY, "Screenshot OCR & Sandboxed Scanners: ", "Add Vietnamese OCR plus isolated /scan-url & /scan-file workers."),
    ]
    for idx, (num, badge_col, lead, body) in enumerate(roadmap_steps):
        ry = 1.42 + idx * 1.09
        add_rect(s13, 0.55, ry, 12.23, 0.96, C_WHITE, line_rgb=C_BORDER, line_pt=1.2, rounded=True, radius=0.10)
        b_shp = add_rect(s13, 0.72, ry + 0.18, 0.78, 0.60, badge_col, rounded=True, radius=0.18)
        btf = b_shp.text_frame
        btf.vertical_anchor = MSO_ANCHOR.MIDDLE
        bp = btf.paragraphs[0]
        bp.alignment = PP_ALIGN.CENTER
        br = bp.add_run()
        br.text = num
        br.font.name = FONT_NAME
        br.font.size = Pt(20)
        br.font.bold = True
        br.font.color.rgb = C_WHITE

        tb = s13.shapes.add_textbox(Inches(1.66), Inches(ry + 0.08), Inches(10.95), Inches(0.80))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]
        p.line_spacing = 1.14
        r_lead = p.add_run()
        r_lead.text = lead
        r_lead.font.name = FONT_NAME
        r_lead.font.size = Pt(20)
        r_lead.font.bold = True
        r_lead.font.color.rgb = C_NAVY
        r_body = p.add_run()
        r_body.text = body
        r_body.font.name = FONT_NAME
        r_body.font.size = Pt(20)
        r_body.font.color.rgb = C_DARK

    set_notes(
        s13,
        "[6:40 – 6:52 | 12s]\n"
        "Matching Section 4.3, five prioritized upgrades take this prototype to production: migrating text_hash to keyed HMAC-SHA256, "
        "expanding blind Hard Negatives, adding a PhoBERT or local LLM second-stage verifier, hardening behind Nginx HTTPS with CSRF "
        "and Redis throttling, and implementing screenshot OCR plus sandboxed URL and file scanners.",
    )

    # ------------------------------------------------------------------
    # SLIDE 14 — THANK YOU & Q&A (6:52 – 7:00 | 8s)
    # ------------------------------------------------------------------
    s14 = prs.slides.add_slide(blank)
    set_slide_bg(s14, C_NAVY)
    add_rect(s14, 0, 0, 0.36, 7.5, C_GOLD)

    add_textbox(s14, 0.90, 1.38, 11.53, 1.10, "THANK YOU & Q&A", size_pt=46, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER)
    add_textbox(
        s14,
        0.90,
        2.56,
        11.53,
        0.72,
        "Questions, Technical Critique & Feedback Welcome",
        size_pt=24,
        color=RGBColor(0xFD, 0xE6, 0x8A),
        align=PP_ALIGN.CENTER,
    )

    add_rect(
        s14,
        1.55,
        3.82,
        10.23,
        2.36,
        RGBColor(0x1E, 0x3A, 0x6E),
        line_rgb=RGBColor(0x60, 0xA5, 0xFA),
        line_pt=1.3,
        rounded=True,
    )
    add_textbox(
        s14,
        1.85,
        4.04,
        9.63,
        1.94,
        "Student: Le Truong Khoi (2380614604 — 23DTHQA3)\n"
        "Supervisor: Dr. Nguyen Quang Trung  ·  Faculty of IT – HUTECH\n"
        "Repository: github.com/truongkhoi29072005-lab/anti-scam-assistant",
        size_pt=20.5,
        color=C_WHITE,
        align=PP_ALIGN.CENTER,
        valign=MSO_ANCHOR.MIDDLE,
        line_spacing=1.42,
    )
    set_notes(
        s14,
        "[6:52 – 7:00 | 8s]\n"
        "That concludes my presentation right on seven minutes. Thank you very much for your attention, "
        "and I welcome your questions and technical feedback.",
    )

    # ------------------------------------------------------------------
    # SLIDE 15 (APPENDIX Q&A) — DATABASE DESIGN (POSTGRESQL ERD)
    # ------------------------------------------------------------------
    s15 = prs.slides.add_slide(blank)
    add_header_footer(s15, "Appendix (Q&A) — PostgreSQL Database ERD", "Appendix · ERD", "Appendix · 15", title_size_pt=28.5)
    add_rect(s15, 0.55, 1.38, 12.23, 5.48, C_WHITE, line_rgb=C_BORDER, line_pt=1.2, rounded=True)
    add_picture_fitted(s15, diagrams["ERD_Final.png"], 0.70, 1.46, 11.93, 5.32)
    set_notes(
        s15,
        "[APPENDIX FOR Q&A — JUMP HERE IF ASKED ABOUT POSTGRESQL SCHEMA OR PRIVACY STORAGE]\n"
        "Figure 3.5 shows the 4 normalized tables in PostgreSQL (anti_scam): scam_categories (6 seeded classes), "
        "checks (SHA-256 text_hash, risk_level, risk_score, predicted_category_id FK, latency_ms), "
        "reports (SHA-256 text_hash, <PHONE>-masked masked_text, indexed keyed HMAC-SHA256 phone_hmac, category_id FK, status CHECK constraint), "
        "and admins (unique email + salted Werkzeug password_hash). Raw messages and raw phone numbers are never stored.",
    )

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    prs.save(str(OUT_PPTX))
    print(f"[OK] Saved Presentation: {OUT_PPTX} ({OUT_PPTX.stat().st_size:,} bytes, {len(prs.slides)} slides)")
    return OUT_PPTX


def main():
    diagrams = sync_report_diagrams()
    chart_png = build_final_benchmark_chart()
    build_pptx(diagrams, chart_png)


if __name__ == "__main__":
    main()
