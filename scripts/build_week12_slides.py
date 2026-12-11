"""Build Week 12 Trial Defense Presentation (7-minute HUTECH Part B & C format)
in academic/technical English for Anti-Scam Assistant.

Outputs inside `docs/week12_submission/`:
  - `assets/UseCase_Week12.png`          (300 DPI UML Use Case diagram, 4 gold Demo highlights)
  - `assets/chart_v22_metrics.png`       (300 DPI Precision/Recall/F1 chart from reports/eval_anti_evasion.md)
  - `AntiScam_Trial_Defense_LeTruongKhoi.pptx` (16:9, 13 main slides + 1 Q&A Appendix ERD)

Reads real metrics from `reports/eval_anti_evasion.md` and embeds English C1, C2, ERD PNGs
from `docs/week6_diagrams/`. Does NOT touch any app/db/model/dataset/test/slides files.
"""

from pathlib import Path
import re

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, FancyBboxPatch, Rectangle
import numpy as np
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

PROJECT_ROOT = Path(__file__).resolve().parent.parent
WEEK6_DIR = PROJECT_ROOT / "docs" / "week6_diagrams"
WEEK12_DIR = PROJECT_ROOT / "docs" / "week12_submission"
ASSETS_DIR = WEEK12_DIR / "assets"
EVAL_MD = PROJECT_ROOT / "reports" / "eval_anti_evasion.md"
OUT_PPTX = WEEK12_DIR / "AntiScam_Trial_Defense_LeTruongKhoi.pptx"

FONT_NAME = "Segoe UI"
plt.rcParams["font.family"] = FONT_NAME

# HUTECH Handbook Clean Palette
HEX_NAVY = "#13315C"
HEX_BLUE = "#2563EB"
HEX_GOLD = "#F0A500"
HEX_GOLD_BG = "#FFF6E2"
HEX_BLUE_BG = "#EFF6FF"
HEX_DARK = "#222B3A"
HEX_MUTED = "#526075"
HEX_BG = "#F5F7FB"
HEX_BORDER = "#D6DFEB"

C_NAVY = RGBColor(0x13, 0x31, 0x5C)
C_BLUE = RGBColor(0x25, 0x63, 0xEB)
C_GOLD = RGBColor(0xF0, 0xA5, 0x00)
C_GOLD_BG = RGBColor(0xFF, 0xF6, 0xE2)
C_BLUE_BG = RGBColor(0xEF, 0xF6, 0xFF)
C_DARK = RGBColor(0x22, 0x2B, 0x3A)
C_MUTED = RGBColor(0x52, 0x60, 0x75)
C_BG = RGBColor(0xF5, 0xF7, 0xFB)
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
C_BORDER = RGBColor(0xD6, 0xDF, 0xEB)
C_GREEN = RGBColor(0x15, 0x80, 0x3D)


# ==========================================================================
# 1. PARSE REAL METRICS FROM reports/eval_anti_evasion.md
# ==========================================================================
def parse_eval_metrics() -> dict:
    txt = EVAL_MD.read_text(encoding="utf-8")
    sec1, rest = txt.split("## 2. So sánh trên `dataset_v2/test_v2.csv`", 1)
    sec2 = rest.split("## 3.", 1)[0]

    def extract(sec: str, prefix: str) -> dict:
        pat = (
            rf"\|\s*\*\*{re.escape(prefix)}[^*]*\*\*\s*\|\s*([0-9.]+)%\s*\|\s*([0-9.]+)%\s*\|"
            rf"\s*([0-9.]+)%\s*\|\s*\*\*([0-9.]+)%\*\*\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*`([0-9.]+)\s*ms`"
        )
        m = re.search(pat, sec)
        if not m:
            raise RuntimeError(f"Could not parse '{prefix}' in {EVAL_MD}")
        return {
            "acc": float(m.group(1)),
            "prec": float(m.group(2)),
            "rec": float(m.group(3)),
            "f1": float(m.group(4)),
            "tp": int(m.group(5)),
            "tn": int(m.group(6)),
            "fp": int(m.group(7)),
            "fn": int(m.group(8)),
            "ms": float(m.group(9)),
        }

    return {
        "test_c": {
            "Hybrid v1": extract(sec1, "Hybrid v1"),
            "ML v2": extract(sec1, "ML v2"),
            "Hybrid v2.1": extract(sec1, "Hybrid v2.1"),
            "Anti-Evasion v2.2": extract(sec1, "Anti-Evasion v2.2"),
        },
        "test_v2": {
            "Hybrid v1": extract(sec2, "Hybrid v1"),
            "ML v2": extract(sec2, "ML v2"),
            "Hybrid v2.1": extract(sec2, "Hybrid v2.1"),
            "Anti-Evasion v2.2": extract(sec2, "Anti-Evasion v2.2"),
        },
    }


# ==========================================================================
# 2. GENERATE UseCase_Week12.png (300 DPI — ENGLISH)
# ==========================================================================
def draw_stick_actor(ax, cx: float, cy: float, label: str):
    ax.add_patch(Circle((cx, cy + 0.56), 0.24, facecolor="#FFFFFF", edgecolor=HEX_NAVY, linewidth=2.4, zorder=5))
    ax.plot([cx, cx], [cy + 0.32, cy - 0.32], color=HEX_NAVY, linewidth=2.6, zorder=5)
    ax.plot([cx - 0.36, cx + 0.36], [cy + 0.14, cy + 0.14], color=HEX_NAVY, linewidth=2.6, zorder=5)
    ax.plot([cx, cx - 0.30], [cy - 0.32, cy - 0.82], color=HEX_NAVY, linewidth=2.6, zorder=5)
    ax.plot([cx, cx + 0.30], [cy - 0.32, cy - 0.82], color=HEX_NAVY, linewidth=2.6, zorder=5)
    ax.text(cx, cy - 1.16, label, color=HEX_NAVY, fontsize=12.5, fontweight="bold", ha="center", va="center", zorder=6)


def build_usecase_png() -> Path:
    W, H = 14.2, 8.0
    fig, ax = plt.subplots(figsize=(W, H), dpi=300)
    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#FFFFFF")
    ax.set_xlim(0, W)
    ax.set_ylim(0, H)
    ax.axis("off")

    bx, by, bw, bh = 2.95, 1.05, 8.30, 6.55
    ax.add_patch(
        FancyBboxPatch(
            (bx, by),
            bw,
            bh,
            boxstyle="round,pad=0.0,rounding_size=0.18",
            facecolor="#F8FAFC",
            edgecolor=HEX_NAVY,
            linewidth=2.0,
            zorder=2,
        )
    )
    ax.add_patch(
        FancyBboxPatch(
            (bx, by + bh - 0.68),
            bw,
            0.68,
            boxstyle="round,pad=0.0,rounding_size=0.18",
            facecolor=HEX_NAVY,
            edgecolor=HEX_NAVY,
            linewidth=1.0,
            zorder=3,
        )
    )
    ax.add_patch(Rectangle((bx, by + bh - 0.68), bw, 0.22, facecolor=HEX_NAVY, edgecolor="none", zorder=3))
    ax.text(
        bx + bw / 2.0,
        by + bh - 0.34,
        "Anti-Scam Assistant System",
        color="#FFFFFF",
        fontsize=14.0,
        fontweight="bold",
        ha="center",
        va="center",
        zorder=4,
    )

    left_actor_x, actor_y = 1.20, 4.15
    right_actor_x = 13.00
    draw_stick_actor(ax, left_actor_x, actor_y, "End User")
    draw_stick_actor(ax, right_actor_x, actor_y, "Administrator")

    left_ucs = [
        ("Analyze Scam Message", True),
        ("Submit Anonymized Report", True),
        ("Look Up Verified Phone", True),
        ("Read Scam Alert Articles", False),
    ]
    right_ucs = [
        ("Admin Login", False),
        ("Review / Approve Reports", True),
        ("Manage Scam Categories", False),
        ("Export Approved CSV", False),
    ]

    ys = [6.02, 4.66, 3.30, 1.94]
    oval_w, oval_h = 3.45, 0.92
    lx_center = bx + 2.15
    rx_center = bx + bw - 2.15

    def draw_uc(cx: float, cy: float, text: str, is_demo: bool):
        fc = HEX_GOLD_BG if is_demo else HEX_BLUE_BG
        ec = HEX_GOLD if is_demo else HEX_BLUE
        lw = 2.6 if is_demo else 1.8
        ax.add_patch(Ellipse((cx, cy), oval_w, oval_h, facecolor=fc, edgecolor=ec, linewidth=lw, zorder=5))
        ax.text(
            cx,
            cy,
            text,
            color=HEX_NAVY if is_demo else HEX_DARK,
            fontsize=10.8,
            fontweight="bold" if is_demo else "semibold",
            ha="center",
            va="center",
            zorder=6,
        )

    for (title, is_demo), uy in zip(left_ucs, ys):
        draw_uc(lx_center, uy, title, is_demo)
        ax.plot(
            [left_actor_x + 0.44, lx_center - oval_w / 2.0],
            [actor_y + 0.08, uy],
            color=HEX_GOLD if is_demo else "#64748B",
            linewidth=2.0 if is_demo else 1.5,
            zorder=4,
        )

    for (title, is_demo), uy in zip(right_ucs, ys):
        draw_uc(rx_center, uy, title, is_demo)
        ax.plot(
            [right_actor_x - 0.44, rx_center + oval_w / 2.0],
            [actor_y + 0.08, uy],
            color=HEX_GOLD if is_demo else "#64748B",
            linewidth=2.0 if is_demo else 1.5,
            zorder=4,
        )

    leg_y = 0.42
    ax.add_patch(
        FancyBboxPatch(
            (2.65, 0.14),
            8.90,
            0.58,
            boxstyle="round,pad=0.0,rounding_size=0.10",
            facecolor="#F8FAFC",
            edgecolor=HEX_BORDER,
            linewidth=1.1,
            zorder=3,
        )
    )
    ax.add_patch(Ellipse((3.25, leg_y), 0.62, 0.30, facecolor=HEX_GOLD_BG, edgecolor=HEX_GOLD, linewidth=2.2, zorder=4))
    ax.text(3.68, leg_y, "= Live Demo Scope (4 Core Use Cases)", color=HEX_NAVY, fontsize=10.2, fontweight="bold", va="center", ha="left", zorder=4)

    ax.add_patch(Ellipse((7.95, leg_y), 0.62, 0.30, facecolor=HEX_BLUE_BG, edgecolor=HEX_BLUE, linewidth=1.6, zorder=4))
    ax.text(8.38, leg_y, "= Supporting / Admin Functions", color=HEX_DARK, fontsize=10.2, va="center", ha="left", zorder=4)

    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    out = ASSETS_DIR / "UseCase_Week12.png"
    fig.savefig(out, dpi=300, bbox_inches="tight", pad_inches=0.10, facecolor="#FFFFFF")
    plt.close(fig)
    print(f"[OK] Generated {out} ({out.stat().st_size:,} bytes)")
    return out


# ==========================================================================
# 3. GENERATE chart_v22_metrics.png (300 DPI — ENGLISH)
# ==========================================================================
def build_metrics_chart_png(metrics: dict) -> Path:
    versions = ["Hybrid v1", "ML v2", "Hybrid v2.1", "Anti-Evasion v2.2"]
    x = np.arange(len(versions))
    bar_w = 0.25

    fig, axes = plt.subplots(2, 1, figsize=(8.2, 6.6), dpi=300)
    fig.patch.set_facecolor("#FFFFFF")

    panels = [
        (axes[0], metrics["test_c"], "Independent Real-World Dataset: TEST_C (n = 50)"),
        (axes[1], metrics["test_v2"], "Clean Vietnamese Test Split: test_v2 (n = 384)"),
    ]

    for ax, data, title in panels:
        ax.set_facecolor("#FFFFFF")
        precs = [data[v]["prec"] for v in versions]
        recs = [data[v]["rec"] for v in versions]
        f1s = [data[v]["f1"] for v in versions]

        b1 = ax.bar(x - bar_w, precs, bar_w, label="Precision (%)", color=HEX_NAVY, edgecolor="none", zorder=3)
        b2 = ax.bar(x, recs, bar_w, label="Recall (%)", color=HEX_BLUE, edgecolor="none", zorder=3)
        b3 = ax.bar(x + bar_w, f1s, bar_w, label="F1-score (%)", color=HEX_GOLD, edgecolor="none", zorder=3)

        for bars, is_f1 in [(b1, False), (b2, False), (b3, True)]:
            for bar in bars:
                h = bar.get_height()
                ax.text(
                    bar.get_x() + bar.get_width() / 2.0,
                    h + 1.8,
                    f"{h:.1f}%",
                    ha="center",
                    va="bottom",
                    fontsize=8.8 if is_f1 else 8.2,
                    fontweight="bold" if is_f1 else "semibold",
                    color=HEX_NAVY if is_f1 else HEX_DARK,
                )

        ax.set_title(title, fontsize=11.8, fontweight="bold", color=HEX_NAVY, pad=10, loc="left")
        ax.set_xticks(x)
        ax.set_xticklabels(versions, fontsize=10.2, fontweight="semibold", color=HEX_DARK)
        ax.set_ylim(0, 114)
        ax.set_yticks([0, 25, 50, 75, 100])
        ax.set_yticklabels(["0%", "25%", "50%", "75%", "100%"], fontsize=9.2, color=HEX_MUTED)
        ax.grid(axis="y", linestyle="--", linewidth=0.7, color="#CBD5E1", alpha=0.8, zorder=1)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_color("#CBD5E1")
        ax.spines["bottom"].set_color("#94A3B8")

    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(
        handles,
        labels,
        loc="upper center",
        bbox_to_anchor=(0.5, 1.00),
        ncol=3,
        frameon=False,
        fontsize=10.5,
    )
    plt.tight_layout(rect=[0, 0, 1, 0.94], h_pad=1.6)

    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    out = ASSETS_DIR / "chart_v22_metrics.png"
    fig.savefig(out, dpi=300, bbox_inches="tight", pad_inches=0.10, facecolor="#FFFFFF")
    plt.close(fig)
    print(f"[OK] Generated {out} ({out.stat().st_size:,} bytes)")
    return out


# ==========================================================================
# 4. PPTX HELPERS (16:9, HUTECH PART B: TITLE >= 28pt, BODY >= 20pt)
# ==========================================================================
def set_slide_bg(slide, color: RGBColor):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(slide, x, y, w, h, fill_rgb: RGBColor, line_rgb: RGBColor | None = None, line_pt: float = 1.0, rounded: bool = False):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    if rounded:
        try:
            shp.adjustments[0] = 0.06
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


def add_textbox(slide, x, y, w, h, text: str, size_pt: float, bold: bool = False, color: RGBColor = C_DARK, align=PP_ALIGN.LEFT):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    tf.margin_top = Inches(0.04)
    tf.margin_bottom = Inches(0.04)
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = text
    r.font.name = FONT_NAME
    r.font.size = Pt(size_pt)
    r.font.bold = bold
    r.font.color.rgb = color
    return tb


def add_bullets(slide, x, y, w, h, items: list[tuple[str, str]], size_pt: float = 21, space_after_pt: float = 14):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.06)
    tf.margin_right = Inches(0.06)
    tf.margin_top = Inches(0.04)
    tf.margin_bottom = Inches(0.04)

    for idx, (lead, body) in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after_pt)
        p.line_spacing = 1.22

        r_dot = p.add_run()
        r_dot.text = "▸  "
        r_dot.font.name = FONT_NAME
        r_dot.font.size = Pt(size_pt)
        r_dot.font.bold = True
        r_dot.font.color.rgb = C_GOLD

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


def add_header_footer(slide, title: str, tag: str, slide_num: int, total_slides: int = 14):
    set_slide_bg(slide, C_BG)
    add_rect(slide, 0, 0, 13.333, 0.12, C_NAVY)
    add_rect(slide, 0, 0.12, 2.4, 0.05, C_GOLD)

    add_rect(slide, 0, 0.17, 13.333, 1.05, C_WHITE)
    add_rect(slide, 0, 1.22, 13.333, 0.02, C_BORDER)

    add_textbox(slide, 0.60, 0.30, 9.60, 0.80, title, size_pt=30, bold=True, color=C_NAVY)

    pill = add_rect(slide, 10.45, 0.42, 2.28, 0.50, C_BLUE_BG, line_rgb=C_BORDER, line_pt=1.0, rounded=True)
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

    add_textbox(
        slide,
        0.60,
        7.05,
        9.50,
        0.34,
        "Anti-Scam Assistant  |  Le Truong Khoi (2380614604)  |  Faculty of IT – HUTECH",
        size_pt=12.5,
        color=C_MUTED,
    )
    add_textbox(
        slide,
        11.20,
        7.05,
        1.53,
        0.34,
        f"{slide_num} / {total_slides}",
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
# 5. BUILD 14-SLIDE ENGLISH DECK
# ==========================================================================
def build_pptx(metrics: dict, usecase_png: Path, chart_png: Path) -> Path:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # SLIDE 1 — TITLE SLIDE (0:15)
    s1 = prs.slides.add_slide(blank)
    set_slide_bg(s1, C_NAVY)
    add_rect(s1, 0, 0, 0.35, 7.5, C_GOLD)
    add_rect(s1, 0.35, 5.75, 12.983, 0.04, C_GOLD)

    add_textbox(s1, 0.95, 0.85, 11.4, 0.55, "HO CHI MINH CITY UNIVERSITY OF TECHNOLOGY (HUTECH)  ·  FACULTY OF IT", size_pt=16, bold=True, color=RGBColor(0xFD, 0xE6, 0x8A))
    add_textbox(s1, 0.95, 1.70, 11.5, 1.20, "ANTI-SCAM ASSISTANT", size_pt=46, bold=True, color=C_WHITE)
    add_textbox(
        s1,
        0.95,
        2.88,
        11.5,
        1.30,
        "A Hybrid Rule-Based & Machine Learning System\nfor Vietnamese Scam Detection",
        size_pt=27,
        color=RGBColor(0xDB, 0xEA, 0xFE),
    )

    p1 = add_rect(s1, 0.95, 4.55, 7.60, 0.62, RGBColor(0x1E, 0x40, 0xAF), line_rgb=RGBColor(0x60, 0xA5, 0xFA), line_pt=1.0, rounded=True)
    tf1 = p1.text_frame
    tf1.vertical_anchor = MSO_ANCHOR.MIDDLE
    pr1 = tf1.paragraphs[0]
    pr1.alignment = PP_ALIGN.CENTER
    r1 = pr1.add_run()
    r1.text = "Week 12 Trial Defense (7 Minutes)  ·  Explainable Hybrid AI & Privacy-by-Design"
    r1.font.name = FONT_NAME
    r1.font.size = Pt(15)
    r1.font.bold = True
    r1.font.color.rgb = C_WHITE

    add_textbox(s1, 0.95, 6.02, 5.8, 1.0, "Student: Le Truong Khoi\nID: 2380614604  ·  Class: 23DTHQA3", size_pt=18, bold=True, color=C_WHITE)
    add_textbox(s1, 7.15, 6.02, 5.5, 1.0, "Supervisor: MSc. Nguyen Quang Trung\nCourse: IT Capstone Project (CMP436)", size_pt=18, color=RGBColor(0xE2, 0xE8, 0xF0), align=PP_ALIGN.RIGHT)
    set_notes(
        s1,
        "[0:00 - 0:15 | 15s]\n"
        "Good morning, Supervisor and Committee members. My name is Le Truong Khoi from Class 23DTHQA3. "
        "Today, I am pleased to present Anti-Scam Assistant — a hybrid rule-based and machine learning web system "
        "for Vietnamese scam message detection and verified phone lookup.",
    )

    # SLIDE 2 — PROBLEM STATEMENT & VALUE PROPOSITION (0:30)
    s2 = prs.slides.add_slide(blank)
    add_header_footer(s2, "Problem Statement & Value Proposition", "01 · Problem", 2)

    add_rect(s2, 0.65, 1.55, 12.03, 3.15, C_WHITE, line_rgb=C_BORDER, line_pt=1.2, rounded=True)
    add_textbox(s2, 0.95, 1.75, 11.4, 0.50, "Rising Vietnamese SMS & Messaging Scams", size_pt=22, bold=True, color=C_NAVY)
    add_bullets(
        s2,
        0.95,
        2.32,
        11.4,
        2.25,
        [
            ("Targeted Impersonation: ", "Fake bank alerts, Police/VNeID threats, courier fees, and job lures."),
            ("Evasion Tactics: ", "Accentless text, split letters (O.T.P, v_c_b), and bare spoofed domains."),
            ("Severe Impact: ", "Victims lose OTPs and bank balances within minutes under urgency pressure."),
        ],
        size_pt=20.5,
        space_after_pt=14,
    )

    add_rect(s2, 0.65, 5.02, 12.03, 1.72, C_GOLD_BG, line_rgb=C_GOLD, line_pt=2.2, rounded=True)
    add_textbox(s2, 0.95, 5.16, 11.4, 0.42, "VALUE PROPOSITION", size_pt=15, bold=True, color=RGBColor(0xB4, 0x53, 0x09))
    add_textbox(
        s2,
        0.95,
        5.58,
        11.4,
        1.05,
        "\"Real-time Vietnamese scam message and phone verification\nwith explainable warnings and strict privacy-by-design.\"",
        size_pt=23,
        bold=True,
        color=C_NAVY,
    )
    set_notes(
        s2,
        "[0:15 - 0:45 | 30s]\n"
        "In Vietnam, fraudulent messages impersonating banks, police VNeID notices, and couriers are escalating rapidly. "
        "Scammers routinely evade simple filters using accentless typing, split characters like O.T.P, and bare lookalike domains. "
        "Our value proposition is clear: real-time Vietnamese scam message and phone verification with explainable warnings and strict privacy-by-design.",
    )

    # SLIDE 3 — TARGET USERS & PAIN POINTS (0:30)
    s3 = prs.slides.add_slide(blank)
    add_header_footer(s3, "Target Users & Core Pain Points", "02 · Users", 3)

    add_rect(s3, 0.65, 1.50, 12.03, 0.95, C_BLUE_BG, line_rgb=C_BLUE, line_pt=1.2, rounded=True)
    add_textbox(
        s3,
        0.95,
        1.70,
        11.4,
        0.55,
        "Target Audience: Everyday Vietnamese users receiving suspicious SMS, Zalo, and Messenger texts",
        size_pt=20.5,
        bold=True,
        color=C_NAVY,
    )

    pains = [
        ("01", "Hard to Spot Disguised Scams", "Urgent threats and brand lookalike domains overwhelm non-technical users."),
        ("02", "Privacy Anxiety", "Users hesitate to paste banking texts or phone numbers into external tools."),
        ("03", "Unverified Blacklists", "Crowdsourced lists without moderation risk noise and false defamation."),
    ]
    for idx, (num, head, desc) in enumerate(pains):
        cx = 0.65 + idx * 4.12
        add_rect(s3, cx, 2.75, 3.80, 3.95, C_WHITE, line_rgb=C_BORDER, line_pt=1.3, rounded=True)
        add_rect(s3, cx, 2.75, 3.80, 0.14, C_GOLD if idx == 1 else C_NAVY)
        add_textbox(s3, cx + 0.25, 3.05, 1.2, 0.75, num, size_pt=34, bold=True, color=C_GOLD)
        add_textbox(s3, cx + 0.25, 3.88, 3.30, 0.85, head, size_pt=21.5, bold=True, color=C_NAVY)
        add_textbox(s3, cx + 0.25, 4.82, 3.30, 1.65, desc, size_pt=20, color=C_DARK)

    set_notes(
        s3,
        "[0:45 - 1:15 | 30s]\n"
        "Our target users are everyday citizens receiving suspicious texts across SMS, Zalo, and Messenger. "
        "They face three core pain points: difficulty spotting disguised social engineering under pressure, "
        "privacy concerns when sharing sensitive messages with external services, and unreliable unmoderated phone lists.",
    )

    # SLIDE 4 — EXISTING SOLUTIONS & LIMITATIONS (0:30)
    s4 = prs.slides.add_slide(blank)
    add_header_footer(s4, "Existing Solutions & Identified Gap", "03 · Survey", 4)

    cols = [
        ("Zalo / Messenger", "In-App Safety Banners", "Closed to each platform; cannot inspect SMS or explain Vietnamese tactics."),
        ("ChongLuaDao / Truecaller", "URL & Caller-ID Focus", "Strong on links and caller tags, but lacks Vietnamese anti-evasion text NLP."),
        ("External Cloud AI APIs", "Third-Party Analysis", "Requires sending raw personal messages and phone numbers off-premise."),
    ]
    for idx, (title, sub, limit) in enumerate(cols):
        cx = 0.65 + idx * 4.12
        add_rect(s4, cx, 1.58, 3.80, 3.55, C_WHITE, line_rgb=C_BORDER, line_pt=1.2, rounded=True)
        add_rect(s4, cx, 1.58, 3.80, 0.72, C_NAVY)
        add_textbox(s4, cx + 0.18, 1.70, 3.44, 0.50, title, size_pt=19.5, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER)
        add_textbox(s4, cx + 0.22, 2.48, 3.36, 0.52, sub, size_pt=19, bold=True, color=C_BLUE)
        add_textbox(s4, cx + 0.22, 3.08, 3.36, 1.85, limit, size_pt=20, color=C_DARK)

    add_rect(s4, 0.65, 5.42, 12.03, 1.32, C_GOLD_BG, line_rgb=C_GOLD, line_pt=2.0, rounded=True)
    add_textbox(
        s4,
        0.95,
        5.62,
        11.4,
        0.92,
        "Research Gap: Need a channel-agnostic, local privacy-first assistant combining\nVietnamese anti-evasion NLP, tactic explanations, and moderated phone lookup.",
        size_pt=20,
        bold=True,
        color=C_NAVY,
    )
    set_notes(
        s4,
        "[1:15 - 1:45 | 30s]\n"
        "Existing platforms leave clear gaps. Zalo and Messenger protect only inside their own apps with generic alerts; "
        "ChongLuaDao and Truecaller focus on URLs or caller IDs rather than obfuscated Vietnamese text; "
        "and cloud LLM APIs raise privacy risks. Anti-Scam Assistant bridges this exact gap.",
    )

    # SLIDE 5 — PROPOSED SOLUTION (0:30)
    s5 = prs.slides.add_slide(blank)
    add_header_footer(s5, "Proposed Solution — Three Core Pillars", "04 · Solution", 5)

    pillars = [
        ("1. Hybrid Engine v2.2", C_NAVY, [
            ("Anti-Evasion: ", "Merges split chars, strips accents, catches bare domains."),
            ("Rules + ML v2: ", "4 behavioral clusters (6 classes) + Calibrated LinearSVC."),
            ("Explainable UI: ", "Highlights spoofed domains, tactics & safe actions."),
        ]),
        ("2. Privacy-by-Design", C_BLUE, [
            ("Zero Raw Text: ", "Logs only SHA-256 text_hash in checks."),
            ("Auto Masking: ", "Masks VN phone numbers to <PHONE>."),
            ("Keyed Lookup: ", "Matches phones via HMAC-SHA256 digests."),
        ]),
        ("3. Admin Moderation", RGBColor(0x0E, 0x74, 0x90), [
            ("Duplicate Guard: ", "Blocks repeated text_hash (HTTP 409)."),
            ("Review Portal: ", "Admin approves or rejects at /admin."),
            ("Verified Only: ", "Phone lookup counts only approved reports."),
        ]),
    ]
    for idx, (head, hcol, blts) in enumerate(pillars):
        cx = 0.60 + idx * 4.14
        add_rect(s5, cx, 1.55, 3.88, 5.20, C_WHITE, line_rgb=C_BORDER, line_pt=1.3, rounded=True)
        add_rect(s5, cx, 1.55, 3.88, 0.72, hcol)
        add_textbox(s5, cx + 0.16, 1.66, 3.56, 0.50, head, size_pt=20, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER)
        add_bullets(s5, cx + 0.18, 2.45, 3.52, 4.15, blts, size_pt=19, space_after_pt=14)

    set_notes(
        s5,
        "[1:45 - 2:15 | 30s]\n"
        "Our solution rests on three pillars: first, a Hybrid Anti-Evasion Engine combining behavioral clusters, "
        "bare-domain spoofing detection, and calibrated ML v2 with user-friendly explanations; "
        "second, Privacy-by-Design using SHA-256, <PHONE> masking, and HMAC-SHA256; "
        "and third, mandatory admin moderation before any phone number triggers community warnings.",
    )

    # SLIDE 6 (⭐) — SYSTEM USE CASES (0:35)
    s6 = prs.slides.add_slide(blank)
    add_header_footer(s6, "System Use Cases — 2 Actors & 4 Live Demo Flows", "⭐ Use Case", 6)
    add_rect(s6, 0.55, 1.42, 12.23, 5.45, C_WHITE, line_rgb=C_BORDER, line_pt=1.2, rounded=True)
    add_picture_fitted(s6, usecase_png, 0.70, 1.52, 11.93, 5.25)
    set_notes(
        s6,
        "[2:15 - 2:50 | 35s]\n"
        "Before the live demonstration, here is the System Use Case diagram featuring two actors—End User and Administrator—across eight functions. "
        "The four gold-highlighted ovals represent the exact end-to-end scope I will demonstrate live: "
        "Analyze Scam Message, Submit Anonymized Report, Review / Approve Reports, and Look Up Verified Phone.",
    )

    # SLIDE 7 (⭐) — C1 SYSTEM CONTEXT (0:25)
    s7 = prs.slides.add_slide(blank)
    add_header_footer(s7, "System Architecture — C1: System Context", "⭐ C4 · C1", 7)
    add_rect(s7, 0.55, 1.42, 12.23, 5.45, C_WHITE, line_rgb=C_BORDER, line_pt=1.2, rounded=True)
    add_picture_fitted(s7, WEEK6_DIR / "C1_System_Context.png", 0.70, 1.52, 11.93, 5.25)
    set_notes(
        s7,
        "[2:50 - 3:15 | 25s]\n"
        "At C1 System Context level, Anti-Scam Assistant operates as a standalone local web system. "
        "Both End Users and Administrators interact over HTTPS in the browser, with zero transmission of raw user messages to third-party APIs.",
    )

    # SLIDE 8 (⭐) — C2 CONTAINER (0:30)
    s8 = prs.slides.add_slide(blank)
    add_header_footer(s8, "System Architecture — C2: Container Diagram", "⭐ C4 · C2", 8)
    add_rect(s8, 0.55, 1.42, 12.23, 5.45, C_WHITE, line_rgb=C_BORDER, line_pt=1.2, rounded=True)
    add_picture_fitted(s8, WEEK6_DIR / "C2_Container.png", 0.70, 1.52, 11.93, 5.25)
    set_notes(
        s8,
        "[3:15 - 3:45 | 30s]\n"
        "Zooming in to C2, the system comprises four clean containers: Web Frontend in HTML/CSS/JS communicating over HTTPS/JSON "
        "with the Python Flask Backend, which internally invokes the Hybrid Anti-Scam Engine and persists anonymized data to PostgreSQL via psycopg2.",
    )

    # SLIDE 9 — LIVE DEMO WALKTHROUGH (2:00)
    s9 = prs.slides.add_slide(blank)
    add_header_footer(s9, "Live Demo Walkthrough — 4 Core Flows", "05 · Demo (2:00)", 9)

    steps = [
        ("STEP 1", "Analyze Scam Message", "Legitimate bank OTP (SAFE) → Fake Police/VNeID & split-char evasion (DANGER + domains + tactics)."),
        ("STEP 2", "Submit Anonymized Report", "Submit real scam with phone → auto-masked to <PHONE>, saved as pending, duplicate blocked (409)."),
        ("STEP 3", "Admin Moderation (/admin)", "Authenticated HttpOnly session → inspect KPI stats & approve report from pending to approved."),
        ("STEP 4", "Look Up Verified Phone", "Before approval returns 0 reports; after approval triggers verified category alert via HMAC-SHA256."),
    ]
    for idx, (tag, title, desc) in enumerate(steps):
        row = idx // 2
        col = idx % 2
        cx = 0.65 + col * 6.18
        cy = 1.55 + row * 2.68
        add_rect(s9, cx, cy, 5.85, 2.38, C_WHITE, line_rgb=C_GOLD, line_pt=2.0, rounded=True)
        badge = add_rect(s9, cx + 0.24, cy + 0.24, 1.38, 0.44, C_GOLD, rounded=True)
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

        add_textbox(s9, cx + 1.78, cy + 0.22, 3.85, 0.50, title, size_pt=21.5, bold=True, color=C_NAVY)
        add_textbox(s9, cx + 0.24, cy + 0.86, 5.38, 1.35, desc, size_pt=19.5, color=C_DARK)

    set_notes(
        s9,
        "[3:45 - 5:45 | 2:00 LIVE DEMO ON http://127.0.0.1:5000]\n"
        "- Step 1 (40s): Paste legitimate bank OTP -> SAFE (10/100). Paste fake Police VNeID with vneid-xacminh.xyz and obfuscated O.T.P/v_c_b/vcb-xacthuc[.]top -> DANGER (95/100) with spoofed domain & tactics.\n"
        "- Step 2 (30s): Open Report tab, submit bank scam containing phone -> confirm <PHONE> masking & pending status; resubmit -> HTTP 409 duplicate guard.\n"
        "- Step 3 (25s): Switch to /admin dashboard, review stats and click Approve.\n"
        "- Step 4 (25s): Return to Phone Lookup tab -> verify approved scam alert returned via HMAC-SHA256.",
    )

    # SLIDE 10 — TECHNOLOGY STACK & SECURITY HARDENING (0:25)
    s10 = prs.slides.add_slide(blank)
    add_header_footer(s10, "Technology Stack & 5 Security Hardening Layers", "06 · Security", 10)

    add_rect(s10, 0.65, 1.55, 5.45, 5.20, C_WHITE, line_rgb=C_BORDER, line_pt=1.3, rounded=True)
    add_rect(s10, 0.65, 1.55, 5.45, 0.68, C_NAVY)
    add_textbox(s10, 0.85, 1.66, 5.05, 0.48, "Implemented Technology Stack", size_pt=21, bold=True, color=C_WHITE)
    add_bullets(
        s10,
        0.85,
        2.45,
        5.05,
        4.10,
        [
            ("Frontend: ", "HTML5, CSS3, Vanilla JS (escapeHtml XSS guard)."),
            ("Backend: ", "Python 3 + Flask REST API (debug=False default)."),
            ("NLP & ML: ", "Scikit-learn (TF-IDF char_wb + Calibrated LinearSVC)."),
            ("Database: ", "PostgreSQL 4 tables (psycopg2 parameterized %s)."),
        ],
        size_pt=20,
        space_after_pt=16,
    )

    add_rect(s10, 6.42, 1.55, 6.26, 5.20, C_WHITE, line_rgb=C_BORDER, line_pt=1.3, rounded=True)
    add_rect(s10, 6.42, 1.55, 6.26, 0.68, C_BLUE)
    add_textbox(s10, 6.62, 1.66, 5.86, 0.48, "5 Verified Security Layers", size_pt=21, bold=True, color=C_WHITE)
    add_bullets(
        s10,
        6.62,
        2.40,
        5.86,
        4.20,
        [
            ("Data Privacy: ", "SHA-256, <PHONE> masking & HMAC-SHA256."),
            ("Admin Auth: ", "Werkzeug password hash, HttpOnly & SameSite=Lax."),
            ("SQLi & XSS: ", "Parameterized SQL %s, validation 400 & escapeHtml."),
            ("Anti-Abuse: ", "Per-IP rate limiting (429) & duplicate check (409)."),
            ("Hardening: ", ".env secret isolation & Security Headers (nosniff/DENY)."),
        ],
        size_pt=19.5,
        space_after_pt=12,
    )
    set_notes(
        s10,
        "[5:45 - 6:10 | 25s]\n"
        "The application runs on Python Flask, Scikit-learn, and PostgreSQL, reinforced by five verified security layers: "
        "cryptographic privacy, salted admin auth with HttpOnly cookies, parameterized SQL and XSS escaping, "
        "per-IP rate limiting returning HTTP 429, and HTTP Security Headers with debug mode disabled by default.",
    )

    # SLIDE 11 — EXPERIMENTAL RESULTS & HONEST LIMITATIONS (0:30)
    s11 = prs.slides.add_slide(blank)
    add_header_footer(s11, "Experimental Results & Honest Limitations", "07 · Results", 11)

    tc_v22 = metrics["test_c"]["Anti-Evasion v2.2"]
    t2_v22 = metrics["test_v2"]["Anti-Evasion v2.2"]

    add_rect(s11, 0.60, 1.50, 5.85, 2.75, C_WHITE, line_rgb=C_BORDER, line_pt=1.3, rounded=True)
    add_rect(s11, 0.60, 1.50, 5.85, 0.56, C_GREEN)
    add_textbox(s11, 0.80, 1.57, 5.45, 0.42, "Verified Metrics (Anti-Evasion v2.2)", size_pt=19.5, bold=True, color=C_WHITE)
    add_bullets(
        s11,
        0.78,
        2.20,
        5.50,
        2.00,
        [
            ("Automated Suite: ", "23 / 23 full-system tests PASSED (0 failed)."),
            ("TEST_C (n=50): ", f"Acc {tc_v22['acc']:.2f}%, Prec {tc_v22['prec']:.0f}%, F1 {tc_v22['f1']:.2f}%."),
            ("test_v2 (n=384): ", f"Acc {t2_v22['acc']:.2f}%, F1 {t2_v22['f1']:.2f}%, ~{tc_v22['ms']:.1f} ms avg."),
        ],
        size_pt=19.5,
        space_after_pt=10,
    )

    add_rect(s11, 0.60, 4.45, 5.85, 2.35, C_GOLD_BG, line_rgb=C_GOLD, line_pt=1.8, rounded=True)
    add_textbox(s11, 0.80, 4.58, 5.45, 0.44, "Honest Limitations", size_pt=19.5, bold=True, color=RGBColor(0x92, 0x40, 0x0E))
    add_bullets(
        s11,
        0.78,
        5.08,
        5.50,
        1.65,
        [
            ("Held-Out Errors: ", f"test_v2 has {t2_v22['fp']} FP (service notices) & {t2_v22['fn']} FN (indirect scams)."),
            ("Scope Limits: ", "No screenshot OCR yet; /scan-url & /scan-file return HTTP 501."),
        ],
        size_pt=18.5,
        space_after_pt=10,
    )

    add_rect(s11, 6.68, 1.50, 6.05, 5.30, C_WHITE, line_rgb=C_BORDER, line_pt=1.3, rounded=True)
    add_picture_fitted(s11, chart_png, 6.80, 1.60, 5.82, 5.10)
    set_notes(
        s11,
        "[6:10 - 6:40 | 30s]\n"
        "In verification, all 23 automated system tests passed. On the independent TEST_C dataset, Anti-Evasion v2.2 achieved "
        f"{tc_v22['acc']:.2f}% Accuracy, {tc_v22['prec']:.0f}% Precision, and {tc_v22['f1']:.2f}% F1; on test_v2 it achieved "
        f"{t2_v22['f1']:.2f}% F1 at ~1.6 ms average latency. Honestly noting limitations: test_v2 retains {t2_v22['fp']} false positives "
        f"on sensitive service alerts and {t2_v22['fn']} false negatives on indirect scams, while screenshot OCR and deep URL scanning remain out of current scope.",
    )

    # SLIDE 12 — FUTURE WORK (0:12)
    s12 = prs.slides.add_slide(blank)
    add_header_footer(s12, "Future Work & Enhancement Roadmap", "08 · Roadmap", 12)

    roadmap = [
        ("01", "Screenshot OCR", "Extract Vietnamese text directly from Zalo, SMS, and Messenger screenshots."),
        ("02", "Deep URL & File Scan", "Implement /scan-url (SSL, redirects, blacklists) and /scan-file inspection."),
        ("03", "PhoBERT / Local LLM", "Improve contextual detection of indirect, link-free social engineering dialogues."),
    ]
    for idx, (num, head, desc) in enumerate(roadmap):
        cx = 0.65 + idx * 4.12
        add_rect(s12, cx, 1.85, 3.80, 4.65, C_WHITE, line_rgb=C_BORDER, line_pt=1.3, rounded=True)
        add_rect(s12, cx, 1.85, 3.80, 0.16, C_BLUE if idx != 2 else C_GOLD)
        add_textbox(s12, cx + 0.26, 2.22, 1.30, 0.80, num, size_pt=36, bold=True, color=C_GOLD)
        add_textbox(s12, cx + 0.26, 3.16, 3.30, 0.90, head, size_pt=22, bold=True, color=C_NAVY)
        add_textbox(s12, cx + 0.26, 4.22, 3.30, 1.95, desc, size_pt=20, color=C_DARK)

    set_notes(
        s12,
        "[6:40 - 6:52 | 12s]\n"
        "For future work, we plan three targeted upgrades: screenshot OCR for faster mobile checking, "
        "completing deep URL and attachment scanning, and evaluating fine-tuned PhoBERT or local LLMs for indirect scams.",
    )

    # SLIDE 13 — THANK YOU & Q&A (0:08)
    s13 = prs.slides.add_slide(blank)
    set_slide_bg(s13, C_NAVY)
    add_rect(s13, 0, 0, 0.35, 7.5, C_GOLD)

    add_textbox(s13, 0.95, 1.45, 11.4, 1.15, "THANK YOU FOR LISTENING!", size_pt=46, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER)
    add_textbox(s13, 0.95, 2.70, 11.4, 0.75, "Questions & Feedback Welcome (Q&A)", size_pt=26, color=RGBColor(0xFD, 0xE6, 0x8A), align=PP_ALIGN.CENTER)

    add_rect(s13, 1.85, 4.05, 9.63, 2.15, RGBColor(0x1E, 0x3A, 0x6E), line_rgb=RGBColor(0x60, 0xA5, 0xFA), line_pt=1.3, rounded=True)
    add_textbox(
        s13,
        2.15,
        4.25,
        9.03,
        1.75,
        "Student: Le Truong Khoi (2380614604 — 23DTHQA3)\n"
        "Supervisor: MSc. Nguyen Quang Trung  ·  Faculty of IT – HUTECH\n"
        "GitHub: github.com/truongkhoi29072005-lab/anti-scam-assistant (branch: feat/anti-evasion-v2-2)",
        size_pt=19,
        color=C_WHITE,
        align=PP_ALIGN.CENTER,
    )
    set_notes(
        s13,
        "[6:52 - 7:00 | 8s]\n"
        "Thank you very much for your attention. I am now happy to answer any questions or feedback from the Committee.",
    )

    # SLIDE 14 (APPENDIX — Q&A) — DATABASE DESIGN C4 / ERD
    s14 = prs.slides.add_slide(blank)
    add_header_footer(s14, "Appendix (Q&A) — Database Design (PostgreSQL ERD)", "Appendix · ERD", 14)
    add_rect(s14, 0.55, 1.42, 12.23, 5.45, C_WHITE, line_rgb=C_BORDER, line_pt=1.2, rounded=True)
    add_picture_fitted(s14, WEEK6_DIR / "ERD_Preliminary.png", 0.70, 1.52, 11.93, 5.25)
    set_notes(
        s14,
        "[APPENDIX FOR Q&A — OPEN ONLY IF ASKED ABOUT DATABASE SCHEMA]\n"
        "The PostgreSQL database `anti_scam` consists of 4 normalized tables: `scam_categories` (6 seeded classes), "
        "`checks` (SHA-256 text_hash only), `reports` (masked_text with <PHONE>, indexed HMAC-SHA256 phone_hmac, status CHECK constraint), "
        "and `admins` (unique email + Werkzeug salted password_hash).",
    )

    WEEK12_DIR.mkdir(parents=True, exist_ok=True)
    prs.save(str(OUT_PPTX))
    print(f"[OK] Saved Presentation: {OUT_PPTX} ({OUT_PPTX.stat().st_size:,} bytes, {len(prs.slides)} slides)")
    return OUT_PPTX


def main():
    metrics = parse_eval_metrics()
    usecase_png = build_usecase_png()
    chart_png = build_metrics_chart_png(metrics)
    build_pptx(metrics, usecase_png, chart_png)


if __name__ == "__main__":
    main()
