"""Build the complete academic English draft of Chapters 1 to 3
(`docs/week13_submission/Chapters_1_to_3_Draft_LeTruongKhoi.docx`)
formatted strictly to HUTECH Institute of International Education (IET) standards:

- Paper size: A4 (21.0 x 29.7 cm)
- Margins: Top 2.0 cm, Bottom 2.5 cm, Left 3.0 cm, Right 2.0 cm
- Font: Times New Roman throughout
- Chapter titles: 16 pt Bold (page break before each chapter)
- Level-1 headings (1.1, 2.1, 3.1): 14 pt Bold
- Level-2 headings (1.1.1, 2.1.1, 3.1.1): 14 pt Italic
- Body text: 13 pt, 1.5 line spacing, Justified
- Centered footer page numbering (PAGE field)
- Front matter: Title page, Table of Contents (Outline), List of Abbreviations,
  List of Tables, List of Figures
- Embeds all 7 figures (C4 C1/C2, ERD, Use Case, Metrics Chart, UI & Admin screenshots)
  and 4 structured tables grounded 100% in verified project artifacts.
"""

from __future__ import annotations

from pathlib import Path
import docx
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Inches, Pt, RGBColor

PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = PROJECT_ROOT / "docs" / "week13_submission"
OUT_DOCX = OUT_DIR / "Chapters_1_to_3_Draft_LeTruongKhoi.docx"

# Verified image assets
FIG_USECASE = PROJECT_ROOT / "docs" / "week12_submission" / "assets" / "UseCase_Week12.png"
FIG_C1 = PROJECT_ROOT / "docs" / "week6_diagrams" / "C1_System_Context.png"
FIG_C2 = PROJECT_ROOT / "docs" / "week6_diagrams" / "C2_Container.png"
FIG_ERD = PROJECT_ROOT / "docs" / "week6_diagrams" / "ERD_Preliminary.png"
FIG_CHART = PROJECT_ROOT / "docs" / "week12_submission" / "assets" / "chart_v22_metrics.png"
FIG_UI_HOME = PROJECT_ROOT / "docs" / "week11_submission" / "screenshots" / "02_ui_polished_home_scanner.png"
FIG_UI_ADMIN = PROJECT_ROOT / "docs" / "week11_submission" / "screenshots" / "05_ui_polished_admin_dashboard.png"

FONT_NAME = "Times New Roman"
NAVY_HEX = "13315C"
SUBTLE_HEX = "F1F5F9"
BORDER_HEX = "CBD5E1"
COLOR_BLACK = RGBColor(0x00, 0x00, 0x00)
COLOR_NAVY = RGBColor(0x13, 0x31, 0x5C)
COLOR_MUTED = RGBColor(0x33, 0x41, 0x55)


def set_run_font(run, size_pt: float, bold: bool = False, italic: bool = False, color: RGBColor = COLOR_BLACK):
    run.font.name = FONT_NAME
    run.font.size = Pt(size_pt)
    run.bold = bold
    run.italic = italic
    run.font.color.rgb = color
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(attr), FONT_NAME)


def configure_document(doc: docx.Document):
    section = doc.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(2.5)
    section.left_margin = Cm(3.0)
    section.right_margin = Cm(2.0)
    section.different_first_page_header_footer = True

    normal = doc.styles["Normal"]
    normal.font.name = FONT_NAME
    normal.font.size = Pt(13)
    normal.font.color.rgb = COLOR_BLACK
    rpr = normal.element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(attr), FONT_NAME)
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    # Footer with centered PAGE field (skipped on cover page via different_first_page_header_footer)
    footer = section.footer
    fp = footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fp.paragraph_format.space_before = Pt(0)
    fp.paragraph_format.space_after = Pt(0)

    r_begin = fp.add_run()
    set_run_font(r_begin, 11, color=COLOR_MUTED)
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    r_begin._element.append(fld_begin)

    r_instr = fp.add_run()
    set_run_font(r_instr, 11, color=COLOR_MUTED)
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    r_instr._element.append(instr)

    r_sep = fp.add_run()
    set_run_font(r_sep, 11, color=COLOR_MUTED)
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    r_sep._element.append(fld_sep)

    r_end = fp.add_run()
    set_run_font(r_end, 11, color=COLOR_MUTED)
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    r_end._element.append(fld_end)


def add_chapter_title(doc: docx.Document, title: str, page_break: bool = True):
    if page_break:
        doc.add_page_break()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(14)
    p.paragraph_format.line_spacing = 1.3
    p.paragraph_format.keep_with_next = True
    run = p.add_run(title)
    set_run_font(run, 16, bold=True, color=COLOR_NAVY)
    return p


def add_h1(doc: docx.Document, text: str):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.3
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    set_run_font(run, 14, bold=True, color=COLOR_BLACK)
    return p


def add_h2(doc: docx.Document, text: str):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(9)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.3
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    set_run_font(run, 14, bold=False, italic=True, color=COLOR_BLACK)
    return p


def add_body(doc: docx.Document, text: str, space_after: float = 6.0):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    run = p.add_run(text)
    set_run_font(run, 13)
    return p


def add_bullet(doc: docx.Document, lead_bold: str, body_text: str):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.left_indent = Cm(0.75)
    p.paragraph_format.first_line_indent = Cm(-0.35)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(4)
    r_dot = p.add_run("•  ")
    set_run_font(r_dot, 13, bold=True)
    if lead_bold:
        r_lead = p.add_run(lead_bold)
        set_run_font(r_lead, 13, bold=True)
    r_txt = p.add_run(body_text)
    set_run_font(r_txt, 13)
    return p


def add_table_caption(doc: docx.Document, label: str, title: str):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.25
    p.paragraph_format.keep_with_next = True
    r1 = p.add_run(f"{label}: ")
    set_run_font(r1, 12, bold=True, color=COLOR_NAVY)
    r2 = p.add_run(title)
    set_run_font(r2, 12, italic=True, color=COLOR_BLACK)
    return p


def set_cell_shading(cell, fill_hex: str):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_cell_margins(cell, top=80, bottom=80, left=110, right=110):
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_mar = OxmlElement("w:tcMar")
    for side, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tc_mar.append(node)
    tc_pr.append(tc_mar)


def style_table_borders(table):
    tbl_pr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="6" w:space="0" w:color="{NAVY_HEX}"/>'
        f'<w:bottom w:val="single" w:sz="6" w:space="0" w:color="{NAVY_HEX}"/>'
        f'<w:left w:val="single" w:sz="4" w:space="0" w:color="{BORDER_HEX}"/>'
        f'<w:right w:val="single" w:sz="4" w:space="0" w:color="{BORDER_HEX}"/>'
        f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="{BORDER_HEX}"/>'
        f'<w:insideV w:val="single" w:sz="4" w:space="0" w:color="{BORDER_HEX}"/>'
        f"</w:tblBorders>"
    )
    tbl_pr.append(borders)


def add_styled_table(
    doc: docx.Document,
    headers: list[str],
    rows: list[list[str]],
    col_widths_cm: list[float],
    font_size: float = 10.5,
    bold_first_col: bool = True,
    center_cols: set[int] | None = None,
):
    center_cols = center_cols or set()
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    style_table_borders(table)

    # Header row (repeat on page splits)
    hdr_row = table.rows[0]
    tr_pr = hdr_row._tr.get_or_add_trPr()
    tr_pr.append(OxmlElement("w:tblHeader"))
    for idx, text in enumerate(headers):
        cell = hdr_row.cells[idx]
        cell.width = Cm(col_widths_cm[idx])
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_shading(cell, NAVY_HEX)
        set_cell_margins(cell, top=90, bottom=90, left=100, right=100)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if idx in center_cols else WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.15
        run = p.add_run(text)
        set_run_font(run, font_size, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF))

    for r_idx, row_vals in enumerate(rows):
        row = table.rows[r_idx + 1]
        tr_pr = row._tr.get_or_add_trPr()
        tr_pr.append(OxmlElement("w:cantSplit"))
        bg = SUBTLE_HEX if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate(row_vals):
            cell = row.cells[c_idx]
            cell.width = Cm(col_widths_cm[c_idx])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            if bg != "FFFFFF":
                set_cell_shading(cell, bg)
            set_cell_margins(cell, top=75, bottom=75, left=100, right=100)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if c_idx in center_cols else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.15
            run = p.add_run(val)
            set_run_font(run, font_size, bold=(bold_first_col and c_idx == 0))

    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_before = Pt(0)
    spacer.paragraph_format.space_after = Pt(4)
    return table


def add_figure(doc: docx.Document, image_path: Path, fig_label: str, caption_text: str, width_cm: float = 15.2):
    if not image_path.exists():
        raise FileNotFoundError(f"Missing figure asset: {image_path}")
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(8)
    p_img.paragraph_format.space_after = Pt(4)
    p_img.paragraph_format.line_spacing = 1.0
    p_img.paragraph_format.keep_with_next = True
    run = p_img.add_run()
    run.add_picture(str(image_path), width=Cm(width_cm))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(0)
    p_cap.paragraph_format.space_after = Pt(10)
    p_cap.paragraph_format.line_spacing = 1.2
    r1 = p_cap.add_run(f"{fig_label}: ")
    set_run_font(r1, 11.5, bold=True, color=COLOR_NAVY)
    r2 = p_cap.add_run(caption_text)
    set_run_font(r2, 11.5, italic=True, color=COLOR_BLACK)


# ==========================================================================
# FRONT MATTER
# ==========================================================================
def build_front_matter(doc: docx.Document):
    # Cover / Title Page
    lines_top = [
        ("HO CHI MINH CITY UNIVERSITY OF TECHNOLOGY (HUTECH)", 14, True, COLOR_NAVY),
        ("INSTITUTE OF INTERNATIONAL EDUCATION (IET)", 13, True, COLOR_NAVY),
        ("FACULTY OF INFORMATION TECHNOLOGY", 13, False, COLOR_MUTED),
    ]
    for txt, sz, bld, col in lines_top:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.line_spacing = 1.25
        r = p.add_run(txt)
        set_run_font(r, sz, bold=bld, color=col)

    for _ in range(3):
        doc.add_paragraph()

    p_type = doc.add_paragraph()
    p_type.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_type.paragraph_format.space_after = Pt(10)
    r = p_type.add_run("SPECIALIZED PROJECT REPORT — DRAFT (CHAPTERS 1–3)")
    set_run_font(r, 14, bold=True, color=COLOR_MUTED)

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(6)
    p_title.paragraph_format.space_after = Pt(8)
    p_title.paragraph_format.line_spacing = 1.35
    r = p_title.add_run("ANTI-SCAM ASSISTANT:\nA HYBRID VIETNAMESE SCAM MESSAGE DETECTION, ANONYMIZED REPORTING, AND VERIFIED PHONE LOOKUP SYSTEM")
    set_run_font(r, 17, bold=True, color=COLOR_NAVY)

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.paragraph_format.space_after = Pt(24)
    r = p_sub.add_run("Course: Specialized IT Project (CMP4401) — Week 13 Submission")
    set_run_font(r, 13, italic=True, color=COLOR_MUTED)

    for _ in range(2):
        doc.add_paragraph()

    meta_rows = [
        ["Student Name", "Le Truong Khoi"],
        ["Student ID", "2380614604"],
        ["Class", "23DTHQA3"],
        ["Major", "Information Technology"],
        ["Academic Term", "Semester 1, 2026–2027"],
    ]
    add_styled_table(
        doc,
        headers=["Project Metadata", "Details"],
        rows=meta_rows,
        col_widths_cm=[5.2, 10.0],
        font_size=12.0,
        bold_first_col=True,
    )

    for _ in range(3):
        doc.add_paragraph()

    p_loc = doc.add_paragraph()
    p_loc.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p_loc.add_run("Ho Chi Minh City, December 2026")
    set_run_font(r, 13, bold=True, color=COLOR_NAVY)

    # Table of Contents (Outline)
    add_chapter_title(doc, "TABLE OF CONTENTS (OUTLINE)", page_break=True)
    toc_entries = [
        ("LIST OF ABBREVIATIONS", True, 0),
        ("LIST OF TABLES", True, 0),
        ("LIST OF FIGURES", True, 0),
        ("CHAPTER 1. INTRODUCTION", True, 0),
        ("1.1 Background and Problem Statement", False, 1),
        ("1.2 Objectives and Scope", False, 1),
        ("1.3 Methodology and Report Structure", False, 1),
        ("CHAPTER 2. THEORETICAL BACKGROUND", True, 0),
        ("2.1 Overview of Online Scams and Social Engineering", False, 1),
        ("2.1.1 Concepts of Online Scams and Social Engineering", False, 2),
        ("2.1.2 Target Scam Categories in the Vietnamese Context", False, 2),
        ("2.1.3 Linguistic and Evasion Characteristics of Vietnamese Scam Messages", False, 2),
        ("2.2 NLP and Machine Learning Techniques for Scam Text Classification", False, 1),
        ("2.2.1 Vietnamese Text Normalization and Anti-Evasion Preprocessing", False, 2),
        ("2.2.2 Feature Representation Using TF-IDF Character N-grams", False, 2),
        ("2.2.3 Classification with Calibrated Linear Support Vector Machines", False, 2),
        ("2.2.4 Hybrid Detection Paradigm: Behavioral Rules, Domain Analysis, and ML", False, 2),
        ("2.2.5 Evaluation Metrics and Theoretical Comparison with Transformer Models", False, 2),
        ("2.3 Explainable AI for User-Facing Scam Warnings", False, 1),
        ("2.3.1 Importance of Explainability for Non-Technical End Users", False, 2),
        ("2.3.2 Four-Component User-Facing Explanation Framework", False, 2),
        ("2.4 Survey of Existing Solutions", False, 1),
        ("2.4.1 Built-in Safety Warnings in Zalo", False, 2),
        ("2.4.2 Link and Message Safety Controls in Facebook Messenger", False, 2),
        ("2.4.3 Community-Driven Platforms: ChongLuaDao and Truecaller", False, 2),
        ("2.4.4 Comparative Analysis and Research Gap Addressed", False, 2),
        ("2.5 Platform and System Technologies", False, 1),
        ("2.5.1 Client-Server Web Architecture and Implemented Stack", False, 2),
        ("2.5.2 Security-by-Design, Privacy Anonymization, and Foundational Standards", False, 2),
        ("CHAPTER 3. SYSTEM ANALYSIS, DESIGN, AND IMPLEMENTATION", True, 0),
        ("3.1 System Requirements and Use Case Analysis", False, 1),
        ("3.2 System Architecture (C4 Model)", False, 1),
        ("3.3 Database Design and Privacy-by-Design", False, 1),
        ("3.4 Core Module Implementation and Security Hardening", False, 1),
        ("3.5 System Verification and Preliminary Evaluation", False, 1),
        ("REFERENCES", True, 0),
    ]
    for title, is_bold, level in toc_entries:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.left_indent = Cm(level * 0.75)
        p.paragraph_format.space_before = Pt(2 if is_bold else 0)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.line_spacing = 1.25
        r = p.add_run(title)
        set_run_font(r, 12.5 if is_bold else 12.0, bold=is_bold, italic=(level == 2), color=COLOR_NAVY if is_bold else COLOR_BLACK)

    # List of Abbreviations
    add_chapter_title(doc, "LIST OF ABBREVIATIONS", page_break=True)
    abbr_rows = [
        ["AI", "Artificial Intelligence"],
        ["API", "Application Programming Interface"],
        ["C4", "Context, Containers, Components, and Code (Architecture Model)"],
        ["CSRF", "Cross-Site Request Forgery"],
        ["CSV", "Comma-Separated Values"],
        ["DOM", "Document Object Model"],
        ["ERD", "Entity-Relationship Diagram"],
        ["FN / FP", "False Negative / False Positive"],
        ["FR / NFR", "Functional Requirement / Non-Functional Requirement"],
        ["HMAC-SHA256", "Hash-Based Message Authentication Code using SHA-256"],
        ["HTTP / HTTPS", "Hypertext Transfer Protocol / Hypertext Transfer Protocol Secure"],
        ["LLM", "Large Language Model"],
        ["ML", "Machine Learning"],
        ["NFC", "Unicode Normalization Form Canonical Composition"],
        ["NLP", "Natural Language Processing"],
        ["OCR", "Optical Character Recognition"],
        ["OTP", "One-Time Password"],
        ["OTT", "Over-The-Top (Messaging Applications such as Zalo, Messenger)"],
        ["OWASP", "Open Worldwide Application Security Project"],
        ["PII", "Personally Identifiable Information"],
        ["PK / FK / UQ / IDX", "Primary Key / Foreign Key / Unique Constraint / Index"],
        ["REST", "Representational State Transfer"],
        ["ROC-AUC", "Receiver Operating Characteristic — Area Under the Curve"],
        ["SHA-256", "Secure Hash Algorithm 256-bit"],
        ["SMS", "Short Message Service"],
        ["SQL / SQLi", "Structured Query Language / SQL Injection"],
        ["SVM", "Support Vector Machine (LinearSVC)"],
        ["TF-IDF", "Term Frequency–Inverse Document Frequency"],
        ["TLD", "Top-Level Domain"],
        ["TN / TP", "True Negative / True Positive"],
        ["URL", "Uniform Resource Locator"],
        ["XAI", "Explainable Artificial Intelligence"],
        ["XSS", "Cross-Site Scripting"],
    ]
    add_styled_table(
        doc,
        headers=["Abbreviation", "Full Term"],
        rows=abbr_rows,
        col_widths_cm=[4.2, 11.8],
        font_size=10.5,
        bold_first_col=True,
    )

    # List of Tables & List of Figures (clean combined page)
    add_chapter_title(doc, "LIST OF TABLES", page_break=True)
    lot_rows = [
        ["Table 2.1", "Comparison of Selected Scam Detection Solutions", "Chapter 2 (Sec. 2.4.4)"],
        ["Table 2.2", "Implemented and Supporting Technology Stack of Anti-Scam Assistant", "Chapter 2 (Sec. 2.5.2)"],
        ["Table 3.1", "PostgreSQL Relational Database Schema (anti_scam) and Privacy Controls", "Chapter 3 (Sec. 3.3)"],
        ["Table 3.2", "Out-of-Sample Evaluation Comparison Across Engine Versions (TEST_C & test_v2)", "Chapter 3 (Sec. 3.5)"],
    ]
    add_styled_table(
        doc,
        headers=["Table", "Caption", "Section"],
        rows=lot_rows,
        col_widths_cm=[2.6, 9.8, 3.6],
        font_size=11.0,
        bold_first_col=True,
    )

    p_lof_head = doc.add_paragraph()
    p_lof_head.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_lof_head.paragraph_format.space_before = Pt(18)
    p_lof_head.paragraph_format.space_after = Pt(12)
    p_lof_head.paragraph_format.keep_with_next = True
    r_lof = p_lof_head.add_run("LIST OF FIGURES")
    set_run_font(r_lof, 16, bold=True, color=COLOR_NAVY)

    lof_rows = [
        ["Figure 3.1", "Use Case Diagram of Anti-Scam Assistant (Live Demo Scope Highlighted)", "Chapter 3 (Sec. 3.1)"],
        ["Figure 3.2", "C1 System Context Diagram of Anti-Scam Assistant", "Chapter 3 (Sec. 3.2)"],
        ["Figure 3.3", "C2 Container Architecture Diagram of Anti-Scam Assistant", "Chapter 3 (Sec. 3.2)"],
        ["Figure 3.4", "Entity-Relationship Diagram (ERD) of the anti_scam PostgreSQL Database", "Chapter 3 (Sec. 3.3)"],
        ["Figure 3.5", "Precision, Recall, and F1-Score Progression Across Engine Versions", "Chapter 3 (Sec. 3.5)"],
        ["Figure 3.6", "End-User Web Interface — Message Check and Explainable Warning Panel", "Chapter 3 (Sec. 3.5)"],
        ["Figure 3.7", "Administrator Moderation Dashboard (/admin)", "Chapter 3 (Sec. 3.5)"],
    ]
    add_styled_table(
        doc,
        headers=["Figure", "Caption", "Section"],
        rows=lof_rows,
        col_widths_cm=[2.6, 9.8, 3.6],
        font_size=11.0,
        bold_first_col=True,
    )


# ==========================================================================
# CHAPTER 1. INTRODUCTION
# ==========================================================================
def build_chapter_1(doc: docx.Document):
    add_chapter_title(doc, "CHAPTER 1. INTRODUCTION", page_break=True)

    add_h1(doc, "1.1 Background and Problem Statement")
    add_body(
        doc,
        "Over the past several years, digital financial services, e-commerce logistics, and national digital identity platforms "
        "(such as VNeID) have expanded rapidly across Vietnam. While these services deliver substantial convenience, they have "
        "also become prime targets for organized online fraud carried out through Short Message Service (SMS) and Over-The-Top "
        "(OTT) messaging applications including Zalo and Facebook Messenger. Threat actors routinely impersonate commercial banks "
        "(e.g., Vietcombank, BIDV, MB Bank, Techcombank), law enforcement and public authorities, parcel couriers, and online "
        "recruiters to deceive ordinary citizens into disclosing One-Time Passwords (OTPs), clicking counterfeit links, or "
        "transferring money under acute psychological pressure.",
    )
    add_body(
        doc,
        "Detecting Vietnamese scam messages reliably poses two intertwined technical challenges. First, attackers actively evade "
        "naive keyword filters by omitting Vietnamese diacritics (e.g., 'tai khoan bi khoa'), injecting separator characters or "
        "leetspeak substitutions (e.g., 'O.T.P', 'o-t-p', 'v_c_b', 'n g a n   h a n g', 'kh0a'), and distributing protocol-free "
        "or defanged lookalike domains (e.g., 'vietcombank.vn-ms.top', 'vneid-xacminh[.]xyz'). Second, legitimate bank OTP "
        "notifications and official police anti-scam advisories share substantial vocabulary with fraudulent messages ('OTP', "
        "'tai khoan', 'ngan hang', 'Cong an'), causing simplistic rule engines or poorly calibrated classifiers to produce severe "
        "false alarms and user alert fatigue.",
    )
    add_body(
        doc,
        "At the same time, existing anti-scam channels leave critical usability and privacy gaps. Platform-specific warnings inside "
        "Zalo or Facebook Messenger do not cover cross-channel SMS texts and seldom explain the underlying manipulation tactics. "
        "Meanwhile, forwarding suspicious personal messages to third-party cloud APIs introduces privacy risks, and unmoderated "
        "community phone lookup lists are susceptible to false accusations and defamation. There is therefore a clear practical "
        "need for a standalone, privacy-preserving, and explainable web application tailored specifically to Vietnamese scam "
        "messages and verified phone lookup.",
    )

    add_h1(doc, "1.2 Objectives and Scope")
    add_body(
        doc,
        "The primary objective of this project is to design, implement, harden, and empirically evaluate Anti-Scam Assistant—a "
        "standalone web-based system that enables Vietnamese end users to verify suspicious messages in real time, submit "
        "anonymized scam reports, and query administrator-verified scam phone numbers without exposing raw personal data.",
    )
    add_body(doc, "Specifically, the implemented scope of the current release encompasses four core deliverables:")
    add_bullet(
        doc,
        "Explainable Hybrid Scam Message Detection (Feature #1): ",
        "Combine anti-evasion Vietnamese text normalization, protocol-free and defanged spoofed domain extraction, four-cluster "
        "behavioral scam rules with a negation-aware Safe-Context Guard, and a calibrated machine learning classifier "
        "(TF-IDF char_wb 2–5 + Calibrated LinearSVC, model v2) to classify messages across six Vietnamese scam categories "
        "with clear risk scores, flagged domains, detected manipulation tactics, and actionable recommendations.",
    )
    add_bullet(
        doc,
        "Privacy-Preserving Community Reporting (Feature #2): ",
        "Allow users to report suspicious messages with automatic Vietnamese phone masking (<PHONE>), SHA-256 content hashing, "
        "keyed HMAC-SHA256 phone indexing, server-side input validation, and duplicate report prevention (HTTP 409) without "
        "storing raw messages or raw phone numbers.",
    )
    add_bullet(
        doc,
        "Administrator Moderation and Verified Phone Lookup (Feature #3): ",
        "Provide an authenticated administrative portal (/admin) for reviewing pending reports (Approve/Reject), monitoring "
        "system statistics, managing scam categories, and exporting anonymized approved datasets, coupled with a public phone "
        "lookup endpoint that exclusively aggregates administrator-approved reports to prevent unverified defamation.",
    )
    add_bullet(
        doc,
        "Defense-in-Depth Security Hardening and Verification: ",
        "Enforce OWASP, Cisco Ethical Hacker, and AWS Security Foundations best practices—including salted password hashes, "
        "HttpOnly/SameSite session cookies, 100% parameterized SQL queries, XSS escaping, per-IP rate limiting (HTTP 429), "
        "HTTP security headers, and automated verification across 23 system test cases.",
    )
    add_body(
        doc,
        "To maintain engineering focus and transparency, the following capabilities are explicitly defined as out of scope for "
        "the current local release and documented as planned future extensions: (1) Optical Character Recognition (OCR) for "
        "extracting text from SMS/Zalo screenshots (users currently paste text directly); (2) live deep URL/webpage/SSL "
        "inspection (/scan-url) and binary/APK attachment scanning (/scan-file), both of which intentionally return HTTP 501 "
        "Not Implemented rather than misleadingly returning SAFE; and (3) GPU-intensive Vietnamese transformer models (PhoBERT) "
        "or external Large Language Model (LLM) APIs, which remain future enhancements once privacy-preserving local inference "
        "infrastructure is provisioned.",
    )

    add_h1(doc, "1.3 Methodology and Report Structure")
    add_body(
        doc,
        "This project follows an iterative software engineering and empirical evaluation methodology spanning four stages: "
        "(1) domain analysis of real Vietnamese scam patterns and architecture modeling using the C4 framework and relational "
        "ERD design; (2) data curation and leak-free dataset partitioning (removing machine-translated and pure promotional spam "
        "samples to build dataset_v2 and reserving an independent real-world SMS benchmark TEST_C); (3) incremental implementation "
        "and security hardening of the Flask API, PostgreSQL repository, hybrid Anti-Evasion v2.2 engine, and user-facing web "
        "interface; and (4) objective verification combining a 23-case automated functional/security test suite with quantitative "
        "out-of-sample classification benchmarks (Accuracy, Precision, Recall, F1-score, Confusion Matrix, and latency).",
    )
    add_body(doc, "The remainder of this draft report is organized into two subsequent chapters:")
    add_bullet(
        doc,
        "Chapter 2 — Theoretical Background: ",
        "Presents the conceptual foundations of online scams and social engineering in Vietnam, NLP and machine learning "
        "classification techniques for Vietnamese text, Explainable AI (XAI) principles, a comparative survey of existing "
        "anti-scam solutions (Zalo, Facebook Messenger, ChongLuaDao, and Truecaller), and the software/security technology stack.",
    )
    add_bullet(
        doc,
        "Chapter 3 — System Analysis, Design, and Implementation: ",
        "Details functional and non-functional requirements, UML Use Case analysis, C4 architecture diagrams (C1 and C2), the "
        "PostgreSQL relational schema (ERD) with privacy-by-design controls, core implementation of the Hybrid Anti-Evasion v2.2 "
        "engine and five security layers, and verified functional/out-of-sample evaluation results.",
    )


# ==========================================================================
# CHAPTER 2. THEORETICAL BACKGROUND (INHERITED & REFINED FROM WEEK 8)
# ==========================================================================
def build_chapter_2(doc: docx.Document):
    add_chapter_title(doc, "CHAPTER 2. THEORETICAL BACKGROUND", page_break=True)

    add_body(
        doc,
        "This chapter establishes the theoretical and technical foundation for the design and implementation of Anti-Scam "
        "Assistant, a web-based Vietnamese scam message detection, anonymous community reporting, and verified phone number "
        "lookup system. The chapter examines the mechanics of online scams and social engineering, Natural Language Processing "
        "(NLP) and Machine Learning (ML) classification pipelines tailored to Vietnamese text, Explainable AI (XAI) principles "
        "for user-facing warnings, a comparative survey of existing anti-scam solutions, and the implemented software and "
        "security technology stack.",
    )

    add_h1(doc, "2.1 Overview of Online Scams and Social Engineering")
    add_h2(doc, "2.1.1 Concepts of Online Scams and Social Engineering")
    add_body(
        doc,
        "Online scams refer to deceptive schemes conducted through digital communication channels—most commonly Short Message "
        "Service (SMS), Over-The-Top (OTT) messaging applications such as Zalo and Facebook Messenger, and web links—to "
        "fraudulently obtain money, credentials, One-Time Passwords (OTP), or sensitive personal data from victims. Unlike purely "
        "technical exploits that target software vulnerabilities, modern messaging scams predominantly rely on social engineering: "
        "the psychological manipulation of human decision-making to bypass rational verification.",
    )
    add_body(
        doc,
        "Across real-world Vietnamese fraud incidents, attackers systematically combine five core psychological triggers: "
        "(1) urgency and artificial time pressure (e.g., threatening account suspension within two hours), (2) impersonation of "
        "trusted authority (such as banks, police agencies, or utility providers), (3) fear of legal or financial loss (e.g., "
        "allegations of money laundering or arrest warrants), (4) greed and abnormal financial incentives (e.g., high-commission "
        "online tasks or unsolicited high-value prizes), and (5) familiarity with routine everyday interactions (e.g., parcel "
        "deliveries or biometric account updates). Understanding these behavioral patterns is essential because lexical "
        "indicators alone change rapidly as scammers adapt their wording.",
    )

    add_h2(doc, "2.1.2 Target Scam Categories in the Vietnamese Context")
    add_body(
        doc,
        "Based on recurring fraud patterns reported in Vietnam and reflected in the PostgreSQL taxonomy (scam_categories) of "
        "Anti-Scam Assistant, this project focuses on six primary scam categories:",
    )
    add_bullet(
        doc,
        "Banking Scam (Lừa đảo ngân hàng): ",
        "Messages impersonating commercial banks (e.g., Vietcombank, MB Bank, BIDV, Techcombank) claiming abnormal transactions, "
        "locked accounts, or mandatory biometric verification to steal login credentials and OTP codes.",
    )
    add_bullet(
        doc,
        "Authority Scam (Giả danh cơ quan nhà nước / Công an): ",
        "Messages impersonating police departments, courts, tax offices, or national digital identity services (VNeID) "
        "threatening prosecution, unpaid traffic fines, or service disconnection to coerce victims into opening counterfeit "
        "domains or installing malicious APK files.",
    )
    add_bullet(
        doc,
        "Phishing Scam (Lừa đảo giả mạo / Phishing): ",
        "General credential-harvesting schemes using deceptive links, brand lookalike domains, or social media account lock "
        "warnings to capture passwords and verification codes.",
    )
    add_bullet(
        doc,
        "Prize Scam (Lừa đảo trúng thưởng): ",
        "Unsolicited notifications claiming the recipient won smartphones, motorbikes, or cash vouchers, followed by requests to "
        "pay upfront processing fees or visit fraudulent redemption links.",
    )
    add_bullet(
        doc,
        "Job Scam (Lừa đảo việc làm): ",
        "Recruitment lures promising easy work-from-home income with no experience, gradually drawing victims into prepaid "
        "task-completion schemes promising escalating commissions.",
    )
    add_bullet(
        doc,
        "Fake Delivery Scam (Lừa đảo giao hàng giả): ",
        "Messages pretending to be couriers or postal offices reporting unpaid shipping fees or held parcels to trick recipients "
        "into transferring money or clicking fraudulent confirmation links.",
    )

    add_h2(doc, "2.1.3 Linguistic and Evasion Characteristics of Vietnamese Scam Messages")
    add_body(
        doc,
        "Automated detection of Vietnamese scam messages faces distinctive linguistic and adversarial challenges. Legitimate and "
        "fraudulent Vietnamese SMS messages are frequently written without diacritics (e.g., 'tai khoan bi khoa'), employ "
        "informal abbreviations (e.g., 'QK', 'GD', 'CTV', 'SDT'), and mix Vietnamese words with English banking or technical "
        "terms. Furthermore, adversaries actively attempt to evade static keyword filters through character splitting (e.g., "
        "'O.T.P', 'o-t-p', 'v_c_b', 'n g a n   h a n g'), zero-width Unicode characters, leetspeak substitutions (e.g., 'kh0a', "
        "'0tp', 'v1etcombank'), and protocol-free or defanged lookalike domains (e.g., 'vietcombank.vn-ms.top', "
        "'vneid-xacminh[.]xyz', or 'techcombank.vn-ctt .vip'). At the same time, legitimate banking OTP alerts and telecom "
        "advisories share overlapping vocabulary ('OTP', 'tai khoan', 'ngan hang'), creating a high risk of false positives if "
        "negation and security advisory context are ignored.",
    )

    add_h1(doc, "2.2 NLP and Machine Learning Techniques for Scam Text Classification")
    add_h2(doc, "2.2.1 Vietnamese Text Normalization and Anti-Evasion Preprocessing")
    add_body(
        doc,
        "Preprocessing converts raw, noisy text into standardized representations suitable for both deterministic analysis and "
        "statistical modeling. In Anti-Scam Assistant, baseline normalization applies Unicode Canonical Composition (NFC) and "
        "whitespace collapsing to ensure deterministic hashing and consistent model inference. To counter deliberate "
        "filter-evasion tactics without corrupting URLs or numerical values, the anti-evasion preprocessing layer removes "
        "invisible zero-width characters, temporarily protects URL and domain spans, merges delimiter- or space-separated "
        "characters (such as 'O.T.P', 'v_c_b', and 'n g a n   h a n g'), applies token-level leetspeak normalization strictly to "
        "letter-bearing tokens, and constructs a parallel accent-stripped (ASCII) representation for diacritic-insensitive rule "
        "matching.",
    )
    add_body(
        doc,
        "During dataset preparation and community reporting, privacy-preserving entity masking replaces sensitive personal "
        "identifiers with canonical placeholders such as <PHONE>, <BANK_ACC>, <MONEY>, <NUMBER>, and <NAME>. This "
        "standardization both protects personally identifiable information (PII) and prevents the classifier from memorizing "
        "arbitrary phone numbers or monetary values instead of generalizable scam language.",
    )

    add_h2(doc, "2.2.2 Feature Representation Using TF-IDF Character N-grams")
    add_body(
        doc,
        "Term Frequency–Inverse Document Frequency (TF-IDF) quantifies the discriminative importance of tokens by weighting local "
        "frequency against inverse corpus prevalence (Almeida et al., 2011). While word-level TF-IDF struggles with Vietnamese "
        "word segmentation ambiguity, missing diacritics, and intentional misspellings, word-boundary character n-grams "
        "(analyzer='char_wb', ngram_range=(2, 5), min_df=2, sublinear_tf=True) capture subword stems, compound syllables, and "
        "morphological variations without requiring an external Vietnamese word segmenter. Sublinear term-frequency scaling "
        "(1 + log(tf)) further dampens the effect of repeated terms in long messages.",
    )

    add_h2(doc, "2.2.3 Classification with Calibrated Linear Support Vector Machines")
    add_body(
        doc,
        "Linear Support Vector Classification (LinearSVC) is well suited to high-dimensional, sparse TF-IDF feature spaces due to "
        "its maximum-margin optimization objective, strong generalization on medium-sized datasets, and sub-millisecond inference "
        "speed on CPU hardware (Pedregosa et al., 2011). To address class imbalance between normal and scam messages, "
        "class_weight='balanced' automatically adjusts misclassification penalties inversely proportional to class frequencies. "
        "Because raw SVM decision margins are not directly interpretable as probabilities, CalibratedClassifierCV (3-fold "
        "cross-validation) wraps LinearSVC to output calibrated scam probabilities P(scam | x) in [0, 1]. A probability decision "
        "threshold (0.35 in the current model v2, selected on an independent validation split of 384 samples with F1 = 0.9652 "
        "without touching held-out test sets) governs ML-based alerting.",
    )

    add_h2(doc, "2.2.4 Hybrid Detection Paradigm: Behavioral Rules, Domain Analysis, and ML")
    add_body(
        doc,
        "Neither pure rule-based systems nor pure statistical classifiers are sufficient in isolation. Static rules offer "
        "deterministic precision and immediate zero-day updates for newly emerging scam scripts, yet they miss unseen phrasing "
        "and suffer high false positives if triggered by isolated keywords. Conversely, supervised ML generalizes across "
        "paraphrased scam messages but may miss newly coined local brand-impersonation templates or subtle typosquatting domains "
        "underrepresented in training data.",
    )
    add_body(
        doc,
        "Anti-Scam Assistant therefore adopts a hybrid behavioral architecture combining four complementary mechanisms: "
        "(1) protocol-free and variant domain extraction comparing candidate domains against an official Vietnamese whitelist "
        "(major banks, carriers, couriers, and .gov.vn domains) to flag typosquatting and high-risk top-level domains; "
        "(2) a Safe-Context Guard with negation-aware matching that protects legitimate OTP alerts ('khong cung cap OTP') and "
        "official anti-scam advisories lacking suspicious links or coercive demands; (3) behavioral cluster evaluation across "
        "four scam dimensions (impersonation, urgency/threat, lure/greed, and action demand) mapped to the six scam categories; "
        "and (4) calibrated ML v2 probability scoring that evaluates both the standard normalized text and, when obfuscation is "
        "detected, the deobfuscated form.",
    )

    add_h2(doc, "2.2.5 Evaluation Metrics and Theoretical Comparison with Transformer Models")
    add_body(
        doc,
        "Model and system effectiveness is evaluated using standard binary classification metrics—Accuracy, Precision, Recall, "
        "F1-score, Confusion Matrix counts (TP, TN, FP, FN), and Area Under the ROC Curve (ROC-AUC)—alongside mean per-message "
        "inference latency (milliseconds). In scam detection, Precision and Recall capture a critical operational trade-off: low "
        "Recall exposes users to missed scams (False Negatives), whereas low Precision induces alert fatigue on legitimate bank "
        "OTPs and carrier notices (False Positives). F1-score provides the harmonic mean balancing both objectives.",
    )
    add_body(
        doc,
        "From a theoretical perspective, pre-trained Vietnamese transformer architectures such as PhoBERT (Nguyen & Nguyen, 2020) "
        "and instruction-tuned Large Language Models (LLMs) offer deeper contextual semantics for nuanced, multi-turn, or "
        "link-free social engineering dialogues. However, transformers require substantially higher memory and GPU compute, while "
        "external LLM APIs introduce network latency, recurring cost, and privacy concerns when transmitting user messages to "
        "third-party servers. Consequently, Anti-Scam Assistant deploys lightweight local TF-IDF + Calibrated LinearSVC with "
        "behavioral anti-evasion rules in the current release (achieving ~1.62–1.75 ms mean local analysis latency), while "
        "reserving fine-tuned PhoBERT or privacy-preserving local LLM integration as a clearly scoped future enhancement.",
    )

    add_h1(doc, "2.3 Explainable AI for User-Facing Scam Warnings")
    add_h2(doc, "2.3.1 Importance of Explainability for Non-Technical End Users")
    add_body(
        doc,
        "Explainable Artificial Intelligence (XAI) seeks to make automated decisions transparent, interpretable, and actionable "
        "to human stakeholders (Ribeiro et al., 2016). In cybersecurity tools aimed at everyday citizens, returning an opaque "
        "binary verdict ('Scam' or 'Safe') or a raw probability score is insufficient: users confronted with an intimidating "
        "message claiming legal prosecution or account suspension need clear evidence explaining why the message is deceptive "
        "before they trust and act upon the warning.",
    )

    add_h2(doc, "2.3.2 Four-Component User-Facing Explanation Framework")
    add_body(
        doc,
        "To translate backend analytical signals into accessible Vietnamese guidance without exposing internal model jargon, "
        "Anti-Scam Assistant structures every analysis response around four user-facing explanation components:",
    )
    add_bullet(
        doc,
        "1. Risk Status and Calibrated Score: ",
        "A clear three-tier verdict (SAFE, WARNING, or DANGER) accompanied by a visual 0–100 risk score meter and severity "
        "indicator (LOW, MEDIUM, CRITICAL) communicating urgency at a glance.",
    )
    add_bullet(
        doc,
        "2. Predicted Scam Category: ",
        "Explicit attribution to one of the six recognized scam classes (or Normal Message / AI Suspicious Message), helping "
        "users connect the message to known real-world fraud patterns.",
    )
    add_bullet(
        doc,
        "3. Concrete Forensic and Psychological Evidence: ",
        "Two dedicated warning blocks highlight (a) extracted suspicious or typosquatting domains (suspicious_domains) with an "
        "explicit do-not-click alert, and (b) detected psychological manipulation tactics (scam_tactics) translated into plain "
        "Vietnamese across five behavioral categories (urgency/threat, authority impersonation, abnormal reward/greed, deceptive "
        "link luring, and OTP/asset capture).",
    )
    add_bullet(
        doc,
        "4. Category-Specific Actionable Recommendations: ",
        "Tailored next-step instructions in Vietnamese (e.g., reminding users that police agencies never issue arrest warrants or "
        "VNeID update links via SMS, or advising direct verification through official banking apps rather than embedded links).",
    )

    # 2.4 Survey of Existing Solutions (with Table 2.1)
    add_h1(doc, "2.4 Survey of Existing Solutions")
    add_h2(doc, "2.4.1 Built-in Safety Warnings in Zalo")
    add_body(
        doc,
        "Zalo, the most widely used messaging platform in Vietnam, incorporates native anti-scam safeguards such as "
        "stranger-account warnings, suspicious link banners, and in-app abuse reporting (Zalo, 2024). Its primary strength is "
        "seamless real-time protection directly inside the Zalo ecosystem. However, protection is confined strictly to messages "
        "occurring within Zalo—it cannot inspect SMS, Facebook Messenger, or cross-channel texts—and its warnings generally "
        "provide brief generic alerts rather than detailed breakdowns of psychological manipulation tactics or obfuscated domain "
        "spoofing.",
    )

    add_h2(doc, "2.4.2 Link and Message Safety Controls in Facebook Messenger")
    add_body(
        doc,
        "Facebook Messenger provides automated spam filtering, suspicious account notices, and URL blocklists backed by Meta's "
        "global threat intelligence (Meta Platforms, 2024). While effective against known malicious links and mass-spam accounts "
        "on Facebook, its heuristic coverage is heavily platform-bound and often lags behind localized Vietnamese social "
        "engineering narratives (such as VNeID updates, local bank biometric scams, or Vietnamese character-splitting evasion). "
        "Furthermore, users receive minimal explanation regarding why a Vietnamese text pattern is hazardous.",
    )

    add_h2(doc, "2.4.3 Community-Driven Platforms: ChongLuaDao and Truecaller")
    add_body(
        doc,
        "Community platforms such as ChongLuaDao (ChongLuaDao, 2024) in Vietnam and Truecaller (Truecaller, 2024) globally play "
        "a vital role in crowdsourced threat intelligence. ChongLuaDao maintains a curated database of malicious websites, "
        "phishing domains, and scam reports with human verification, while Truecaller provides caller-ID identification and "
        "spam-score tagging for phone numbers. Nevertheless, ChongLuaDao primarily emphasizes URL/website blacklisting rather "
        "than real-time NLP analysis of arbitrary Vietnamese text messages, whereas Truecaller focuses on caller reputation, "
        "relies on broad user contact/phone indexing with associated privacy trade-offs, and does not analyze Vietnamese message "
        "semantics or psychological tactics.",
    )

    add_h2(doc, "2.4.4 Comparative Analysis and Research Gap Addressed")
    add_body(
        doc,
        "Table 2.1 synthesizes the strengths and limitations of the surveyed solutions across five criteria directly aligned "
        "with the objectives of Anti-Scam Assistant.",
    )
    add_table_caption(doc, "Table 2.1", "Comparison of Selected Scam Detection Solutions")
    add_styled_table(
        doc,
        headers=[
            "Solution",
            "VN Content Detection",
            "Real-Time Warning",
            "Tactic Explainability",
            "Privacy Protection",
            "Key Limitations",
        ],
        rows=[
            [
                "Zalo (Built-in Safety)",
                "Partial (platform cues & links)",
                "Yes (inside Zalo only)",
                "Low (generic caution banner)",
                "Platform-managed (closed)",
                "Cannot inspect SMS or external channels; limited tactic breakdown.",
            ],
            [
                "Facebook Messenger",
                "Partial (global spam & URLs)",
                "Yes (inside Messenger only)",
                "Low (brief safety notice)",
                "Platform-managed (cloud)",
                "Locked to Meta ecosystem; slower on localized VN evasion wording.",
            ],
            [
                "ChongLuaDao / Truecaller",
                "Low for free-text SMS (URL / caller-ID)",
                "Yes for known URLs / calls",
                "Low–Moderate (category tags)",
                "Moderate (contact/phone DB)",
                "No hybrid VN text + anti-evasion NLP; unmoderated tags risk noise.",
            ],
            [
                "Anti-Scam Assistant (Proposed)",
                "High (6 VN classes, anti-evasion + bare domains + ML v2)",
                "Yes (~1.6–1.8 ms local web analysis)",
                "High (risk score, spoofed domains, 5 tactics, guidance)",
                "High (standalone, SHA-256, <PHONE>, HMAC-SHA256, moderated)",
                "Manual paste workflow; cold-start phone DB; URL/file scan planned (501).",
            ],
        ],
        col_widths_cm=[2.6, 2.7, 2.3, 2.5, 2.6, 3.3],
        font_size=9.5,
        bold_first_col=True,
    )
    add_body(
        doc,
        "As summarized in Table 2.1, a clear practical gap remains for Vietnamese end users: there is a lack of a "
        "channel-agnostic, privacy-preserving tool that simultaneously (1) detects localized and obfuscated Vietnamese scam "
        "messages across SMS, Zalo, and Messenger without transmitting raw personal text to external third-party APIs, "
        "(2) explains detected spoofed domains and social engineering tactics in plain Vietnamese, and (3) combines crowdsourced "
        "phone reporting with mandatory administrative moderation and keyed HMAC-SHA256 anonymization. Anti-Scam Assistant is "
        "specifically architected to close this gap.",
    )

    # 2.5 Platform and System Technologies (with Table 2.2)
    add_h1(doc, "2.5 Platform and System Technologies")
    add_h2(doc, "2.5.1 Client-Server Web Architecture and Implemented Stack")
    add_body(
        doc,
        "Anti-Scam Assistant follows a modular Client-Server web architecture documented using the C4 Model (Brown, 2024). The "
        "browser-based frontend renders responsive HTML5, CSS3, and Vanilla JavaScript views supporting message inspection, "
        "verified phone lookup, community scam reporting, educational alert articles, and an administrative moderation portal. "
        "All dynamic values inserted into the DOM are sanitized using a dedicated escapeHtml() helper to mitigate Cross-Site "
        "Scripting (XSS).",
    )
    add_body(
        doc,
        "The backend is implemented in Python using the Flask micro-framework (Pallets Projects, 2024), exposing JSON REST "
        "endpoints (/analyze-content, /categories, /report, /lookup-phone, and authenticated /api/admin/* endpoints) while "
        "explicitly returning HTTP 501 Not Implemented for future placeholder routes (/scan-url, /scan-file). Machine learning "
        "artifacts are serialized and loaded at startup via Joblib and Scikit-learn. Persistent data resides in a PostgreSQL "
        "relational database (PostgreSQL Global Development Group, 2024) accessed through psycopg2 using 100% parameterized SQL "
        "queries (%s placeholders) across four normalized tables: scam_categories, checks, reports, and admins.",
    )

    add_h2(doc, "2.5.2 Security-by-Design, Privacy Anonymization, and Foundational Standards")
    add_body(
        doc,
        "The system's security architecture draws directly upon defensive principles from the OWASP Cheat Sheet Series (OWASP "
        "Foundation, 2024), Cisco Ethical Hacker fundamentals (Cisco Networking Academy, 2024), and AWS Cloud Security "
        "Foundations (Amazon Web Services, 2024). Specifically, Anti-Scam Assistant enforces privacy-by-design at the database "
        "schema level: no table stores original raw user messages or unmasked phone numbers. Message checks record only the "
        "SHA-256 hash (text_hash) of normalized text; user reports automatically mask Vietnamese phone numbers as <PHONE> in "
        "masked_text, prevent duplicate active submissions via text_hash (HTTP 409), and index normalized phone numbers solely as "
        "keyed HMAC-SHA256 digests (phone_hmac). Phone lookup queries strictly aggregate records with status = 'approved' to "
        "prevent unverified defamation.",
    )
    add_body(
        doc,
        "Administrative authentication hashes passwords using Werkzeug's salted password hashing (generate_password_hash / "
        "check_password_hash) and issues HttpOnly, SameSite=Lax session cookies signed with a secret loaded from .env (excluded "
        "from version control). Runtime hardening includes in-memory per-IP rate limiting (30 requests/minute for "
        "/analyze-content and 10 requests/minute for /report, returning HTTP 429 on excess), HTTP Security Headers "
        "(X-Content-Type-Options: nosniff, X-Frame-Options: DENY, Referrer-Policy: strict-origin-when-cross-origin), and safe "
        "default binding to 127.0.0.1:5000 with FLASK_DEBUG=false. Table 2.2 summarizes the implemented technology stack and "
        "supporting future roadmap.",
    )
    add_table_caption(doc, "Table 2.2", "Implemented and Supporting Technology Stack of Anti-Scam Assistant")
    add_styled_table(
        doc,
        headers=["Layer / Domain", "Technology / Standard", "Role in Current System & Scope Status"],
        rows=[
            [
                "Web Frontend",
                "HTML5, CSS3, Vanilla JavaScript",
                "Implemented: 3-tab user portal (Check, Lookup, Report), alert articles modal, Admin dashboard, XSS protection via escapeHtml().",
            ],
            [
                "Backend API",
                "Python 3, Flask, python-dotenv",
                "Implemented: REST JSON APIs, session auth, IP rate limiting (HTTP 429), Security Headers, HTTP 501 for future URL/file routes.",
            ],
            [
                "NLP & ML Engine",
                "Scikit-learn, Joblib, Unicode/Regex",
                "Implemented: Anti-evasion normalization, protocol-free domain detector, 4-cluster behavioral rules, TF-IDF (char_wb 2–5) + Calibrated LinearSVC (model v2).",
            ],
            [
                "Database",
                "PostgreSQL, psycopg2",
                "Implemented: 4 relational tables (scam_categories, checks, reports, admins) with parameterized queries and indexed phone_hmac.",
            ],
            [
                "Security & Privacy",
                "SHA-256, HMAC-SHA256, Werkzeug Security, OWASP",
                "Implemented: Zero raw message/phone storage, <PHONE> masking, salted password hashes, HttpOnly/SameSite cookies, debug=False default.",
            ],
            [
                "Supporting / Future",
                "PhoBERT / Local LLM, OCR, AWS Cloud",
                "Theoretical foundation & future roadmap (not deployed in current local release; grounded in Cisco Ethical Hacker & AWS Security principles).",
            ],
        ],
        col_widths_cm=[3.2, 4.3, 8.5],
        font_size=10.0,
        bold_first_col=True,
    )


# ==========================================================================
# CHAPTER 3. SYSTEM ANALYSIS, DESIGN, AND IMPLEMENTATION
# ==========================================================================
def build_chapter_3(doc: docx.Document):
    add_chapter_title(doc, "CHAPTER 3. SYSTEM ANALYSIS, DESIGN, AND IMPLEMENTATION", page_break=True)

    # 3.1 Requirements & Use Case Analysis
    add_h1(doc, "3.1 System Requirements and Use Case Analysis")
    add_body(
        doc,
        "Anti-Scam Assistant serves two distinct user roles: End Users (ordinary Vietnamese citizens verifying suspicious SMS or "
        "OTT messages, reporting scams, and checking phone numbers) and Administrators (moderators responsible for validating "
        "submitted reports, maintaining the scam taxonomy, and exporting verified datasets). Based on stakeholder pain points "
        "and privacy constraints, the system requirements are organized into six Functional Requirements (FR1–FR6) and five "
        "Non-Functional Requirements (NFR1–NFR5).",
    )
    add_h2(doc, "3.1.1 Functional Requirements (FR1–FR6)")
    add_bullet(
        doc,
        "FR1 — Real-Time Scam Message Inspection: ",
        "Accept pasted Vietnamese text messages via POST /analyze-content and return a structured verdict (SAFE, WARNING, or "
        "DANGER), calibrated risk score (0–100), scam category, extracted suspicious domains, detected psychological manipulation "
        "tactics, and plain-Vietnamese actionable advice.",
    )
    add_bullet(
        doc,
        "FR2 — Anonymized Scam Reporting: ",
        "Allow end users to submit scam reports via POST /report with category selection (loaded from GET /categories) and "
        "optional notes, automatically masking Vietnamese phone numbers as <PHONE>, rejecting invalid payloads (HTTP 400), and "
        "blocking active duplicate submissions (HTTP 409).",
    )
    add_bullet(
        doc,
        "FR3 — Verified Phone Number Lookup: ",
        "Allow end users to query Vietnamese phone numbers in flexible formats (0xxx, +84xxx, 84xxx with spaces/dots/dashes) via "
        "POST /lookup-phone and return the count and categories of administrator-approved reports only.",
    )
    add_bullet(
        doc,
        "FR4 — Administrator Authentication and Report Moderation: ",
        "Provide a password-protected administrative portal (/admin) allowing signed-in administrators to inspect summary "
        "statistics, filter reports by status (pending, approved, rejected), and approve or reject pending reports with automatic "
        "reviewed_at timestamps.",
    )
    add_bullet(
        doc,
        "FR5 — Scam Category Management and Approved Dataset Export: ",
        "Enable administrators to add new scam categories and update Vietnamese display names while preserving foreign-key "
        "integrity, and provide a CLI utility (scripts/export_approved_reports.py) to export anonymized approved reports to "
        "UTF-8-SIG CSV.",
    )
    add_bullet(
        doc,
        "FR6 — Scam Awareness Articles and Explicit Scope Signaling: ",
        "Present educational Vietnamese scam-warning articles via an interactive modal on the web portal, and explicitly return "
        "HTTP 501 Not Implemented for placeholder URL/file scanning routes (/scan-url, /scan-file).",
    )

    add_h2(doc, "3.1.2 Non-Functional Requirements (NFR1–NFR5)")
    add_bullet(
        doc,
        "NFR1 — Privacy-by-Design: ",
        "Never store raw user messages or unmasked phone numbers in PostgreSQL; persist only SHA-256 digests, <PHONE>-masked "
        "report text, and keyed HMAC-SHA256 phone hashes.",
    )
    add_bullet(
        doc,
        "NFR2 — Sub-5 ms Local Analysis Latency: ",
        "Complete end-to-end local hybrid message classification in under 5 ms on average without external cloud API calls.",
    )
    add_bullet(
        doc,
        "NFR3 — Web Application Security Hardening: ",
        "Mitigate SQL injection, XSS, CSRF, session fixation, credential leaks, and API flooding through parameterized SQL, "
        "escapeHtml(), salted password hashing, HttpOnly/SameSite cookies, HTTP security headers, and per-IP rate limiting.",
    )
    add_bullet(
        doc,
        "NFR4 — False-Positive Resilience and Anti-Evasion Robustness: ",
        "Maintain high precision on legitimate banking OTP alerts and public safety advisories while catching accentless text, "
        "character-split tokens, leetspeak, and protocol-free spoofed domains.",
    )
    add_bullet(
        doc,
        "NFR5 — Maintainability and Reproducible Verification: ",
        "Separate frontend, Flask API, hybrid scanner, and database repository cleanly, backed by an automated test suite that "
        "cleans up all synthetic records after execution.",
    )
    add_body(
        doc,
        "Figure 3.1 illustrates the UML Use Case diagram of Anti-Scam Assistant, highlighting the four core end-to-end workflows "
        "demonstrated during live defense (Analyze Scam Message, Submit Anonymized Report, Look Up Verified Phone, and "
        "Review/Approve Reports).",
    )
    add_figure(
        doc,
        FIG_USECASE,
        "Figure 3.1",
        "Use Case Diagram of Anti-Scam Assistant (Gold-bordered ovals indicate the four core live-demo workflows).",
        width_cm=15.0,
    )

    # 3.2 System Architecture (C4 Model)
    add_h1(doc, "3.2 System Architecture (C4 Model)")
    add_body(
        doc,
        "Following the C4 architecture modeling methodology (Brown, 2024), Anti-Scam Assistant is documented across two "
        "progressive levels of abstraction: the System Context level (C1) showing external actors and system boundaries, and the "
        "Container level (C2) depicting the four deployable runtime units inside the boundary.",
    )
    add_body(
        doc,
        "At the C1 System Context level (Figure 3.2), Anti-Scam Assistant operates as a self-contained web application with zero "
        "runtime dependencies on third-party AI or threat-intelligence APIs. End Users interact over HTTPS to inspect messages, "
        "submit scam reports, and query phone numbers, while Administrators authenticate over HTTPS to moderate reports and "
        "manage scam categories. Running locally ensures that sensitive citizen messages never leave the host environment.",
    )
    add_figure(
        doc,
        FIG_C1,
        "Figure 3.2",
        "C1 System Context Diagram of Anti-Scam Assistant.",
        width_cm=14.6,
    )
    add_body(
        doc,
        "Zooming inside the system boundary, the C2 Container diagram (Figure 3.3) decomposes the application into four flat, "
        "loosely coupled containers: (1) Web Frontend (HTML/CSS/JS) delivering the user tabs and administrative portal; "
        "(2) Web & API Backend (Python/Flask) enforcing input validation, rate limiting, security headers, admin sessions, and "
        "cryptographic anonymization; (3) Hybrid Anti-Scam Engine (Rule + ML) executing anti-evasion text normalization, bare "
        "domain detection, behavioral clustering, and calibrated LinearSVC inference via direct in-process Python calls; and "
        "(4) Database (PostgreSQL) persisting relational tables via parameterized psycopg2 queries.",
    )
    add_body(
        doc,
        "In a typical end-to-end message check flow, the Web Frontend submits JSON over HTTPS to POST /analyze-content; the "
        "Flask Backend validates payload bounds and IP rate limits, invokes the Hybrid Anti-Scam Engine (~1.6–1.8 ms), computes "
        "the SHA-256 hash of the normalized text, logs anonymous telemetry into the checks table, and returns the explainable "
        "JSON payload for XSS-safe rendering.",
    )
    add_figure(
        doc,
        FIG_C2,
        "Figure 3.3",
        "C2 Container Architecture Diagram of Anti-Scam Assistant.",
        width_cm=14.8,
    )

    # 3.3 Database Design and Privacy-by-Design
    add_h1(doc, "3.3 Database Design and Privacy-by-Design")
    add_body(
        doc,
        "Persistent storage is implemented in PostgreSQL (database anti_scam) across four normalized tables—scam_categories, "
        "checks, reports, and admins—as depicted in the Entity-Relationship Diagram in Figure 3.4. The taxonomy table "
        "scam_categories acts as the parent reference entity with one-to-many (1 : 0..N) foreign-key relationships to both "
        "checks (via predicted_category_id) and reports (via category_id). Administrator accounts are isolated in the admins "
        "table to authenticate moderation operations.",
    )
    add_figure(
        doc,
        FIG_ERD,
        "Figure 3.4",
        "Entity-Relationship Diagram (ERD) of the anti_scam PostgreSQL Database.",
        width_cm=15.4,
    )
    add_body(
        doc,
        "Privacy-by-design is enforced structurally across the schema rather than left as an optional application convention. "
        "No column in any table stores raw unmasked messages or raw phone numbers. Table 3.1 details the schema structure, key "
        "constraints, and specific privacy controls applied to each table.",
    )
    add_table_caption(doc, "Table 3.1", "PostgreSQL Relational Database Schema (anti_scam) and Privacy Controls")
    add_styled_table(
        doc,
        headers=["Table", "Key Columns & Constraints", "Purpose & Privacy-by-Design Control"],
        rows=[
            [
                "scam_categories",
                "id (PK, SMALLINT), code (UQ, VARCHAR), name_vi (VARCHAR)",
                "Stores the 6 canonical Vietnamese scam categories (Banking, Job, Fake Delivery, Phishing, Prize, Authority). Deletion disabled in UI to preserve FK integrity.",
            ],
            [
                "checks",
                "id (PK, BIGSERIAL), text_hash (CHAR(64)), risk_level, risk_score, predicted_category_id (FK), latency_ms, created_at",
                "Logs anonymous message inspection telemetry for analytics and performance auditing. Stores ONLY SHA-256 digest of normalized text—zero raw message content.",
            ],
            [
                "reports",
                "id (PK, BIGSERIAL), text_hash (CHAR(64)), masked_text (TEXT), phone_hmac (CHAR(64), IDX), category_id (FK), comment, status, created_at, reviewed_at",
                "Stores community reports with automatic <PHONE> masking in masked_text, SHA-256 duplicate prevention (HTTP 409), indexed keyed HMAC-SHA256 phone lookup, and mandatory moderation status ('pending' | 'approved' | 'rejected').",
            ],
            [
                "admins",
                "id (PK, SERIAL), email (UQ, VARCHAR), password_hash (VARCHAR), role (VARCHAR)",
                "Authenticates portal administrators. Passwords are never stored in plaintext; provisioned via CLI using Werkzeug salted hashes.",
            ],
        ],
        col_widths_cm=[3.0, 5.8, 7.2],
        font_size=9.8,
        bold_first_col=True,
    )

    # 3.4 Core Module Implementation and Security Hardening
    add_h1(doc, "3.4 Core Module Implementation and Security Hardening")
    add_h2(doc, "3.4.1 Hybrid Anti-Evasion v2.2 Detection Engine")
    add_body(
        doc,
        "The core classification pipeline spans scripts/text_normalize.py and scanner/message_scanner.py and executes five "
        "coordinated stages for every incoming message:",
    )
    add_bullet(
        doc,
        "Stage 1 — Anti-Evasion Normalization: ",
        "Applies Unicode NFC normalization, removes invisible zero-width characters, temporarily protects URL/domain spans, "
        "collapses delimiter- or space-split tokens ('O.T.P' → 'OTP', 'v_c_b' → 'vcb', 'n g a n   h a n g' → 'ngan hang'), "
        "normalizes leetspeak digits strictly inside letter-bearing tokens ('kh0a' → 'khoa'), and builds a parallel "
        "accent-stripped ASCII string for diacritic-insensitive matching.",
    )
    add_bullet(
        doc,
        "Stage 2 — Protocol-Free and Defanged Domain Spoofing Detector: ",
        "Extracts both standard URLs and bare/defanged domains (including '[.]', '(.)', 'hxxp://', and spaces before TLDs such "
        "as 'techcombank.vn-ctt .vip'). Candidate domains are checked against an official Vietnamese whitelist (major banks, "
        "telecom carriers, couriers, and '*.gov.vn'). Non-whitelisted domains mimicking brand/authority tokens or using high-risk "
        "TLDs (.top, .xyz, .vip, .cc, .click, .icu) in a luring context are appended to suspicious_domains.",
    )
    add_bullet(
        doc,
        "Stage 3 — Negation-Aware Safe-Context Guard: ",
        "Detects explicit security-advisory negation phrases (e.g., 'khong chia se OTP', 'khong bam link la', official '[TB]' "
        "police warnings). When a message contains legitimate advisory phrasing and lacks suspicious domains, money-transfer "
        "demands, or coercive links, the guard prevents false positives from overlapping banking or authority vocabulary.",
    )
    add_bullet(
        doc,
        "Stage 4 — Four-Cluster Behavioral Scoring and Tactic Attribution: ",
        "Evaluates four psychological clusters—impersonation, urgency/threat, lure/greed, and action demand—mapped to the six "
        "scam categories, populating human-readable Vietnamese scam_tactics and tailored recommendations.",
    )
    add_bullet(
        doc,
        "Stage 5 — Calibrated ML v2 Fusion: ",
        "Scores both normalized and deobfuscated text using the serialized TF-IDF (char_wb 2–5, min_df=2, sublinear_tf=True) + "
        "Calibrated LinearSVC model (model/v2/model_v2.joblib, trained on 2,289 spam-free Vietnamese samples with validation "
        "threshold 0.35). Strong behavioral signals or spoofed domains trigger DANGER (score 85–95), while ML-only hits above "
        "0.35 without Safe-Context suppression raise WARNING (AI Suspicious Message), preserving high recall without "
        "sacrificing precision.",
    )

    add_h2(doc, "3.4.2 Community Reporting, Phone Lookup, and Admin Moderation Flow")
    add_body(
        doc,
        "When an end user submits a report to POST /report, app.py validates message length (5–2,000 characters), comment length "
        "(<= 500 characters), and category existence, computes SHA-256 text_hash, rejects active duplicates with HTTP 409, masks "
        "Vietnamese phone numbers into <PHONE>, computes keyed HMAC-SHA256 phone_hmac, and inserts a 'pending' row. On /admin, "
        "signed-in administrators review pending submissions via GET /api/admin/reports?status=pending and execute "
        "POST /api/admin/reports/<id>/review (approve or reject). Only after approval does POST /lookup-phone include that "
        "phone_hmac in public lookup warnings, preventing false public alerts from unverified reports.",
    )

    add_h2(doc, "3.4.3 Five Implemented Security Hardening Layers")
    add_body(
        doc,
        "Grounded in Cisco Ethical Hacker, AWS Security Foundations, and OWASP standards, five defense-in-depth security "
        "controls are implemented and verified directly in code:",
    )
    add_bullet(
        doc,
        "1. Admin Authentication & Session Hardening: ",
        "CLI account creation via scripts/create_admin.py using Werkzeug salted password hashes (minimum 8 characters), session "
        "clearing on login against session fixation, HttpOnly and SameSite=Lax cookies, and HTTP 401 enforcement on all "
        "/api/admin/* endpoints.",
    )
    add_bullet(
        doc,
        "2. Cryptographic Privacy & One-Way Anonymization: ",
        "Zero storage of raw messages or phone numbers via SHA-256 text hashing, regex <PHONE> masking, and keyed HMAC-SHA256 "
        "phone indexing resistant to rainbow-table reversal.",
    )
    add_bullet(
        doc,
        "3. Input Validation, Parameterized SQL & XSS Defense: ",
        "Strict server-side validation returning HTTP 400 on malformed input, 100% psycopg2 %s parameterized SQL queries across "
        "db/db.py, and universal client-side escapeHtml() sanitization in static/main.js and templates/admin.html.",
    )
    add_bullet(
        doc,
        "4. Per-IP Rate Limiting & Duplicate Flood Control: ",
        "Thread-safe 60-second sliding-window IP limiter capping POST /analyze-content at 30 req/min and POST /report at "
        "10 req/min (HTTP 429 on excess), combined with SHA-256 duplicate blocking (HTTP 409).",
    )
    add_bullet(
        doc,
        "5. Secure Runtime Defaults, Secret Isolation & Security Headers: ",
        "Secrets isolated in .env (excluded via .gitignore), safe runtime defaults (FLASK_DEBUG=false, host 127.0.0.1), and "
        "automatic attachment of X-Content-Type-Options: nosniff, X-Frame-Options: DENY, and Referrer-Policy: "
        "strict-origin-when-cross-origin on every HTTP response.",
    )

    # 3.5 Verification and Preliminary Evaluation
    add_h1(doc, "3.5 System Verification and Preliminary Evaluation")
    add_h2(doc, "3.5.1 Automated Functional and Security Test Suite (23/23 Passed)")
    add_body(
        doc,
        "End-to-end verification is automated via tests/test_full_system.py using Flask's test_client() against the live "
        "PostgreSQL anti_scam database with automatic post-test record cleanup. All 23 test cases (TC-01 through TC-23) pass "
        "(100% Pass Rate, 0 Fail), covering normal and scam message detection (TC-01–TC-05), report submission and <PHONE> "
        "masking (TC-06), input validation (TC-07), pending vs. approved phone lookup contrast (TC-08, TC-11), admin "
        "authentication and review (TC-09, TC-10, TC-14), security headers and safe defaults (TC-12), duplicate HTTP 409 "
        "protection (TC-13), per-IP HTTP 429 rate limiting (TC-15), HTTP 501 placeholder routes (TC-16), Authority Scam and bare "
        "domain spoofing (TC-17, TC-18), Safe-Context Guard on real OTPs and official advisories (TC-19, TC-23), and "
        "anti-evasion obfuscation (TC-20–TC-22).",
    )

    add_h2(doc, "3.5.2 Quantitative Out-of-Sample Evaluation and Error Analysis")
    add_body(
        doc,
        "To evaluate generalization objectively without data leakage, five engine iterations—from legacy Hybrid v1 to the final "
        "Anti-Evasion v2.2 engine—were benchmarked on two strictly separated held-out datasets: (1) TEST_C (dataset_v1/test_real.csv, "
        "n = 50: 35 scam / 15 normal real-world Vietnamese SMS samples sourced from Hugging Face with fixed seed=42), and "
        "(2) test_v2 (dataset_v2/test_v2.csv, n = 384: 103 scam / 281 normal spam-free Vietnamese samples partitioned 70/15/15 "
        "with zero overlap against train_v2 and TEST_C). Table 3.2 and Figure 3.5 summarize the progression.",
    )
    add_table_caption(doc, "Table 3.2", "Out-of-Sample Evaluation Comparison Across Engine Versions (TEST_C & test_v2)")
    add_styled_table(
        doc,
        headers=["Dataset & Engine Version", "Acc.", "Prec.", "Rec.", "F1", "TP / TN / FP / FN", "Avg Latency"],
        rows=[
            ["TEST_C (n=50) — Hybrid v1 (Legacy)", "44.00%", "59.46%", "62.86%", "61.11%", "22 / 0 / 15 / 13", "0.77 ms"],
            ["TEST_C (n=50) — ML v2 Only", "86.00%", "100.00%", "80.00%", "88.89%", "28 / 15 / 0 / 7", "1.46 ms"],
            ["TEST_C (n=50) — Hybrid v2 (Legacy OR)", "84.00%", "86.49%", "91.43%", "88.89%", "32 / 10 / 5 / 3", "0.84 ms"],
            ["TEST_C (n=50) — Hybrid v2.1", "96.00%", "100.00%", "94.29%", "97.06%", "33 / 15 / 0 / 2", "1.54 ms"],
            ["TEST_C (n=50) — Anti-Evasion v2.2", "96.00%", "100.00%", "94.29%", "97.06%", "33 / 15 / 0 / 2", "1.62 ms"],
            ["test_v2 (n=384) — Hybrid v1 (Legacy)", "36.20%", "24.28%", "65.05%", "35.36%", "67 / 72 / 209 / 36", "0.99 ms"],
            ["test_v2 (n=384) — ML v2 Only", "96.88%", "93.33%", "95.15%", "94.23%", "98 / 274 / 7 / 5", "1.50 ms"],
            ["test_v2 (n=384) — Hybrid v2 (Legacy OR)", "71.09%", "48.06%", "96.12%", "64.08%", "99 / 174 / 107 / 4", "0.98 ms"],
            ["test_v2 (n=384) — Hybrid v2.1", "94.79%", "86.09%", "96.12%", "90.83%", "99 / 265 / 16 / 4", "1.93 ms"],
            ["test_v2 (n=384) — Anti-Evasion v2.2", "96.09%", "90.74%", "95.15%", "92.89%", "98 / 271 / 10 / 5", "1.75 ms"],
        ],
        col_widths_cm=[5.6, 1.5, 1.6, 1.5, 1.5, 2.7, 1.6],
        font_size=9.2,
        bold_first_col=True,
        center_cols={1, 2, 3, 4, 5, 6},
    )
    add_body(
        doc,
        "Two empirical findings stand out clearly. First, upgrading from legacy keyword-OR rules (Hybrid v2) to behavioral "
        "clustering with the Safe-Context Guard (Anti-Evasion v2.2) slashes False Positives on test_v2 by over 90% (from 107 "
        "down to 10) while lifting F1-score from 64.08% to 92.89% and achieving 97.06% F1 (0 FP) on TEST_C at an average latency "
        "of only 1.62–1.75 ms. Second, transparent inspection of the remaining errors highlights well-understood boundaries: the "
        "10 False Positives on test_v2 stem primarily from legitimate gaming/e-wallet verification messages containing third-party "
        "domains or financial keywords, whereas the 5 False Negatives on test_v2 and 2 False Negatives on TEST_C involve indirect "
        "conversational scams or source messages whose URLs had been stripped into generic placeholders. In addition, a dedicated "
        "6-case anti-evasion suite (EV-01–EV-06) confirmed 6/6 Pass on accentless, character-split, defanged-domain, and "
        "official-advisory messages.",
    )
    add_figure(
        doc,
        FIG_CHART,
        "Figure 3.5",
        "Precision, Recall, and F1-Score Progression Across Detection Engine Versions on TEST_C (n=50) and test_v2 (n=384).",
        width_cm=15.4,
    )

    add_h2(doc, "3.5.3 Implemented Web User Interface and Administrative Portal")
    add_body(
        doc,
        "Figures 3.6 and 3.7 present the finalized, production-ready web interfaces verified during runtime testing. The "
        "end-user portal (Figure 3.6) provides a clean three-tab workspace (Message Check, Verified Phone Lookup, and Scam "
        "Report) alongside one-click sample scenarios and interactive warning cards free of internal technical jargon. The "
        "administrator portal at /admin (Figure 3.7) equips moderators with real-time summary counters, status filters, "
        "one-click Approve/Reject controls, and scam category management.",
    )
    add_figure(
        doc,
        FIG_UI_HOME,
        "Figure 3.6",
        "End-User Web Interface — Message Check, Sample Scenarios, and Explainable Warning Portal.",
        width_cm=15.0,
    )
    add_figure(
        doc,
        FIG_UI_ADMIN,
        "Figure 3.7",
        "Administrator Moderation Dashboard (/admin) Showing Summary Metrics, Pending Queue, and Category Management.",
        width_cm=15.0,
    )


# ==========================================================================
# REFERENCES (ALPHABETICALLY SORTED BY AUTHOR/ORGANIZATION SURNAME — HUTECH)
# ==========================================================================
def build_references(doc: docx.Document):
    add_chapter_title(doc, "REFERENCES", page_break=True)

    refs = [
        "[1] Almeida, T. A., Hidalgo, J. M. G., & Yamakami, A. (2011). Contributions to the study of SMS spam filtering: New collection and results. Proceedings of the 11th ACM Symposium on Document Engineering (DocEng '11), 259–262. https://doi.org/10.1145/2034691.2034742",
        "[2] Amazon Web Services (AWS). (2024). AWS Academy Cloud Foundations & Cloud Security Foundations. https://aws.amazon.com/training/awsacademy/ (Accessed: December 11, 2026).",
        "[3] Brown, S. (2024). The C4 Model for Visualising Software Architecture. https://c4model.com/ (Accessed: December 11, 2026).",
        "[4] ChongLuaDao. (2024). ChongLuaDao — Community Anti-Phishing and Scam Warning Platform in Vietnam. https://chongluadao.vn/ (Accessed: December 11, 2026).",
        "[5] Cisco Networking Academy. (2024). Ethical Hacker Course Curriculum: Social Engineering, Web Application Security, and Threat Mitigation. https://www.netacad.com/ (Accessed: December 11, 2026).",
        "[6] Meta Platforms, Inc. (2024). Messenger Privacy and Safety Controls. https://www.messenger.com/privacy (Accessed: December 11, 2026).",
        "[7] Nguyen, D. Q., & Nguyen, A. T. (2020). PhoBERT: Pre-trained language models for Vietnamese. Findings of the Association for Computational Linguistics: EMNLP 2020, 1037–1042. https://doi.org/10.18653/v1/2020.findings-emnlp.92",
        "[8] OWASP Foundation. (2024). OWASP Cheat Sheet Series (SQL Injection Prevention, Cross Site Scripting Prevention, Session Management, Password Storage). https://cheatsheetseries.owasp.org/ (Accessed: December 11, 2026).",
        "[9] Pallets Projects. (2024). Flask Web Development Documentation & Werkzeug Security Helpers. https://flask.palletsprojects.com/ (Accessed: December 11, 2026).",
        "[10] Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., Grisel, O., Blondel, M., Prettenhofer, P., Weiss, R., Dubourg, V., Vanderplas, J., Passos, A., Cournapeau, D., Brucher, M., Perrot, M., & Duchesnay, E. (2011). Scikit-learn: Machine Learning in Python. Journal of Machine Learning Research, 12, 2825–2830.",
        "[11] PostgreSQL Global Development Group. (2024). PostgreSQL 16 Official Documentation. https://www.postgresql.org/docs/ (Accessed: December 11, 2026).",
        "[12] Ribeiro, M. T., Singh, S., & Guestrin, C. (2016). \"Why Should I Trust You?\": Explaining the predictions of any classifier. Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining, 1135–1144. https://doi.org/10.1145/2939672.2939778",
        "[13] Truecaller. (2024). Caller ID and Spam Blocking Overview. https://www.truecaller.com/ (Accessed: December 11, 2026).",
        "[14] Zalo. (2024). Zalo Safety and Anti-Scam Protection Guidelines. https://zalo.me/ (Accessed: December 11, 2026).",
    ]

    for ref in refs:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = 1.4
        p.paragraph_format.left_indent = Cm(0.95)
        p.paragraph_format.first_line_indent = Cm(-0.95)
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(6)
        r = p.add_run(ref)
        set_run_font(r, 12.5)


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    doc = docx.Document()
    configure_document(doc)

    build_front_matter(doc)
    build_chapter_1(doc)
    build_chapter_2(doc)
    build_chapter_3(doc)
    build_references(doc)

    doc.save(OUT_DOCX)
    print(f"[OK] Saved HUTECH Chapters 1-3 Draft: {OUT_DOCX} ({OUT_DOCX.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
