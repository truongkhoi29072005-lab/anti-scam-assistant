"""Build Official Final Defense Presentation (CMP436 — Executive Minimalist 14-Slide Edition)
synchronized 100% with the 52-page report `CMP436_LeTruongKhoi_NguyenQuangTrung.pdf`.

Design Principles (Executive Minimalist):
  - 30–45 words max on text slides (keyword phrases only, zero prose paragraphs)
  - >= 35–40% whitespace, crisp flat cards (no heavy shadows), generous padding
  - Clear typography hierarchy: Slide Title 30–32pt, KPI numbers 34–40pt,
    Main content 20–22pt, Sublabels >= 16–18pt
  - Reuses the 6 existing 300 DPI PNGs inside `docs/final_defense/assets/`
  - Full expert engineering rationale & 7:00 timing live inside Speaker Notes

Output:
  - `docs/final_defense/AntiScam_Final_Defense_LeTruongKhoi.pptx` (16:9, 13 main + Slide 14 Appendix ERD)

SAFETY: Read-only on `assets/` and all existing project directories; writes ONLY the PPTX.
Does NOT read `.env` or modify any app/db/model/dataset/test/week6..week15 files.
"""

from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Inches, Pt

PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = PROJECT_ROOT / "docs" / "final_defense"
ASSETS_DIR = OUT_DIR / "assets"
OUT_PPTX = OUT_DIR / "AntiScam_Final_Defense_LeTruongKhoi.pptx"

REQUIRED_ASSETS = [
    "UseCase_Final.png",
    "C1_System_Context_HTTP.png",
    "C2_Container_HTTP.png",
    "C3_Component_Engine.png",
    "ERD_Final.png",
    "chart_final_benchmarks.png",
]

FONT_NAME = "Segoe UI"

# Executive Minimalist Palette
C_NAVY = RGBColor(0x13, 0x31, 0x5C)
C_BLUE = RGBColor(0x25, 0x63, 0xEB)
C_GOLD = RGBColor(0xF0, 0xA5, 0x00)
C_GOLD_DARK = RGBColor(0x9A, 0x4A, 0x05)
C_GOLD_BG = RGBColor(0xFF, 0xFB, 0xEB)
C_BLUE_BG = RGBColor(0xEF, 0xF6, 0xFF)
C_DARK = RGBColor(0x1E, 0x29, 0x3B)
C_MUTED = RGBColor(0x64, 0x74, 0x8B)
C_BG = RGBColor(0xF8, 0xFA, 0xFC)
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
C_BORDER = RGBColor(0xE2, 0xE8, 0xF0)
C_GREEN = RGBColor(0x15, 0x80, 0x3D)
C_RED = RGBColor(0xDC, 0x26, 0x26)
C_AMBER = RGBColor(0xB4, 0x53, 0x09)

FOOTER_TEXT = "Anti-Scam Assistant  |  Le Truong Khoi (2380614604)  |  CMP436 – HUTECH"


# ==========================================================================
# 1. VERIFY EXISTING 300 DPI ASSETS (READ-ONLY)
# ==========================================================================
def load_existing_assets() -> dict[str, Path]:
    paths: dict[str, Path] = {}
    for name in REQUIRED_ASSETS:
        p = ASSETS_DIR / name
        if not p.exists():
            raise FileNotFoundError(f"Expected 300 DPI asset missing: {p}")
        paths[name] = p
    return paths


# ==========================================================================
# 2. CLEAN FLAT PPTX HELPERS (ZERO DEFAULT DROP SHADOWS)
# ==========================================================================
def strip_shadow(shape):
    """Remove PowerPoint theme default shadow cleanly via p:style/a:effectRef idx=0."""
    shape.shadow.inherit = False
    style = shape._element.find(qn("p:style"))
    if style is not None:
        eff = style.find(qn("a:effectRef"))
        if eff is not None:
            eff.set("idx", "0")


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
    strip_shadow(shp)
    return shp


def add_pill(
    slide,
    x: float,
    y: float,
    w: float,
    h: float,
    text: str,
    fill_rgb: RGBColor,
    text_rgb: RGBColor,
    size_pt: float = 16.0,
    bold: bool = True,
    line_rgb: RGBColor | None = None,
    line_pt: float = 1.0,
    radius: float = 0.28,
):
    shp = add_rect(slide, x, y, w, h, fill_rgb, line_rgb=line_rgb, line_pt=line_pt, rounded=True, radius=radius)
    tf = shp.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = Inches(0.10)
    tf.margin_right = Inches(0.10)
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
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    for idx, line in enumerate(text.split("\n")):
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


def add_header_footer(
    slide,
    title: str,
    tag: str,
    page_label: str,
    title_size_pt: float = 30.5,
):
    set_slide_bg(slide, C_BG)
    # Ultra-clean minimal top stripe
    add_rect(slide, 0, 0, 13.333, 0.08, C_NAVY)
    add_rect(slide, 0, 0.08, 2.20, 0.04, C_GOLD)

    # Pure white header area
    add_rect(slide, 0, 0.12, 13.333, 1.06, C_WHITE)
    add_rect(slide, 0, 1.18, 13.333, 0.015, C_BORDER)

    # Slide Title (30–32pt bold Navy)
    add_textbox(
        slide,
        0.58,
        0.24,
        10.00,
        0.82,
        title,
        size_pt=title_size_pt,
        bold=True,
        color=C_NAVY,
        valign=MSO_ANCHOR.MIDDLE,
    )

    # Minimal right pill
    add_pill(
        slide,
        10.75,
        0.41,
        2.00,
        0.48,
        tag,
        fill_rgb=C_BLUE_BG,
        text_rgb=C_NAVY,
        size_pt=14.0,
        bold=True,
        line_rgb=C_BORDER,
        line_pt=1.0,
        radius=0.30,
    )

    # Clean minimal footer
    add_rect(slide, 0.58, 7.00, 12.17, 0.012, C_BORDER)
    add_textbox(slide, 0.58, 7.06, 9.80, 0.32, FOOTER_TEXT, size_pt=12.0, color=C_MUTED)
    add_textbox(slide, 10.75, 7.06, 2.00, 0.32, page_label, size_pt=12.5, bold=True, color=C_NAVY, align=PP_ALIGN.RIGHT)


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


def set_cell_borders(cell, top=None, bottom=None, left=None, right=None):
    tcPr = cell._tc.get_or_add_tcPr()
    for tag in ("a:lnL", "a:lnR", "a:lnT", "a:lnB"):
        old = tcPr.find(qn(tag))
        if old is not None:
            tcPr.remove(old)
    # OOXML schema requires lnL, lnR, lnT, lnB BEFORE solidFill/noFill inside a:tcPr
    ordered = [("a:lnL", left), ("a:lnR", right), ("a:lnT", top), ("a:lnB", bottom)]
    for pos, (tag, spec) in enumerate(ordered):
        ln = OxmlElement(tag)
        if spec is None:
            ln.append(OxmlElement("a:noFill"))
        else:
            hex_col, pt_w = spec
            ln.set("w", str(int(pt_w * 12700)))
            sf = OxmlElement("a:solidFill")
            clr = OxmlElement("a:srgbClr")
            clr.set("val", hex_col)
            sf.append(clr)
            ln.append(sf)
        tcPr.insert(pos, ln)


def set_notes(slide, text: str):
    slide.notes_slide.notes_text_frame.text = text


# ==========================================================================
# 3. BUILD 14-SLIDE EXECUTIVE MINIMALIST PRESENTATION
# ==========================================================================
def build_pptx(assets: dict[str, Path]) -> Path:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # ------------------------------------------------------------------
    # SLIDE 1 — TITLE SLIDE (0:00 – 0:15 | 15s)
    # ------------------------------------------------------------------
    s1 = prs.slides.add_slide(blank)
    set_slide_bg(s1, C_NAVY)
    add_rect(s1, 0, 0, 0.24, 7.5, C_GOLD)
    add_rect(s1, 0.92, 5.52, 11.50, 0.025, C_GOLD)

    add_textbox(
        s1,
        0.92,
        0.95,
        11.5,
        0.46,
        "HO CHI MINH CITY UNIVERSITY OF TECHNOLOGY (HUTECH)  ·  FACULTY OF IT",
        size_pt=16,
        bold=True,
        color=RGBColor(0xFD, 0xE6, 0x8A),
    )
    add_textbox(s1, 0.92, 1.72, 11.5, 1.05, "ANTI-SCAM ASSISTANT", size_pt=50, bold=True, color=C_WHITE)
    add_textbox(
        s1,
        0.92,
        2.86,
        11.5,
        1.15,
        "Hybrid Vietnamese Scam Detection, Anonymized Reporting\n& Verified Phone Lookup",
        size_pt=24,
        color=RGBColor(0xDB, 0xEA, 0xFE),
        line_spacing=1.24,
    )
    add_pill(
        s1,
        0.92,
        4.32,
        7.30,
        0.64,
        "Final Defense (7 Minutes)  ·  CMP436 Specialized Project",
        fill_rgb=RGBColor(0x1E, 0x40, 0xAF),
        text_rgb=C_WHITE,
        size_pt=16.5,
        bold=True,
        line_rgb=RGBColor(0x60, 0xA5, 0xFA),
        line_pt=1.0,
        radius=0.22,
    )

    add_textbox(
        s1,
        0.92,
        5.82,
        6.00,
        1.00,
        "Le Truong Khoi (2380614604 · 23DTHQA3)",
        size_pt=19,
        bold=True,
        color=C_WHITE,
    )
    add_textbox(
        s1,
        6.40,
        5.82,
        6.02,
        1.00,
        "Supervisor: Dr. Nguyen Quang Trung\nHUTECH  ·  Dec 2026",
        size_pt=19,
        color=RGBColor(0xE2, 0xE8, 0xF0),
        align=PP_ALIGN.RIGHT,
        line_spacing=1.32,
    )
    set_notes(
        s1,
        "[0:00 – 0:15 | 15s]\n"
        "Good morning, Committee members and Dr. Nguyen Quang Trung. I am Le Truong Khoi from Class 23DTHQA3. "
        "Today I present Anti-Scam Assistant—a standalone Vietnamese scam detection, anonymized reporting, and "
        "verified phone lookup prototype engineered with explainable hybrid NLP and strict privacy-by-design.",
    )

    # ------------------------------------------------------------------
    # SLIDE 2 — PROBLEM & PAIN POINTS (0:15 – 0:50 | 35s)
    # ------------------------------------------------------------------
    s2 = prs.slides.add_slide(blank)
    add_header_footer(s2, "Problem & Core Pain Points", "01 · Problem", "2 / 13", title_size_pt=31.0)

    # Top Row: 3 Big KPI Cards (NCA 2024)
    kpis = [
        ("18,900B VND", "~$744M lost in 2024 (NCA)", C_NAVY),
        ("62.08%", "Authority & bank impersonation", C_GOLD),
        ("1 in 220", "Smartphone users affected", C_BLUE),
    ]
    for idx, (num, label, accent) in enumerate(kpis):
        kx = 0.58 + idx * 4.18
        add_rect(s2, kx, 1.54, 3.82, 2.18, C_WHITE, line_rgb=C_BORDER, line_pt=1.1, rounded=True, radius=0.07)
        add_rect(s2, kx, 1.54, 3.82, 0.12, accent)
        add_textbox(s2, kx + 0.20, 1.94, 3.42, 0.80, num, size_pt=37, bold=True, color=C_NAVY, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
        add_textbox(s2, kx + 0.22, 2.86, 3.38, 0.60, label, size_pt=18, color=C_MUTED, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

    # Bottom Row: 3 Short Keyword Cards
    pains = [
        ("Evasion Tactics", "O.T.P, v_c_b, bare spoofed domains", C_NAVY),
        ("Privacy Fear", "Raw SMS exposed to cloud APIs", C_GOLD),
        ("False Defamation", "Unmoderated community phone lists", C_BLUE),
    ]
    for idx, (head, desc, accent) in enumerate(pains):
        cx = 0.58 + idx * 4.18
        add_rect(s2, cx, 4.08, 3.82, 2.38, C_WHITE, line_rgb=C_BORDER, line_pt=1.1, rounded=True, radius=0.07)
        add_rect(s2, cx + 0.30, 4.44, 0.56, 0.08, accent)
        add_textbox(s2, cx + 0.30, 4.66, 3.22, 0.56, head, size_pt=22, bold=True, color=C_NAVY)
        add_textbox(s2, cx + 0.30, 5.30, 3.22, 0.90, desc, size_pt=20, color=C_DARK, line_spacing=1.22)

    set_notes(
        s2,
        "[0:15 – 0:50 | 35s]\n"
        "Vietnam's 2024 NCA nationwide survey quantified VND 18,900 billion—approximately USD 744 million—in online scam losses, "
        "hitting 1 in 220 smartphone users (0.45%). Over 62.08% encountered bank or police impersonation, while only 45.69% formally reported. "
        "Citizens and existing filters fail on three fronts: adversaries evade keyword checks via accentless typing, split tokens (O.T.P, v_c_b), "
        "leetspeak (kh0a), and bare/defanged domains (vneid-xacminh[.]xyz); users fear leaking raw banking SMS to external cloud APIs; "
        "and unmoderated crowdsourced phone lists risk noise and false defamation.",
    )

    # ------------------------------------------------------------------
    # SLIDE 3 — EXISTING SOLUTIONS VS. OUR GAP (0:50 – 1:20 | 30s)
    # ------------------------------------------------------------------
    s3 = prs.slides.add_slide(blank)
    add_header_footer(s3, "Existing Solutions vs. Our Gap", "02 · Gap", "3 / 13", title_size_pt=31.0)

    tbl_shape = s3.shapes.add_table(5, 5, Inches(0.58), Inches(1.56), Inches(12.17), Inches(4.12))
    tbl = tbl_shape.table
    col_ws = [3.15, 2.28, 2.15, 2.25, 2.34]
    for ci, cw in enumerate(col_ws):
        tbl.columns[ci].width = Inches(cw)
    row_hs = [0.74, 0.80, 0.80, 0.80, 0.98]
    for ri, rh in enumerate(row_hs):
        tbl.rows[ri].height = Inches(rh)

    headers = ["Solution", "VN Anti-Evasion", "Explainable", "Local Privacy", "Moderated Lookup"]
    matrix_rows = [
        ("Zalo / Messenger", "Partial", "✗", "Closed App", "✗"),
        ("ChongLuaDao / Truecaller", "✗ (URL/Call)", "Partial", "Partial", "Partial"),
        ("Cloud LLM APIs", "✓", "✓", "✗ (Off-premise)", "✗"),
        ("Anti-Scam Assistant", "✓ (v2.2)", "✓ (4-part XAI)", "✓ (Local)", "✓ (/admin)"),
    ]

    for ci, htxt in enumerate(headers):
        cell = tbl.cell(0, ci)
        cell.fill.solid()
        cell.fill.fore_color.rgb = C_NAVY
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        set_cell_borders(cell, bottom=("0B203F", 1.5))
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT if ci == 0 else PP_ALIGN.CENTER
        r = p.add_run()
        r.text = htxt
        r.font.name = FONT_NAME
        r.font.size = Pt(18)
        r.font.bold = True
        r.font.color.rgb = C_WHITE

    for ri, row_vals in enumerate(matrix_rows, start=1):
        is_ours = ri == 4
        bg = C_BLUE_BG if is_ours else (C_WHITE if ri % 2 == 1 else RGBColor(0xF8, 0xFA, 0xFC))
        for ci, val in enumerate(row_vals):
            cell = tbl.cell(ri, ci)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            if is_ours:
                set_cell_borders(cell, top=("2563EB", 1.8), bottom=("2563EB", 1.8))
            else:
                set_cell_borders(cell, bottom=("E2E8F0", 1.0))

            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if ci == 0 else PP_ALIGN.CENTER
            r = p.add_run()
            r.text = val
            r.font.name = FONT_NAME
            r.font.size = Pt(20 if is_ours else 18.5)
            r.font.bold = is_ours or ci == 0 or val in ("✓", "✗")
            if val.startswith("✓"):
                r.font.color.rgb = C_GREEN
            elif val.startswith("✗"):
                r.font.color.rgb = C_RED
            elif val == "Partial":
                r.font.color.rgb = C_AMBER
            elif is_ours or ci == 0:
                r.font.color.rgb = C_NAVY
            else:
                r.font.color.rgb = C_DARK

    # Concise bottom takeaway strip (<= 12 words)
    add_rect(s3, 0.58, 5.96, 12.17, 0.72, C_GOLD_BG, line_rgb=C_GOLD, line_pt=1.5, rounded=True, radius=0.14)
    add_textbox(
        s3,
        0.85,
        6.02,
        11.63,
        0.60,
        "Channel-agnostic, local privacy-first Vietnamese anti-scam assistant.",
        size_pt=21.5,
        bold=True,
        color=C_NAVY,
        align=PP_ALIGN.CENTER,
        valign=MSO_ANCHOR.MIDDLE,
    )
    set_notes(
        s3,
        "[0:50 – 1:20 | 30s]\n"
        "Comparing existing defenses from Table 2.1 exposes the exact gap we close. Zalo and Messenger are ecosystem-locked with brief "
        "banners and cannot inspect SMS; ChongLuaDao and Truecaller focus on malicious URLs or caller IDs without Vietnamese anti-evasion text NLP; "
        "and cloud LLM APIs expose raw personal messages off-premise. Anti-Scam Assistant delivers all four pillars simultaneously on local hardware.",
    )

    # ------------------------------------------------------------------
    # SLIDE 4 — PROPOSED SOLUTION: 3 CORE PILLARS (1:20 – 1:55 | 35s)
    # ------------------------------------------------------------------
    s4 = prs.slides.add_slide(blank)
    add_header_footer(s4, "Proposed Solution — 3 Core Pillars", "03 · Solution", "4 / 13", title_size_pt=31.0)

    pillars = [
        (
            "01",
            "Hybrid Engine v2.2",
            C_NAVY,
            ["Anti-evasion normalizer", "4 behavioral clusters + ML v2", "Explainable domains & tactics"],
        ),
        (
            "02",
            "Privacy-by-Design",
            C_BLUE,
            ["Zero raw text stored", "Auto <PHONE> masking", "Keyed HMAC-SHA256 lookup"],
        ),
        (
            "03",
            "Admin Moderation",
            C_GOLD,
            ["SHA-256 duplicate block (409)", "/admin review workflow", "Verified-only phone alerts"],
        ),
    ]
    for idx, (num, title, accent, items) in enumerate(pillars):
        cx = 0.58 + idx * 4.18
        add_rect(s4, cx, 1.58, 3.82, 5.02, C_WHITE, line_rgb=C_BORDER, line_pt=1.1, rounded=True, radius=0.07)
        add_rect(s4, cx, 1.58, 3.82, 0.13, accent)
        add_textbox(s4, cx + 0.30, 1.92, 1.20, 0.66, num, size_pt=34, bold=True, color=C_GOLD)
        add_textbox(s4, cx + 0.30, 2.66, 3.22, 0.56, title, size_pt=22, bold=True, color=C_NAVY)
        add_rect(s4, cx + 0.30, 3.34, 3.22, 0.015, C_BORDER)

        for bi, btxt in enumerate(items):
            by = 3.64 + bi * 0.92
            tb = s4.shapes.add_textbox(Inches(cx + 0.28), Inches(by), Inches(3.28), Inches(0.76))
            tf = tb.text_frame
            tf.word_wrap = True
            tf.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = tf.paragraphs[0]
            p.line_spacing = 1.15
            r1 = p.add_run()
            r1.text = "▸ "
            r1.font.name = FONT_NAME
            r1.font.size = Pt(20)
            r1.font.bold = True
            r1.font.color.rgb = accent if accent != C_NAVY else C_GOLD
            r2 = p.add_run()
            r2.text = btxt
            r2.font.name = FONT_NAME
            r2.font.size = Pt(20.5)
            r2.font.color.rgb = C_DARK

    set_notes(
        s4,
        "[1:20 – 1:55 | 35s]\n"
        "Our proposed solution rests on three clean pillars. Pillar 1—Hybrid Engine v2.2—combines anti-evasion text normalization, "
        "four behavioral threat clusters across six Vietnamese scam categories, and calibrated TF-IDF char_wb + LinearSVC at threshold 0.35 "
        "to produce 4-part explainable warnings. Pillar 2 enforces Privacy-by-Design locally: zero raw messages persisted, automatic <PHONE> "
        "masking, and keyed HMAC-SHA256 phone indexing. Pillar 3 enforces mandatory /admin moderation with HTTP 409 duplicate blocking "
        "so only verified reports trigger public phone alerts.",
    )

    # ------------------------------------------------------------------
    # SLIDE 5 (⭐) — SYSTEM USE CASES (1:55 – 2:20 | 25s)
    # ------------------------------------------------------------------
    s5 = prs.slides.add_slide(blank)
    add_header_footer(s5, "System Use Cases", "⭐ Use Case", "5 / 13", title_size_pt=31.0)
    add_rect(s5, 0.58, 1.36, 12.17, 4.92, C_WHITE, line_rgb=C_BORDER, line_pt=1.0, rounded=True, radius=0.04)
    add_picture_fitted(s5, assets["UseCase_Final.png"], 0.72, 1.44, 11.89, 4.76)
    add_pill(
        s5,
        1.75,
        6.40,
        9.83,
        0.46,
        "2 actors  ·  8 use cases  ·  4 gold ovals = Live Demo Scope",
        fill_rgb=C_GOLD_BG,
        text_rgb=C_NAVY,
        size_pt=17,
        bold=True,
        line_rgb=C_GOLD,
        line_pt=1.2,
        radius=0.25,
    )
    set_notes(
        s5,
        "[1:55 – 2:20 | 25s]\n"
        "Figure 3.1 maps our eight implemented use cases across End User and Administrator. "
        "The four gold-bordered ovals mark our exact end-to-end Live Demo Scope: Analyze Scam Message, "
        "Submit Anonymized Report, Review / Approve Reports, and Look Up Verified Phone.",
    )

    # ------------------------------------------------------------------
    # SLIDE 6 (⭐) — ARCHITECTURE C1: SYSTEM CONTEXT (2:20 – 2:40 | 20s)
    # ------------------------------------------------------------------
    s6 = prs.slides.add_slide(blank)
    add_header_footer(s6, "Architecture C1 — System Context (Local HTTP)", "⭐ C4 · C1", "6 / 13", title_size_pt=30.0)
    add_rect(s6, 0.58, 1.36, 12.17, 4.92, C_WHITE, line_rgb=C_BORDER, line_pt=1.0, rounded=True, radius=0.04)
    add_picture_fitted(s6, assets["C1_System_Context_HTTP.png"], 0.72, 1.44, 11.89, 4.76)
    add_pill(
        s6,
        1.55,
        6.40,
        10.23,
        0.46,
        "Standalone local prototype (127.0.0.1:5000)  —  zero external API calls",
        fill_rgb=C_BLUE_BG,
        text_rgb=C_NAVY,
        size_pt=17,
        bold=True,
        line_rgb=C_BORDER,
        line_pt=1.0,
        radius=0.25,
    )
    set_notes(
        s6,
        "[2:20 – 2:40 | 20s]\n"
        "Matching Figure 3.2, C1 transparently represents our actual local academic prototype running over loopback HTTP on 127.0.0.1:5000 "
        "with zero external AI calls. Public Internet deployment explicitly requires TLS/HTTPS termination via Nginx reverse proxy (Slide 12).",
    )

    # ------------------------------------------------------------------
    # SLIDE 7 (⭐) — ARCHITECTURE C2: CONTAINER DIAGRAM (2:40 – 3:05 | 25s)
    # ------------------------------------------------------------------
    s7 = prs.slides.add_slide(blank)
    add_header_footer(s7, "Architecture C2 — Container (Local HTTP)", "⭐ C4 · C2", "7 / 13", title_size_pt=30.5)
    add_rect(s7, 0.58, 1.36, 12.17, 4.92, C_WHITE, line_rgb=C_BORDER, line_pt=1.0, rounded=True, radius=0.04)
    add_picture_fitted(s7, assets["C2_Container_HTTP.png"], 0.72, 1.44, 11.89, 4.76)
    add_pill(
        s7,
        1.55,
        6.40,
        10.23,
        0.46,
        "4 decoupled containers:  Web UI  ·  Flask API  ·  Hybrid Engine  ·  PostgreSQL",
        fill_rgb=C_BLUE_BG,
        text_rgb=C_NAVY,
        size_pt=17,
        bold=True,
        line_rgb=C_BORDER,
        line_pt=1.0,
        radius=0.25,
    )
    set_notes(
        s7,
        "[2:40 – 3:05 | 25s]\n"
        "Figure 3.3 decomposes the application into four flat containers: HTML/CSS/JS Web Frontend communicating via JSON/HTTP with the "
        "Python Flask Backend (127.0.0.1:5000), which invokes the Hybrid Anti-Scam Engine in-process via Python calls for sub-2 ms speed, "
        "and persists anonymized records in PostgreSQL through parameterized psycopg2 SQL.",
    )

    # ------------------------------------------------------------------
    # SLIDE 8 (⭐ TRỌNG TÂM) — ARCHITECTURE C3: HYBRID ENGINE (3:05 – 3:45 | 40s)
    # ------------------------------------------------------------------
    s8 = prs.slides.add_slide(blank)
    add_header_footer(s8, "Architecture C3 — Hybrid Rule + ML Engine", "⭐ C4 · C3", "8 / 13", title_size_pt=30.5)
    add_rect(s8, 0.58, 1.34, 12.17, 4.82, C_WHITE, line_rgb=C_BORDER, line_pt=1.0, rounded=True, radius=0.04)
    add_picture_fitted(s8, assets["C3_Component_Engine.png"], 0.70, 1.40, 11.93, 4.70)

    # 3 Concise Bottom Keyword Badges (all single-line at 16pt)
    add_pill(
        s8,
        0.58,
        6.28,
        5.84,
        0.56,
        "TF-IDF char_wb (2–5) + Calibrated LinearSVC (0.35)",
        fill_rgb=C_BLUE_BG,
        text_rgb=C_NAVY,
        size_pt=16,
        bold=True,
        line_rgb=C_BORDER,
        line_pt=1.0,
        radius=0.22,
    )
    add_pill(
        s8,
        6.55,
        6.28,
        3.92,
        0.56,
        "Safe-Context Guard (0 FP on OTP)",
        fill_rgb=C_GOLD_BG,
        text_rgb=C_GOLD_DARK,
        size_pt=16,
        bold=True,
        line_rgb=C_GOLD,
        line_pt=1.3,
        radius=0.22,
    )
    add_pill(
        s8,
        10.60,
        6.28,
        2.15,
        0.56,
        "~1.6–2.2 ms CPU",
        fill_rgb=C_BLUE_BG,
        text_rgb=C_NAVY,
        size_pt=16,
        bold=True,
        line_rgb=C_BORDER,
        line_pt=1.0,
        radius=0.22,
    )
    set_notes(
        s8,
        "[3:05 – 3:45 | 40s — CORE TECHNICAL HIGHLIGHT]\n"
        "Figure 3.4 zooms inside the Hybrid Anti-Scam Engine. Raw input passes through our order-sensitive Anti-Evasion Text Normalizer: "
        "Unicode NFC, zero-width stripping, URL-span protection, split-letter merging (O.T.P, v_c_b, n g a n  h a n g), leetspeak restoration "
        "strictly on letter-bearing tokens, and an ASCII mirror. Four specialized analyzers then run in parallel: Domain Spoofing Detector "
        "against a Vietnamese whitelist, negation-aware Safe-Context Guard protecting genuine bank OTPs, 4-cluster Behavioral Rule Scorer "
        "mapping 6 scam classes, and Calibrated ML v2 (TF-IDF char_wb 2–5 + LinearSVC @ 0.35). Fusing all four signals gives us zero-day "
        "rule determinism, 0 FP on real OTPs, and ML paraphrase generalization in 1.6–2.2 ms on CPU.",
    )

    # ------------------------------------------------------------------
    # SLIDE 9 (⭐ TRỌNG TÂM) — LIVE DEMO WALKTHROUGH (3:45 – 5:45 | 2:00)
    # ------------------------------------------------------------------
    s9 = prs.slides.add_slide(blank)
    add_header_footer(s9, "Live Demo Walkthrough (2:00)", "04 · Demo", "9 / 13", title_size_pt=31.0)

    demo_cards = [
        ("01", "Message Check", "Real OTP (SAFE) → VNeID & O.T.P evasion (DANGER)", C_NAVY),
        ("02", "Anonymized Report", "Auto <PHONE> mask (pending) + Duplicate block (409)", C_BLUE),
        ("03", "Admin Moderation", "/admin login → Approve pending BIDV report", C_GOLD),
        ("04", "Verified Lookup", "Pending (0 alerts) → Approved (HMAC warning)", C_GREEN),
    ]
    card_w = 2.74
    gap = 0.403
    for idx, (num, title, desc, accent) in enumerate(demo_cards):
        cx = 0.58 + idx * (card_w + gap)
        add_rect(s9, cx, 1.88, card_w, 4.46, C_WHITE, line_rgb=C_GOLD if idx == 2 else C_BORDER, line_pt=1.8 if idx == 2 else 1.1, rounded=True, radius=0.08)
        add_rect(s9, cx, 1.88, card_w, 0.13, accent)
        add_textbox(s9, cx + 0.22, 2.24, 1.20, 0.68, num, size_pt=36, bold=True, color=C_GOLD)
        add_textbox(s9, cx + 0.22, 3.04, card_w - 0.44, 0.72, title, size_pt=21.5, bold=True, color=C_NAVY, line_spacing=1.12)
        add_rect(s9, cx + 0.22, 3.86, card_w - 0.44, 0.015, C_BORDER)
        add_textbox(s9, cx + 0.22, 4.08, card_w - 0.44, 2.00, desc, size_pt=20, color=C_DARK, line_spacing=1.24)

        if idx < 3:
            add_textbox(
                s9,
                cx + card_w + 0.03,
                3.78,
                gap - 0.06,
                0.60,
                "→",
                size_pt=28,
                bold=True,
                color=C_GOLD,
                align=PP_ALIGN.CENTER,
                valign=MSO_ANCHOR.MIDDLE,
            )

    set_notes(
        s9,
        "[3:45 – 5:45 | 2:00 LIVE BROWSER DEMO ON http://127.0.0.1:5000]\n"
        "- 01 Message Check (40s): Real bank OTP ('Khong chia se ma nay cho bat ky ai') -> SAFE (10/100) via Safe-Context Guard. "
        "Fake Police/VNeID with bare domain vneid-xacminh.xyz -> DANGER (95/100) with spoofed domain & tactics. "
        "Obfuscated banking scam (n g a n  h a n g, v_c_b, kh0a, O.T.P, vcb-xacthuc[.]top) -> normalized & flagged DANGER (95/100).\n"
        "- 02 Anonymized Report (30s): Submit VNPost scam with 0905 718 264 -> HTTP 201, <PHONE> masked, pending. Resubmit -> HTTP 409 Conflict.\n"
        "- 03 Admin Moderation (25s): Sign in to /admin (HttpOnly session), review KPI bar, approve pending BIDV report (0974 815 293).\n"
        "- 04 Verified Lookup (25s): Query 0974 815 293 — 0 alerts while pending, immediately 1 verified Banking Scam warning after approval via HMAC-SHA256.",
    )

    # ------------------------------------------------------------------
    # SLIDE 10 (⭐ TRỌNG TÂM) — SECURITY & PRIVACY (OWASP) (5:45 – 6:10 | 25s)
    # ------------------------------------------------------------------
    s10 = prs.slides.add_slide(blank)
    add_header_footer(s10, "Security & Privacy-by-Design (OWASP)", "05 · Security", "10 / 13", title_size_pt=31.0)

    # Top Stack Strip: 4 Tech Pills
    tech_pills = ["Python 3.14 / Flask", "Scikit-learn 1.8", "PostgreSQL 16", "HTML5 / JS"]
    pill_w = 2.84
    pill_gap = 0.27
    for idx, ttxt in enumerate(tech_pills):
        px = 0.58 + idx * (pill_w + pill_gap)
        add_pill(s10, px, 1.44, pill_w, 0.54, ttxt, fill_rgb=C_NAVY, text_rgb=C_WHITE, size_pt=16.5, bold=True, radius=0.25)

    # 5 Compact OWASP Cards: 3 top + 2 centered bottom (explicit clean line breaks)
    owasp_top = [
        ("Privacy Hashing", "SHA-256 · <PHONE>\nKeyed HMAC-SHA256", C_GOLD),
        ("Admin Auth", "Werkzeug salted hash\nHttpOnly · SameSite=Lax", C_BLUE),
        ("Injection Defense", "Parameterized SQL (%s)\nescapeHtml() XSS guard", C_NAVY),
    ]
    for idx, (head, desc, accent) in enumerate(owasp_top):
        cx = 0.58 + idx * 4.18
        add_rect(s10, cx, 2.28, 3.82, 2.04, C_WHITE, line_rgb=C_BORDER, line_pt=1.1, rounded=True, radius=0.07)
        add_rect(s10, cx, 2.28, 0.11, 2.04, accent)
        add_textbox(s10, cx + 0.30, 2.48, 3.38, 0.50, head, size_pt=21.5, bold=True, color=C_NAVY)
        add_textbox(s10, cx + 0.30, 3.06, 3.38, 1.08, desc, size_pt=20, color=C_DARK, line_spacing=1.24)

    owasp_bot = [
        ("Anti-Abuse", "IP Rate Limit (429)\nDuplicate Guard (409)", C_BLUE),
        ("Hardening", ".env secrets · Security Headers\ndebug=False · HTTP 501", C_NAVY),
    ]
    for idx, (head, desc, accent) in enumerate(owasp_bot):
        cx = 1.24 + idx * 5.66
        add_rect(s10, cx, 4.62, 5.20, 2.00, C_WHITE, line_rgb=C_BORDER, line_pt=1.1, rounded=True, radius=0.07)
        add_rect(s10, cx, 4.62, 0.11, 2.00, accent)
        add_textbox(s10, cx + 0.32, 4.82, 4.70, 0.50, head, size_pt=21.5, bold=True, color=C_NAVY)
        add_textbox(s10, cx + 0.32, 5.40, 4.70, 1.04, desc, size_pt=20, color=C_DARK, line_spacing=1.24)

    set_notes(
        s10,
        "[5:45 – 6:10 | 25s]\n"
        "Built on Python 3.14 Flask, Scikit-learn 1.8, PostgreSQL 16, and Vanilla JS, the application enforces five verified OWASP layers: "
        "(1) cryptographic anonymization via SHA-256 text_hash, automatic <PHONE> masking, and keyed HMAC-SHA256 phone_hmac; "
        "(2) salted Werkzeug admin passwords with HttpOnly and SameSite=Lax cookies; (3) 100% parameterized psycopg2 SQL and escapeHtml() XSS defense; "
        "(4) per-IP sliding-window rate limits (30/min check, 10/min report returning HTTP 429) plus HTTP 409 duplicate blocking; and "
        "(5) .env secret isolation, HTTP Security Headers (nosniff, X-Frame-Options: DENY), debug=False default, and explicit HTTP 501 on unimplemented routes.",
    )

    # ------------------------------------------------------------------
    # SLIDE 11 (⭐ TRỌNG TÂM) — RESULTS & BLIND HOLDOUT (6:10 – 6:35 | 25s)
    # ------------------------------------------------------------------
    s11 = prs.slides.add_slide(blank)
    add_header_footer(s11, "Experimental Results & Blind Holdout", "06 · Results", "11 / 13", title_size_pt=31.0)

    # Left Column (40%): 4 Bold KPI Cards (NO Limitations mixed in!)
    result_kpis = [
        ("23 / 23 PASS", "+ 6/6 anti-evasion unit tests", C_GREEN, C_WHITE, C_BORDER, 1.1, 34),
        ("97.1% F1", "TEST_C · n=50 · 0 FP · 1.62 ms", C_NAVY, C_WHITE, C_BORDER, 1.1, 35),
        ("92.9% F1", "test_v2 · n=384 · 1.75 ms", C_BLUE, C_WHITE, C_BORDER, 1.1, 35),
        ("91.1% F1 · 99.2% Prec", "TEST_B Blind (n=178) · 1 FP · 2.18 ms", C_GOLD, C_GOLD_BG, C_GOLD, 2.2, 26.5),
    ]
    for idx, (val, sub, accent, bg_col, border_col, b_pt, val_pt) in enumerate(result_kpis):
        ky = 1.44 + idx * 1.38
        is_blind = idx == 3
        add_rect(s11, 0.58, ky, 4.92, 1.22, bg_col, line_rgb=border_col, line_pt=b_pt, rounded=True, radius=0.09)
        add_rect(s11, 0.58, ky, 0.12, 1.22, accent)
        add_textbox(
            s11,
            0.84,
            ky + 0.10,
            4.58,
            0.58,
            val,
            size_pt=val_pt,
            bold=True,
            color=C_GREEN if idx == 0 else C_NAVY,
            valign=MSO_ANCHOR.MIDDLE,
        )
        add_textbox(
            s11,
            0.84,
            ky + 0.72,
            4.58,
            0.40,
            sub,
            size_pt=16.5 if is_blind else 17.5,
            bold=is_blind,
            color=C_GOLD_DARK if is_blind else C_MUTED,
            valign=MSO_ANCHOR.MIDDLE,
        )

    # Right Column (60%): Large Clean Benchmark Chart
    add_rect(s11, 5.72, 1.44, 7.03, 5.36, C_WHITE, line_rgb=C_BORDER, line_pt=1.1, rounded=True, radius=0.05)
    add_picture_fitted(s11, assets["chart_final_benchmarks.png"], 5.82, 1.52, 6.83, 5.20)

    set_notes(
        s11,
        "[6:10 – 6:35 | 25s]\n"
        "All 23 automated system tests and 6 anti-evasion unit tests passed with zero synthetic DB rows left behind. "
        "On iterative benchmarks (Table 3.5), Anti-Evasion v2.2 jumped to 97.06% F1 on TEST_C (0 FP, 1.62 ms) and 92.89% F1 on test_v2 "
        "(10 FP / 5 FN, 1.75 ms). Crucially, to guard against adaptive refinement bias and data leakage, we froze v2.2 and ran it on a strictly "
        "untouched social-media blind holdout, TEST_B (n = 178): it sustained 99.19% Precision—only 1 false positive out of 32 normal messages—"
        "and 91.11% F1 at 2.18 ms average latency.",
    )

    # ------------------------------------------------------------------
    # SLIDE 12 — LIMITATIONS -> PRIORITIZED ROADMAP (6:35 – 6:52 | 17s)
    # ------------------------------------------------------------------
    s12 = prs.slides.add_slide(blank)
    add_header_footer(s12, "Limitations → Prioritized Roadmap", "07 · Roadmap", "12 / 13", title_size_pt=31.0)

    add_textbox(s12, 0.58, 1.44, 5.28, 0.42, "CURRENT LIMITATION", size_pt=16, bold=True, color=C_GOLD_DARK)
    add_textbox(s12, 6.91, 1.44, 5.84, 0.42, "PRIORITIZED NEXT STEP", size_pt=16, bold=True, color=C_NAVY)

    mappings = [
        ("Unkeyed SHA-256 (text_hash)", "Migrate to Keyed HMAC-SHA256"),
        ("Link-Free Blind Recall (84.3%)", "PhoBERT / Local LLM + Blind Corpus"),
        ("Local HTTP & In-Memory Limit", "Nginx HTTPS/TLS + CSRF + Redis"),
        ("Manual Paste & HTTP 501 Routes", "Screenshot OCR + /scan-url & /scan-file"),
    ]
    for idx, (lim, nxt) in enumerate(mappings):
        ry = 2.00 + idx * 1.22
        # Left Limitation Card
        add_rect(s12, 0.58, ry, 5.28, 0.98, C_GOLD_BG, line_rgb=C_GOLD, line_pt=1.3, rounded=True, radius=0.10)
        add_rect(s12, 0.58, ry, 0.11, 0.98, C_GOLD)
        add_textbox(s12, 0.84, ry + 0.10, 4.92, 0.78, lim, size_pt=20.0, bold=True, color=C_DARK, valign=MSO_ANCHOR.MIDDLE)

        # Center Arrow
        add_textbox(
            s12,
            5.92,
            ry + 0.10,
            0.93,
            0.78,
            "→",
            size_pt=32,
            bold=True,
            color=C_GOLD,
            align=PP_ALIGN.CENTER,
            valign=MSO_ANCHOR.MIDDLE,
        )

        # Right Roadmap Card
        add_rect(s12, 6.91, ry, 5.84, 0.98, C_WHITE, line_rgb=C_BLUE, line_pt=1.3, rounded=True, radius=0.10)
        add_rect(s12, 6.91, ry, 0.11, 0.98, C_BLUE if idx > 0 else C_NAVY)
        add_textbox(s12, 7.17, ry + 0.10, 5.48, 0.78, nxt, size_pt=20.0, bold=True, color=C_NAVY, valign=MSO_ANCHOR.MIDDLE)

    set_notes(
        s12,
        "[6:35 – 6:52 | 17s]\n"
        "Every limitation in Section 4.2 maps one-to-one to our prioritized roadmap in Section 4.3: "
        "(1) unkeyed SHA-256 on short text_hash values carries offline dictionary risk—Priority 1 migrates it to keyed HMAC-SHA256 with TEXT_HMAC_SECRET; "
        "(2) link-free conversational scams lowered TEST_B recall to 84.25%—addressed by a PhoBERT or local LLM second-stage verifier plus an expanded blind Hard Negative corpus; "
        "(3) local HTTP and in-memory throttling move behind Nginx HTTPS/TLS, Gunicorn, CSRF tokens, and Redis; "
        "and (4) manual paste and HTTP 501 placeholders advance to Vietnamese screenshot OCR plus sandboxed /scan-url and /scan-file workers.",
    )

    # ------------------------------------------------------------------
    # SLIDE 13 — THANK YOU & Q&A (6:52 – 7:00 | 8s)
    # ------------------------------------------------------------------
    s13 = prs.slides.add_slide(blank)
    set_slide_bg(s13, C_NAVY)
    add_rect(s13, 0, 0, 0.24, 7.5, C_GOLD)

    add_textbox(s13, 0.90, 1.56, 11.53, 1.15, "THANK YOU!", size_pt=54, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER)
    add_textbox(
        s13,
        0.90,
        2.78,
        11.53,
        0.68,
        "Questions & Discussion",
        size_pt=26,
        color=RGBColor(0xFD, 0xE6, 0x8A),
        align=PP_ALIGN.CENTER,
    )
    add_rect(s13, 4.96, 3.74, 3.41, 0.04, C_GOLD)

    add_textbox(
        s13,
        1.50,
        4.18,
        10.33,
        2.10,
        "Le Truong Khoi (2380614604 · 23DTHQA3)\n"
        "Supervisor: Dr. Nguyen Quang Trung  ·  HUTECH\n"
        "github.com/truongkhoi29072005-lab/anti-scam-assistant",
        size_pt=20.5,
        color=C_WHITE,
        align=PP_ALIGN.CENTER,
        valign=MSO_ANCHOR.MIDDLE,
        line_spacing=1.48,
    )
    set_notes(
        s13,
        "[6:52 – 7:00 | 8s]\n"
        "That concludes my presentation right on seven minutes. Thank you very much for your attention, "
        "and I welcome your questions and technical critique.",
    )

    # ------------------------------------------------------------------
    # SLIDE 14 (APPENDIX Q&A) — POSTGRESQL SCHEMA (ERD)
    # ------------------------------------------------------------------
    s14 = prs.slides.add_slide(blank)
    add_header_footer(s14, "Appendix (Q&A) — PostgreSQL Schema (ERD)", "Appendix · ERD", "Appendix · 14", title_size_pt=30.0)
    add_rect(s14, 0.58, 1.36, 12.17, 4.92, C_WHITE, line_rgb=C_BORDER, line_pt=1.0, rounded=True, radius=0.04)
    add_picture_fitted(s14, assets["ERD_Final.png"], 0.72, 1.44, 11.89, 4.76)
    add_pill(
        s14,
        1.75,
        6.40,
        9.83,
        0.46,
        "4 relational tables  ·  Zero raw messages or plaintext phone numbers",
        fill_rgb=C_BLUE_BG,
        text_rgb=C_NAVY,
        size_pt=17,
        bold=True,
        line_rgb=C_BORDER,
        line_pt=1.0,
        radius=0.25,
    )
    set_notes(
        s14,
        "[APPENDIX FOR Q&A ONLY — JUMP HERE IF ASKED ABOUT DATABASE SCHEMA]\n"
        "Figure 3.5 shows the 4 normalized tables in PostgreSQL (anti_scam): scam_categories (6 seeded classes), "
        "checks (SHA-256 text_hash, risk_level, risk_score, predicted_category_id FK, latency_ms), "
        "reports (SHA-256 text_hash, <PHONE>-masked masked_text, indexed keyed HMAC-SHA256 phone_hmac, category_id FK, status CHECK constraint), "
        "and admins (unique email + salted Werkzeug password_hash). Zero raw messages or plaintext phone numbers are persisted.",
    )

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    prs.save(str(OUT_PPTX))
    print(f"[OK] Saved Executive Minimalist Presentation: {OUT_PPTX} ({OUT_PPTX.stat().st_size:,} bytes, {len(prs.slides)} slides)")
    return OUT_PPTX


def main():
    assets = load_existing_assets()
    build_pptx(assets)


if __name__ == "__main__":
    main()
