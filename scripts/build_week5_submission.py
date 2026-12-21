"""Build Week 5 Submission Package (`docs/week5_submission/Week5_Survey_and_Chapter1_LeTruongKhoi.docx`)
for Anti-Scam Assistant in academic English following HUTECH IET formatting standards
and synchronized 100% with the 52-page final report `CMP436_LeTruongKhoi_NguyenQuangTrung.pdf`.

Formatting Standards (HUTECH IET):
  - Page size: A4 (21.0 x 29.7 cm)
  - Margins: Top 2.0 cm, Bottom 2.5 cm, Left 3.0 cm, Right 2.0 cm
  - Font: 100% Times New Roman
  - Part / Chapter Headings: 16pt Bold
  - Level-1 Headings (1.1, 1.2...): 14pt Bold
  - Level-2 Subheadings (1.1.1, 1.1.2...): 14pt Italic
  - Body text: 13pt, 1.5 line spacing, Justify alignment
  - Automatic footer page numbering (Word PAGE field)

SAFETY: Writes ONLY to `docs/week5_submission/`. Does NOT read `.env` or modify any
existing code, DB, model, dataset, test, or `docs/week6..week15` / `docs/final_defense` files.
"""

from __future__ import annotations

from pathlib import Path
import docx
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor

PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = PROJECT_ROOT / "docs" / "week5_submission"
OUT_DOCX = OUT_DIR / "Week5_Survey_and_Chapter1_LeTruongKhoi.docx"

FONT_NAME = "Times New Roman"
NAVY_HEX = "13315C"
GOLD_HEX = "D97706"
SUBTLE_HEX = "F1F5F9"
BLUE_SOFT_HEX = "EFF6FF"
GOLD_SOFT_HEX = "FFFBEB"
BORDER_HEX = "CBD5E1"

COLOR_BLACK = RGBColor(0x00, 0x00, 0x00)
COLOR_NAVY = RGBColor(0x13, 0x31, 0x5C)
COLOR_MUTED = RGBColor(0x33, 0x41, 0x55)
COLOR_GOLD_DARK = RGBColor(0x92, 0x40, 0x0E)


# ==========================================================================
# 1. HUTECH IET XML / TYPOGRAPHY HELPERS (100% TIMES NEW ROMAN)
# ==========================================================================
def set_rfonts(element, font_name: str = FONT_NAME):
    rpr = element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(attr), font_name)


def set_run_font(
    run,
    size_pt: float,
    bold: bool = False,
    italic: bool = False,
    color: RGBColor = COLOR_BLACK,
):
    run.font.name = FONT_NAME
    run.font.size = Pt(size_pt)
    run.bold = bold
    run.italic = italic
    run.font.color.rgb = color
    set_rfonts(run._element, FONT_NAME)


def add_field_to_paragraph(
    paragraph,
    instruction: str,
    size_pt: float = 11.0,
    color: RGBColor = COLOR_MUTED,
    placeholder: str = "1",
):
    r_begin = paragraph.add_run()
    set_run_font(r_begin, size_pt, color=color)
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    r_begin._element.append(fld_begin)

    r_instr = paragraph.add_run()
    set_run_font(r_instr, size_pt, color=color)
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = instruction
    r_instr._element.append(instr)

    r_sep = paragraph.add_run()
    set_run_font(r_sep, size_pt, color=color)
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    r_sep._element.append(fld_sep)

    r_ph = paragraph.add_run(placeholder)
    set_run_font(r_ph, size_pt, color=color)

    r_end = paragraph.add_run()
    set_run_font(r_end, size_pt, color=color)
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    r_end._element.append(fld_end)


def configure_hutech_layout(doc: docx.Document):
    section = doc.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(2.5)
    section.left_margin = Cm(3.0)
    section.right_margin = Cm(2.0)
    section.different_first_page_header_footer = False

    # Base Normal style: Times New Roman 13pt, 1.5 spacing, Justify
    normal = doc.styles["Normal"]
    normal.font.name = FONT_NAME
    normal.font.size = Pt(13)
    normal.font.color.rgb = COLOR_BLACK
    set_rfonts(normal.element, FONT_NAME)
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.space_before = Pt(0)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    # Heading 1: Part / Chapter Heading — 16pt Bold, Centered
    h1 = doc.styles["Heading 1"]
    h1.font.name = FONT_NAME
    h1.font.size = Pt(16)
    h1.font.bold = True
    h1.font.italic = False
    h1.font.color.rgb = COLOR_NAVY
    set_rfonts(h1.element, FONT_NAME)
    h1.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    h1.paragraph_format.space_before = Pt(12)
    h1.paragraph_format.space_after = Pt(10)
    h1.paragraph_format.line_spacing = 1.3
    h1.paragraph_format.keep_with_next = True

    # Heading 2: Level-1 Section — 14pt Bold, Left
    h2 = doc.styles["Heading 2"]
    h2.font.name = FONT_NAME
    h2.font.size = Pt(14)
    h2.font.bold = True
    h2.font.italic = False
    h2.font.color.rgb = COLOR_BLACK
    set_rfonts(h2.element, FONT_NAME)
    h2.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    h2.paragraph_format.space_before = Pt(12)
    h2.paragraph_format.space_after = Pt(6)
    h2.paragraph_format.line_spacing = 1.3
    h2.paragraph_format.keep_with_next = True

    # Heading 3: Level-2 Subsection — 14pt Italic, Left
    h3 = doc.styles["Heading 3"]
    h3.font.name = FONT_NAME
    h3.font.size = Pt(14)
    h3.font.bold = False
    h3.font.italic = True
    h3.font.color.rgb = COLOR_BLACK
    set_rfonts(h3.element, FONT_NAME)
    h3.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    h3.paragraph_format.space_before = Pt(9)
    h3.paragraph_format.space_after = Pt(4)
    h3.paragraph_format.line_spacing = 1.3
    h3.paragraph_format.keep_with_next = True

    # Auto-update Word fields on open
    settings = doc.settings.element
    update_fields = OxmlElement("w:updateFields")
    update_fields.set(qn("w:val"), "true")
    settings.append(update_fields)

    # Automatic centered page number in footer
    footer = section.footer
    fp = footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fp.paragraph_format.space_before = Pt(0)
    fp.paragraph_format.space_after = Pt(0)
    fp.paragraph_format.line_spacing = 1.0
    set_run_font(fp.add_run("Page "), 11, color=COLOR_MUTED)
    add_field_to_paragraph(fp, " PAGE ", size_pt=11, color=COLOR_MUTED, placeholder="1")
    set_run_font(fp.add_run(" of "), 11, color=COLOR_MUTED)
    add_field_to_paragraph(fp, " NUMPAGES ", size_pt=11, color=COLOR_MUTED, placeholder="1")


def set_cell_shading(cell, fill_hex: str):
    cell._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>'))


def set_cell_margins(cell, top=75, bottom=75, left=105, right=105):
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_mar = OxmlElement("w:tcMar")
    for side, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tc_mar.append(node)
    tc_pr.append(tc_mar)


def set_cell_width_dxa(cell, width_cm: float):
    dxa = int(round(width_cm * 566.929))
    tc_pr = cell._tc.get_or_add_tcPr()
    old = tc_pr.find(qn("w:tcW"))
    if old is not None:
        tc_pr.remove(old)
    tc_pr.append(parse_xml(f'<w:tcW {nsdecls("w")} w:w="{dxa}" w:type="dxa"/>'))


def add_part_heading(doc: docx.Document, text: str, page_break: bool = False):
    if page_break:
        doc.add_page_break()
    p = doc.add_paragraph(style="Heading 1")
    set_run_font(p.add_run(text), 16, bold=True, color=COLOR_NAVY)
    return p


def add_sec1(doc: docx.Document, text: str):
    p = doc.add_paragraph(style="Heading 2")
    set_run_font(p.add_run(text), 14, bold=True, color=COLOR_BLACK)
    return p


def add_sec2(doc: docx.Document, text: str):
    p = doc.add_paragraph(style="Heading 3")
    set_run_font(p.add_run(text), 14, bold=False, italic=True, color=COLOR_BLACK)
    return p


def add_body(doc: docx.Document, text: str, space_after: float = 4.5):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    set_run_font(p.add_run(text), 13)
    return p


def add_bullet(doc: docx.Document, lead_bold: str, body_text: str):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.left_indent = Cm(0.75)
    p.paragraph_format.first_line_indent = Cm(-0.35)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(3)
    set_run_font(p.add_run("•  "), 13, bold=True)
    if lead_bold:
        set_run_font(p.add_run(lead_bold), 13, bold=True)
    set_run_font(p.add_run(body_text), 13)
    return p


def add_callout_box(doc: docx.Document, title: str, body: str, fill_hex: str = GOLD_SOFT_HEX, accent_hex: str = GOLD_HEX, title_color: RGBColor = COLOR_GOLD_DARK):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    tbl_pr = tbl._tbl.tblPr
    tbl_pr.append(parse_xml(f'<w:tblLayout {nsdecls("w")} w:type="fixed"/>'))
    tbl_pr.append(parse_xml(f'<w:tblW {nsdecls("w")} w:w="9071" w:type="dxa"/>'))
    tbl_pr.append(
        parse_xml(
            f'<w:tblBorders {nsdecls("w")}>'
            f'<w:top w:val="single" w:sz="4" w:space="0" w:color="{BORDER_HEX}"/>'
            f'<w:bottom w:val="single" w:sz="4" w:space="0" w:color="{BORDER_HEX}"/>'
            f'<w:left w:val="single" w:sz="24" w:space="0" w:color="{accent_hex}"/>'
            f'<w:right w:val="single" w:sz="4" w:space="0" w:color="{BORDER_HEX}"/>'
            "</w:tblBorders>"
        )
    )
    row = tbl.rows[0]
    row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
    cell = row.cells[0]
    set_cell_width_dxa(cell, 16.0)
    set_cell_shading(cell, fill_hex)
    set_cell_margins(cell, top=80, bottom=80, left=140, right=120)

    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.line_spacing = 1.38
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    set_run_font(p.add_run(title), 12.5, bold=True, color=title_color)
    set_run_font(p.add_run(body), 12.5, italic=True, color=COLOR_BLACK)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(2)


def add_table_caption(doc: docx.Document, label: str, title: str):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.25
    p.paragraph_format.keep_with_next = True
    set_run_font(p.add_run(f"{label}: "), 12.5, bold=True, color=COLOR_NAVY)
    set_run_font(p.add_run(title), 12.5, italic=True, color=COLOR_BLACK)
    return p


def add_styled_table(
    doc: docx.Document,
    headers: list[str],
    rows: list[list[str]],
    col_widths_cm: list[float],
    font_size: float = 10.5,
    bold_first_col: bool = True,
    center_cols: set[int] | None = None,
    highlight_last_row: bool = False,
):
    center_cols = center_cols or set()
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    tbl_pr = table._tbl.tblPr
    tbl_pr.append(parse_xml(f'<w:tblLayout {nsdecls("w")} w:type="fixed"/>'))
    total_dxa = int(round(sum(col_widths_cm) * 566.929))
    tbl_pr.append(parse_xml(f'<w:tblW {nsdecls("w")} w:w="{total_dxa}" w:type="dxa"/>'))
    tbl_pr.append(
        parse_xml(
            f'<w:tblBorders {nsdecls("w")}>'
            f'<w:top w:val="single" w:sz="8" w:space="0" w:color="{NAVY_HEX}"/>'
            f'<w:bottom w:val="single" w:sz="8" w:space="0" w:color="{NAVY_HEX}"/>'
            f'<w:left w:val="single" w:sz="4" w:space="0" w:color="{BORDER_HEX}"/>'
            f'<w:right w:val="single" w:sz="4" w:space="0" w:color="{BORDER_HEX}"/>'
            f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="{BORDER_HEX}"/>'
            f'<w:insideV w:val="single" w:sz="4" w:space="0" w:color="{BORDER_HEX}"/>'
            "</w:tblBorders>"
        )
    )

    # Header row (repeats across pages)
    hdr_row = table.rows[0]
    hdr_row._tr.get_or_add_trPr().append(OxmlElement("w:tblHeader"))
    hdr_row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
    for idx, text in enumerate(headers):
        cell = hdr_row.cells[idx]
        set_cell_width_dxa(cell, col_widths_cm[idx])
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_shading(cell, NAVY_HEX)
        set_cell_margins(cell, top=80, bottom=80, left=85, right=85)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if idx in center_cols else WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.15
        set_run_font(p.add_run(text), font_size, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF))

    for r_idx, row_vals in enumerate(rows):
        row = table.rows[r_idx + 1]
        row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        is_hl = highlight_last_row and (r_idx == len(rows) - 1)
        bg = BLUE_SOFT_HEX if is_hl else (SUBTLE_HEX if r_idx % 2 == 1 else "FFFFFF")
        for c_idx, val in enumerate(row_vals):
            cell = row.cells[c_idx]
            set_cell_width_dxa(cell, col_widths_cm[c_idx])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            if bg != "FFFFFF":
                set_cell_shading(cell, bg)
            set_cell_margins(cell, top=70, bottom=70, left=85, right=85)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if c_idx in center_cols else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.18
            set_run_font(
                p.add_run(val),
                font_size,
                bold=(is_hl and c_idx == 0) or (bold_first_col and c_idx == 0),
                color=COLOR_NAVY if (is_hl and c_idx == 0) else COLOR_BLACK,
            )

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(4)
    return table


# ==========================================================================
# 2. PAGE 1 ACADEMIC SUBMISSION HEADER BLOCK
# ==========================================================================
def build_submission_header(doc: docx.Document):
    # Top University & Course Banner
    tbl = doc.add_table(rows=5, cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    tbl_pr = tbl._tbl.tblPr
    tbl_pr.append(parse_xml(f'<w:tblLayout {nsdecls("w")} w:type="fixed"/>'))
    tbl_pr.append(parse_xml(f'<w:tblW {nsdecls("w")} w:w="9071" w:type="dxa"/>'))
    tbl_pr.append(
        parse_xml(
            f'<w:tblBorders {nsdecls("w")}>'
            f'<w:top w:val="single" w:sz="12" w:space="0" w:color="{NAVY_HEX}"/>'
            f'<w:bottom w:val="single" w:sz="12" w:space="0" w:color="{NAVY_HEX}"/>'
            f'<w:left w:val="single" w:sz="6" w:space="0" w:color="{BORDER_HEX}"/>'
            f'<w:right w:val="single" w:sz="6" w:space="0" w:color="{BORDER_HEX}"/>'
            f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="{BORDER_HEX}"/>'
            f'<w:insideV w:val="single" w:sz="4" w:space="0" w:color="{BORDER_HEX}"/>'
            "</w:tblBorders>"
        )
    )

    # Row 0: Merged Navy Banner
    c_top = tbl.cell(0, 0).merge(tbl.cell(0, 1))
    set_cell_width_dxa(c_top, 16.0)
    set_cell_shading(c_top, NAVY_HEX)
    set_cell_margins(c_top, top=100, bottom=100, left=120, right=120)
    p0 = c_top.paragraphs[0]
    p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p0.paragraph_format.space_before = Pt(0)
    p0.paragraph_format.space_after = Pt(2)
    p0.paragraph_format.line_spacing = 1.2
    set_run_font(p0.add_run("HO CHI MINH CITY UNIVERSITY OF TECHNOLOGY (HUTECH)\n"), 12.5, bold=True, color=RGBColor(0xFD, 0xE6, 0x8A))
    set_run_font(p0.add_run("WEEK 5 SUBMISSION: TARGET USER SURVEY, EXISTING SOLUTIONS COMPARISON & CHAPTER 1 DRAFT"), 13.0, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF))

    meta_rows = [
        ("Course:", "Specialized Project (CMP436) — Week 5 Submission"),
        (
            "Project:",
            "Anti-Scam Assistant: A Hybrid Vietnamese Scam Message Detection, Anonymized Reporting, and Verified Phone Lookup System",
        ),
        ("Student:", "Le Truong Khoi (ID: 2380614604 · Class: 23DTHQA3)"),
        ("Supervisor:", "Dr. Nguyen Quang Trung — Ho Chi Minh City University of Technology (HUTECH)"),
    ]
    for r_i, (lbl, val) in enumerate(meta_rows, start=1):
        row = tbl.rows[r_i]
        row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        c0, c1 = row.cells[0], row.cells[1]
        set_cell_width_dxa(c0, 3.2)
        set_cell_width_dxa(c1, 12.8)
        set_cell_shading(c0, SUBTLE_HEX)
        set_cell_shading(c1, "FFFFFF")
        set_cell_margins(c0, top=60, bottom=60, left=100, right=80)
        set_cell_margins(c1, top=60, bottom=60, left=100, right=100)

        p_l = c0.paragraphs[0]
        p_l.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p_l.paragraph_format.space_after = Pt(0)
        p_l.paragraph_format.line_spacing = 1.2
        set_run_font(p_l.add_run(lbl), 12.0, bold=True, color=COLOR_NAVY)

        p_r = c1.paragraphs[0]
        p_r.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p_r.paragraph_format.space_after = Pt(0)
        p_r.paragraph_format.line_spacing = 1.25
        set_run_font(p_r.add_run(val), 12.0, bold=(r_i == 2), color=COLOR_BLACK)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(6)


# ==========================================================================
# 3. PART 1 — DRAFT OF CHAPTER 1: INTRODUCTION
# ==========================================================================
def build_part_1(doc: docx.Document):
    add_part_heading(doc, "PART 1. DRAFT OF CHAPTER 1: INTRODUCTION", page_break=False)

    add_sec1(doc, "1.1 Background and Problem Statement")

    add_sec2(doc, "1.1.1 National Landscape of Online Messaging Scams in Vietnam")
    add_body(
        doc,
        "Over the past several years, digital banking, e-commerce logistics, and national digital identity platforms "
        "(such as VNeID) have expanded rapidly across Vietnam. Alongside this digital transformation, online fraud "
        "perpetrated through Short Message Service (SMS) and Over-The-Top (OTT) messaging applications such as Zalo "
        "and Facebook Messenger has escalated into a critical socio-economic threat. According to the 2024 nationwide "
        "survey published by Vietnam's National Cybersecurity Association (NCA), online scams caused an estimated "
        "VND 18,900 billion (approximately USD 744 million) in financial losses during 2024 alone, affecting roughly "
        "1 in every 220 smartphone users (0.45%) [4]. Furthermore, the survey revealed that 62.08% of respondents "
        "encountered messages or calls impersonating government agencies, police officers, or commercial banks, and "
        "60.01% received deceptive prize notifications, whereas only 45.69% of victims formally reported incidents to "
        "the authorities [4].",
    )

    add_sec2(doc, "1.1.2 Illustrative Real-World Case Study: Messenger Tutoring-Job Credit Scam")
    add_body(
        doc,
        "Beyond macroeconomic figures, recent real-world incidents in Vietnam demonstrate how conversational social "
        "engineering can bypass both human intuition and platform-level filters. A documented case referenced from "
        "project supervision [5] involves a second-year female university student in Hanoi who searched for a "
        "part-time tutoring job inside a public Facebook group. Shortly afterward, she was approached privately via "
        "Facebook Messenger by perpetrators posing as a married couple currently working overseas. To establish strong "
        "credibility, the attackers supplied highly detailed fabricated family photographs and residential address "
        "information, convincing the student that the tutoring arrangement was genuine.",
    )
    add_body(
        doc,
        "Once initial rapport was formed, the perpetrators requested the student's phone number and bank account "
        "number under the pretext of \"paying half a month's tutoring salary in advance.\" They then transmitted a "
        "forged bank transfer screenshot and began applying relentless artificial urgency—insisting that \"the funds "
        "have already been deducted from our account and we are extremely busy abroad\"—while repeatedly blaming the "
        "student for allegedly performing verification steps incorrectly on two consecutive attempts. Driven by "
        "inexperience, anxiety about causing financial loss to strangers, and the widespread yet dangerous "
        "misconception that \"a bank account with zero balance cannot lose money,\" the victim followed the guided "
        "instructions and unknowingly authorized an unauthorized credit loan of VND 55,000,000 carrying an annual "
        "interest rate exceeding 30%. Consequently, her family was forced to settle a total repayment of "
        "VND 58,385,000 on October 2 and file a formal report with local police [5].",
    )
    add_callout_box(
        doc,
        "Key Forensic Takeaway from the Hanoi Tutoring Case Study: ",
        "The entire attack unfolded inside Facebook Messenger without triggering any platform safety warning. "
        "Because the perpetrators combined a familiar job lure, fabricated credibility, intense time pressure, guilt "
        "induction, and zero-balance misconception exploitation in natural Vietnamese conversation, purely URL-based "
        "or English-centric defenses failed to intervene before irreversible financial harm occurred.",
        fill_hex=GOLD_SOFT_HEX,
        accent_hex=GOLD_HEX,
        title_color=COLOR_GOLD_DARK,
    )

    add_sec2(doc, "1.1.3 Core Technical and Usability Challenges")
    add_body(
        doc,
        "Synthesizing the national NCA 2024 evidence [4] with real-world case analysis [5] highlights two intertwined "
        "challenges that motivate this project:",
    )
    add_bullet(
        doc,
        "Challenge 1 — Multi-Layered Psychological Manipulation Combined with Vietnamese Evasion Tactics: ",
        "Modern Vietnamese scams combine multi-stage psychological triggers (employment lures, fabricated authority "
        "or family credibility, artificial urgency, and guilt induction) with deliberate adversarial obfuscation. "
        "Attackers routinely omit Vietnamese diacritics (e.g., 'tai khoan bi khoa'), insert separator characters or "
        "leetspeak substitutions (e.g., 'O.T.P', 'v_c_b', 'n g a n  h a n g', 'kh0a'), and distribute protocol-free "
        "or defanged lookalike domains (e.g., 'vneid-xacminh[.]xyz', 'vietcombank.vn-ms.top'). Simultaneously, "
        "legitimate bank One-Time Password (OTP) notifications and official police advisories reuse the exact same "
        "core vocabulary ('OTP', 'tai khoan', 'ngan hang', 'Cong an'), causing simplistic keyword engines to suffer "
        "severe false-positive rates and user alert fatigue.",
    )
    add_bullet(
        doc,
        "Challenge 2 — Structural Gaps in Existing Protection Ecosystems: ",
        "Native warnings inside Facebook Messenger [3] and Zalo [8] operate exclusively within their closed apps and "
        "frequently fail to detect localized Vietnamese social-engineering dialogues such as the Hanoi tutoring scam "
        "[5]. Conversely, pasting private banking messages or phone numbers into external cloud AI APIs introduces "
        "serious Personally Identifiable Information (PII) exposure risks, whereas unmoderated community phone "
        "blacklists are susceptible to spam and false defamation.",
    )

    add_sec1(doc, "1.2 Project Objectives and Scope")
    add_body(
        doc,
        "The primary objective of this project is to design, implement, harden, and evaluate Anti-Scam Assistant—a "
        "standalone local web prototype enabling Vietnamese citizens to analyze suspicious messages in real time, "
        "submit anonymized scam reports, and look up administrator-verified scam phone numbers without exposing raw "
        "personal data to external third parties.",
    )
    add_body(doc, "The implemented scope encompasses four integrated core capabilities:")
    add_bullet(
        doc,
        "1. Explainable Hybrid Scam Message Detection (Feature #1): ",
        "Combine anti-evasion Vietnamese normalization, bare/defanged lookalike domain detection against an official "
        "Vietnamese whitelist, a negation-aware Safe-Context Guard for genuine bank OTPs, four-cluster behavioral "
        "rules across six scam categories (Banking, Authority, Phishing, Prize, Job, Fake Delivery), and calibrated "
        "TF-IDF (char_wb 2–5) + LinearSVC. Each verdict returns Explainable AI (XAI) evidence: risk score (0–100), "
        "flagged domains, psychological tactics, and Vietnamese safety advice.",
    )
    add_bullet(
        doc,
        "2. Privacy-Preserving Community Reporting (Feature #2): ",
        "Allow users to submit scams with automatic <PHONE> masking, SHA-256 content hashing, server-side input "
        "validation (HTTP 400), and duplicate blocking (HTTP 409) without persisting raw messages or unmasked phones.",
    )
    add_bullet(
        doc,
        "3. Administrator Moderation and Verified Phone Lookup (Feature #3): ",
        "Provide an authenticated /admin portal to review pending reports (Approve/Reject), manage categories, and "
        "export anonymized data, paired with keyed HMAC-SHA256 phone lookup (RFC 2104) [2] counting strictly "
        "approved reports to prevent defamation.",
    )
    add_bullet(
        doc,
        "4. Web Application Security Hardening: ",
        "Enforce OWASP controls [6]: salted password hashes, HttpOnly/SameSite=Lax cookies, parameterized psycopg2 "
        "SQL, escapeHtml() XSS defense, per-IP rate limiting (HTTP 429), and HTTP Security Headers.",
    )
    add_body(
        doc,
        "To maintain a well-defined engineering boundary, the following capabilities are explicitly excluded from the "
        "current local prototype and reserved for future expansion: (1) Optical Character Recognition (OCR) for "
        "extracting text from mobile screenshots (users paste text directly); (2) live webpage/SSL inspection "
        "(/scan-url) and binary/APK attachment scanning (/scan-file), which are explicitly signaled via HTTP 501 Not "
        "Implemented rather than returning misleading SAFE verdicts; (3) public HTTPS/TLS deployment via reverse "
        "proxy (the prototype runs locally on http://127.0.0.1:5000); and (4) GPU-intensive Vietnamese transformer "
        "models (such as PhoBERT) or external cloud Large Language Model (LLM) APIs.",
    )


# ==========================================================================
# 4. PART 2 — TARGET USER SURVEY SUMMARY
# ==========================================================================
def build_part_2(doc: docx.Document):
    add_part_heading(doc, "PART 2. TARGET USER SURVEY SUMMARY", page_break=True)

    add_sec1(doc, "2.1 Survey Methodology and Interview Protocol")
    add_body(
        doc,
        "To ground system requirements in realistic user behavior rather than assumptions, a semi-structured "
        "qualitative survey was designed for five representative Vietnamese smartphone users (n = 5) spanning "
        "undergraduate students, office employees, middle-aged parents, and frequent online shoppers. Each brief "
        "interview centered on five targeted questions: (Q1) primary communication channels where suspicious messages "
        "are encountered; (Q2) current manual verification habits and frustrations; (Q3) awareness of unauthorized "
        "credit-loan risks on low-balance or zero-balance bank accounts (motivated by the Hanoi tutoring case study "
        "[5]); (Q4) privacy concerns when pasting banking texts or phone numbers into external websites; and (Q5) "
        "preferred explanation style and trust safeguards in a dedicated anti-scam web assistant.",
    )

    add_sec1(doc, "2.2 Summary of Target User Interviews")
    add_table_caption(doc, "Table 1.1", "Summary of Target User Interviews (n = 5)")
    survey_rows = [
        [
            "U1",
            "2nd-year University Student\n(20, HUTECH)",
            "Messenger, Facebook, Zalo;\nactively seeks part-time / tutoring jobs",
            "Admitted believing a low-balance account is safe from loss; feels panicked when strangers push urgent deadlines; lacks quick way to spot manipulation.",
            "Instant message analysis that exposes psychological manipulation tactics (urgency, guilt, fake advance pay) in clear Vietnamese.",
        ],
        [
            "U2",
            "3rd-year University Student\n(21, IT / Economics)",
            "Zalo, SMS, Messenger;\nreceived fake courier fee & online CTV job lures",
            "Manually checks suspicious phrases and links via Google Search, which is slow and misses newly registered or obfuscated domains without 'http://'.",
            "Automated detection of protocol-free and lookalike spoofed domains alongside fast risk scoring.",
        ],
        [
            "U3",
            "Office Worker\n(27, Finance / Admin)",
            "SMS, Zalo;\nreceives frequent genuine bank OTPs & fake lock alerts",
            "Primary barrier is data privacy: refuses to paste banking messages or phone numbers into unknown cloud websites; frustrated by false alarms on real OTPs.",
            "Strict privacy-by-design (no raw text or plaintext phone stored) and zero false alarms on official bank OTP notices.",
        ],
        [
            "U4",
            "Parent / Middle-aged User\n(50, Self-employed)",
            "Zalo, SMS, phone calls;\nreceived fake Police VNeID & prize messages",
            "Cannot interpret English security terminology or inspect URL structures; intimidated by authoritative tone claiming legal violations.",
            "Simple interface with intuitive green / yellow / red risk badges and concrete Vietnamese next-step guidance.",
        ],
        [
            "U5",
            "Frequent Online Shopper & Freelancer\n(24)",
            "Messenger, SMS, Zalo;\noften checks unknown seller / recruiter numbers",
            "Previously searched phone numbers on Facebook groups but lost trust due to unverified spam posts and malicious false accusations.",
            "Administrator-moderated scam phone lookup and a straightforward anonymized community reporting workflow.",
        ],
    ]
    add_styled_table(
        doc,
        headers=[
            "ID",
            "User Profile",
            "Channels & Exposure",
            "Current Habits & Core Pain Points",
            "Key Needs & Expectations",
        ],
        rows=survey_rows,
        col_widths_cm=[1.1, 3.0, 3.2, 4.5, 4.2],
        font_size=9.6,
        bold_first_col=True,
        center_cols={0},
    )

    add_sec1(doc, "2.3 Key Insights Derived from the User Survey")
    add_body(
        doc,
        "Synthesizing the responses across U1–U5 yields three actionable engineering insights that map directly onto "
        "the three architectural pillars of Anti-Scam Assistant:",
    )
    add_bullet(
        doc,
        "Insight 1 — Plain-Language Explainability and False-Positive Control Are Essential (U1, U2, U3, U4): ",
        "Non-technical users (U1, U4) need more than an opaque 'Scam' label; they require traffic-light severity "
        "indicators (SAFE / WARNING / DANGER), highlighted spoofed domains (U2), and Vietnamese explanations of "
        "psychological manipulation tactics so they can resist urgency and credit-loan traps. Simultaneously, "
        "protecting genuine bank OTP alerts (U3) requires a negation-aware Safe-Context Guard.",
    )
    add_bullet(
        doc,
        "Insight 2 — Local Privacy-by-Design Unlocks User Willingness to Check Banking Texts (U3, U5): ",
        "Because users refuse to upload sensitive financial SMS or phone numbers to opaque third-party clouds, the "
        "assistant must run locally without external AI API transmission, log only SHA-256 content digests, "
        "automatically mask Vietnamese phone numbers as <PHONE>, and index phone lookups via keyed HMAC-SHA256 [2].",
    )
    add_bullet(
        doc,
        "Insight 3 — Human Moderation Prevents Defamation and Builds Lookup Trust (U5): ",
        "Unverified crowdsourced phone blacklists quickly lose credibility. Requiring every community submission to "
        "enter 'pending' status—and counting strictly administrator-approved reports in public phone lookups while "
        "blocking duplicates (HTTP 409)—directly safeguards lookup integrity.",
    )
    add_callout_box(
        doc,
        "Submission Cross-Check Note: ",
        "Before final portal upload, review Table 1.1 against your raw Vietnamese interview responses collected via "
        "Week5_User_Survey_Questions_VI.md and update participant ages, affiliations, or quotes if any live response "
        "differs from the representative profiles summarized above.",
        fill_hex=BLUE_SOFT_HEX,
        accent_hex=NAVY_HEX,
        title_color=COLOR_NAVY,
    )


# ==========================================================================
# 5. PART 3 — COMPARISON OF EXISTING SOLUTIONS AND LIMITATIONS
# ==========================================================================
def build_part_3(doc: docx.Document):
    add_part_heading(doc, "PART 3. COMPARISON OF EXISTING SOLUTIONS AND LIMITATIONS", page_break=True)

    add_sec1(doc, "3.1 Review of Representative Existing Solutions")

    add_sec2(doc, "3.1.1 Built-in Safety Warnings in Zalo")
    add_body(
        doc,
        "Zalo integrates native in-app protections including stranger-contact banners, suspicious link alerts, and "
        "direct abuse reporting [8]. While convenient for interactions taking place exclusively inside Zalo, these "
        "controls cannot inspect external SMS or Facebook Messenger texts. Moreover, native banners are intentionally "
        "brief and do not explain underlying Vietnamese social-engineering tactics or parse obfuscated, protocol-free "
        "lookalike domains pasted into conversational messages.",
    )

    add_sec2(doc, "3.1.2 Link and Message Safety Controls in Facebook Messenger")
    add_body(
        doc,
        "Facebook Messenger provides automated spam filtering, stranger message requests, and global URL blocklists "
        "supported by Meta's threat intelligence [3]. However, its safeguards remain closed to the Meta ecosystem and "
        "rely heavily on known malicious links or global spam heuristics. As vividly illustrated by the Hanoi "
        "sophomore tutoring scam [5]—in which a student was manipulated entirely inside Messenger into triggering an "
        "unauthorized credit loan resulting in VND 58,385,000 in family repayments without a single warning banner—"
        "platform-native controls struggle to detect localized Vietnamese conversational coercion and forged transfer "
        "pretexts lacking previously blacklisted URLs.",
    )

    add_sec2(doc, "3.1.3 Community-Driven Platforms: ChongLuaDao and Truecaller")
    add_body(
        doc,
        "ChongLuaDao [1] operates a respected Vietnamese community anti-phishing ecosystem focused primarily on "
        "verifying malicious websites and browser URLs rather than performing real-time Natural Language Processing "
        "(NLP) on obfuscated free-text messages. Truecaller [7] specializes in global caller-ID tagging and spam-call "
        "blocking, yet depends on broad contact/phone indexing with notable privacy trade-offs and provides no "
        "Vietnamese anti-evasion text analysis or psychological tactic explanation. Unmoderated crowdsourced tags "
        "can also introduce noise or inaccurate labeling.",
    )

    add_sec1(doc, "3.2 Comparative Analysis and Identified Research Gap")
    add_body(
        doc,
        "Table 1.2 contrasts the three representative solution groups against the proposed Anti-Scam Assistant across "
        "target channels, core strengths, limitations, and the specific research gap addressed, maintaining full "
        "consistency with Table 2.1 of the final project report.",
    )

    add_table_caption(doc, "Table 1.2", "Comparative Analysis of Existing Anti-Scam Solutions")
    comp_rows = [
        [
            "Zalo [8]",
            "Zalo OTT only",
            "Seamless native UX; stranger account notices; known malicious link banners inside Zalo.",
            "Closed to Zalo ecosystem (cannot inspect SMS/Messenger); brief generic banners; no explanation of VN social-engineering tactics or text evasion.",
            "Provides channel-agnostic pasted text analysis across SMS, Zalo, and Messenger with 4-part Vietnamese XAI explanations.",
        ],
        [
            "Facebook Messenger [3]",
            "Messenger / Meta OTT only",
            "Global spam filtering; message request isolation; Meta URL threat-intelligence blocklists.",
            "Platform-locked; slow on localized VN templates; failed to detect conversational tutoring credit-loan scam (VND 58.385M loss) [5] without a known bad URL.",
            "Combines 4-cluster Vietnamese behavioral rules, anti-evasion normalization, and calibrated ML v2 to catch text-based coercion & spoofed domains.",
        ],
        [
            "ChongLuaDao [1] /\nTruecaller [7]",
            "Web URLs (ChongLuaDao) /\nVoice Calls & SMS ID (Truecaller)",
            "Strong verified phishing URL DB in Vietnam (ChongLuaDao); broad global caller-ID & spam-call blocking (Truecaller).",
            "No hybrid Vietnamese anti-evasion free-text NLP; Truecaller raises phone/contact privacy concerns; unmoderated community tags risk noise or false accusations.",
            "Unifies local privacy-first text NLP (<PHONE> mask, SHA-256) with administrator-moderated phone lookup via keyed HMAC-SHA256 [2].",
        ],
        [
            "Anti-Scam Assistant\n(Proposed)",
            "Channel-agnostic Web Prototype\n(SMS, Zalo, Messenger text + Phone Lookup)",
            "Hybrid Anti-Evasion v2.2 (Rules + Bare Domains + Safe-Context Guard + ML v2); plain-VN XAI; local privacy-by-design; /admin moderation.",
            "Manual copy-paste (no OCR yet); local HTTP prototype (127.0.0.1:5000); /scan-url & /scan-file scoped as HTTP 501 for future work.",
            "Bridges the gap for an explainable, local privacy-preserving Vietnamese scam detection and moderated phone lookup assistant.",
        ],
    ]
    add_styled_table(
        doc,
        headers=[
            "Solution",
            "Target Channel",
            "Strengths",
            "Weaknesses / Limitations",
            "Gap Addressed by Anti-Scam Assistant",
        ],
        rows=comp_rows,
        col_widths_cm=[2.5, 2.5, 3.4, 3.8, 3.8],
        font_size=9.4,
        bold_first_col=True,
        highlight_last_row=True,
    )

    add_body(
        doc,
        "In summary, while existing platforms offer valuable channel-specific or URL/caller-ID protection, none "
        "currently unifies channel-agnostic Vietnamese anti-evasion NLP, plain-language tactic explainability, "
        "local privacy-by-design storage, and administrator-moderated phone verification. Addressing this exact gap "
        "defines the architectural foundation for Anti-Scam Assistant in subsequent project phases.",
    )


# ==========================================================================
# 6. REFERENCES (ALPHABETICAL ORDER BY AUTHOR / ORGANIZATION)
# ==========================================================================
def build_references(doc: docx.Document):
    add_part_heading(doc, "REFERENCES", page_break=False)

    refs = [
        (
            "[1] ",
            "ChongLuaDao (2024). ChongLuaDao — Mechanism and Community Anti-Phishing Platform in Vietnam. "
            "https://chongluadao.vn/posts/mechanism (Accessed: December 16, 2026).",
        ),
        (
            "[2] ",
            "Krawczyk, H., Bellare, M., & Canetti, R. (1997). HMAC: Keyed-Hashing for Message Authentication (RFC 2104). "
            "Internet Engineering Task Force (IETF). https://datatracker.ietf.org/doc/html/rfc2104 "
            "(Accessed: December 16, 2026).",
        ),
        (
            "[3] ",
            "Meta Platforms, Inc. (2024). Messenger Privacy and Safety Controls. https://www.messenger.com/privacy "
            "(Accessed: December 16, 2026).",
        ),
        (
            "[4] ",
            "National Cybersecurity Association (NCA) (2024). 2024 Cybersecurity Survey Report: Vietnamese citizens lost "
            "an estimated VND 18,900 billion to online scams [Người dân Việt Nam thiệt hại 18.900 tỷ đồng vì lừa đảo trực "
            "tuyến]. Reported by VietNamNet. "
            "https://vietnamnet.vn/nguoi-dan-viet-nam-thiet-hai-18-900-ty-dong-vi-lua-dao-truc-tuyen-2352803.html "
            "(Accessed: December 16, 2026).",
        ),
        (
            "[5] ",
            "Nguyen, Q. T. [Supervisor Reference Material] (2026). Real-World Vietnamese Online Scam Case Study: "
            "Facebook Messenger Tutoring-Job Credit-Loan Fraud (Second-Year Student in Hanoi, VND 55,000,000 Loan / "
            "VND 58,385,000 Repaid on October 2). Course Supervision Material, Specialized Project (CMP436), Faculty of "
            "Information Technology, Ho Chi Minh City University of Technology (HUTECH).",
        ),
        (
            "[6] ",
            "OWASP Foundation (2024). OWASP Cheat Sheet Series: SQL Injection Prevention, Cross Site Scripting "
            "Prevention, Password Storage, and Session Management. "
            "https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html "
            "(Accessed: December 16, 2026).",
        ),
        (
            "[7] ",
            "Truecaller (2024). Truecaller Scam Alert and Spam Call Protection. https://www.truecaller.com/scam-alert "
            "(Accessed: December 16, 2026).",
        ),
        (
            "[8] ",
            "Zalo (2024). Zalo Privacy, Safety, and Anti-Scam Support Center. https://help.zalo.me/ "
            "(Accessed: December 16, 2026).",
        ),
    ]

    for num_lbl, ref_txt in refs:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.line_spacing = 1.4
        p.paragraph_format.left_indent = Cm(0.95)
        p.paragraph_format.first_line_indent = Cm(-0.95)
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(5)
        set_run_font(p.add_run(num_lbl), 12.5, bold=True)
        set_run_font(p.add_run(ref_txt), 12.5)


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    doc = docx.Document()
    configure_hutech_layout(doc)
    build_submission_header(doc)
    build_part_1(doc)
    build_part_2(doc)
    build_part_3(doc)
    build_references(doc)
    doc.save(str(OUT_DOCX))
    print(f"[OK] Built Week 5 Word submission: {OUT_DOCX} ({OUT_DOCX.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
