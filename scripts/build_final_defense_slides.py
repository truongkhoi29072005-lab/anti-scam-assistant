"""Build Official Final Defense Presentation — Executive Minimalist Edition
(16 slides = 13 main slides + 3 Q&A Appendices: Slide 14 ERD, Slide 15 Data & Anti-Leakage,
Slide 16 ML Evolution, Confusion Matrices & Error Analysis), synchronized 100% with
the 62-page final report `docs/week15_submission/CMP436_LeTruongKhoi_NguyenQuangTrung.pdf`
and hardened security codebase (Keyed HMAC-SHA256 text_hash & phone_hmac, Synchronizer
X-CSRF-Token HTTP 403, 24/24 PASS, Wilson 95% CIs on TEST_B, 3 AWS Academy Certificates).

Outputs strictly inside `docs/final_defense/`:
  - `assets/UseCase_Final.png`               (Figure 3.1)
  - `assets/C1_System_Context_HTTP.png`      (Figure 3.2 — Local HTTP)
  - `assets/C2_Container_HTTP.png`           (Figure 3.3 — auth/CSRF & keyed HMAC)
  - `assets/C3_Component_Engine.png`         (Figure 3.4 — HMAC-SHA256 check)
  - `assets/ERD_Final.png`                   (Figure 3.5 — Keyed HMAC-SHA256 text & phone)
  - `assets/chart_final_benchmarks.png`      (300 DPI Table 3.5 + TEST_B Wilson 95% CI subtitle)
  - `AntiScam_Final_Defense_LeTruongKhoi.pptx` (16:9, 14 slides)
  - `AntiScam_Final_Defense_LeTruongKhoi.pdf`  (exported via genuine Microsoft PowerPoint 16 COM)

SAFETY: Read-only on all other project folders; writes ONLY inside `docs/final_defense/`.
"""

from __future__ import annotations

from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
import shutil
import subprocess
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
from matplotlib.patches import Circle, Ellipse, FancyArrowPatch, FancyBboxPatch, Rectangle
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
OUT_PDF = OUT_DIR / "AntiScam_Final_Defense_LeTruongKhoi.pdf"

# Canonical 62-page report diagram sources (read-only; C2 & C3 are rendered
# directly into docs/final_defense/assets/ with HUTECH verb + [protocol] labels)
HUTECH_LOGO = PROJECT_ROOT / "docs" / "week15_submission" / "diagrams" / "hutech_logo.png"
SRC_DIAGRAMS = {
    "UseCase_Final.png": PROJECT_ROOT / "docs" / "week12_submission" / "assets" / "UseCase_Week12.png",
    "C1_System_Context_HTTP.png": PROJECT_ROOT / "docs" / "week15_submission" / "diagrams" / "C1_System_Context.png",
    "ERD_Final.png": PROJECT_ROOT / "docs" / "week15_submission" / "diagrams" / "ERD_Preliminary.png",
}

FONT_NAME = "Segoe UI"
plt.rcParams["font.family"] = FONT_NAME

# Executive Minimalist Light Palette
HEX_NAVY = "#13315C"
HEX_BLUE = "#2563EB"
HEX_TEAL = "#0E7490"
HEX_GOLD = "#F0A500"
HEX_GOLD_BG = "#FFF6E2"
HEX_BLUE_BG = "#EFF6FF"
HEX_DARK = "#1E293B"
HEX_MUTED = "#64748B"
HEX_BG = "#F8FAFC"
HEX_BORDER = "#DCE4F0"
HEX_GREEN = "#15803D"

C_NAVY = RGBColor(0x13, 0x31, 0x5C)
C_BLUE = RGBColor(0x25, 0x63, 0xEB)
C_TEAL = RGBColor(0x0E, 0x74, 0x90)
C_GOLD = RGBColor(0xF0, 0xA5, 0x00)
C_GOLD_DARK = RGBColor(0x9A, 0x4A, 0x05)
C_GOLD_BG = RGBColor(0xFF, 0xF6, 0xE2)
C_BLUE_BG = RGBColor(0xEF, 0xF6, 0xFF)
C_DARK = RGBColor(0x1E, 0x29, 0x3B)
C_MUTED = RGBColor(0x64, 0x74, 0x8B)
C_BG = RGBColor(0xF8, 0xFA, 0xFC)
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
C_BORDER = RGBColor(0xDC, 0xE4, 0xF0)
C_GREEN = RGBColor(0x15, 0x80, 0x3D)
C_RED = RGBColor(0xB9, 0x1C, 0x1C)
C_SOFT_ROW = RGBColor(0xF1, 0xF5, 0xF9)

FOOTER_TEXT = "Anti-Scam Assistant  |  Le Truong Khoi (2380614604)  |  CMP436 – HUTECH"


# ==========================================================================
# 1. SYNC CANONICAL REPORT DIAGRAMS (READ-ONLY COPY)
# ==========================================================================
def _c4_setup_canvas(width: float, height: float, title: str):
    fig, ax = plt.subplots(figsize=(width, height), dpi=300)
    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#FFFFFF")
    ax.set_xlim(0, width)
    ax.set_ylim(0, height)
    ax.axis("off")
    ax.text(0.55, height - 0.44, title, color=HEX_NAVY, fontsize=20.5, fontweight="bold", va="center", ha="left", zorder=5)
    ax.plot([0.55, width - 0.55], [height - 0.80, height - 0.80], color="#E2E8F0", linewidth=1.2, zorder=4)
    ax.plot([0.55, 2.15], [height - 0.80, height - 0.80], color=HEX_GOLD, linewidth=3.0, solid_capstyle="round", zorder=5)
    return fig, ax


def _c4_card(ax, x, y, w, h, fc, ec, lw=1.5, ls="-", rounding=0.20, zorder=4):
    ax.add_patch(
        FancyBboxPatch(
            (x, y),
            w,
            h,
            boxstyle=f"round,pad=0.0,rounding_size={rounding}",
            facecolor=fc,
            edgecolor=ec,
            linewidth=lw,
            linestyle=ls,
            zorder=zorder,
        )
    )


def _c4_person(ax, x, y, w, h, title):
    _c4_card(ax, x, y, w, h, HEX_NAVY, "#0B203F", lw=1.5, rounding=0.20, zorder=5)
    cx = x + w / 2.0
    iy = y + h - 0.34
    ax.add_patch(Circle((cx, iy + 0.08), 0.12, facecolor="#FFFFFF", edgecolor="none", zorder=6))
    ax.add_patch(
        FancyBboxPatch(
            (cx - 0.21, iy - 0.14),
            0.42,
            0.16,
            boxstyle="round,pad=0.0,rounding_size=0.08",
            facecolor="#FFFFFF",
            edgecolor="none",
            zorder=6,
        )
    )
    ax.text(cx, y + 0.36, title, color="#FFFFFF", fontsize=14.8, fontweight="bold", ha="center", va="center", zorder=6)


def _c4_box(ax, x, y, w, h, fc, ec, title, subtitle="", tech="", title_sz=15.0, tech_sz=10.6, sub_sz=11.4):
    _c4_card(ax, x, y, w, h, fc, ec, lw=1.5, rounding=0.18, zorder=5)
    cx = x + w / 2.0
    if tech and subtitle:
        ax.text(cx, y + h * 0.72, title, color="#FFFFFF", fontsize=title_sz, fontweight="bold", ha="center", va="center", zorder=6)
        ax.text(cx, y + h * 0.44, tech, color="#DBEAFE", fontsize=tech_sz, fontfamily="Consolas", ha="center", va="center", zorder=6)
        ax.text(cx, y + h * 0.18, subtitle, color="#F8FAFC", fontsize=sub_sz, ha="center", va="center", zorder=6)
    elif tech:
        ax.text(cx, y + h * 0.64, title, color="#FFFFFF", fontsize=title_sz, fontweight="bold", ha="center", va="center", zorder=6)
        ax.text(cx, y + h * 0.30, tech, color="#DBEAFE", fontsize=tech_sz, fontfamily="Consolas", ha="center", va="center", zorder=6)
    elif subtitle:
        ax.text(cx, y + h * 0.64, title, color="#FFFFFF", fontsize=title_sz, fontweight="bold", ha="center", va="center", zorder=6)
        ax.text(cx, y + h * 0.30, subtitle, color="#EFF6FF", fontsize=sub_sz, ha="center", va="center", linespacing=1.22, zorder=6)


def _c4_database(ax, x, y, w, h, title, tech, subtitle):
    ell_h = 0.30
    by = y + ell_h / 2.0
    bh = h - ell_h
    ax.add_patch(Ellipse((x + w / 2.0, by), w, ell_h, facecolor=HEX_BLUE, edgecolor="#1D4ED8", linewidth=1.5, zorder=5))
    ax.add_patch(Rectangle((x, by), w, bh, facecolor=HEX_BLUE, edgecolor="none", zorder=5))
    ax.plot([x, x], [by, by + bh], color="#1D4ED8", linewidth=1.5, zorder=6)
    ax.plot([x + w, x + w], [by, by + bh], color="#1D4ED8", linewidth=1.5, zorder=6)
    ax.add_patch(Ellipse((x + w / 2.0, by + bh), w, ell_h, facecolor="#60A5FA", edgecolor="#1D4ED8", linewidth=1.5, zorder=7))
    cx = x + w / 2.0
    ax.text(cx, y + h - 0.50, title, color="#FFFFFF", fontsize=14.8, fontweight="bold", ha="center", va="center", zorder=8)
    ax.text(cx, y + h - 0.80, tech, color="#DBEAFE", fontsize=10.6, fontfamily="Consolas", ha="center", va="center", zorder=8)
    ax.text(cx, y + 0.26, subtitle, color="#F8FAFC", fontsize=11.2, ha="center", va="center", zorder=8)


def _c4_arrow(ax, p1, p2, label="", label_pos=None, fontsize=10.6, bg_color="#FFFFFF"):
    ax.add_patch(
        FancyArrowPatch(
            p1,
            p2,
            arrowstyle="-|>,head_length=9,head_width=5.5",
            linewidth=1.8,
            color=HEX_MUTED,
            zorder=7,
        )
    )
    if label:
        lx, ly = label_pos if label_pos else ((p1[0] + p2[0]) / 2.0, (p1[1] + p2[1]) / 2.0)
        ax.text(
            lx,
            ly,
            label,
            color="#334155",
            fontsize=fontsize,
            fontweight="semibold",
            ha="center",
            va="center",
            linespacing=1.22,
            bbox=dict(boxstyle="round,pad=0.20,rounding_size=0.08", facecolor=bg_color, edgecolor="none", alpha=0.96),
            zorder=10,
        )


def _c4_legend(ax, width, y, items):
    item_widths = [0.40 + len(lbl) * 0.115 for _, _, _, lbl in items]
    gap = 0.72
    total_w = sum(item_widths) + gap * (len(items) - 1)
    cur_x = (width - total_w) / 2.0
    cy = y + 0.22
    for (kind, fc, ec, lbl), iw in zip(items, item_widths):
        if kind == "box":
            ax.add_patch(
                FancyBboxPatch(
                    (cur_x, cy - 0.11),
                    0.30,
                    0.22,
                    boxstyle="round,pad=0.0,rounding_size=0.05",
                    facecolor=fc,
                    edgecolor=ec,
                    linewidth=1.2,
                    zorder=4,
                )
            )
        elif kind == "db":
            ax.add_patch(Rectangle((cur_x, cy - 0.08), 0.30, 0.16, facecolor=fc, edgecolor=ec, linewidth=1.0, zorder=4))
            ax.add_patch(Ellipse((cur_x + 0.15, cy + 0.08), 0.30, 0.09, facecolor="#60A5FA", edgecolor=ec, linewidth=0.9, zorder=5))
            ax.add_patch(Ellipse((cur_x + 0.15, cy - 0.08), 0.30, 0.09, facecolor=fc, edgecolor=ec, linewidth=0.9, zorder=4))
        ax.text(cur_x + 0.40, cy, lbl, color="#334155", fontsize=10.8, fontweight="semibold", va="center", ha="left", zorder=4)
        cur_x += iw + gap


def build_slide_c2_diagram() -> Path:
    """Render minimalist C2 Container diagram with HUTECH verb + [protocol] arrow labels
    strictly inside docs/final_defense/assets/C2_Container_HTTP.png."""
    W, H = 14.0, 10.45
    fig, ax = _c4_setup_canvas(W, H, "C2 — Container Architecture")

    _c4_person(ax, 2.80, 8.10, 3.30, 1.16, "End User")
    _c4_person(ax, 7.90, 8.10, 3.30, 1.16, "Administrator")

    bx, by, bw, bh = 0.70, 0.90, 12.60, 6.30
    _c4_card(ax, bx, by, bw, bh, HEX_BG, "#94A3B8", lw=1.4, ls="--", rounding=0.20, zorder=2)
    ax.text(bx + 0.28, by + 0.22, "Anti-Scam Assistant", color=HEX_MUTED, fontsize=10.8, fontweight="bold", ha="left", va="center", zorder=3)

    _c4_box(ax, 3.90, 5.64, 6.20, 1.24, HEX_BLUE, "#1D4ED8", "Web Frontend", subtitle="User & admin UI", tech="HTML / CSS / JS")
    _c4_box(ax, 3.90, 3.54, 6.20, 1.24, HEX_BLUE, "#1D4ED8", "Web & API Backend", subtitle="REST API, auth & privacy", tech="Python / Flask")
    _c4_box(ax, 1.15, 1.50, 5.45, 1.24, HEX_BLUE, "#1D4ED8", "Hybrid Anti-Scam Engine", subtitle="Scam message analysis", tech="Rule + ML", title_sz=14.6)
    _c4_database(ax, 7.40, 1.44, 5.45, 1.36, "Database", "PostgreSQL", "Reports, checks & admins")

    _c4_arrow(ax, (5.00, 8.06), (5.00, 6.93), "Uses [HTTP]", label_pos=(5.00, 7.62), fontsize=10.6, bg_color="#FFFFFF")
    _c4_arrow(ax, (9.00, 8.06), (9.00, 6.93), "Uses [HTTP]", label_pos=(9.00, 7.62), fontsize=10.6, bg_color="#FFFFFF")
    _c4_arrow(ax, (7.00, 5.60), (7.00, 4.83), "Calls API [JSON/HTTP]", label_pos=(7.00, 5.22), fontsize=10.6, bg_color=HEX_BG)
    _c4_arrow(ax, (5.30, 3.50), (4.05, 2.79), "Analyzes [Python]", label_pos=(4.62, 3.16), fontsize=10.4, bg_color=HEX_BG)
    _c4_arrow(ax, (8.70, 3.50), (9.95, 2.85), "Queries [SQL]", label_pos=(9.38, 3.17), fontsize=10.4, bg_color=HEX_BG)

    _c4_legend(
        ax,
        W,
        0.22,
        [
            ("box", HEX_NAVY, "#0B203F", "Person"),
            ("box", HEX_BLUE, "#1D4ED8", "Container"),
            ("db", HEX_BLUE, "#1D4ED8", "Database"),
        ],
    )
    out_path = ASSETS_DIR / "C2_Container_HTTP.png"
    fig.savefig(out_path, dpi=300, bbox_inches="tight", pad_inches=0.14, facecolor="#FFFFFF")
    plt.close(fig)
    print(f"[OK] Generated {out_path.name} ({out_path.stat().st_size:,} bytes)")
    return out_path


def build_slide_c3_diagram() -> Path:
    """Render minimalist C3 Component diagram with HUTECH verb + [protocol] entry label
    strictly inside docs/final_defense/assets/C3_Component_Engine.png."""
    W, H = 14.8, 10.05
    fig, ax = _c4_setup_canvas(W, H, "C3 — Component Diagram: Hybrid Anti-Scam Engine")

    _c4_box(ax, 5.20, 7.95, 4.40, 0.92, HEX_NAVY, "#0B203F", "Web & API Backend", tech="Flask", title_sz=13.8, tech_sz=10.4)

    bx, by, bw, bh = 0.65, 0.88, 13.50, 6.22
    _c4_card(ax, bx, by, bw, bh, HEX_BG, "#94A3B8", lw=1.4, ls="--", rounding=0.20, zorder=2)
    ax.text(bx + 0.28, by + 0.22, "Hybrid Anti-Scam Engine", color=HEX_MUTED, fontsize=10.8, fontweight="bold", ha="left", va="center", zorder=3)

    _c4_arrow(ax, (7.40, 7.91), (7.40, 6.79), "Passes text [Python]", label_pos=(7.40, 7.50), fontsize=10.6, bg_color="#FFFFFF")

    norm_x, norm_y, norm_w, norm_h = 4.70, 5.68, 5.40, 1.06
    _c4_box(ax, norm_x, norm_y, norm_w, norm_h, HEX_BLUE, "#1D4ED8", "Text Normalizer", subtitle="Anti-evasion & Unicode cleaning", title_sz=14.6, sub_sz=11.0)

    col_w, col_h, col_y = 2.96, 1.24, 3.55
    xs = [1.00, 4.28, 7.56, 10.84]
    cxs = [x + col_w / 2.0 for x in xs]
    analyzers = [
        (HEX_BLUE, "#1D4ED8", "Domain Detector", "Fake URLs & brands"),
        (HEX_BLUE, "#1D4ED8", "Safe-Context Guard", "Legitimate OTP filter"),
        (HEX_BLUE, "#1D4ED8", "Behavioral Rules", "Scam tactics & types"),
        (HEX_TEAL, "#155E75", "ML Classifier", "TF-IDF + LinearSVC"),
    ]
    for x0, (fc, ec, title, sub) in zip(xs, analyzers):
        _c4_box(ax, x0, col_y, col_w, col_h, fc, ec, title, subtitle=sub, title_sz=13.2, sub_sz=10.4)

    bus_top_y = 5.20
    ax.plot([7.40, 7.40], [norm_y, bus_top_y], color=HEX_MUTED, linewidth=1.8, zorder=6)
    ax.plot([cxs[0], cxs[-1]], [bus_top_y, bus_top_y], color=HEX_MUTED, linewidth=1.8, zorder=6)
    for cx in cxs:
        _c4_arrow(ax, (cx, bus_top_y), (cx, col_y + col_h + 0.04))

    agg_x, agg_y, agg_w, agg_h = 4.70, 1.48, 5.40, 1.06
    _c4_box(ax, agg_x, agg_y, agg_w, agg_h, HEX_BLUE, "#1D4ED8", "Decision Aggregator", subtitle="Risk score, level & explanation", title_sz=14.6, sub_sz=11.0)

    bus_bot_y = 3.04
    for cx in cxs:
        ax.plot([cx, cx], [col_y, bus_bot_y], color=HEX_MUTED, linewidth=1.8, zorder=6)
    ax.plot([cxs[0], cxs[-1]], [bus_bot_y, bus_bot_y], color=HEX_MUTED, linewidth=1.8, zorder=6)
    _c4_arrow(ax, (7.40, bus_bot_y), (7.40, agg_y + agg_h + 0.04))

    _c4_legend(
        ax,
        W,
        0.22,
        [
            ("box", HEX_NAVY, "#0B203F", "External"),
            ("box", HEX_BLUE, "#1D4ED8", "Engine Component"),
            ("box", HEX_TEAL, "#155E75", "ML Classifier"),
        ],
    )
    out_path = ASSETS_DIR / "C3_Component_Engine.png"
    fig.savefig(out_path, dpi=300, bbox_inches="tight", pad_inches=0.14, facecolor="#FFFFFF")
    plt.close(fig)
    print(f"[OK] Generated {out_path.name} ({out_path.stat().st_size:,} bytes)")
    return out_path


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
    synced["C2_Container_HTTP.png"] = build_slide_c2_diagram()
    synced["C3_Component_Engine.png"] = build_slide_c3_diagram()
    return synced


# ==========================================================================
# 2. GENERATE 300 DPI BENCHMARK CHART (TABLE 3.5 + WILSON 95% CI SUBTITLE)
# ==========================================================================
def build_final_benchmark_chart() -> Path:
    test_c_labels = ["Hybrid v1", "ML v2 Only", "Anti-Evasion v2.2"]
    test_c_prec = [59.46, 100.00, 100.00]
    test_c_rec = [62.86, 80.00, 94.29]
    test_c_f1 = [61.11, 88.89, 97.06]

    test_v2_labels = ["Hybrid v1", "Hybrid v2 (OR)", "Anti-Evasion v2.2"]
    test_v2_prec = [24.28, 48.06, 90.74]
    test_v2_rec = [65.05, 96.12, 95.15]
    test_v2_f1 = [35.36, 64.08, 92.89]

    test_b_vals = [99.19, 84.25, 91.11]  # Prec, Rec, F1 (only 1 FP / 32 normal)

    fig = plt.figure(figsize=(8.6, 7.9), dpi=300)
    fig.patch.set_facecolor("#FFFFFF")
    gs = GridSpec(3, 1, height_ratios=[1.0, 1.0, 1.06], hspace=0.56, top=0.89, bottom=0.05, left=0.09, right=0.98)

    bar_w = 0.24

    def fmt1(v: float) -> str:
        return f"{Decimal(str(v)).quantize(Decimal('0.1'), rounding=ROUND_HALF_UP)}%"

    def style_ax(ax, title: str, title_color: str = HEX_NAVY, pad: float = 10):
        ax.set_facecolor("#FFFFFF")
        ax.set_title(title, fontsize=12.2, fontweight="bold", color=title_color, pad=pad, loc="left")
        ax.set_ylim(0, 120)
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
                    h + 2.4,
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
        "1. TEST_C (n = 50, iter.)  ·  v2.2: 0 FP · 1.62 ms",
    )

    # Panel 2: test_v2 (n=384, iterative)
    ax2 = fig.add_subplot(gs[1])
    plot_grouped(
        ax2,
        test_v2_labels,
        test_v2_prec,
        test_v2_rec,
        test_v2_f1,
        "2. test_v2 (n = 384, iter.)  ·  v2.2: 10 FP / 5 FN · 1.75 ms",
    )

    # Panel 3: TEST_B (n=178, Untouched BLIND Holdout) + Clean Wilson 95% CI Subtitle
    ax3 = fig.add_subplot(gs[2])
    bx = np.array([0.0, 0.95, 1.90])
    b_colors = [HEX_NAVY, HEX_BLUE, HEX_GOLD]
    b_labels = ["Precision", "Recall", "F1-score"]
    bars_b = ax3.bar(bx, test_b_vals, width=0.56, color=b_colors, edgecolor="none", zorder=3)
    for idx_b, bar in enumerate(bars_b):
        h = bar.get_height()
        ax3.text(
            bar.get_x() + bar.get_width() / 2.0,
            h + 2.6,
            fmt1(h),
            ha="center",
            va="bottom",
            fontsize=11.0,
            fontweight="bold",
            color=HEX_NAVY if idx_b in (0, 2) else HEX_BLUE,
        )

    style_ax(
        ax3,
        "3. TEST_B (n = 178, BLIND Holdout)  ·  Frozen Anti-Evasion v2.2",
        title_color="#9A4A05",
        pad=20,
    )
    ax3.text(
        0.0,
        1.035,
        "95% Wilson CI: Prec [95.6–99.9%] · Rec [77.5–89.3%] · Spec 96.9% [84.3–99.5%]",
        transform=ax3.transAxes,
        ha="left",
        va="bottom",
        fontsize=9.5,
        fontweight="semibold",
        color=HEX_MUTED,
    )
    ax3.set_facecolor("#FFFDF7")
    ax3.set_xlim(-0.55, 4.35)
    ax3.set_xticks(bx)
    ax3.set_xticklabels(b_labels, fontsize=10.8, fontweight="bold", color=HEX_DARK)

    # Right-side callout summary box inside Panel 3
    card = FancyBboxPatch(
        (2.48, 12),
        1.78,
        94,
        boxstyle="round,pad=0.0,rounding_size=0.08",
        facecolor=HEX_GOLD_BG,
        edgecolor=HEX_GOLD,
        linewidth=1.8,
        zorder=4,
    )
    ax3.add_patch(card)
    ax3.text(3.37, 89, "BLIND HOLDOUT", ha="center", va="center", fontsize=9.8, fontweight="bold", color="#9A4A05", zorder=5)
    ax3.text(3.37, 67, "1 FP / 32 normal", ha="center", va="center", fontsize=10.8, fontweight="bold", color=HEX_NAVY, zorder=5)
    ax3.text(3.37, 46, "123 TP · 31 TN · 23 FN", ha="center", va="center", fontsize=9.6, fontweight="semibold", color=HEX_DARK, zorder=5)
    ax3.text(3.37, 25, "Avg Latency: 2.18 ms", ha="center", va="center", fontsize=9.6, fontweight="semibold", color=HEX_MUTED, zorder=5)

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
# 3. EXECUTIVE MINIMALIST PPTX HELPERS (16:9, CLEAN WHITESPACE >= 35%)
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
    radius: float = 0.08,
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
    line_spacing: float = 1.18,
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


def add_pill_label(
    slide,
    x: float,
    y: float,
    w: float,
    h: float,
    text: str,
    fill_rgb: RGBColor,
    text_rgb: RGBColor,
    line_rgb: RGBColor | None = None,
    size_pt: float = 16.0,
    bold: bool = True,
    radius: float = 0.22,
):
    pill = add_rect(slide, x, y, w, h, fill_rgb, line_rgb=line_rgb, line_pt=1.0, rounded=True, radius=radius)
    tf = pill.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = Inches(0.08)
    tf.margin_right = Inches(0.08)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = text
    r.font.name = FONT_NAME
    r.font.size = Pt(size_pt)
    r.font.bold = bold
    r.font.color.rgb = text_rgb
    return pill


def add_bullets_plain(
    slide,
    x: float,
    y: float,
    w: float,
    h: float,
    items: list[str],
    size_pt: float = 20.5,
    space_after_pt: float = 16.0,
    line_spacing: float = 1.22,
    bullet_color: RGBColor = C_GOLD,
):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    tf.margin_top = Inches(0.04)
    tf.margin_bottom = Inches(0.04)
    for idx, item in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after_pt if idx < len(items) - 1 else 0)
        p.line_spacing = line_spacing
        r_dot = p.add_run()
        r_dot.text = "▸ "
        r_dot.font.name = FONT_NAME
        r_dot.font.size = Pt(size_pt)
        r_dot.font.bold = True
        r_dot.font.color.rgb = bullet_color
        r_txt = p.add_run()
        r_txt.text = item
        r_txt.font.name = FONT_NAME
        r_txt.font.size = Pt(size_pt)
        r_txt.font.bold = False
        r_txt.font.color.rgb = C_DARK
    return tb


def add_header_footer(
    slide,
    title: str,
    tag: str,
    page_label: str,
    title_size_pt: float = 31.0,
):
    set_slide_bg(slide, C_BG)
    # Clean top thin Navy + Gold accent bar
    add_rect(slide, 0, 0, 13.333, 0.09, C_NAVY)
    add_rect(slide, 0, 0.09, 2.35, 0.05, C_GOLD)

    # Spacious white header band
    add_rect(slide, 0, 0.14, 13.333, 1.04, C_WHITE)
    add_rect(slide, 0, 1.18, 13.333, 0.02, C_BORDER)

    add_textbox(
        slide,
        0.58,
        0.24,
        9.75,
        0.84,
        title,
        size_pt=title_size_pt,
        bold=True,
        color=C_NAVY,
        valign=MSO_ANCHOR.MIDDLE,
    )

    add_pill_label(
        slide,
        10.50,
        0.40,
        2.25,
        0.52,
        tag,
        fill_rgb=C_BLUE_BG,
        text_rgb=C_NAVY,
        line_rgb=C_BORDER,
        size_pt=16.0,
        bold=True,
    )

    # Minimal consistent footer
    add_rect(slide, 0.58, 6.99, 12.17, 0.015, C_BORDER)
    add_textbox(slide, 0.58, 7.05, 9.85, 0.34, FOOTER_TEXT, size_pt=12.5, color=C_MUTED)
    add_textbox(
        slide,
        10.70,
        7.05,
        2.05,
        0.34,
        page_label,
        size_pt=13.0,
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
# 4. BUILD 14-SLIDE EXECUTIVE MINIMALIST PRESENTATION (13 MAIN + SLIDE 14 ERD)
# ==========================================================================
def build_pptx(diagrams: dict[str, Path], chart_png: Path) -> Path:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # ------------------------------------------------------------------
    # SLIDE 1 — TITLE SLIDE (0:00 – 0:25 | 25s)
    # ------------------------------------------------------------------
    s1 = prs.slides.add_slide(blank)
    set_slide_bg(s1, C_NAVY)
    add_rect(s1, 0, 0, 0.34, 7.5, C_GOLD)
    add_rect(s1, 0.34, 5.56, 12.993, 0.035, C_GOLD)

    if not HUTECH_LOGO.exists():
        raise FileNotFoundError(f"Missing HUTECH logo: {HUTECH_LOGO}")
    logo_card_w, logo_card_h = 2.86, 0.92
    logo_card_x = 0.34 + (13.333 - 0.34 - logo_card_w) / 2.0
    logo_card_y = 0.30
    add_rect(
        s1,
        logo_card_x,
        logo_card_y,
        logo_card_w,
        logo_card_h,
        C_WHITE,
        line_rgb=RGBColor(0xE2, 0xE8, 0xF0),
        line_pt=1.0,
        rounded=True,
        radius=0.14,
    )
    add_picture_fitted(
        s1,
        HUTECH_LOGO,
        logo_card_x + 0.14,
        logo_card_y + 0.08,
        logo_card_w - 0.28,
        logo_card_h - 0.16,
    )

    add_textbox(
        s1,
        0.95,
        1.38,
        11.77,
        0.42,
        "HO CHI MINH CITY UNIVERSITY OF TECHNOLOGY (HUTECH)",
        size_pt=15.5,
        bold=True,
        color=RGBColor(0xFD, 0xE6, 0x8A),
        align=PP_ALIGN.CENTER,
    )
    add_pill_label(
        s1,
        0.95,
        1.94,
        5.55,
        0.46,
        "2-Hour Scam Panic → ~2 ms Local Verdict",
        fill_rgb=RGBColor(0x2B, 0x36, 0x4E),
        text_rgb=RGBColor(0xFD, 0xE6, 0x8A),
        line_rgb=C_GOLD,
        size_pt=15.0,
        bold=True,
        radius=0.22,
    )
    add_textbox(s1, 0.95, 2.52, 11.6, 0.92, "ANTI-SCAM ASSISTANT", size_pt=44, bold=True, color=C_WHITE)
    add_textbox(
        s1,
        0.95,
        3.50,
        11.80,
        0.64,
        "Self-Hostable Vietnamese Scam Detection · Zero-Cloud Privacy · Verified Phone Lookup",
        size_pt=18.2,
        bold=True,
        color=RGBColor(0xDB, 0xEA, 0xFE),
        line_spacing=1.2,
    )
    add_pill_label(
        s1,
        0.95,
        4.36,
        7.50,
        0.56,
        "Major: Information Technology  ·  Specialized Project (CMP436)",
        fill_rgb=RGBColor(0x1E, 0x40, 0xAF),
        text_rgb=C_WHITE,
        line_rgb=RGBColor(0x60, 0xA5, 0xFA),
        size_pt=16.5,
        bold=True,
        radius=0.18,
    )
    add_textbox(
        s1,
        0.95,
        5.84,
        6.20,
        1.08,
        "Le Truong Khoi (2380614604 · 23DTHQA3)\nHUTECH · CMP436 · 2026",
        size_pt=20.0,
        bold=True,
        color=C_WHITE,
        line_spacing=1.32,
    )
    add_textbox(
        s1,
        7.00,
        5.84,
        5.70,
        1.08,
        "Supervisor: Dr. Nguyen Quang Trung\nFinal Defense · 7 Minutes + 3 Minutes Q&A",
        size_pt=20.0,
        color=RGBColor(0xE2, 0xE8, 0xF0),
        align=PP_ALIGN.RIGHT,
        line_spacing=1.32,
    )
    set_notes(
        s1,
        "[0:00 – 0:35 | 35s — 2-Hour Scam Panic Hook]\n"
        "Imagine a family member suddenly receiving a fake police or bank SMS threatening to lock their account and pressuring them to click an unfamiliar link within 2 hours. "
        "In panic, people ask friends, Google it, or paste it onto unknown websites—wasting time and risking sensitive data leaks. "
        "I am Le Truong Khoi (23DTHQA3), supervised by Dr. Nguyen Quang Trung. Anti-Scam Assistant checks Vietnamese scam messages in around 2 ms, explains tactics, "
        "never sends data to external AI or stores raw check text, and warns only on admin-verified phone numbers.",
    )

    # ------------------------------------------------------------------
    # SLIDE 2 — PROBLEM & PAIN POINTS (0:25 – 0:55 | 30s)
    # ------------------------------------------------------------------
    s2 = prs.slides.add_slide(blank)
    add_header_footer(
        s2,
        "18,900B VND Lost — Static Filters Miss Evasion & Cloud AI Leaks SMS",
        "01 · Problem",
        "2 / 13",
        title_size_pt=23.5,
    )

    kpis = [
        ("18,900B VND", "2024 VN scam losses (NCA)", C_NAVY),
        ("62.08%", "Bank / police impersonation", C_GOLD),
        ("1 in 220", "Smartphone users hit", C_BLUE),
    ]
    for idx, (val, desc, bar_col) in enumerate(kpis):
        kx = 0.58 + idx * 4.16
        add_rect(s2, kx, 1.48, 3.85, 1.72, C_WHITE, line_rgb=C_BORDER, line_pt=1.2, rounded=True)
        add_rect(s2, kx, 1.48, 3.85, 0.12, bar_col)
        add_textbox(s2, kx + 0.12, 1.74, 3.61, 0.68, val, size_pt=36, bold=True, color=C_NAVY, align=PP_ALIGN.CENTER)
        add_textbox(s2, kx + 0.12, 2.50, 3.61, 0.52, desc, size_pt=18, color=C_MUTED, align=PP_ALIGN.CENTER)

    pains = [
        ("01 · Filter Evasion", "Split O.T.P, kh0a & bare domains bypass rules.", C_NAVY),
        ("02 · 3rd-Party Cloud AI", "Pasting bank SMS sends raw text off-premise.", C_GOLD),
        ("03 · Unmoderated Lists", "Crowd phone reports risk false defamation.", C_BLUE),
    ]
    for idx, (head, desc, bar_col) in enumerate(pains):
        px = 0.58 + idx * 4.16
        add_rect(s2, px, 3.62, 3.85, 2.88, C_WHITE, line_rgb=C_BORDER, line_pt=1.2, rounded=True)
        add_rect(s2, px, 3.62, 0.12, 2.88, bar_col)
        add_textbox(s2, px + 0.30, 3.92, 3.35, 0.58, head, size_pt=21.5, bold=True, color=C_NAVY)
        add_textbox(s2, px + 0.30, 4.64, 3.35, 1.55, desc, size_pt=20.5, color=C_DARK, line_spacing=1.28)

    set_notes(
        s2,
        "[0:35 – 1:00 | 25s]\n"
        "That 2-hour panic scenario is far from rare—per the 2024 NCA survey, online scams caused VND 18,900 billion in losses, hit 1 in 220 smartphone users, "
        "and over 62% impersonated banks or police. Three bottlenecks persist: split O.T.P, kh0a, and bare domains bypass static filters; "
        "pasting bank SMS onto third-party web/AI services risks leaks; and unmoderated phone lists risk false defamation.",
    )

    # ------------------------------------------------------------------
    # SLIDE 3 — EXISTING SOLUTIONS VS. OUR GAP (0:55 – 1:25 | 30s)
    # Colorblind-safe: Navy/Blue checks + Muted Slate crosses (ZERO red-green clash!)
    # ------------------------------------------------------------------
    s3 = prs.slides.add_slide(blank)
    add_header_footer(
        s3,
        "Existing Tools Excel Narrowly Yet Miss Self-Hosted Vietnamese NLP",
        "02 · Gap",
        "3 / 13",
        title_size_pt=24.0,
    )

    tbl_shape = s3.shapes.add_table(5, 5, Inches(0.58), Inches(1.54), Inches(12.17), Inches(4.15))
    tbl = tbl_shape.table
    col_ws = [2.62, 2.85, 2.15, 2.30, 2.25]
    for ci, cw in enumerate(col_ws):
        tbl.columns[ci].width = Inches(cw)

    headers = ["Solution", "Strength", "VN Evasion", "Zero-Cloud", "Moderated DB"]
    matrix_rows = [
        ["Zalo / Messenger", "Built-in chat alerts", "✗", "✗ (Cloud)", "✗"],
        ["ChongLuaDao", "Verified URL database", "✗ (URL only)", "✓ (Public)", "✓ (URLs)"],
        ["Truecaller", "Crowd caller ID", "✗ (Calls)", "✗ (Contacts)", "✗ (Crowd)"],
        ["Anti-Scam Assistant", "Hybrid XAI + /admin", "✓ (v2.2)", "✓ (Self-Hosted)", "✓ (HMAC)"],
    ]

    for ci, h_txt in enumerate(headers):
        cell = tbl.cell(0, ci)
        cell.fill.solid()
        cell.fill.fore_color.rgb = C_NAVY
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT if ci in (0, 1) else PP_ALIGN.CENTER
        r = p.add_run()
        r.text = h_txt
        r.font.name = FONT_NAME
        r.font.size = Pt(18.0)
        r.font.bold = True
        r.font.color.rgb = C_WHITE

    for ri, row_vals in enumerate(matrix_rows, start=1):
        is_ours = ri == 4
        bg = C_GOLD_BG if is_ours else (C_SOFT_ROW if ri % 2 == 0 else C_WHITE)
        for ci, val in enumerate(row_vals):
            cell = tbl.cell(ri, ci)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if ci in (0, 1) else PP_ALIGN.CENTER
            r = p.add_run()
            r.text = val
            r.font.name = FONT_NAME
            r.font.size = Pt(19.0 if is_ours else 18.0)
            r.font.bold = is_ours or ci == 0 or val.startswith("✓")
            if ci == 0:
                r.font.color.rgb = C_NAVY
            elif ci == 1:
                r.font.color.rgb = C_NAVY if is_ours else C_DARK
            elif val.startswith("✓"):
                r.font.color.rgb = C_NAVY if is_ours else C_BLUE
            else:
                r.font.color.rgb = C_MUTED

    add_pill_label(
        s3,
        0.58,
        6.02,
        12.17,
        0.64,
        "Gap: Channel-agnostic, self-hostable Vietnamese NLP with tactic XAI & verified HMAC lookup.",
        fill_rgb=C_BLUE_BG,
        text_rgb=C_NAVY,
        line_rgb=C_BLUE,
        size_pt=17.5,
        bold=True,
        radius=0.18,
    )
    set_notes(
        s3,
        "[1:00 – 1:25 | 25s]\n"
        "Existing solutions each excel in a narrow scope: Zalo & Messenger provide built-in chat alerts yet remain closed; "
        "ChongLuaDao excels at verified URLs yet lacks obfuscated Vietnamese text NLP; Truecaller provides crowd caller ID without moderation. "
        "Anti-Scam Assistant bridges this gap with self-hostable Vietnamese NLP, tactic XAI, and verified HMAC phone lookup.",
    )

    # ------------------------------------------------------------------
    # SLIDE 4 — PROPOSED SOLUTION: 3 VERIFIABLE PILLARS (1:25 – 1:55 | 30s)
    # ------------------------------------------------------------------
    s4 = prs.slides.add_slide(blank)
    add_header_footer(
        s4,
        "Trust Architecture, Not Promises: 3 Verifiable Security Pillars",
        "03 · Solution",
        "4 / 13",
        title_size_pt=25.5,
    )

    pillars = [
        (
            "Pillar 1 · Hybrid Engine v2.2",
            C_NAVY,
            [
                "Anti-evasion normalizer",
                "4 behavioral clusters + ML v2",
                "Explainable domains & tactics",
            ],
        ),
        (
            "Pillar 2 · Inspect-and-Forget",
            C_BLUE,
            [
                "0 cloud AI calls (<15 MB CPU)",
                "Drop check text after ~2 ms",
                "Keyed HMAC-SHA256 & <PHONE>",
            ],
        ),
        (
            "Pillar 3 · Moderated Alerts",
            C_TEAL,
            [
                "HMAC dup guard (409)",
                "/admin CSRF review (403)",
                "Approved-only phone alerts",
            ],
        ),
    ]
    for idx, (head, hcol, blts) in enumerate(pillars):
        cx = 0.58 + idx * 4.16
        add_rect(s4, cx, 1.56, 3.85, 5.04, C_WHITE, line_rgb=C_BORDER, line_pt=1.3, rounded=True)
        add_rect(s4, cx, 1.56, 3.85, 0.86, hcol)
        add_textbox(
            s4,
            cx + 0.14,
            1.64,
            3.57,
            0.70,
            head,
            size_pt=20.5,
            bold=True,
            color=C_WHITE,
            align=PP_ALIGN.CENTER,
            valign=MSO_ANCHOR.MIDDLE,
        )
        add_bullets_plain(s4, cx + 0.22, 2.74, 3.42, 3.55, blts, size_pt=20.5, space_after_pt=24.0, line_spacing=1.24)

    set_notes(
        s4,
        "[1:25 – 1:55 | 30s]\n"
        "Rather than locking into a browser extension or Telegram Bot tied to one platform (Week 0 outline), we chose a channel-agnostic Web App so users can paste messages from any channel, "
        "backed by three verifiable pillars: (1) Hybrid Engine v2.2 normalizes evasion and explains domains & tactics; "
        "(2) Inspect-and-Forget runs locally with 0 external AI calls (<15 MB CPU), drops raw check text after ~2 ms, and persists only keyed HMAC-SHA256 & <PHONE>; "
        "(3) Moderated Alerts combine HTTP 409 deduplication with /admin CSRF (403) review.",
    )

    # ------------------------------------------------------------------
    # SLIDE 5 (⭐) — SYSTEM USE CASES (1:55 – 2:10 | 15s)
    # ------------------------------------------------------------------
    s5 = prs.slides.add_slide(blank)
    add_header_footer(
        s5,
        "Use Case: 2 Actors, 8 Functions — 4 Gold Flows Anchor Our Demo",
        "⭐ Use Case",
        "5 / 13",
        title_size_pt=25.0,
    )
    add_rect(s5, 0.58, 1.38, 12.17, 4.92, C_WHITE, line_rgb=C_BORDER, line_pt=1.2, rounded=True)
    add_picture_fitted(s5, diagrams["UseCase_Final.png"], 0.72, 1.46, 11.89, 4.76)
    add_pill_label(
        s5,
        0.58,
        6.40,
        12.17,
        0.46,
        "2 actors · 8 implemented use cases · 4 gold-bordered flows demonstrated live",
        fill_rgb=C_GOLD_BG,
        text_rgb=C_NAVY,
        line_rgb=C_GOLD,
        size_pt=16.5,
        bold=True,
    )
    set_notes(
        s5,
        "[1:55 – 2:10 | 15s]\n"
        "Figure 3.1 maps 2 actors and 8 implemented use cases. The 4 gold-bordered ovals anchor our closed-loop Live Demo.",
    )

    # ------------------------------------------------------------------
    # SLIDE 6 (⭐) — ARCHITECTURE C1: SYSTEM CONTEXT (2:10 – 2:25 | 15s)
    # ------------------------------------------------------------------
    s6 = prs.slides.add_slide(blank)
    add_header_footer(
        s6,
        "C1 Context: Offline Zero-Cloud Prototype, Ready to Self-Host",
        "⭐ C4 · C1",
        "6 / 13",
        title_size_pt=25.5,
    )
    add_rect(s6, 0.58, 1.38, 12.17, 4.92, C_WHITE, line_rgb=C_BORDER, line_pt=1.2, rounded=True)
    add_picture_fitted(s6, diagrams["C1_System_Context_HTTP.png"], 0.72, 1.46, 11.89, 4.76)
    add_pill_label(
        s6,
        0.58,
        6.40,
        12.17,
        0.46,
        "Runs locally at 127.0.0.1:5000 [HTTP] · Self-hostable by schools/banks behind Nginx HTTPS",
        fill_rgb=C_BLUE_BG,
        text_rgb=C_NAVY,
        line_rgb=C_BORDER,
        size_pt=16.5,
        bold=True,
    )
    set_notes(
        s6,
        "[2:10 – 2:25 | 15s]\n"
        "At C1, our prototype runs locally at 127.0.0.1:5000 over HTTP with zero external AI calls. "
        "In production, citizens do not install Python—schools, banks, and enterprises self-host it behind Nginx HTTPS or package it on-device.",
    )

    # ------------------------------------------------------------------
    # SLIDE 7 (⭐) — ARCHITECTURE C2: CONTAINER DIAGRAM (2:25 – 2:45 | 20s)
    # ------------------------------------------------------------------
    s7 = prs.slides.add_slide(blank)
    add_header_footer(
        s7,
        "C2 Container: 4 Flat Layers Keep Inference Around ~2 ms",
        "⭐ C4 · C2",
        "7 / 13",
        title_size_pt=24.0,
    )
    add_rect(s7, 0.58, 1.38, 12.17, 4.92, C_WHITE, line_rgb=C_BORDER, line_pt=1.2, rounded=True)
    add_picture_fitted(s7, diagrams["C2_Container_HTTP.png"], 0.72, 1.46, 11.89, 4.76)
    add_pill_label(
        s7,
        0.58,
        6.40,
        12.17,
        0.46,
        "4 flat containers · REST JSON/HTTP · Auth/CSRF & keyed HMAC · In-process Python (~2 ms) · Parameterized SQL",
        fill_rgb=C_BLUE_BG,
        text_rgb=C_NAVY,
        line_rgb=C_BORDER,
        size_pt=15.5,
        bold=True,
    )
    set_notes(
        s7,
        "[2:25 – 2:45 | 20s]\n"
        "At C2, four flat containers separate concerns cleanly with verb + [protocol] labels. "
        "Flask enforces auth, CSRF, and keyed HMAC, invokes the Hybrid Engine in-process in Python to keep inference around ~2 ms, "
        "and isolates PostgreSQL via parameterized SQL.",
    )

    # ------------------------------------------------------------------
    # SLIDE 8 (⭐) — ARCHITECTURE C3: HYBRID ENGINE (2:45 – 3:15 | 30s)
    # ------------------------------------------------------------------
    s8 = prs.slides.add_slide(blank)
    add_header_footer(
        s8,
        "C3 Engine: Normalizer + 4 Parallel Detectors in ~1.7–2.2 ms",
        "⭐ C4 · C3",
        "8 / 13",
        title_size_pt=23.5,
    )
    add_rect(s8, 0.58, 1.38, 12.17, 4.92, C_WHITE, line_rgb=C_BORDER, line_pt=1.2, rounded=True)
    add_picture_fitted(s8, diagrams["C3_Component_Engine.png"], 0.72, 1.46, 11.89, 4.76)
    add_pill_label(
        s8,
        0.58,
        6.40,
        12.17,
        0.46,
        "4 behavioral clusters + Safe-Context Guard (22-char lookbehind) + Calibrated ML v2 (@ 0.35) · ~1.7–2.2 ms CPU",
        fill_rgb=C_GOLD_BG,
        text_rgb=C_NAVY,
        line_rgb=C_GOLD,
        size_pt=15.5,
        bold=True,
    )
    set_notes(
        s8,
        "[2:45 – 3:15 | 30s — TECHNICAL HIGHLIGHT]\n"
        "Inside C3, Text Normalizer deobfuscates O.T.P and kh0a while preserving URL spans; four parallel detectors combine Vietnamese domain whitelisting, "
        "a 22-char negation Safe-Context Guard protecting genuine bank OTPs, 4 behavioral threat clusters, and Calibrated ML v2 (@ 0.35); "
        "Decision Aggregator returns explainable risk, domains, and advice in ~1.7–2.2 ms on CPU.",
    )

    # ------------------------------------------------------------------
    # SLIDE 9 — LIVE DEMO: FLOW BAR + 3 REAL SCENARIOS (3:15 – 5:25 | 2:10)
    # ------------------------------------------------------------------
    s9 = prs.slides.add_slide(blank)
    add_header_footer(
        s9,
        "Live Demo: 3 Real Scenarios From Message Scan to Verified Alert",
        "04 · Demo 2:10",
        "9 / 13",
        title_size_pt=25.0,
    )

    # Top horizontal 3-step flow diagram bar (point here before Alt+Tab!)
    add_rect(s9, 0.58, 1.40, 12.17, 0.88, C_NAVY, rounded=True, radius=0.14)
    flow_nodes = [
        (0.76, 3.10, "1. Scan 3 Messages"),
        (4.32, 3.45, "2. Mask <PHONE> & Block 409"),
        (8.23, 4.34, "3. Lookup 0 → CSRF Approve → Alert"),
    ]
    for fx, fw, ftxt in flow_nodes:
        add_pill_label(
            s9,
            fx,
            1.54,
            fw,
            0.60,
            ftxt,
            fill_rgb=RGBColor(0x1E, 0x3A, 0x6E),
            text_rgb=C_WHITE,
            line_rgb=C_GOLD,
            size_pt=15.5,
            bold=True,
            radius=0.18,
        )
    add_textbox(s9, 3.86, 1.54, 0.46, 0.60, "▶", size_pt=18, bold=True, color=C_GOLD, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    add_textbox(s9, 7.77, 1.54, 0.46, 0.60, "▶", size_pt=18, bold=True, color=C_GOLD, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

    # 3 Contrasting Real-World Scenario Cards
    demo_cards = [
        (
            "01",
            "3-Case Scan (~45s)",
            "Real OTP (SAFE 10/100) → VNeID bare domain & O.T.P/kh0a evasion (DANGER + XAI).",
            "Feature #1 · Analyze Scam Message",
        ),
        (
            "02",
            "Privacy Report (~30s)",
            "Submit phone → <PHONE> mask (201 pending) → Repeat submit blocked (409).",
            "Feature #2 · Anonymized Reporting",
        ),
        (
            "03",
            "Anti-Defamation & Lookup (~55s)",
            "Lookup 0974 815 293 (0 alerts) → /admin CSRF Approve → Re-lookup (1 Verified Banking alert).",
            "Feature #3 · Moderation & HMAC Lookup",
        ),
    ]
    for idx, (num, title, desc, tag) in enumerate(demo_cards):
        cx = 0.58 + idx * 4.16
        add_rect(s9, cx, 2.52, 3.85, 3.64, C_WHITE, line_rgb=C_GOLD, line_pt=2.0, rounded=True)
        add_pill_label(s9, cx + 0.22, 2.72, 0.72, 0.46, num, fill_rgb=C_GOLD, text_rgb=C_NAVY, size_pt=17.0, bold=True)
        add_textbox(
            s9,
            cx + 1.04,
            2.66,
            2.66,
            0.58,
            title,
            size_pt=18.5,
            bold=True,
            color=C_NAVY,
            valign=MSO_ANCHOR.MIDDLE,
        )
        add_textbox(s9, cx + 0.22, 3.38, 3.41, 2.02, desc, size_pt=18.5, color=C_DARK, line_spacing=1.28)
        add_rect(s9, cx + 0.22, 5.50, 3.41, 0.015, C_BORDER)
        add_textbox(s9, cx + 0.22, 5.58, 3.41, 0.44, tag, size_pt=14.5, bold=True, color=C_BLUE)

    add_pill_label(
        s9,
        0.58,
        6.34,
        12.17,
        0.50,
        "Demo Protocol: Point at flow bar first · Narrate while clicking · Zoom with Win + '+' · Cut off at 01:35 left",
        fill_rgb=C_GOLD_BG,
        text_rgb=C_NAVY,
        line_rgb=C_GOLD,
        size_pt=15.5,
        bold=True,
    )
    set_notes(
        s9,
        "[3:15 – 5:25 | 2:10 LIVE DEMO — HARD STOP AT 01:35 REMAINING]\n"
        "Point at the top 3-step flow bar BEFORE Alt+Tab to pre-opened projector browser (127.0.0.1:5000 & /admin). Narrate while clicking; zoom with Win + '+'.\n"
        "- Scenario 1 (~45s): Genuine OTP -> SAFE (10/100); Police VNeID + bare domain vneid-xacminh.xyz -> DANGER + XAI; split O.T.P/kh0a -> DANGER.\n"
        "- Scenario 2 (~30s): Submit phone -> HTTP 201, <PHONE> mask, pending; repeat submit -> blocked HTTP 409 via keyed HMAC.\n"
        "- Scenario 3 (~55s): Look up 0974 815 293 while pending -> 0 alerts -> switch to /admin (X-CSRF-Token) Approve BIDV -> re-lookup -> 1 Verified Banking alert.",
    )

    # ------------------------------------------------------------------
    # SLIDE 10 — STACK, OWNERSHIP & 3 OWASP LAYERS (5:25 – 5:50 | 25s)
    # ------------------------------------------------------------------
    s10 = prs.slides.add_slide(blank)
    add_header_footer(
        s10,
        "Lightweight Stack & 3 OWASP Layers Protect Privacy and /admin",
        "05 · Security",
        "10 / 13",
        title_size_pt=25.0,
    )

    stack_rationale = [
        ("Flask", "Clean REST API"),
        ("LinearSVC + TF-IDF", "~2 ms CPU · <15 MB"),
        ("PostgreSQL", "FK & %s SQL"),
        ("Vanilla JS", "Zero bloat"),
    ]
    for idx, (tool, why) in enumerate(stack_rationale):
        px = 0.58 + idx * 3.11
        add_rect(s10, px, 1.38, 2.86, 0.78, C_BLUE_BG, line_rgb=C_BORDER, line_pt=1.2, rounded=True, radius=0.16)
        add_textbox(s10, px + 0.08, 1.44, 2.70, 0.34, tool, size_pt=16.5, bold=True, color=C_NAVY, align=PP_ALIGN.CENTER)
        add_textbox(s10, px + 0.08, 1.78, 2.70, 0.32, why, size_pt=14.0, color=C_MUTED, align=PP_ALIGN.CENTER)

    owasp_cols = [
        (
            "1 · Data Privacy",
            C_NAVY,
            [
                "Keyed HMAC-SHA256 (text & phone)",
                "Auto <PHONE> mask",
                ".env isolated keys",
            ],
        ),
        (
            "2 · /admin Auth & CSRF",
            C_BLUE,
            [
                "Werkzeug salted hash",
                "HttpOnly / SameSite=Lax",
                "X-CSRF-Token (403)",
            ],
        ),
        (
            "3 · Abuse & Scope",
            C_GOLD,
            [
                "Parameterized SQL (%s)",
                "escapeHtml() XSS guard",
                "Rate (429) · Dup (409) · Stubs (501)",
            ],
        ),
    ]
    for idx, (head, top_col, blts) in enumerate(owasp_cols):
        cx = 0.58 + idx * 4.16
        add_rect(s10, cx, 2.34, 3.85, 3.68, C_WHITE, line_rgb=C_BORDER, line_pt=1.2, rounded=True)
        add_rect(s10, cx, 2.34, 3.85, 0.11, top_col)
        add_textbox(s10, cx + 0.22, 2.58, 3.41, 0.48, head, size_pt=21.0, bold=True, color=C_NAVY)
        add_bullets_plain(s10, cx + 0.22, 3.18, 3.41, 2.66, blts, size_pt=18.5, space_after_pt=16.0, line_spacing=1.22)

    add_pill_label(
        s10,
        0.58,
        6.22,
        12.17,
        0.58,
        "Platform used: Flask, Scikit-learn, PostgreSQL   |   Self-built: Anti-Evasion v2.2, Privacy HMAC, CSRF /admin, 24/24 Tests",
        fill_rgb=C_NAVY,
        text_rgb=RGBColor(0xFD, 0xE6, 0x8A),
        size_pt=15.0,
        bold=True,
        radius=0.16,
    )
    set_notes(
        s10,
        "[5:25 – 5:50 | 25s]\n"
        "We chose Flask, LinearSVC + TF-IDF (<15 MB, ~2 ms CPU), PostgreSQL, and Vanilla JS for lightweight performance. "
        "On that base, we self-built Anti-Evasion v2.2 and 3 OWASP layers: keyed HMAC-SHA256 + <PHONE> + .env isolation; "
        "Werkzeug salted auth + HttpOnly/Lax + X-CSRF-Token (403); and parameterized SQL, escapeHtml(), IP rate limits (429), dedup (409), and fail-closed 501 stubs.",
    )

    # ------------------------------------------------------------------
    # SLIDE 11 — EXPERIMENTAL RESULTS & BLIND HOLDOUT (5:50 – 6:15 | 25s)
    # Colorblind-safe KPI accents (Navy, Blue, Teal, Gold — NO green/red clash)
    # ------------------------------------------------------------------
    s11 = prs.slides.add_slide(blank)
    add_header_footer(
        s11,
        "99.2% Blind Precision (1 FP/32) · 24/24 Automated Tests Pass",
        "06 · Results",
        "11 / 13",
        title_size_pt=25.5,
    )

    left_kpis = [
        ("24 / 24 PASS", "test_full_system.py · incl. CSRF TC-24 & 6/6 anti-evasion", C_NAVY),
        ("97.1% F1", "TEST_C · n=50 · 0 FP · 1.62 ms CPU", C_BLUE),
        ("92.9% F1", "test_v2 · n=384 · 1.75 ms CPU", C_TEAL),
    ]
    for idx, (big, sub, accent) in enumerate(left_kpis):
        ky = 1.40 + idx * 1.11
        add_rect(s11, 0.58, ky, 5.56, 0.98, C_WHITE, line_rgb=C_BORDER, line_pt=1.2, rounded=True, radius=0.06)
        add_rect(s11, 0.58, ky, 0.14, 0.98, accent)
        add_textbox(s11, 0.84, ky + 0.04, 5.20, 0.50, big, size_pt=28.5, bold=True, color=C_NAVY)
        add_textbox(s11, 0.84, ky + 0.56, 5.20, 0.36, sub, size_pt=14.2 if idx == 0 else 15.5, color=C_MUTED)

    ky4 = 4.74
    add_rect(s11, 0.58, ky4, 5.56, 2.08, C_GOLD_BG, line_rgb=C_GOLD, line_pt=2.2, rounded=True, radius=0.05)
    add_rect(s11, 0.58, ky4, 0.14, 2.08, C_GOLD)
    add_textbox(s11, 0.84, ky4 + 0.08, 5.22, 0.52, "99.2% Prec · 91.1% F1", size_pt=27.5, bold=True, color=C_NAVY)
    add_textbox(
        s11,
        0.84,
        ky4 + 0.66,
        5.22,
        0.38,
        "TEST_B Blind · n=178 · 1 FP/32 normal · 2.18 ms",
        size_pt=15.5,
        bold=True,
        color=C_DARK,
    )
    add_textbox(
        s11,
        0.84,
        ky4 + 1.10,
        5.22,
        0.86,
        "95% Wilson CI: Prec [95.6–99.9%]\nSpec 96.9% [84.3–99.5%]",
        size_pt=15.5,
        color=C_GOLD_DARK,
        bold=True,
        line_spacing=1.22,
    )

    add_rect(s11, 6.32, 1.40, 6.43, 5.42, C_WHITE, line_rgb=C_BORDER, line_pt=1.2, rounded=True, radius=0.03)
    add_picture_fitted(s11, chart_png, 6.40, 1.46, 6.27, 5.30)

    set_notes(
        s11,
        "[5:50 – 6:15 | 25s]\n"
        "test_full_system.py passes 24/24 automated tests (incl. CSRF TC-24 & 6/6 anti-evasion). "
        "On untouched blind holdout TEST_B (n=178), frozen v2.2 achieves 99.2% Precision (1 FP / 32 normal), 91.1% F1 at 2.18 ms, "
        "with transparent 95% Wilson CIs (Prec 95.6–99.9%, Spec 96.9% [84.3–99.5%], Rec 84.3% [77.5–89.3%]). "
        "Iterative splits reach 97.1% F1 on TEST_C (0 FP, 1.62 ms) and 92.9% F1 on test_v2 (1.75 ms).",
    )

    # ------------------------------------------------------------------
    # SLIDE 12 — 4 HONEST LIMITATIONS -> PRODUCTION MILESTONES (6:15 – 6:40 | 25s)
    # ------------------------------------------------------------------
    s12 = prs.slides.add_slide(blank)
    add_header_footer(
        s12,
        "4 Honest Limitations Define Our Next Production Milestones",
        "07 · Roadmap",
        "12 / 13",
        title_size_pt=25.5,
    )

    add_pill_label(s12, 0.58, 1.44, 5.45, 0.50, "Current Limitations (Ch. 4.2)", fill_rgb=C_GOLD_BG, text_rgb=C_GOLD_DARK, line_rgb=C_GOLD, size_pt=17.5, bold=True)
    add_pill_label(s12, 6.86, 1.44, 5.89, 0.50, "Next Production Milestones (Ch. 4.3)", fill_rgb=C_NAVY, text_rgb=C_WHITE, size_pt=17.5, bold=True)

    pairs = [
        ("Small Blind Normal Set (n=32)", "Expand Blind Corpus & Hard Negatives"),
        ("Link-Free Blind Recall (84.3%)", "PhoBERT / Local LLM 2nd-Stage Verifier"),
        ("Local HTTP & In-Memory Limit", "On-Prem Nginx HTTPS · Key Rotation · Redis"),
        ("Manual Paste & HTTP 501 Routes", "Screenshot OCR + Sandboxed /scan-url & /scan-file"),
    ]
    for idx, (lim, road) in enumerate(pairs):
        ry = 2.18 + idx * 1.16
        add_rect(s12, 0.58, ry, 5.45, 0.94, C_WHITE, line_rgb=C_GOLD, line_pt=1.4, rounded=True)
        add_textbox(s12, 0.78, ry + 0.06, 5.05, 0.82, lim, size_pt=19.5, bold=True, color=C_DARK, valign=MSO_ANCHOR.MIDDLE)
        add_textbox(s12, 6.03, ry + 0.06, 0.83, 0.82, "→", size_pt=30, bold=True, color=C_BLUE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
        add_rect(s12, 6.86, ry, 5.89, 0.94, C_WHITE, line_rgb=C_BLUE, line_pt=1.4, rounded=True)
        add_textbox(s12, 7.08, ry + 0.06, 5.45, 0.82, road, size_pt=19.0, bold=True, color=C_NAVY, valign=MSO_ANCHOR.MIDDLE)

    set_notes(
        s12,
        "[6:15 – 6:40 | 25s]\n"
        "Four honest limitations map 1-to-1 to our production roadmap: expand beyond TEST_B's 32 normal samples with Hard Negatives; "
        "add a 2nd-stage PhoBERT or local LLM verifier for 84.3% link-free recall; deploy on-premise behind Nginx HTTPS with key rotation & Redis; "
        "and add screenshot OCR plus sandboxed /scan-url & /scan-file workers.",
    )

    # ------------------------------------------------------------------
    # SLIDE 13 — 3-PIECE CLOSING & Q&A ANCHOR (6:40 – 7:00 | 20s)
    # ------------------------------------------------------------------
    s13 = prs.slides.add_slide(blank)
    set_slide_bg(s13, C_NAVY)
    add_rect(s13, 0, 0, 0.34, 7.5, C_GOLD)

    add_textbox(
        s13,
        0.58,
        0.54,
        12.26,
        0.72,
        "THANK YOU & Q&A — Inspect Locally, Forget Raw Data",
        size_pt=28.0,
        bold=True,
        color=C_WHITE,
        align=PP_ALIGN.CENTER,
    )
    add_textbox(
        s13,
        0.70,
        1.28,
        12.10,
        0.48,
        "Questions, Technical Critique & Feedback Welcome",
        size_pt=19.5,
        color=RGBColor(0xFD, 0xE6, 0x8A),
        align=PP_ALIGN.CENTER,
    )

    pieces = [
        (
            "Delivered (Đã hoàn thành)",
            RGBColor(0x1E, 0x3A, 0x6E),
            RGBColor(0x60, 0xA5, 0xFA),
            C_WHITE,
            [
                "99.2% blind Prec (~2.18 ms)",
                "0 cloud calls, Keyed HMAC & CSRF",
                "24/24 PASS & 3 AWS Certs (100h)",
            ],
        ),
        (
            "Honest Limit (Còn yếu)",
            RGBColor(0x2B, 0x36, 0x4E),
            C_GOLD,
            RGBColor(0xFD, 0xE6, 0x8A),
            [
                "84.3% recall on link-free scams",
                "Small blind normal set (n=32)",
                "Local HTTP prototype",
            ],
        ),
        (
            "Next Step (Bước tiếp theo)",
            RGBColor(0x1E, 0x3A, 0x6E),
            RGBColor(0x60, 0xA5, 0xFA),
            C_WHITE,
            [
                "2nd-stage PhoBERT / local LLM",
                "On-prem Nginx HTTPS & Redis",
                "Screenshot OCR & sandbox",
            ],
        ),
    ]
    for idx, (head, bg_c, bd_c, hd_c, lines) in enumerate(pieces):
        px = 0.78 + idx * 4.02
        add_rect(s13, px, 2.02, 3.80, 3.68, bg_c, line_rgb=bd_c, line_pt=1.8, rounded=True)
        add_rect(s13, px, 2.02, 3.80, 0.12, bd_c)
        add_textbox(s13, px + 0.18, 2.26, 3.44, 0.50, head, size_pt=19.0, bold=True, color=hd_c)
        tb = s13.shapes.add_textbox(Inches(px + 0.18), Inches(2.90), Inches(3.44), Inches(2.60))
        tf = tb.text_frame
        tf.word_wrap = True
        for li, ln in enumerate(lines):
            p = tf.paragraphs[0] if li == 0 else tf.add_paragraph()
            p.space_after = Pt(14 if li < len(lines) - 1 else 0)
            p.line_spacing = 1.24
            r1 = p.add_run()
            r1.text = "▸ "
            r1.font.name = FONT_NAME
            r1.font.size = Pt(17.5)
            r1.font.bold = True
            r1.font.color.rgb = C_GOLD
            r2 = p.add_run()
            r2.text = ln
            r2.font.name = FONT_NAME
            r2.font.size = Pt(17.5)
            r2.font.color.rgb = RGBColor(0xE2, 0xE8, 0xF0)

    add_rect(s13, 0.78, 6.02, 11.84, 0.02, RGBColor(0x47, 0x55, 0x69))
    add_textbox(
        s13,
        0.78,
        6.16,
        6.80,
        0.96,
        "Le Truong Khoi (2380614604 · 23DTHQA3)\nSupervisor: Dr. Nguyen Quang Trung · HUTECH",
        size_pt=17.5,
        bold=True,
        color=C_WHITE,
        line_spacing=1.32,
    )
    add_textbox(
        s13,
        6.68,
        6.28,
        5.94,
        0.70,
        "github.com/truongkhoi29072005-lab/anti-scam-assistant",
        size_pt=14.2,
        bold=True,
        color=RGBColor(0xFD, 0xE6, 0x8A),
        align=PP_ALIGN.RIGHT,
        valign=MSO_ANCHOR.MIDDLE,
    )
    set_notes(
        s13,
        "[6:40 – 7:00 | 20s — 3-Piece Closing]\n"
        "Delivered: 99.2% blind precision (~2.18 ms), zero cloud AI calls, zero raw check text or raw phone numbers stored, 24/24 PASS & 3 AWS Certs (100h). "
        "Honest limit: 84.3% recall on link-free scams, small blind normal set (n=32), local HTTP prototype. "
        "Next step: 2nd-stage PhoBERT/local LLM, on-prem Nginx HTTPS & Redis, screenshot OCR & sandbox. Thank you and I welcome your questions!",
    )

    # ------------------------------------------------------------------
    # SLIDE 14 (APPENDIX Q&A) — POSTGRESQL DATABASE SCHEMA (ERD)
    # ------------------------------------------------------------------
    s14 = prs.slides.add_slide(blank)
    add_header_footer(
        s14,
        "Appendix ERD: 4 Normalized Tables Store Zero Raw Phone or Check Text",
        "Appendix · ERD",
        "Appendix · 14",
        title_size_pt=23.0,
    )
    add_rect(s14, 0.58, 1.38, 12.17, 4.92, C_WHITE, line_rgb=C_BORDER, line_pt=1.2, rounded=True)
    add_picture_fitted(s14, diagrams["ERD_Final.png"], 0.72, 1.46, 11.89, 4.76)
    add_pill_label(
        s14,
        0.58,
        6.40,
        12.17,
        0.46,
        "4 normalized PostgreSQL tables (anti_scam) · Keyed HMAC-SHA256 (text & phone) · <PHONE> masking",
        fill_rgb=C_BLUE_BG,
        text_rgb=C_NAVY,
        line_rgb=C_BORDER,
        size_pt=16.0,
        bold=True,
    )
    set_notes(
        s14,
        "[APPENDIX FOR Q&A — JUMP HERE IF ASKED ABOUT POSTGRESQL SCHEMA OR PRIVACY STORAGE]\n"
        "Figure 3.5 shows 4 normalized PostgreSQL tables (anti_scam): scam_categories (6 classes), checks (keyed HMAC-SHA256 text_hash — zero raw check text), "
        "reports (keyed HMAC-SHA256 text_hash for HTTP 409 dedup, <PHONE>-masked masked_text, indexed keyed HMAC-SHA256 phone_hmac — zero raw phone numbers), "
        "and admins (unique email + salted Werkzeug password_hash).",
    )

    # ------------------------------------------------------------------
    # SLIDE 15 (APPENDIX D) — DATA & ANTI-LEAKAGE
    # ------------------------------------------------------------------
    s15 = prs.slides.add_slide(blank)
    add_header_footer(
        s15,
        "Appendix Data: 7,099 → 3,057 Clean Samples With 0% Cross-Split Leakage",
        "Appendix · DATA",
        "Appendix · 15",
        title_size_pt=22.0,
    )

    # Left panel: Cleaning Funnel & Anti-Leakage
    add_rect(s15, 0.58, 1.38, 6.26, 5.44, C_WHITE, line_rgb=C_BORDER, line_pt=1.2, rounded=True)
    add_textbox(s15, 0.78, 1.48, 5.86, 0.42, "Cleaning Funnel & Anti-Leakage Protocol", size_pt=18.5, bold=True, color=C_NAVY)
    add_rect(s15, 0.78, 1.92, 5.86, 0.02, C_BORDER)

    add_rect(s15, 0.78, 2.04, 5.86, 0.78, C_BLUE_BG, line_rgb=C_BLUE, line_pt=1.1, rounded=True, radius=0.10)
    add_textbox(
        s15,
        0.92,
        2.08,
        5.58,
        0.70,
        "I/O: Raw VN SMS/Chat → Risk Level + Score + Tactic XAI\nMetrics: F1 + Precision/Specificity (imbalanced 21%–82% scam)",
        size_pt=12.2,
        bold=True,
        color=C_NAVY,
        valign=MSO_ANCHOR.MIDDLE,
        line_spacing=1.22,
    )

    funnel_cards = [
        ("1. dataset_v1 Audit: Caught <NUMBER> skew (0.00% TRAIN vs 56.23% TEST_D); dropped 4,479 Kaggle translated rows.", C_NAVY, C_BG, C_BORDER),
        ("2. Clean VN Corpus (7,099 → 3,057): Removed 15 promo/spam & 48 TEST_C overlaps · 0% synthetic · +0 news crawl.", C_BLUE, C_BG, C_BORDER),
        ("3. Casual Chat Balance: Added +500 short casual VN chats (train_v2 only) fixing TC-01 false alarms.", C_NAVY, C_BG, C_BORDER),
        ("Zero-Leakage: 0% overlap across all splits · Threshold 0.35 tuned solely on val_v2 (Val F1 = 96.52%), never touching test sets.", C_GOLD, C_GOLD_BG, C_GOLD),
    ]
    for idx, (ftxt, bar_c, fill_c, line_c) in enumerate(funnel_cards):
        fy = 2.94 + idx * 0.94
        add_rect(s15, 0.78, fy, 5.86, 0.84, fill_c, line_rgb=line_c, line_pt=1.1, rounded=True, radius=0.10)
        add_rect(s15, 0.78, fy, 0.11, 0.84, bar_c)
        add_textbox(s15, 0.98, fy + 0.04, 5.56, 0.76, ftxt, size_pt=13.2, bold=(idx == 3), color=C_NAVY if idx == 3 else C_DARK, valign=MSO_ANCHOR.MIDDLE, line_spacing=1.15)

    # Right panel: Verified Split Distribution Table
    add_rect(s15, 7.04, 1.38, 5.71, 5.44, C_WHITE, line_rgb=C_BORDER, line_pt=1.2, rounded=True)
    add_textbox(s15, 7.24, 1.48, 5.31, 0.42, "Verified Split Distribution (seed = 42)", size_pt=18.5, bold=True, color=C_NAVY)
    add_rect(s15, 7.24, 1.92, 5.31, 0.02, C_BORDER)

    d_tbl = s15.shapes.add_table(6, 4, Inches(7.24), Inches(2.08), Inches(5.31), Inches(3.86)).table
    for ci, cw in enumerate([1.32, 0.78, 1.24, 1.97]):
        d_tbl.columns[ci].width = Inches(cw)
    d_headers = ["Split", "Total", "Scam / Norm", "Role"]
    d_rows = [
        ["train_v2", "2,289", "480 / 1,809", "Train ML v2 (+500 casual)"],
        ["val_v2", "384", "103 / 281", "Tune 0.35 (Val F1 96.5%)"],
        ["test_v2", "384", "103 / 281", "Clean iterative eval"],
        ["TEST_C Real", "50", "35 / 15", "Real VN SMS (0 overlap)"],
        ["TEST_B Blind", "178", "146 / 32", "Untouched blind holdout"],
    ]
    for ci, htxt in enumerate(d_headers):
        cell = d_tbl.cell(0, ci)
        cell.fill.solid()
        cell.fill.fore_color.rgb = C_NAVY
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT if ci in (0, 3) else PP_ALIGN.CENTER
        r = p.add_run()
        r.text = htxt
        r.font.name = FONT_NAME
        r.font.size = Pt(13.0)
        r.font.bold = True
        r.font.color.rgb = C_WHITE
    for ri, rvals in enumerate(d_rows, start=1):
        is_hl = ri == 5
        bg = C_GOLD_BG if is_hl else (C_SOFT_ROW if ri % 2 == 0 else C_WHITE)
        for ci, val in enumerate(rvals):
            cell = d_tbl.cell(ri, ci)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if ci in (0, 3) else PP_ALIGN.CENTER
            r = p.add_run()
            r.text = val
            r.font.name = FONT_NAME
            r.font.size = Pt(12.8)
            r.font.bold = is_hl or ci == 0
            r.font.color.rgb = C_NAVY if (is_hl or ci == 0) else C_DARK

    add_pill_label(
        s15,
        7.24,
        6.12,
        5.31,
        0.54,
        "dataset_v2_stats.json: train∩val = 0 · train∩test = 0 · v2∩TEST_C = 0",
        fill_rgb=C_BLUE_BG,
        text_rgb=C_NAVY,
        line_rgb=C_BLUE,
        size_pt=12.5,
        bold=True,
        radius=0.14,
    )
    set_notes(
        s15,
        "[APPENDIX D FOR Q&A — DATA CLEANING, IMBALANCE & ANTI-LEAKAGE]\n"
        "Verified directly from dataset_v2/dataset_v2_stats.json: dataset_v1 audit uncovered <NUMBER> artifact skew (0.00% TRAIN vs 56.23% TEST_D) "
        "and Kaggle machine-translated noise. Filtering 7,099 -> 3,057 real Vietnamese samples (0% synthetic, +0 news crawl) plus 500 casual VN chats "
        "(train_v2 only, fixing TC-01) achieved 0% cross-split overlap; threshold 0.35 was tuned solely on val_v2 (Val F1 = 96.52%).",
    )

    # ------------------------------------------------------------------
    # SLIDE 16 (APPENDIX M) — ML EVOLUTION, CONFUSION MATRICES & ERRORS
    # ------------------------------------------------------------------
    s16 = prs.slides.add_slide(blank)
    add_header_footer(
        s16,
        "Appendix ML: Evolution, Confusion Matrices & Representative Error Cases",
        "Appendix · ML",
        "Appendix · 16",
        title_size_pt=22.0,
    )

    add_pill_label(
        s16,
        0.58,
        1.34,
        12.17,
        0.46,
        "Pipeline: TF-IDF (char_wb, n-gram 2–5, sublinear_tf) + LinearSVC (class_weight='balanced') + CalibratedClassifierCV (cv=3) @ 0.35",
        fill_rgb=C_BLUE_BG,
        text_rgb=C_NAVY,
        line_rgb=C_BLUE,
        size_pt=13.5,
        bold=True,
        radius=0.14,
    )

    # Upper-left: 4-Version Evolution table
    add_rect(s16, 0.58, 1.92, 5.65, 2.52, C_WHITE, line_rgb=C_BORDER, line_pt=1.2, rounded=True)
    add_textbox(s16, 0.74, 1.98, 5.33, 0.36, "4-Version Evolution (F1 & FP)", size_pt=16.0, bold=True, color=C_NAVY)
    e_tbl = s16.shapes.add_table(5, 3, Inches(0.74), Inches(2.38), Inches(5.33), Inches(1.94)).table
    for ci, cw in enumerate([1.95, 1.69, 1.69]):
        e_tbl.columns[ci].width = Inches(cw)
    for ci, htxt in enumerate(["Version", "TEST_C (50)", "test_v2 (384)"]):
        cell = e_tbl.cell(0, ci)
        cell.fill.solid()
        cell.fill.fore_color.rgb = C_NAVY
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT if ci == 0 else PP_ALIGN.CENTER
        r = p.add_run()
        r.text = htxt
        r.font.name = FONT_NAME
        r.font.size = Pt(12.5)
        r.font.bold = True
        r.font.color.rgb = C_WHITE
    e_rows = [
        ["Hybrid v1", "61.1% (15 FP)", "35.4% (209 FP)"],
        ["ML v2 Only", "88.9% (0 FP)", "94.2% (7 FP)"],
        ["Hybrid v2 (OR)", "88.9% (5 FP)", "64.1% (107 FP)"],
        ["Anti-Evasion v2.2", "97.1% (0 FP)", "92.9% (10 FP)"],
    ]
    for ri, rvals in enumerate(e_rows, start=1):
        is_hl = ri == 4
        bg = C_GOLD_BG if is_hl else (C_SOFT_ROW if ri % 2 == 0 else C_WHITE)
        for ci, val in enumerate(rvals):
            cell = e_tbl.cell(ri, ci)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if ci == 0 else PP_ALIGN.CENTER
            r = p.add_run()
            r.text = val
            r.font.name = FONT_NAME
            r.font.size = Pt(12.2)
            r.font.bold = is_hl or ci == 0
            r.font.color.rgb = C_NAVY if (is_hl or ci == 0) else C_DARK

    # Upper-right: Blind TEST_B Contrast & Confusion Matrix table
    add_rect(s16, 6.43, 1.92, 6.32, 2.52, C_WHITE, line_rgb=C_BORDER, line_pt=1.2, rounded=True)
    add_textbox(
        s16,
        6.59,
        1.98,
        6.00,
        0.34,
        "Blind TEST_B Contrast & Confusion Matrices (+2.9% F1 · +7 TP)",
        size_pt=13.5,
        bold=True,
        color=C_NAVY,
    )
    cm_tbl = s16.shapes.add_table(5, 6, Inches(6.59), Inches(2.36), Inches(6.00), Inches(1.94)).table
    for ci, cw in enumerate([2.90, 0.70, 0.60, 0.60, 0.60, 0.60]):
        cm_tbl.columns[ci].width = Inches(cw)
    for ci, htxt in enumerate(["Dataset / Engine", "F1", "TP", "TN", "FP", "FN"]):
        cell = cm_tbl.cell(0, ci)
        cell.fill.solid()
        cell.fill.fore_color.rgb = C_NAVY
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT if ci == 0 else PP_ALIGN.CENTER
        r = p.add_run()
        r.text = htxt
        r.font.name = FONT_NAME
        r.font.size = Pt(12.0)
        r.font.bold = True
        r.font.color.rgb = C_WHITE
    cm_rows = [
        ["TEST_B Blind — ML v2 (2.05 ms)", "88.2%", "116", "31", "1", "30"],
        ["TEST_B Blind — v2.2 (2.18 ms)", "91.1%", "123", "31", "1", "23"],
        ["TEST_C Real — v2.2 (n=50)", "97.1%", "33", "15", "0", "2"],
        ["test_v2 — v2.2 (n=384)", "92.9%", "98", "271", "10", "5"],
    ]
    for ri, rvals in enumerate(cm_rows, start=1):
        is_hl = ri == 2
        bg = C_GOLD_BG if is_hl else (C_SOFT_ROW if ri % 2 == 0 else C_WHITE)
        for ci, val in enumerate(rvals):
            cell = cm_tbl.cell(ri, ci)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if ci == 0 else PP_ALIGN.CENTER
            r = p.add_run()
            r.text = val
            r.font.name = FONT_NAME
            r.font.size = Pt(11.6 if ci == 0 else 12.2)
            r.font.bold = is_hl or ci == 0
            r.font.color.rgb = C_NAVY if (is_hl or ci == 0) else C_DARK

    # Bottom 2 real error cards
    err_cards = [
        (
            0.58,
            C_GOLD,
            "Typical FP (TEST_B Blind · 1/32 normal → WARNING 55)",
            "“Review laptop cho sinh viên CNTT”",
            "Cause: Short post shares char n-grams (sinh viên) with student job scams → expand Hard Negatives.",
        ),
        (
            6.78,
            C_BLUE,
            "Typical FN — Link-Free (TEST_B Blind → SAFE 10)",
            "“Làm online lương 1000k mỗi ngày không cần kinh nghiệm”",
            "Cause: Link-free, brand-free lure lacks domain/threat cluster → 2nd-stage PhoBERT / Local LLM.",
        ),
    ]
    for ex, ecol, etitle, equote, ecause in err_cards:
        add_rect(s16, ex, 4.58, 5.97, 1.60, C_WHITE, line_rgb=C_BORDER, line_pt=1.2, rounded=True)
        add_rect(s16, ex, 4.58, 0.12, 1.60, ecol)
        add_textbox(s16, ex + 0.22, 4.66, 5.62, 0.36, etitle, size_pt=14.2, bold=True, color=C_NAVY)
        add_textbox(s16, ex + 0.22, 5.04, 5.62, 0.44, equote, size_pt=13.8, bold=True, color=C_DARK)
        add_textbox(s16, ex + 0.22, 5.50, 5.62, 0.62, ecause, size_pt=12.8, color=C_MUTED, line_spacing=1.18)

    add_pill_label(
        s16,
        0.58,
        6.32,
        12.17,
        0.52,
        "Data Drift & Retrain Loop:  /report (<PHONE>) → /admin Approve → export_approved_reports.py (CSV) → Retrain & Re-tune on val_v2",
        fill_rgb=C_NAVY,
        text_rgb=RGBColor(0xFD, 0xE6, 0x8A),
        size_pt=13.5,
        bold=True,
        radius=0.14,
    )
    set_notes(
        s16,
        "[APPENDIX M FOR Q&A — ML EVOLUTION, CONFUSION MATRICES, REAL ERRORS & DATA DRIFT]\n"
        "Pipeline: TF-IDF (char_wb 2-5, sublinear_tf) + LinearSVC (L2 regularized, balanced) + CalibratedClassifierCV (cv=3) @ 0.35. "
        "Generalization & overfit control verified across 3 strictly isolated test sets: test_v2 (92.9%), TEST_C (97.1%, 0 FP), and blind TEST_B (ML v2 Only 88.21% F1 / 116-31-1-30 @ 2.05 ms vs Anti-Evasion v2.2 91.11% F1 / 123-31-1-23 @ 2.18 ms -> +2.90 pp F1, +7 TP, 0 +FP). "
        "Data drift loop uses moderated /report -> /admin Approve -> scripts/export_approved_reports.py (CSV) -> retrain & re-tune threshold on val_v2.",
    )

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    prs.save(str(OUT_PPTX))
    print(f"[OK] Saved Presentation: {OUT_PPTX} ({OUT_PPTX.stat().st_size:,} bytes, {len(prs.slides)} slides)")
    return OUT_PPTX


# ==========================================================================
# 5. EXPORT PDF DIRECTLY VIA GENUINE MICROSOFT POWERPOINT 16 COM (ROT)
# ==========================================================================
def export_pdf_via_powerpoint_com(pptx_path: Path, pdf_path: Path) -> None:
    ppt_exe = Path(r"C:\Program Files\Microsoft Office\root\Office16\POWERPNT.EXE")
    if not ppt_exe.exists():
        raise FileNotFoundError(f"Genuine Microsoft PowerPoint executable not found at {ppt_exe}")

    ps_script = rf"""
$ErrorActionPreference = 'Stop'
$pptx = '{str(pptx_path.resolve())}'
$pdf  = '{str(pdf_path.resolve())}'
$exe  = '{str(ppt_exe)}'

Get-Process POWERPNT -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
Start-Sleep -Milliseconds 500

$proc = Start-Process -FilePath $exe -ArgumentList '/B' -PassThru
$app = $null
for ($i = 0; $i -lt 30; $i++) {{
    Start-Sleep -Milliseconds 500
    try {{
        $cand = [System.Runtime.InteropServices.Marshal]::GetActiveObject('PowerPoint.Application')
        if ($cand -and ($cand.Path -like '*Microsoft Office*')) {{
            $app = $cand
            break
        }}
    }} catch {{}}
}}
if (-not $app) {{
    if ($proc -and -not $proc.HasExited) {{ Stop-Process -Id $proc.Id -Force -ErrorAction SilentlyContinue }}
    throw 'Could not attach to genuine Microsoft PowerPoint (Office 16) via ROT.'
}}

Write-Output ("MSPPT_ATTACHED|" + $app.Name + "|" + $app.Version + "|" + $app.Path)
try {{
    # Open(FileName, ReadOnly=msoTrue(-1), Untitled=msoFalse(0), WithWindow=msoFalse(0))
    $pres = $app.Presentations.Open($pptx, -1, 0, 0)
    # 32 = ppSaveAsPDF
    $pres.SaveAs($pdf, 32)
    $pres.Close()
    Write-Output "MSPPT_EXPORT_OK|$pdf"
}} finally {{
    try {{ $app.Quit() }} catch {{}}
    [void][System.Runtime.InteropServices.Marshal]::ReleaseComObject($app)
    Start-Sleep -Milliseconds 500
    if ($proc -and -not $proc.HasExited) {{ Stop-Process -Id $proc.Id -Force -ErrorAction SilentlyContinue }}
}}
"""
    res = subprocess.run(
        ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", ps_script],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    if res.stdout:
        print(res.stdout.strip())
    if res.stderr:
        print(res.stderr.strip(), file=sys.stderr)
    if res.returncode != 0:
        raise RuntimeError(f"Microsoft PowerPoint COM export failed (exit code {res.returncode}).")


def main():
    diagrams = sync_report_diagrams()
    chart_png = build_final_benchmark_chart()
    build_pptx(diagrams, chart_png)
    export_pdf_via_powerpoint_com(OUT_PPTX, OUT_PDF)
    print(f"[OK] Exported Backup PDF via Microsoft PowerPoint: {OUT_PDF} ({OUT_PDF.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
