"""Build the complete, committee-ready Week 15 Final Report
(`docs/week15_submission/CMP436_LeTruongKhoi_NguyenQuangTrung.docx` and `.pdf`)
for Anti-Scam Assistant incorporating ALL final supervisor (Dr. Nguyen Quang Trung)
formatting and technical revisions (A.1–A.4 and B.1–B.5):

A. FORMATTING (HUTECH Institute Template):
   - A.1 Title Page: Discipline = 'INFORMATION TECHNOLOGY' (uppercase), removed
     'Course Code: CMP436', removed cover signature boxes (kept on Declaration).
   - A.2 Structure & Length: 4 Chapters, main body (Ch. 1–4) = 40–50 pages,
     Chapter 2 expanded to 15–18 pages; Times New Roman 13pt, 1.5 line spacing,
     margins 2.0/2.5/3.0/2.0 cm, centered bottom page numbering.
   - A.3 References: Strictly alphabetical A–Z ([1]–[20]); primary NCA 2024
     report citation (replacing VietNamNet); single accurate Hugging Face dataset
     repository citation (no merged IEEE/HF publisher); 100% verified in-text [n].
   - A.4 Genuine Microsoft Word COM export (Office 16 WINWORD.EXE via ROT, NEVER
     WPS) updating TOC, List of Tables, and List of Figures before PDF export.

B. TECHNICAL DEPTH:
   - B.1 Wilson 95% Confidence Intervals for TEST_B (n=178, 32 normal, 1 FP) in
     Table 3.5 and Section 3.5.2.
   - B.2 Keyed HMAC-SHA256 upgraded for checks.text_hash and reports.text_hash
     (TEXT_HMAC_SECRET) synced across Chapters 1–4, diagrams, tables, and Appendix A.
   - B.3 Synchronizer CSRF Token (X-CSRF-Token + hmac.compare_digest, HTTP 403)
     on all state-changing admin routes + Table 3.3 updated to 24/24 PASS (TC-24).
   - B.4 Expanded Chapter 2 (15–18 pages): Case Study (VND 58.385M tutoring-to-
     credit-loan scam), TF-IDF/LinearSVC/Platt math, 4-cluster + Safe-Context Guard,
     Section 2.4.5 Literature Review of published Vietnamese SMS studies (Table 2.2),
     and RFC 2104 HMAC / Synchronizer CSRF / Sliding-Window Rate Limiter internals.
   - B.5 Appendix B embedding all three genuine AWS Academy Graduate certificates
     (Cloud Security Foundations, Cloud Foundations & Cloud Architecting — 100 hrs)
     from docs/certificates/.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

import docx
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor

PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = PROJECT_ROOT / "docs" / "week15_submission"
OUT_DOCX = OUT_DIR / "CMP436_LeTruongKhoi_NguyenQuangTrung.docx"
OUT_PDF = OUT_DIR / "CMP436_LeTruongKhoi_NguyenQuangTrung.pdf"

# All 17 verified image assets (15 Chapter 3 figures + 2 Appendix B AWS certificates)
FIG_USECASE = PROJECT_ROOT / "docs" / "week12_submission" / "assets" / "UseCase_Week12.png"
FIG_C1 = PROJECT_ROOT / "docs" / "week15_submission" / "diagrams" / "C1_System_Context.png"
FIG_C2 = PROJECT_ROOT / "docs" / "week15_submission" / "diagrams" / "C2_Container.png"
FIG_C3 = PROJECT_ROOT / "docs" / "week15_submission" / "diagrams" / "C3_Component_Hybrid_Engine.png"
FIG_ERD = PROJECT_ROOT / "docs" / "week15_submission" / "diagrams" / "ERD_Preliminary.png"
FIG_UI_HOME = PROJECT_ROOT / "docs" / "week11_submission" / "screenshots" / "02_ui_polished_home_scanner.png"
FIG_DEMO_OTP = PROJECT_ROOT / "docs" / "week8_submission" / "demo_feature1" / "01_demo_safe_otp.png"
FIG_DEMO_AUTH = PROJECT_ROOT / "docs" / "week8_submission" / "demo_feature1" / "02_demo_scam_authority_domain.png"
FIG_DEMO_EVASION = PROJECT_ROOT / "docs" / "week8_submission" / "demo_feature1" / "03_demo_scam_anti_evasion.png"
FIG_DEMO_REPORT = PROJECT_ROOT / "docs" / "week9_submission" / "02_report_submitted_masked_phone.png"
FIG_DEMO_LOOKUP_PRE = PROJECT_ROOT / "docs" / "week10_submission" / "demo_feature3" / "01_lookup_before_approval_pending.png"
FIG_UI_ADMIN = PROJECT_ROOT / "docs" / "week10_submission" / "demo_feature3" / "02_admin_review_approve.png"
FIG_DEMO_LOOKUP_POST = PROJECT_ROOT / "docs" / "week10_submission" / "demo_feature3" / "03_lookup_after_approval_warning.png"
FIG_SEC_PROOF = PROJECT_ROOT / "docs" / "week11_submission" / "screenshots" / "01_security_headers_and_auth_proof.png"
FIG_CHART = PROJECT_ROOT / "docs" / "week12_submission" / "assets" / "chart_v22_metrics.png"

FIG_HUTECH_LOGO = PROJECT_ROOT / "docs" / "week15_submission" / "diagrams" / "hutech_logo.png"
CERT_DIR = PROJECT_ROOT / "docs" / "week15_submission" / "certificates"
FIG_AWS_SEC = CERT_DIR / "AWS_Cloud_Security_Foundations_LeTruongKhoi.png"
FIG_AWS_CLOUD = CERT_DIR / "AWS_Cloud_Foundations_LeTruongKhoi.png"
FIG_AWS_ARCH = CERT_DIR / "AWS_Cloud_Architecting_LeTruongKhoi.png"

FONT_NAME = "Times New Roman"
FONT_MONO = "Courier New"
NAVY_HEX = "13315C"
SUBTLE_HEX = "F1F5F9"
CODE_BG_HEX = "F8FAFC"
BORDER_HEX = "CBD5E1"
COLOR_BLACK = RGBColor(0x00, 0x00, 0x00)
COLOR_NAVY = RGBColor(0x13, 0x31, 0x5C)
COLOR_MUTED = RGBColor(0x33, 0x41, 0x55)

_BOOKMARK_ID = 100


def _next_bookmark_id() -> str:
    global _BOOKMARK_ID
    _BOOKMARK_ID += 1
    return str(_BOOKMARK_ID)


def ensure_certificate_pngs() -> None:
    """Render AWS Academy PDF certificates in docs/certificates/ to crisp 250 DPI PNGs if missing."""
    if FIG_AWS_SEC.exists() and FIG_AWS_CLOUD.exists() and FIG_AWS_ARCH.exists():
        return
    import fitz

    CERT_DIR.mkdir(parents=True, exist_ok=True)
    mapping = [
        (
            PROJECT_ROOT / "docs" / "certificates" / "AWS_Academy_Graduate___Cloud_Security_Foundations_LeTruongKhoi.pdf",
            FIG_AWS_SEC,
        ),
        (
            PROJECT_ROOT / "docs" / "certificates" / "AWS_Academy_Graduate___Cloud_Foundations_LeTruongKhoi.pdf",
            FIG_AWS_CLOUD,
        ),
        (
            PROJECT_ROOT / "docs" / "certificates" / "AWS_Academy_Graduate___Cloud_Architecting___Training_Badge_Badge20261224-21-uousdo.pdf",
            FIG_AWS_ARCH,
        ),
    ]
    for src_pdf, dst_png in mapping:
        if src_pdf.exists() and not dst_png.exists():
            pdf_doc = fitz.open(str(src_pdf))
            pix = pdf_doc[0].get_pixmap(dpi=250)
            pix.save(str(dst_png))
            pdf_doc.close()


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
    font_name: str = FONT_NAME,
):
    run.font.name = font_name
    run.font.size = Pt(size_pt)
    run.bold = bold
    run.italic = italic
    run.font.color.rgb = color
    set_rfonts(run._element, font_name)


def add_bookmark_to_paragraph(paragraph, bookmark_name: str):
    bid = _next_bookmark_id()
    bm_start = OxmlElement("w:bookmarkStart")
    bm_start.set(qn("w:id"), bid)
    bm_start.set(qn("w:name"), bookmark_name)
    bm_end = OxmlElement("w:bookmarkEnd")
    bm_end.set(qn("w:id"), bid)
    paragraph._p.insert(0, bm_start)
    paragraph._p.append(bm_end)


def add_field_to_paragraph(
    paragraph,
    instruction: str,
    size_pt: float = 12,
    color: RGBColor = COLOR_BLACK,
    placeholder: str = "",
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

    if placeholder:
        r_ph = paragraph.add_run(placeholder)
        set_run_font(r_ph, size_pt, color=color)

    r_end = paragraph.add_run()
    set_run_font(r_end, size_pt, color=color)
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    r_end._element.append(fld_end)


def configure_styles_and_layout(doc: docx.Document):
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
    set_rfonts(normal.element, FONT_NAME)
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    # Heading 1: Chapters — 16pt Bold, Times New Roman, Centered
    h1 = doc.styles["Heading 1"]
    h1.font.name = FONT_NAME
    h1.font.size = Pt(16)
    h1.font.bold = True
    h1.font.italic = False
    h1.font.color.rgb = COLOR_NAVY
    set_rfonts(h1.element, FONT_NAME)
    h1.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    h1.paragraph_format.space_before = Pt(6)
    h1.paragraph_format.space_after = Pt(14)
    h1.paragraph_format.line_spacing = 1.3
    h1.paragraph_format.keep_with_next = True

    # Heading 2: Level-1 sections (1.1, 2.1, 3.1, 4.1) — 14pt Bold, Left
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

    # Heading 3: Level-2 subsections (2.1.1, 3.4.1...) — 14pt Italic, Left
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

    settings = doc.settings.element
    update_fields = OxmlElement("w:updateFields")
    update_fields.set(qn("w:val"), "true")
    settings.append(update_fields)

    # Centered Bottom Page Numbering (hidden on Page 1 cover)
    footer = section.footer
    fp = footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fp.paragraph_format.space_before = Pt(0)
    fp.paragraph_format.space_after = Pt(0)
    add_field_to_paragraph(fp, " PAGE ", size_pt=11, color=COLOR_MUTED, placeholder="1")


def add_unnumbered_front_heading(
    doc: docx.Document, title: str, page_break: bool = True, include_in_toc: bool = False
):
    if page_break:
        doc.add_page_break()
    if include_in_toc:
        p = doc.add_paragraph(style="Heading 1")
    else:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.space_after = Pt(14)
        p.paragraph_format.line_spacing = 1.3
        p.paragraph_format.keep_with_next = True
    set_run_font(p.add_run(title), 16, bold=True, color=COLOR_NAVY)
    return p


def add_chapter(doc: docx.Document, title: str, page_break: bool = True):
    if page_break:
        doc.add_page_break()
    p = doc.add_paragraph(style="Heading 1")
    set_run_font(p.add_run(title), 16, bold=True, color=COLOR_NAVY)
    return p


def add_sec1(doc: docx.Document, text: str):
    p = doc.add_paragraph(style="Heading 2")
    set_run_font(p.add_run(text), 14, bold=True, color=COLOR_BLACK)
    return p


def add_sec2(doc: docx.Document, text: str):
    p = doc.add_paragraph(style="Heading 3")
    set_run_font(p.add_run(text), 14, bold=False, italic=True, color=COLOR_BLACK)
    return p


def add_body(doc: docx.Document, text: str, space_after: float = 6.0):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    set_run_font(p.add_run(text), 13)
    return p


def add_rich_body(doc: docx.Document, parts: list, space_after: float = 6.0):
    """Add a justified 13pt body paragraph supporting inline subscript/superscript tuples."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    for item in parts:
        if isinstance(item, tuple):
            txt, mode = item
            r = p.add_run(txt)
            set_run_font(r, 13)
            if mode == "sub":
                r.font.subscript = True
            elif mode == "sup":
                r.font.superscript = True
        else:
            set_run_font(p.add_run(item), 13)
    return p


OMML_EQUATIONS = {
    "2.1": '<m:oMath xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math" xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><m:sSub><m:e><m:r><m:rPr><m:sty m:val="p" /></m:rPr><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">tf</m:t></m:r></m:e><m:sub><m:r><m:rPr><m:sty m:val="p" /></m:rPr><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">sub</m:t></m:r></m:sub></m:sSub><m:d><m:dPr><m:begChr m:val="(" /><m:endChr m:val=")" /></m:dPr><m:e><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">t, d</m:t></m:r></m:e></m:d><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">=1+</m:t></m:r><m:r><m:rPr><m:sty m:val="p" /></m:rPr><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">ln </m:t></m:r><m:d><m:dPr><m:begChr m:val="(" /><m:endChr m:val=")" /></m:dPr><m:e><m:r><m:rPr><m:sty m:val="p" /></m:rPr><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">tf</m:t></m:r><m:d><m:dPr><m:begChr m:val="(" /><m:endChr m:val=")" /></m:dPr><m:e><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">t, d</m:t></m:r></m:e></m:d></m:e></m:d><m:r><m:rPr><m:sty m:val="p" /></m:rPr><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">,   </m:t></m:r><m:r><m:rPr><m:sty m:val="p" /></m:rPr><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">tf</m:t></m:r><m:d><m:dPr><m:begChr m:val="(" /><m:endChr m:val=")" /></m:dPr><m:e><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">t, d</m:t></m:r></m:e></m:d><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">&gt;0</m:t></m:r><m:r><m:rPr><m:sty m:val="p" /></m:rPr><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">  (0 otherwise)</m:t></m:r></m:oMath>',
    "2.2": '<m:oMath xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math" xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><m:r><m:rPr><m:sty m:val="p" /></m:rPr><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">idf</m:t></m:r><m:d><m:dPr><m:begChr m:val="(" /><m:endChr m:val=")" /></m:dPr><m:e><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">t</m:t></m:r></m:e></m:d><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">=</m:t></m:r><m:r><m:rPr><m:sty m:val="p" /></m:rPr><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">ln </m:t></m:r><m:d><m:dPr><m:begChr m:val="(" /><m:endChr m:val=")" /></m:dPr><m:e><m:f><m:num><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">1+N</m:t></m:r></m:num><m:den><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">1+</m:t></m:r><m:r><m:rPr><m:sty m:val="p" /></m:rPr><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">df</m:t></m:r><m:d><m:dPr><m:begChr m:val="(" /><m:endChr m:val=")" /></m:dPr><m:e><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">t</m:t></m:r></m:e></m:d></m:den></m:f></m:e></m:d><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">+1</m:t></m:r></m:oMath>',
    "2.3": '<m:oMath xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math" xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">w</m:t></m:r><m:d><m:dPr><m:begChr m:val="(" /><m:endChr m:val=")" /></m:dPr><m:e><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">t, d</m:t></m:r></m:e></m:d><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">=</m:t></m:r><m:f><m:num><m:sSub><m:e><m:r><m:rPr><m:sty m:val="p" /></m:rPr><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">tf</m:t></m:r></m:e><m:sub><m:r><m:rPr><m:sty m:val="p" /></m:rPr><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">sub</m:t></m:r></m:sub></m:sSub><m:d><m:dPr><m:begChr m:val="(" /><m:endChr m:val=")" /></m:dPr><m:e><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">t, d</m:t></m:r></m:e></m:d><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">×</m:t></m:r><m:r><m:rPr><m:sty m:val="p" /></m:rPr><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">idf</m:t></m:r><m:d><m:dPr><m:begChr m:val="(" /><m:endChr m:val=")" /></m:dPr><m:e><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">t</m:t></m:r></m:e></m:d></m:num><m:den><m:rad><m:radPr><m:degHide m:val="1" /></m:radPr><m:deg /><m:e><m:nary><m:naryPr><m:chr m:val="∑" /><m:limLoc m:val="undOvr" /><m:supHide m:val="1" /></m:naryPr><m:sub><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">t\'∈d</m:t></m:r></m:sub><m:sup /><m:e><m:sSup><m:e><m:d><m:dPr><m:begChr m:val="[" /><m:endChr m:val="]" /></m:dPr><m:e><m:sSub><m:e><m:r><m:rPr><m:sty m:val="p" /></m:rPr><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">tf</m:t></m:r></m:e><m:sub><m:r><m:rPr><m:sty m:val="p" /></m:rPr><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">sub</m:t></m:r></m:sub></m:sSub><m:d><m:dPr><m:begChr m:val="(" /><m:endChr m:val=")" /></m:dPr><m:e><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">t\', d</m:t></m:r></m:e></m:d><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">×</m:t></m:r><m:r><m:rPr><m:sty m:val="p" /></m:rPr><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">idf</m:t></m:r><m:d><m:dPr><m:begChr m:val="(" /><m:endChr m:val=")" /></m:dPr><m:e><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">t\'</m:t></m:r></m:e></m:d></m:e></m:d></m:e><m:sup><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">2</m:t></m:r></m:sup></m:sSup></m:e></m:nary></m:e></m:rad></m:den></m:f></m:oMath>',
    "2.4": '<m:oMath xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math" xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><m:limLow><m:e><m:r><m:rPr><m:sty m:val="p" /></m:rPr><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">min</m:t></m:r></m:e><m:lim><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">w, b</m:t></m:r></m:lim></m:limLow><m:r><m:rPr><m:sty m:val="p" /></m:rPr><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve"> </m:t></m:r><m:f><m:num><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">1</m:t></m:r></m:num><m:den><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">2</m:t></m:r></m:den></m:f><m:sSubSup><m:e><m:d><m:dPr><m:begChr m:val="‖" /><m:endChr m:val="‖" /></m:dPr><m:e><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">w</m:t></m:r></m:e></m:d></m:e><m:sub><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">2</m:t></m:r></m:sub><m:sup><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">2</m:t></m:r></m:sup></m:sSubSup><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">+C</m:t></m:r><m:nary><m:naryPr><m:chr m:val="∑" /><m:limLoc m:val="undOvr" /></m:naryPr><m:sub><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">i=1</m:t></m:r></m:sub><m:sup><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">N</m:t></m:r></m:sup><m:e><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">α</m:t></m:r><m:d><m:dPr><m:begChr m:val="(" /><m:endChr m:val=")" /></m:dPr><m:e><m:sSub><m:e><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">y</m:t></m:r></m:e><m:sub><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">i</m:t></m:r></m:sub></m:sSub></m:e></m:d><m:r><m:rPr><m:sty m:val="p" /></m:rPr><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve"> max</m:t></m:r><m:sSup><m:e><m:d><m:dPr><m:begChr m:val="(" /><m:endChr m:val=")" /></m:dPr><m:e><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">0, 1−</m:t></m:r><m:sSub><m:e><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">y</m:t></m:r></m:e><m:sub><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">i</m:t></m:r></m:sub></m:sSub><m:d><m:dPr><m:begChr m:val="(" /><m:endChr m:val=")" /></m:dPr><m:e><m:sSup><m:e><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">w</m:t></m:r></m:e><m:sup><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">T</m:t></m:r></m:sup></m:sSup><m:sSub><m:e><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">x</m:t></m:r></m:e><m:sub><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">i</m:t></m:r></m:sub></m:sSub><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">+b</m:t></m:r></m:e></m:d></m:e></m:d></m:e><m:sup><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">2</m:t></m:r></m:sup></m:sSup></m:e></m:nary></m:oMath>',
    "2.5": '<m:oMath xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math" xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">P</m:t></m:r><m:d><m:dPr><m:begChr m:val="(" /><m:endChr m:val=")" /></m:dPr><m:e><m:r><m:rPr><m:sty m:val="p" /></m:rPr><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">scam</m:t></m:r><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve"> | x</m:t></m:r></m:e></m:d><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">=</m:t></m:r><m:f><m:num><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">1</m:t></m:r></m:num><m:den><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">1+</m:t></m:r><m:r><m:rPr><m:sty m:val="p" /></m:rPr><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">exp</m:t></m:r><m:d><m:dPr><m:begChr m:val="(" /><m:endChr m:val=")" /></m:dPr><m:e><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">A f</m:t></m:r><m:d><m:dPr><m:begChr m:val="(" /><m:endChr m:val=")" /></m:dPr><m:e><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">x</m:t></m:r></m:e></m:d><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">+B</m:t></m:r></m:e></m:d></m:den></m:f></m:oMath>',
    "2.6": '<m:oMath xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math" xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><m:r><m:rPr><m:sty m:val="p" /></m:rPr><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">Precision</m:t></m:r><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">=</m:t></m:r><m:f><m:num><m:r><m:rPr><m:sty m:val="p" /></m:rPr><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">TP</m:t></m:r></m:num><m:den><m:r><m:rPr><m:sty m:val="p" /></m:rPr><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">TP + FP</m:t></m:r></m:den></m:f><m:r><m:rPr><m:sty m:val="p" /></m:rPr><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve"> ,      Recall</m:t></m:r><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">=</m:t></m:r><m:f><m:num><m:r><m:rPr><m:sty m:val="p" /></m:rPr><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">TP</m:t></m:r></m:num><m:den><m:r><m:rPr><m:sty m:val="p" /></m:rPr><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">TP + FN</m:t></m:r></m:den></m:f></m:oMath>',
    "2.7": '<m:oMath xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math" xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><m:r><m:rPr><m:sty m:val="p" /></m:rPr><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">Specificity</m:t></m:r><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">=</m:t></m:r><m:f><m:num><m:r><m:rPr><m:sty m:val="p" /></m:rPr><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">TN</m:t></m:r></m:num><m:den><m:r><m:rPr><m:sty m:val="p" /></m:rPr><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">TN + FP</m:t></m:r></m:den></m:f><m:r><m:rPr><m:sty m:val="p" /></m:rPr><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve"> ,      Accuracy</m:t></m:r><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">=</m:t></m:r><m:f><m:num><m:r><m:rPr><m:sty m:val="p" /></m:rPr><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">TP + TN</m:t></m:r></m:num><m:den><m:r><m:rPr><m:sty m:val="p" /></m:rPr><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">TP + TN + FP + FN</m:t></m:r></m:den></m:f></m:oMath>',
    "2.8": '<m:oMath xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math" xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><m:sSub><m:e><m:r><m:rPr><m:sty m:val="p" /></m:rPr><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">F</m:t></m:r></m:e><m:sub><m:r><m:rPr><m:sty m:val="p" /></m:rPr><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">1</m:t></m:r></m:sub></m:sSub><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">=</m:t></m:r><m:f><m:num><m:r><m:rPr><m:sty m:val="p" /></m:rPr><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">2 × Precision × Recall</m:t></m:r></m:num><m:den><m:r><m:rPr><m:sty m:val="p" /></m:rPr><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">Precision + Recall</m:t></m:r></m:den></m:f></m:oMath>',
    "2.9": '<m:oMath xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math" xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><m:sSub><m:e><m:r><m:rPr><m:sty m:val="p" /></m:rPr><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">CI</m:t></m:r></m:e><m:sub><m:r><m:rPr><m:sty m:val="p" /></m:rPr><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">Wilson</m:t></m:r></m:sub></m:sSub><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">=</m:t></m:r><m:f><m:num><m:acc><m:accPr><m:chr m:val="\u0302" /></m:accPr><m:e><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">p</m:t></m:r></m:e></m:acc><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">+</m:t></m:r><m:f><m:num><m:sSup><m:e><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">z</m:t></m:r></m:e><m:sup><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">2</m:t></m:r></m:sup></m:sSup></m:num><m:den><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">2n</m:t></m:r></m:den></m:f><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve"> ± z</m:t></m:r><m:rad><m:radPr><m:degHide m:val="1" /></m:radPr><m:deg /><m:e><m:f><m:num><m:acc><m:accPr><m:chr m:val="\u0302" /></m:accPr><m:e><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">p</m:t></m:r></m:e></m:acc><m:d><m:dPr><m:begChr m:val="(" /><m:endChr m:val=")" /></m:dPr><m:e><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">1−</m:t></m:r><m:acc><m:accPr><m:chr m:val="\u0302" /></m:accPr><m:e><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">p</m:t></m:r></m:e></m:acc></m:e></m:d></m:num><m:den><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">n</m:t></m:r></m:den></m:f><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">+</m:t></m:r><m:f><m:num><m:sSup><m:e><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">z</m:t></m:r></m:e><m:sup><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">2</m:t></m:r></m:sup></m:sSup></m:num><m:den><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">4</m:t></m:r><m:sSup><m:e><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">n</m:t></m:r></m:e><m:sup><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">2</m:t></m:r></m:sup></m:sSup></m:den></m:f></m:e></m:rad></m:num><m:den><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">1+</m:t></m:r><m:f><m:num><m:sSup><m:e><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">z</m:t></m:r></m:e><m:sup><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">2</m:t></m:r></m:sup></m:sSup></m:num><m:den><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">n</m:t></m:r></m:den></m:f></m:den></m:f></m:oMath>',
    "2.10": '<m:oMath xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math" xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><m:sSub><m:e><m:r><m:rPr><m:sty m:val="p" /></m:rPr><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">HMAC</m:t></m:r></m:e><m:sub><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">K</m:t></m:r></m:sub></m:sSub><m:d><m:dPr><m:begChr m:val="(" /><m:endChr m:val=")" /></m:dPr><m:e><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">m</m:t></m:r></m:e></m:d><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">=</m:t></m:r><m:r><m:rPr><m:sty m:val="p" /></m:rPr><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">SHA256</m:t></m:r><m:d><m:dPr><m:begChr m:val="(" /><m:endChr m:val=")" /></m:dPr><m:e><m:d><m:dPr><m:begChr m:val="(" /><m:endChr m:val=")" /></m:dPr><m:e><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">K\'⊕</m:t></m:r><m:r><m:rPr><m:sty m:val="p" /></m:rPr><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">opad</m:t></m:r></m:e></m:d><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve"> ‖ </m:t></m:r><m:r><m:rPr><m:sty m:val="p" /></m:rPr><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">SHA256</m:t></m:r><m:d><m:dPr><m:begChr m:val="(" /><m:endChr m:val=")" /></m:dPr><m:e><m:d><m:dPr><m:begChr m:val="(" /><m:endChr m:val=")" /></m:dPr><m:e><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">K\'⊕</m:t></m:r><m:r><m:rPr><m:sty m:val="p" /></m:rPr><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve">ipad</m:t></m:r></m:e></m:d><m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" /></w:rPr><m:t xml:space="preserve"> ‖ m</m:t></m:r></m:e></m:d></m:e></m:d></m:oMath>',
}


def add_bullet(doc: docx.Document, lead_bold: str, body_text: str):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.left_indent = Cm(0.75)
    p.paragraph_format.first_line_indent = Cm(-0.35)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(4)
    set_run_font(p.add_run("•  "), 13, bold=True)
    if lead_bold:
        set_run_font(p.add_run(lead_bold), 13, bold=True)
    set_run_font(p.add_run(body_text), 13)
    return p


def add_numbered_equation(doc: docx.Document, equation_text: str, eq_number: str):
    tbl = doc.add_table(rows=1, cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    tbl_pr = tbl._tbl.tblPr
    tbl_pr.append(
        parse_xml(
            f'<w:tblBorders {nsdecls("w")}>'
            '<w:top w:val="none"/><w:bottom w:val="none"/><w:left w:val="none"/>'
            '<w:right w:val="none"/><w:insideH w:val="none"/><w:insideV w:val="none"/>'
            "</w:tblBorders>"
        )
    )
    tbl_pr.append(parse_xml(f'<w:tblLayout {nsdecls("w")} w:type="fixed"/>'))
    tbl_pr.append(parse_xml(f'<w:tblW {nsdecls("w")} w:w="9072" w:type="dxa"/>'))

    widths_dxa = (8100, 972)
    row = tbl.rows[0]
    for i, w_dxa in enumerate(widths_dxa):
        row.cells[i]._tc.get_or_add_tcPr().append(
            parse_xml(f'<w:tcW {nsdecls("w")} w:w="{w_dxa}" w:type="dxa"/>')
        )
        row.cells[i].vertical_alignment = WD_ALIGN_VERTICAL.CENTER

    p_eq = row.cells[0].paragraphs[0]
    p_eq.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_eq.paragraph_format.left_indent = Cm(0.3)
    p_eq.paragraph_format.space_before = Pt(3)
    p_eq.paragraph_format.space_after = Pt(3)
    p_eq.paragraph_format.line_spacing = 1.2
    if equation_text.lstrip().startswith("<m:oMath"):
        p_eq._p.append(parse_xml(equation_text))
    else:
        set_run_font(p_eq.add_run(equation_text), 12.5, italic=True)

    p_num = row.cells[1].paragraphs[0]
    p_num.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_num.paragraph_format.space_before = Pt(3)
    p_num.paragraph_format.space_after = Pt(3)
    set_run_font(p_num.add_run(eq_number), 12.5)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(3)


def add_code_block(doc: docx.Document, code_text: str, caption: str = "", font_size: float = 9.3):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    tbl._tbl.tblPr.append(
        parse_xml(
            f'<w:tblBorders {nsdecls("w")}>'
            f'<w:top w:val="single" w:sz="4" w:space="0" w:color="{BORDER_HEX}"/>'
            f'<w:bottom w:val="single" w:sz="4" w:space="0" w:color="{BORDER_HEX}"/>'
            f'<w:left w:val="single" w:sz="16" w:space="0" w:color="{NAVY_HEX}"/>'
            f'<w:right w:val="single" w:sz="4" w:space="0" w:color="{BORDER_HEX}"/>'
            "</w:tblBorders>"
        )
    )
    row = tbl.rows[0]
    row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
    cell = row.cells[0]
    cell.width = Cm(16.0)
    set_cell_shading(cell, CODE_BG_HEX)
    set_cell_margins(cell, top=95, bottom=95, left=125, right=105)

    lines = code_text.strip("\n").splitlines()
    for idx, line in enumerate(lines):
        p = cell.paragraphs[0] if idx == 0 else cell.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.12
        set_run_font(
            p.add_run(line if line else " "),
            font_size,
            font_name=FONT_MONO,
            color=RGBColor(0x0F, 0x17, 0x2A),
        )

    if caption:
        pc = doc.add_paragraph()
        pc.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pc.paragraph_format.space_before = Pt(3)
        pc.paragraph_format.space_after = Pt(8)
        pc.paragraph_format.line_spacing = 1.2
        set_run_font(pc.add_run(caption), 11.0, italic=True, color=COLOR_MUTED)
    else:
        sp = doc.add_paragraph()
        sp.paragraph_format.space_after = Pt(4)


def add_table_caption(doc: docx.Document, label: str, title: str, bookmark: str | None = None):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.25
    p.paragraph_format.keep_with_next = True
    set_run_font(p.add_run(f"{label}: "), 12, bold=True, color=COLOR_NAVY)
    set_run_font(p.add_run(title), 12, italic=True, color=COLOR_BLACK)
    if bookmark:
        add_bookmark_to_paragraph(p, bookmark)
    return p


def set_cell_shading(cell, fill_hex: str):
    cell._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>'))


def set_cell_margins(cell, top=75, bottom=75, left=100, right=100):
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_mar = OxmlElement("w:tcMar")
    for side, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tc_mar.append(node)
    tc_pr.append(tc_mar)


def style_table_borders(table):
    table._tbl.tblPr.append(
        parse_xml(
            f'<w:tblBorders {nsdecls("w")}>'
            f'<w:top w:val="single" w:sz="6" w:space="0" w:color="{NAVY_HEX}"/>'
            f'<w:bottom w:val="single" w:sz="6" w:space="0" w:color="{NAVY_HEX}"/>'
            f'<w:left w:val="single" w:sz="4" w:space="0" w:color="{BORDER_HEX}"/>'
            f'<w:right w:val="single" w:sz="4" w:space="0" w:color="{BORDER_HEX}"/>'
            f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="{BORDER_HEX}"/>'
            f'<w:insideV w:val="single" w:sz="4" w:space="0" w:color="{BORDER_HEX}"/>'
            "</w:tblBorders>"
        )
    )


def add_styled_table(
    doc: docx.Document,
    headers: list[str],
    rows: list[list[str]],
    col_widths_cm: list[float],
    font_size: float = 10.0,
    bold_first_col: bool = True,
    center_cols: set[int] | None = None,
    pageref_col: int | None = None,
    cell_pad_v: int = 65,
    trailing_spacer: bool = True,
):
    center_cols = center_cols or set()
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    style_table_borders(table)

    hdr_row = table.rows[0]
    hdr_row._tr.get_or_add_trPr().append(OxmlElement("w:tblHeader"))
    for idx, text in enumerate(headers):
        cell = hdr_row.cells[idx]
        cell.width = Cm(col_widths_cm[idx])
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_shading(cell, NAVY_HEX)
        set_cell_margins(cell, top=min(80, cell_pad_v + 15), bottom=min(80, cell_pad_v + 15), left=90, right=90)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if idx in center_cols else WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.15
        set_run_font(p.add_run(text), font_size, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF))

    for r_idx, row_vals in enumerate(rows):
        row = table.rows[r_idx + 1]
        row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        bg = SUBTLE_HEX if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate(row_vals):
            cell = row.cells[c_idx]
            cell.width = Cm(col_widths_cm[c_idx])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            if bg != "FFFFFF":
                set_cell_shading(cell, bg)
            set_cell_margins(cell, top=cell_pad_v, bottom=cell_pad_v, left=90, right=90)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if c_idx in center_cols else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.15
            if pageref_col is not None and c_idx == pageref_col:
                add_field_to_paragraph(p, f" PAGEREF {val} \\h ", size_pt=font_size, color=COLOR_NAVY, placeholder="0")
            else:
                set_run_font(p.add_run(val), font_size, bold=(bold_first_col and c_idx == 0))

    if trailing_spacer:
        sp = doc.add_paragraph()
        sp.paragraph_format.space_before = Pt(0)
        sp.paragraph_format.space_after = Pt(4)
    return table


def add_figure(
    doc: docx.Document,
    image_path: Path,
    fig_label: str,
    caption_text: str,
    bookmark: str,
    width_cm: float = 14.8,
):
    if not image_path.exists():
        raise FileNotFoundError(f"Missing figure asset: {image_path}")
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(6)
    p_img.paragraph_format.space_after = Pt(4)
    p_img.paragraph_format.line_spacing = 1.0
    p_img.paragraph_format.keep_with_next = True
    p_img.add_run().add_picture(str(image_path), width=Cm(width_cm))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(0)
    p_cap.paragraph_format.space_after = Pt(8)
    p_cap.paragraph_format.line_spacing = 1.2
    set_run_font(p_cap.add_run(f"{fig_label}: "), 11.5, bold=True, color=COLOR_NAVY)
    set_run_font(p_cap.add_run(caption_text), 11.5, italic=True, color=COLOR_BLACK)
    add_bookmark_to_paragraph(p_cap, bookmark)


# ==========================================================================
# FRONT MATTER (A.1 COMPLIANT TITLE PAGE)
# ==========================================================================
def build_title_page(doc: docx.Document):
    frame = doc.add_table(rows=1, cols=1)
    frame.alignment = WD_TABLE_ALIGNMENT.CENTER
    frame.autofit = False
    cell = frame.rows[0].cells[0]
    cell.width = Cm(16.0)
    set_cell_margins(cell, top=220, bottom=240, left=280, right=280)

    frame._tbl.tblPr.append(
        parse_xml(
            f'<w:tblBorders {nsdecls("w")}>'
            f'<w:top w:val="double" w:sz="12" w:space="0" w:color="{NAVY_HEX}"/>'
            f'<w:bottom w:val="double" w:sz="12" w:space="0" w:color="{NAVY_HEX}"/>'
            f'<w:left w:val="double" w:sz="12" w:space="0" w:color="{NAVY_HEX}"/>'
            f'<w:right w:val="double" w:sz="12" w:space="0" w:color="{NAVY_HEX}"/>'
            "</w:tblBorders>"
        )
    )

    def add_cp(
        text: str,
        sz: float,
        bold: bool = False,
        italic: bool = False,
        color: RGBColor = COLOR_BLACK,
        before: float = 0,
        after: float = 4,
    ):
        p = cell.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(before)
        p.paragraph_format.space_after = Pt(after)
        p.paragraph_format.line_spacing = 1.30
        set_run_font(p.add_run(text), sz, bold=bold, italic=italic, color=color)
        return p

    p0 = cell.paragraphs[0]
    p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p0.paragraph_format.space_before = Pt(4)
    p0.paragraph_format.space_after = Pt(12)
    p0.paragraph_format.line_spacing = 1.0
    if FIG_HUTECH_LOGO.exists():
        p0.add_run().add_picture(str(FIG_HUTECH_LOGO), width=Cm(5.2))
        add_cp("MINISTRY OF EDUCATION & TRAINING", 13.5, bold=True, color=COLOR_NAVY, before=2, after=4)
    else:
        set_run_font(p0.add_run("MINISTRY OF EDUCATION & TRAINING"), 13.5, bold=True, color=COLOR_NAVY)

    add_cp(
        "HOCHIMINH CITY UNIVERSITY OF TECHNOLOGY",
        13.5,
        bold=True,
        color=COLOR_NAVY,
        before=0,
        after=34,
    )
    add_cp("SPECIALIZED PROJECT", 19, bold=True, color=COLOR_NAVY, before=6, after=22)
    add_cp(
        "ANTI-SCAM ASSISTANT:\nA HYBRID VIETNAMESE SCAM MESSAGE DETECTION,\nANONYMIZED REPORTING, AND VERIFIED PHONE LOOKUP SYSTEM",
        15,
        bold=True,
        color=COLOR_NAVY,
        before=6,
        after=34,
    )

    meta_tbl = cell.add_table(rows=6, cols=2)
    meta_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    meta_tbl.autofit = False
    meta_tbl._tbl.tblPr.append(
        parse_xml(
            f'<w:tblBorders {nsdecls("w")}>'
            '<w:top w:val="none"/><w:bottom w:val="none"/><w:left w:val="none"/>'
            '<w:right w:val="none"/><w:insideH w:val="none"/><w:insideV w:val="none"/>'
            "</w:tblBorders>"
        )
    )
    meta_rows = [
        ("Discipline:", "INFORMATION TECHNOLOGY"),
        ("Major:", "INFORMATION TECHNOLOGY"),
        ("Supervisor:", "Dr. Nguyen Quang Trung"),
        ("Student's name:", "Le Truong Khoi"),
        ("Student ID:", "2380614604"),
        ("Class:", "23DTHQA3"),
    ]
    for r_i, (k, v) in enumerate(meta_rows):
        row = meta_tbl.rows[r_i]
        row.cells[0].width = Cm(4.5)
        row.cells[1].width = Cm(9.7)
        set_cell_margins(row.cells[0], top=55, bottom=55, left=110, right=50)
        set_cell_margins(row.cells[1], top=55, bottom=55, left=50, right=80)
        pk = row.cells[0].paragraphs[0]
        pk.alignment = WD_ALIGN_PARAGRAPH.LEFT
        pk.paragraph_format.space_after = Pt(0)
        set_run_font(pk.add_run(k), 13, bold=True)

        pv = row.cells[1].paragraphs[0]
        pv.alignment = WD_ALIGN_PARAGRAPH.LEFT
        pv.paragraph_format.space_after = Pt(0)
        set_run_font(pv.add_run(v), 13, bold=(k in ("Discipline:", "Supervisor:", "Student's name:")))

    add_cp("Ho Chi Minh City, 2026", 13.5, bold=True, color=COLOR_NAVY, before=56, after=8)


def build_front_matter(doc: docx.Document):
    build_title_page(doc)

    # DECLARATION (retains student signature block)
    add_unnumbered_front_heading(doc, "DECLARATION", page_break=True, include_in_toc=True)
    add_body(
        doc,
        "I hereby declare that this Specialized Project report, titled \"Anti-Scam Assistant: A Hybrid Vietnamese Scam "
        "Message Detection, Anonymized Reporting, and Verified Phone Lookup System\", is the result of my own work, "
        "carried out under the supervision of Dr. Nguyen Quang Trung at Ho Chi Minh City University of Technology (HUTECH).",
    )
    add_body(
        doc,
        "All source code, architectural designs, database schemas, and experimental evaluation results presented in this "
        "report are truthful and reproducible from the submitted project repository. All external datasets, scholarly "
        "publications, software libraries, and technical references used during the project have been properly acknowledged "
        "and cited in the References section. This report has not been submitted previously, in whole or in part, for any "
        "other course or academic qualification.",
    )
    p_sig = doc.add_paragraph()
    p_sig.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_sig.paragraph_format.space_before = Pt(24)
    p_sig.paragraph_format.space_after = Pt(36)
    p_sig.paragraph_format.line_spacing = 1.4
    set_run_font(p_sig.add_run("Ho Chi Minh City, December 2026\nStudent's Signature\n\n\n"), 13, italic=True)
    set_run_font(p_sig.add_run("Le Truong Khoi\nStudent ID: 2380614604"), 13, bold=True)

    # ACKNOWLEDGEMENT
    add_unnumbered_front_heading(doc, "ACKNOWLEDGEMENT", page_break=True, include_in_toc=True)
    add_body(
        doc,
        "I would like to express my sincere gratitude to my supervisor, Dr. Nguyen Quang Trung, for his dedicated guidance, "
        "rigorous technical feedback, and constructive reviews throughout this Specialized Project. His comments on "
        "experimental validity, Wilson statistical confidence intervals, keyed HMAC-SHA256 privacy design, synchronizer "
        "CSRF token enforcement, C4 architectural modeling, and academic writing standards helped improve both the "
        "software system and this report.",
    )
    add_body(
        doc,
        "I am also grateful to the lecturers of Ho Chi Minh City University of Technology for providing a solid foundation "
        "in software engineering, databases, machine learning, and information security, as well as to the researchers who "
        "published open-licensed Vietnamese SMS phishing datasets to advance anti-fraud research.",
    )

    # ABSTRACT
    add_unnumbered_front_heading(doc, "ABSTRACT", page_break=True, include_in_toc=True)
    add_body(
        doc,
        "Online messaging fraud targeting Vietnamese citizens via SMS and Over-The-Top (OTT) platforms increasingly combines "
        "impersonation of banks, employers, and public authorities with adversarial text obfuscation (diacritic removal, "
        "character splitting, leetspeak, and protocol-free lookalike domains). Existing tools are either locked to one "
        "messaging platform, transmit raw private messages externally, or expose unmoderated community reports.",
    )
    add_body(
        doc,
        "This project designs, implements, and evaluates Anti-Scam Assistant, a standalone local web prototype "
        "built with Python Flask, PostgreSQL, and Scikit-learn. The Hybrid Anti-Evasion v2.2 engine integrates "
        "Unicode/deobfuscation normalization, protocol-free and defanged domain spoofing detection, a negation-aware "
        "Safe-Context Guard, four-cluster behavioral rules across six Vietnamese scam categories, and a calibrated TF-IDF "
        "(char_wb 2–5) + LinearSVC classifier trained on spam-free Vietnamese data. Privacy-by-design is enforced via "
        "keyed HMAC-SHA256 content hashing (TEXT_HMAC_SECRET), automatic <PHONE> masking, keyed HMAC-SHA256 phone indexing "
        "(PHONE_HMAC_SECRET), mandatory admin moderation, and constant-time synchronizer CSRF token validation on all "
        "state-changing admin routes.",
    )
    add_body(
        doc,
        "Automated verification passed 24/24 functional and security tests (including HTTP 403 CSRF rejection in TC-24). "
        "On iterative benchmarks, the engine reached 96.09% accuracy / 92.89% F1 on test_v2 (n = 384) and 97.06% F1 on "
        "TEST_C (n = 50). On the blind holdout set TEST_B, which was not used during development (n = 178: 146 scam, "
        "32 normal), it attained 99.19% precision [95% Wilson CI: 95.57%–99.86%], 96.88% specificity [84.26%–99.45%], "
        "84.25% recall [77.47%–89.27%], 86.52% accuracy [80.72%–90.77%], and 91.11% F1 with a mean latency of 2.18 ms.",
    )
    p_kw = doc.add_paragraph()
    p_kw.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_kw.paragraph_format.space_before = Pt(8)
    set_run_font(p_kw.add_run("Keywords: "), 13, bold=True)
    set_run_font(
        p_kw.add_run(
            "Vietnamese scam detection, hybrid NLP, anti-evasion text normalization, TF-IDF LinearSVC, "
            "privacy-by-design, keyed HMAC-SHA256, CSRF token, OWASP web security."
        ),
        13,
        italic=True,
    )

    # AUTOMATIC TABLE OF CONTENTS
    add_unnumbered_front_heading(doc, "TABLE OF CONTENTS", page_break=True, include_in_toc=False)
    p_toc = doc.add_paragraph()
    p_toc.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_toc.paragraph_format.line_spacing = 1.25
    add_field_to_paragraph(p_toc, ' TOC \\o "1-3" \\h \\z \\u ', size_pt=12, placeholder="Updating TOC...")

    # LIST OF ABBREVIATIONS
    add_unnumbered_front_heading(doc, "LIST OF ABBREVIATIONS", page_break=True, include_in_toc=True)
    abbr_rows = [
        ["AI", "Artificial Intelligence"],
        ["API", "Application Programming Interface"],
        ["AWS", "Amazon Web Services"],
        ["C4", "Context, Containers, Components, and Code (Architecture Model)"],
        ["CI", "Confidence Interval"],
        ["CNN", "Convolutional Neural Network"],
        ["CSRF", "Cross-Site Request Forgery"],
        ["CSV", "Comma-Separated Values"],
        ["DOM", "Document Object Model"],
        ["ERD", "Entity-Relationship Diagram"],
        ["FN / FP", "False Negative / False Positive"],
        ["FR / NFR", "Functional Requirement / Non-Functional Requirement"],
        ["HMAC-SHA256", "Hash-Based Message Authentication Code using SHA-256"],
        ["HTTP / HTTPS", "Hypertext Transfer Protocol / Hypertext Transfer Protocol Secure"],
        ["LLM", "Large Language Model"],
        ["LSTM", "Long Short-Term Memory"],
        ["ML", "Machine Learning"],
        ["NCA", "National Cybersecurity Association (Vietnam)"],
        ["NFC", "Unicode Normalization Form Canonical Composition"],
        ["NLP", "Natural Language Processing"],
        ["OCR", "Optical Character Recognition"],
        ["OTP", "One-Time Password"],
        ["OTT", "Over-The-Top (Messaging Applications such as Zalo, Messenger)"],
        ["OWASP", "Open Worldwide Application Security Project"],
        ["PII", "Personally Identifiable Information"],
        ["PK / FK / UQ / IDX", "Primary Key / Foreign Key / Unique Constraint / Index"],
        ["REST", "Representational State Transfer"],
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
        ["Abbreviation", "Full Term"],
        abbr_rows,
        [4.2, 11.8],
        font_size=8.8,
        cell_pad_v=22,
        trailing_spacer=False,
    )

    # LIST OF TABLES (with live Word PAGEREF fields)
    add_unnumbered_front_heading(doc, "LIST OF TABLES", page_break=True, include_in_toc=True)
    lot_rows = [
        ["Table 2.1", "Comparison of Selected Deployed Scam Detection Solutions", "tbl_2_1"],
        ["Table 2.2", "Comparative Summary of Published SMS Spam and Scam Detection Studies vs. Anti-Scam Assistant", "tbl_2_2"],
        ["Table 2.3", "Implemented and Supporting Technology Stack of Anti-Scam Assistant", "tbl_2_3"],
        ["Table 3.1", "PostgreSQL Relational Database Schema (anti_scam) and Privacy Controls", "tbl_3_1"],
        ["Table 3.2", "REST API Specification of Anti-Scam Assistant (with CSRF and Rate Limiting)", "tbl_3_2"],
        ["Table 3.3", "Automated Functional and Security Test Suite Results (TC-01 to TC-24)", "tbl_3_3"],
        ["Table 3.4", "Non-Functional Requirements Verification Matrix (NFR1 to NFR5)", "tbl_3_4"],
        ["Table 3.5", "Evaluation Metrics Across Iterative Benchmarks (TEST_C, test_v2) and Blind Holdout (TEST_B) with 95% Wilson CIs", "tbl_3_5"],
    ]
    add_styled_table(
        doc,
        headers=["No.", "Table Title", "Page"],
        rows=lot_rows,
        col_widths_cm=[2.3, 12.0, 1.7],
        font_size=10.2,
        center_cols={2},
        pageref_col=2,
    )

    # LIST OF FIGURES (with live Word PAGEREF fields)
    add_unnumbered_front_heading(doc, "LIST OF FIGURES", page_break=True, include_in_toc=True)
    lof_rows = [
        ["Figure 3.1", "Use Case Diagram of Anti-Scam Assistant (Live Demo Scope Highlighted)", "fig_3_1"],
        ["Figure 3.2", "C1 System Context Diagram of Anti-Scam Assistant (Local HTTP)", "fig_3_2"],
        ["Figure 3.3", "C2 Container Architecture Diagram of Anti-Scam Assistant (Local HTTP)", "fig_3_3"],
        ["Figure 3.4", "C3 Component Diagram of the Hybrid Anti-Scam Engine Container", "fig_3_4"],
        ["Figure 3.5", "Entity-Relationship Diagram (ERD) of the anti_scam PostgreSQL Database", "fig_3_5"],
        ["Figure 3.6", "End-User Web Portal — Message Check Workspace and Sample Scenarios", "fig_3_6"],
        ["Figure 3.7", "Live Demo Scenario 1 — Legitimate Bank OTP Protected by Safe-Context Guard (SAFE)", "fig_3_7"],
        ["Figure 3.8", "Live Demo Scenario 2 — Authority Impersonation and Bare Domain Spoofing (DANGER)", "fig_3_8"],
        ["Figure 3.9", "Live Demo Scenario 3 — Anti-Evasion Detection of Obfuscated Banking Scam (DANGER)", "fig_3_9"],
        ["Figure 3.10", "Live Demo Scenario 4 — Anonymized Scam Report Confirmation with <PHONE> Masking", "fig_3_10"],
        ["Figure 3.11", "Live Demo Scenario 5a — Phone Lookup Before Admin Approval (0 Approved Reports)", "fig_3_11"],
        ["Figure 3.12", "Live Demo Scenario 5b — Admin Portal Approving Pending BIDV Report (#32)", "fig_3_12"],
        ["Figure 3.13", "Live Demo Scenario 5c — Phone Lookup After Admin Approval (1 Verified Warning)", "fig_3_13"],
        ["Figure 3.14", "Runtime Security Check — HTTP Headers, Auth 401 Block & Per-IP Rate Limiter (429)", "fig_3_14"],
        ["Figure 3.15", "Precision, Recall, and F1-Score Progression Across Engine Versions (TEST_C & test_v2)", "fig_3_15"],
        ["Figure B.1", "AWS Academy Graduate — Cloud Security Foundations Training Badge Certificate", "fig_b_1"],
        ["Figure B.2", "AWS Academy Graduate — Cloud Foundations Training Badge Certificate", "fig_b_2"],
        ["Figure B.3", "AWS Academy Graduate — Cloud Architecting Training Badge Certificate", "fig_b_3"],
    ]
    add_styled_table(
        doc,
        headers=["No.", "Figure Title", "Page"],
        rows=lof_rows,
        col_widths_cm=[2.3, 12.1, 1.6],
        font_size=8.8,
        center_cols={2},
        pageref_col=2,
        cell_pad_v=24,
        trailing_spacer=False,
    )


# ==========================================================================
# CHAPTER 1. INTRODUCTION
# ==========================================================================
def build_chapter_1(doc: docx.Document):
    add_chapter(doc, "CHAPTER 1. INTRODUCTION", page_break=True)

    add_sec1(doc, "1.1 Background and Problem Statement")
    add_body(
        doc,
        "Over the past several years, digital banking, e-commerce logistics, and national digital identity services (such as "
        "VNeID) have expanded rapidly across Vietnam. Alongside this digital transformation, online fraud conducted via Short "
        "Message Service (SMS) and Over-The-Top (OTT) messaging applications such as Zalo and Facebook Messenger has escalated "
        "into a major societal risk. According to the 2024 Cybersecurity Research and Survey Report published by Vietnam's "
        "National Cybersecurity Association (NCA), online scams caused an estimated VND 18,900 billion (approximately "
        "USD 744 million) in financial losses during 2024 alone, affecting roughly 1 in every 220 smartphone users (0.45%) "
        "[7]. The same nationwide survey of more than 59,000 individual respondents revealed that 62.08% encountered messages "
        "or calls impersonating government agencies, police officers, or commercial banks, 60.01% received deceptive prize "
        "notifications, and 66.24% experienced unauthorized misuse of their personal data, while only 45.69% of victims "
        "formally reported incidents to authorities [7].",
    )
    add_body(
        doc,
        "Detecting Vietnamese scam messages reliably poses two intertwined technical challenges. First, adversaries actively "
        "evade static keyword filters by omitting Vietnamese diacritics (e.g., 'tai khoan bi khoa'), injecting separator "
        "characters or leetspeak substitutions (e.g., 'O.T.P', 'o-t-p', 'v_c_b', 'n g a n   h a n g', 'kh0a'), and "
        "distributing protocol-free or defanged lookalike domains (e.g., 'vietcombank.vn-ms.top', 'vneid-xacminh[.]xyz'). "
        "Second, legitimate bank One-Time Password (OTP) notifications and official public safety advisories share extensive "
        "vocabulary with fraudulent messages ('OTP', 'tai khoan', 'ngan hang', 'Cong an'), causing simplistic rule engines or "
        "poorly calibrated classifiers to generate false alarms and user alert fatigue.",
    )
    add_body(
        doc,
        "Meanwhile, existing anti-scam channels exhibit structural usability and privacy limitations. Native safety banners "
        "inside Zalo [20] or Facebook Messenger [6] do not inspect cross-channel SMS texts and seldom explain the underlying "
        "manipulation tactics. Conversely, forwarding personal messages to third-party cloud APIs introduces privacy risks, "
        "and unmoderated community phone lookup lists risk false accusations and defamation. Consequently, there is a clear "
        "practical need for a standalone, privacy-preserving, and explainable web application tailored specifically to "
        "Vietnamese scam messages and moderated phone lookup.",
    )

    add_sec1(doc, "1.2 Objectives and Scope")
    add_body(
        doc,
        "The primary objective of this project is to design, implement, and evaluate Anti-Scam Assistant, a standalone "
        "local web prototype enabling Vietnamese end users to inspect suspicious messages in real time, submit anonymized "
        "scam reports, and query administrator-verified scam phone numbers without exposing raw personal data.",
    )
    add_body(doc, "The implemented scope of this project covers four core deliverables:")
    add_bullet(
        doc,
        "Explainable Hybrid Scam Message Detection (Feature #1): ",
        "Combine anti-evasion Vietnamese text normalization, protocol-free and defanged spoofed domain extraction, "
        "four-cluster behavioral scam rules with a negation-aware Safe-Context Guard, and a calibrated machine learning "
        "classifier (TF-IDF char_wb 2–5 + Calibrated LinearSVC, model v2) to classify messages across six Vietnamese scam "
        "categories with transparent risk scores, flagged domains, detected manipulation tactics, and actionable advice.",
    )
    add_bullet(
        doc,
        "Privacy-Preserving Community Reporting (Feature #2): ",
        "Enable users to report suspicious messages with automatic Vietnamese phone masking (<PHONE>), keyed HMAC-SHA256 "
        "content hashing (TEXT_HMAC_SECRET), keyed HMAC-SHA256 phone indexing (PHONE_HMAC_SECRET) [5], server-side input "
        "validation, and duplicate report prevention (HTTP 409) without persisting raw messages or unmasked phone numbers.",
    )
    add_bullet(
        doc,
        "Administrator Moderation and Verified Phone Lookup (Feature #3): ",
        "Provide an authenticated administrative portal (/admin) for moderating pending reports (Approve/Reject), viewing "
        "system statistics, managing scam categories, and exporting anonymized approved datasets, paired with a public phone "
        "lookup endpoint that aggregates only administrator-approved reports to prevent unverified defamation.",
    )
    add_bullet(
        doc,
        "Web Application Security Hardening and Verification: ",
        "Apply OWASP Cheat Sheet practices [9]—including salted password hashing, HttpOnly/SameSite session cookies, "
        "synchronizer CSRF token verification (X-CSRF-Token via hmac.compare_digest returning HTTP 403 on missing/invalid "
        "tokens), all SQL queries parameterized via psycopg2, client-side XSS escaping, per-IP rate limiting (HTTP 429), "
        "HTTP security headers, and automated verification across 24 system test cases.",
    )
    add_body(
        doc,
        "To maintain a realistic engineering boundary, the following capabilities are explicitly out of scope for the current "
        "local prototype and deferred to future work: (1) Optical Character Recognition (OCR) for extracting text from "
        "screenshots (users paste text directly); (2) live deep URL/webpage/SSL inspection (/scan-url) and binary/APK "
        "attachment scanning (/scan-file), both of which return HTTP 501 Not Implemented explicitly rather than returning a "
        "misleading SAFE verdict; (3) public HTTPS/TLS deployment via reverse proxy (the prototype runs locally over HTTP on "
        "127.0.0.1:5000); and (4) GPU-intensive Vietnamese transformer models such as PhoBERT [8] or external Large Language "
        "Model (LLM) APIs.",
    )

    add_sec1(doc, "1.3 Methodology and Report Structure")
    add_body(
        doc,
        "This project adopts an iterative software engineering and empirical evaluation methodology spanning four phases: "
        "(1) domain analysis of Vietnamese fraud scenarios and C4/ERD architecture modeling [2]; (2) dataset curation removing "
        "machine-translated and promotional spam samples to build dataset_v2 while reserving external evaluation splits [16]; "
        "(3) incremental implementation and security hardening of the Flask API [10], PostgreSQL repository [14], Hybrid "
        "Anti-Evasion v2.2 engine, and web interface; and (4) verification combining a 24-case automated system test suite "
        "with quantitative classification benchmarks (Accuracy, Precision, Recall, Specificity, F1-score, 95% Wilson Score "
        "Confidence Intervals [19], Confusion Matrix, and latency).",
    )
    add_body(doc, "The remainder of this report is organized into three subsequent chapters and two appendices:")
    add_bullet(
        doc,
        "Chapter 2 — Theoretical Background: ",
        "Reviews online scams and social engineering in Vietnam (including an illustrative university-student tutoring-loan "
        "case study), the foundations of NLP and ML classification, Explainable AI (XAI) principles, a survey of "
        "existing platforms and published Vietnamese SMS detection literature, and the cryptographic/web security architecture.",
    )
    add_bullet(
        doc,
        "Chapter 3 — System Analysis, Design, and Implementation: ",
        "Presents functional and non-functional requirements, Use Case analysis, C4 architecture diagrams (C1, C2, and C3 "
        "for the Hybrid Anti-Scam Engine), PostgreSQL relational design (ERD), REST API specification, project structure, "
        "core code implementation, five live demonstration scenarios, and functional (24/24 PASS) plus quantitative "
        "evaluation results with 95% Wilson Confidence Intervals.",
    )
    add_bullet(
        doc,
        "Chapter 4 — Conclusion and Future Work: ",
        "Synthesizes project achievements against stated objectives, discusses deployment and experimental limitations, "
        "and outlines prioritized directions for future enhancement.",
    )
    add_bullet(
        doc,
        "Appendix A & Appendix B: ",
        "Appendix A provides reproducible step-by-step setup and test execution commands; Appendix B documents the student's "
        "three AWS Academy Graduate course completion certificates (Cloud Security Foundations, Cloud Foundations, and "
        "Cloud Architecting — 100 total training hours).",
    )


# ==========================================================================
# CHAPTER 2. THEORETICAL BACKGROUND (EXPANDED TO 15–18 PAGES — ITEM B.4)
# ==========================================================================
def build_chapter_2(doc: docx.Document):
    add_chapter(doc, "CHAPTER 2. THEORETICAL BACKGROUND", page_break=True)

    add_body(
        doc,
        "This chapter establishes the theoretical, empirical, and security foundations of Anti-Scam Assistant: Vietnamese "
        "online scam mechanics and an illustrative student tutoring-loan case study (Section 2.1); NLP and ML "
        "classification pipelines with anti-evasion normalization, TF-IDF char_wb, LinearSVC, Platt calibration, and "
        "Wilson confidence intervals (Section 2.2); Explainable AI principles (Section 2.3); a survey of deployed tools "
        "and published Vietnamese SMS detection literature (Section 2.4); and the cryptographic and web-security "
        "architecture (Section 2.5).",
    )

    # ------------------------------------------------------------------
    # 2.1 OVERVIEW OF ONLINE SCAMS AND SOCIAL ENGINEERING
    # ------------------------------------------------------------------
    add_sec1(doc, "2.1 Overview of Online Scams and Social Engineering")

    add_sec2(doc, "2.1.1 Concepts of Online Scams, Psychological Triggers, and Attack Lifecycle")
    add_body(
        doc,
        "Online scams are financially motivated deception schemes delivered over SMS, OTT messaging applications (Zalo, "
        "Facebook Messenger, Telegram), counterfeit links, and voice calls to extract funds, credentials, OTP codes, or "
        "unauthorized credit commitments. Rather than exploiting low-level software vulnerabilities, messaging scams rely "
        "primarily on social engineering: manipulating human cognitive heuristics, emotional urgency, and institutional "
        "trust so victims voluntarily execute harmful actions.",
    )
    add_body(
        doc,
        "Fraud campaigns documented by Vietnam's National Cybersecurity Association (NCA) [7] typically follow a four-stage "
        "lifecycle: (1) Reconnaissance via leaked personal data—66.24% of surveyed Vietnamese users reported unauthorized "
        "personal data exposure [7]; (2) Initial Lure Delivery via bulk SMS, OTT chats, or student job posts; "
        "(3) Psychological Escalation compressing verification time through legal or financial threats; and "
        "(4) Monetization via phishing logins, OTP capture, or fraudulent transfers. Across these stages, attackers "
        "systematically combine five psychological levers [7]:",
    )
    add_bullet(
        doc,
        "Urgency & Scarcity: ",
        "Imposing artificial deadlines ('trong 2 gio', 'het han hom nay') to prevent victims from consulting relatives or "
        "official hotlines.",
    )
    add_bullet(
        doc,
        "Authority Impersonation: ",
        "Posing as commercial banks, police officers, courts, tax offices, VNeID services, or couriers to evoke habitual "
        "compliance.",
    )
    add_bullet(
        doc,
        "Fear of Loss or Sanction: ",
        "Threatening criminal prosecution ('khoi to', 'rua tien'), frozen accounts ('tam khoa'), or financial liability.",
    )
    add_bullet(
        doc,
        "Asymmetric Greed: ",
        "Promising effortless remote commissions ('hoa hong 20–30%'), advance tutoring salaries, or unsolicited luxury "
        "prizes.",
    )
    add_bullet(
        doc,
        "Routine Familiarity: ",
        "Embedding deceptive prompts inside mundane workflows (biometric updates, parcel fees, part-time onboarding).",
    )

    add_sec2(doc, "2.1.2 Illustrative Case Study: University Student Tutoring-to-Credit-Loan Scam (VND 58.385 Million)")
    add_body(
        doc,
        "To illustrate how contemporary Vietnamese messaging fraud chains multiple social-engineering tactics across "
        "platforms rather than relying on a single static keyword, this section describes an illustrative tutoring "
        "recruitment scam that targets university students seeking part-time income on social media. Its pattern is "
        "consistent with the impersonation and financial-lure surge reported by NCA [7]. A second-year undergraduate "
        "searching Facebook tutoring groups responded to a polished recruitment post promising competitive hourly "
        "remuneration to teach a primary-school student remotely. The fraud unfolded in five stages:",
    )
    add_bullet(
        doc,
        "Stage 1 — Credible Persona and Trust Establishment: ",
        "The perpetrator posed as a Vietnamese parent temporarily working abroad, sharing fabricated family details and "
        "weekly lesson plans to cultivate familiarity before introducing any monetary transaction.",
    )
    add_bullet(
        doc,
        "Stage 2 — Advance Salary Pretext and Doctored Remittance Proof: ",
        "Once classes were scheduled, the fake parent offered to transfer half a month's tutoring fee in advance and sent "
        "a forged international bank transfer slip over chat to create reciprocal obligation.",
    )
    add_bullet(
        doc,
        "Stage 3 — Manufactured Clearing Crisis and Guilt Escalation: ",
        "When funds naturally failed to credit the student's domestic bank account, the attacker claimed the overseas "
        "remittance was 'frozen in an interbank clearing queue' and warned that the parent would forfeit the money unless "
        "the student completed immediate verification—converting trust into acute anxiety.",
    )
    add_bullet(
        doc,
        "Stage 4 — Secondary Accomplice Impersonating Bank Support: ",
        "A second accomplice posing as an international banking officer contacted the victim via messaging links, "
        "directing them to submit identity information, disclose SMS OTP codes, and approve banking application prompts "
        "under the guise of 'activating an international overdraft clearing channel'.",
    )
    add_bullet(
        doc,
        "Stage 5 — Unauthorized Consumer Credit Loan (VND 58.385 Million): ",
        "Unbeknownst to the panicked student, the guided confirmations authorized an online consumer credit loan "
        "disbursed straight to criminal-controlled accounts. Including principal, origination fees, and punitive interest, "
        "the student and family were forced to settle a total obligation of VND 58.385 million.",
    )
    add_body(
        doc,
        "This VND 58.385 million case leads to three design requirements for Anti-Scam Assistant. First, scams can move "
        "from Job Scam recruitment into Banking/Phishing credential theft, which shows why the behavioral analysis must "
        "detect cross-category combinations (impersonation + urgency + OTP/link action demand). Second, irreversible harm "
        "concentrates at concrete pivot messages demanding OTP disclosure, unofficial links, or calls to personal mobile "
        "numbers posing as bank hotlines. Third, plain-language tactic explanations ('Banks never require opening a credit "
        "or overdraft facility to receive a salary transfer') can help users, especially students, to stop before "
        "transferring funds or sharing OTPs.",
    )

    add_sec2(doc, "2.1.3 Target Scam Categories in the Vietnamese Context")
    add_body(
        doc,
        "Aligned with nationwide Vietnamese fraud statistics [7] and the PostgreSQL scam_categories taxonomy, Anti-Scam "
        "Assistant targets six scam categories:",
    )
    add_bullet(
        doc,
        "Banking Scam (Lừa đảo ngân hàng): ",
        "Impersonates domestic banks (Vietcombank, MB Bank, BIDV, Techcombank, VietinBank, Agribank, ACB, VPBank) citing "
        "overseas charges, biometric synchronization, or locked accounts to steal logins and OTP codes.",
    )
    add_bullet(
        doc,
        "Authority Scam (Giả danh cơ quan nhà nước / Công an): ",
        "Impersonates police, courts, prosecutors, tax offices, utilities, or VNeID Level-2 services threatening arrest "
        "warrants, traffic fines, or identity lockouts to push counterfeit domains or malicious APK files.",
    )
    add_bullet(
        doc,
        "Phishing Scam (Lừa đảo giả mạo / Phishing): ",
        "Credential-harvesting lures using lookalike brand domains, social-media termination alerts ('Facebook bi khoa'), "
        "fake unemployment-insurance subsidies ('quy BHTN'), or fraudulent tax refund portals.",
    )
    add_bullet(
        doc,
        "Prize Scam (Lừa đảo trúng thưởng): ",
        "Unsolicited notifications of high-value prizes or expiring bank loyalty points ('diem Vietcom Priority') "
        "demanding upfront processing fees or clicks on redemption phishing links.",
    )
    add_bullet(
        doc,
        "Job Scam (Lừa đảo việc làm): ",
        "Recruitment traps ('viec nhe luong cao', online order-processing tasks, or fake tutoring offers) promising "
        "abnormal commissions (20–30%) that escalate into prepaid deposits or fraudulent credit-loan schemes.",
    )
    add_bullet(
        doc,
        "Fake Delivery Scam (Lừa đảo giao hàng giả): ",
        "Impersonates couriers (GHN, GHTK, Viettel Post) claiming unpaid shipping or customs fees to elicit transfers to "
        "personal accounts or card submission on spoofed tracking links.",
    )

    add_sec2(doc, "2.1.4 Linguistic and Adversarial Evasion Characteristics of Vietnamese Scam Messages")
    add_body(
        doc,
        "Automated classification of Vietnamese scam messages faces distinctive linguistic obstacles absent from English "
        "SMS benchmarks [1, 12, 18]. Informal Vietnamese SMS traffic frequently drops diacritics to fit 160-character "
        "GSM-7 frames—producing tonal homograph ambiguity ('khoa' = lock / university faculty / course; 'mat' = lose / "
        "face / secret)—while blending informal abbreviations ('QK', 'GD', 'CTV', 'SDT', 'CK', 'CCCD') with English "
        "banking terms ('OTP', 'ApplePay', 'SmartOTP'). Beyond organic noise, fraudsters actively deploy five adversarial "
        "evasion tactics against keyword blacklists and word-level NLP tokenizers:",
    )
    add_bullet(
        doc,
        "Character Splitting and Delimiter Injection: ",
        "Breaking sensitive tokens with periods, hyphens, underscores, or single spaces ('O.T.P', 'o-t-p', 'v_c_b', "
        "'v.n.e.i.d', 'n g a n   h a n g', 'b o   c o n g   a n'), fragmenting standard word-level vocabulary lookups.",
    )
    add_bullet(
        doc,
        "Invisible Zero-Width Unicode Insertion: ",
        "Embedding non-printing characters (U+200B, U+200C, U+200D, U+FEFF) inside keywords so text appears intact to "
        "human victims while defeating exact string matching.",
    )
    add_bullet(
        doc,
        "Leetspeak and Homoglyph Substitution: ",
        "Replacing letters with visually similar digits ('kh0a', '0tp', 'v1etcombank'), requiring selective restoration "
        "that leaves legitimate monetary values ('14.850.000 VND') and 6-digit OTPs ('482910') uncorrupted.",
    )
    add_bullet(
        doc,
        "Protocol-Free, Defanged, and Spaced-TLD Domains: ",
        "Omitting 'http://' ('vietcombank.vn-ms.top'), defanging dots ('vneid-xacminh[.]xyz'), or inserting whitespace "
        "before high-risk TLDs ('techcombank.vn-ctt .vip') to evade naive URL regular expressions.",
    )
    add_bullet(
        doc,
        "Vocabulary Collision with Legitimate Advisories: ",
        "Genuine bank OTP reminders ('Khong gui OTP cho ai ke ca Ngan hang') and official police notices ('[TB] Cong an "
        "TP.HCM khuyen cao khong bam link la') share almost identical nouns with scams, differing primarily through "
        "negation polarity and absence of malicious links.",
    )

    # ------------------------------------------------------------------
    # 2.2 NLP AND MACHINE LEARNING TECHNIQUES FOR SCAM TEXT CLASSIFICATION
    # ------------------------------------------------------------------
    add_sec1(doc, "2.2 NLP and Machine Learning Techniques for Scam Text Classification")

    add_sec2(doc, "2.2.1 Vietnamese Text Normalization and Anti-Evasion Preprocessing")
    add_body(
        doc,
        "Preprocessing converts noisy, adversarial inputs into canonical representations for deterministic hashing, rule "
        "evaluation, and ML inference. Baseline Unicode Normalization Form Canonical Composition (NFC) unifies precomposed "
        "and decomposed Vietnamese diacritics across operating systems. Building on NFC, the five-stage anti-evasion "
        "pipeline (scripts/text_normalize.py) executes: (1) removal of zero-width Unicode characters while flagging "
        "evasion; (2) placeholder protection of embedded URL/domain spans; (3) merging of delimiter- and space-separated "
        "character tokens ('O.T.P' → 'OTP', 'v_c_b' → 'vcb', 'n g a n   h a n g' → 'ngan hang') prior to restoring URL "
        "spans; (4) token-level leetspeak restoration ('0'→'o', '1'→'i', '3'→'e', '4'→'a', '5'→'s', '@'→'a') restricted "
        "strictly to letter-bearing tokens so numeric values ('482910', '14.850.000') remain intact; and (5) parallel "
        "accent-stripped ASCII mirroring ('đ'→'d', NFD mark stripping) for diacritic-insensitive rule matching. During "
        "dataset curation and reporting, entity masking standardizes personal identifiers (<PHONE>, <BANK_ACC>, <MONEY>, "
        "<NUMBER>, <NAME>) [16] to protect PII and prevent model overfitting to incidental numbers.",
    )

    add_sec2(doc, "2.2.2 Feature Representation Using TF-IDF Character N-grams (char_wb)")
    add_body(
        doc,
        "Linear classifiers operate over numerical sparse vectors capturing discriminative linguistic signals. Word-level "
        "TF-IDF degrades noticeably on Vietnamese SMS data because compound Vietnamese words ('tài khoản', 'ngân hàng', "
        "'xác minh') span multiple whitespace-separated syllables, external Vietnamese word segmenters lose accuracy on "
        "unaccented informal SMS grammar [12], and even a one-character typo ('vietinbamk') maps an informative token to "
        "an out-of-vocabulary miss.",
    )
    add_body(
        doc,
        "To achieve segmentation-free robustness across diacritic variations and spelling perturbations, Anti-Scam "
        "Assistant employs word-boundary character n-grams via Scikit-learn's TfidfVectorizer configured with "
        "analyzer='char_wb', ngram_range=(2, 5), min_df=2, and sublinear_tf=True [11]. Padding each token with boundary "
        "spaces prior to extracting 2- to 5-character subwords preserves syllable prefixes, suffixes, and morphological "
        "stems while discarding noisy cross-word boundary artifacts. Sublinear term-frequency scaling dampens keyword "
        "repetition (Equation 2.1), smooth Inverse Document Frequency weights corpus rarity across N training messages "
        "(Equation 2.2), and L2 vector normalization ensures short SMS lures and multi-sentence threats occupy a uniform "
        "norm scale (Equation 2.3) [1, 11]:",
    )
    add_numbered_equation(doc, OMML_EQUATIONS["2.1"], "(2.1)")
    add_numbered_equation(doc, OMML_EQUATIONS["2.2"], "(2.2)")
    add_numbered_equation(doc, OMML_EQUATIONS["2.3"], "(2.3)")

    add_sec2(doc, "2.2.3 Classification with LinearSVC (Squared Hinge Loss) and Platt Sigmoid Calibration")
    add_rich_body(
        doc,
        [
            "Linear Support Vector Classification (LinearSVC) is effective in high-dimensional, sparse TF-IDF spaces due to "
            "its convex maximum-margin formulation and sub-millisecond CPU inference [1, 11]. Given L2-normalized vectors x",
            ("i", "sub"),
            " ∈ R",
            ("M", "sup"),
            " and binary class labels y",
            ("i", "sub"),
            " ∈ {−1, +1}, L2-regularized LinearSVC solves the class-weighted squared hinge loss primal objective in "
            "Equation (2.4) [11]:",
        ],
    )
    add_numbered_equation(doc, OMML_EQUATIONS["2.4"], "(2.4)")
    add_rich_body(
        doc,
        [
            "Setting class_weight='balanced' assigns inverse-frequency penalty weights α(y) = N / (2 × N",
            ("y", "sub"),
            "), preventing majority normal messages from dominating the separating hyperplane while regularization "
            "parameter C balances margin width against training errors. Because raw signed SVM margins f(x) = w",
            ("T", "sup"),
            "x + b do not directly represent calibrated posterior probabilities, wrapping LinearSVC in 3-fold "
            "CalibratedClassifierCV applies Platt sigmoid scaling [11, 13], estimating scalar parameters (A, B) via "
            "regularized maximum likelihood on cross-validation folds to map decision margins into probabilities "
            "P(scam | x) ∈ [0, 1] (Equation 2.5):",
        ],
    )
    add_numbered_equation(doc, OMML_EQUATIONS["2.5"], "(2.5)")
    add_body(
        doc,
        "Calibrated probabilities allow operating-point optimization tailored to asymmetric scam costs rather than "
        "defaulting blindly to 0.50. For model v2 (trained on spam-free Vietnamese corpus train_v2, n = 2,289), threshold "
        "sweeping on the disjoint validation split (val_v2, n = 384) selected τ = 0.35 (achieving validation F1 = 0.9652), "
        "which was frozen in model/v2/model_v2_info.json prior to blind evaluation.",
    )

    add_sec2(doc, "2.2.4 Hybrid Detection Paradigm: Behavioral Rules, Domain Analysis, Safe-Context Guard, and ML Fusion")
    add_body(
        doc,
        "Earlier system iterations showed that static keyword-OR rules trigger excessive false alarms on legitimate bank "
        "and carrier notices, whereas pure supervised ML misses previously unseen local lookalike domains "
        "('vneid-xacminh.xyz') and unseen obfuscated templates. Hybrid Anti-Evasion v2.2 therefore fuses four complementary "
        "mechanisms:",
    )
    add_bullet(
        doc,
        "1. Protocol-Free & Defanged Domain Spoofing Detector: ",
        "Restores defanged syntax ('[.]', '(.)', 'hxxp://', spaced TLDs like 'techcombank.vn-ctt .vip'), extracts bare "
        "and protocol-prefixed domains while ignoring numeric decimals ('14.850.000'), verifies candidates against an "
        "official Vietnamese whitelist (major banks, carriers, couriers, '*.gov.vn'), and flags non-whitelisted domains "
        "matching brand-impersonation fragments or high-risk TLDs (.top, .xyz, .vip, .icu, .click, .online, .tk) under "
        "lure context.",
    )
    add_bullet(
        doc,
        "2. Negation-Aware Safe-Context Guard: ",
        "Every affirmative scam phrase check scans a 22-character lookbehind window for Vietnamese negation prefixes "
        "('khong ', 'ko ', 'dung ', 'tranh ', 'tuyet doi khong '). Authentic bank OTP reminders ('khong chia se OTP') and "
        "official '[TB]' police advisories containing zero suspicious domains and zero affirmative coercive demands "
        "short-circuit immediately to SAFE (risk_score = 10).",
    )
    add_bullet(
        doc,
        "3. Four-Cluster Behavioral Rule Scorer: ",
        "Requires co-occurrence across four threat clusters—Impersonation, Urgency/Threat, Lure/Greed, and Action Demand—"
        "rather than single weak keywords, mapping hits across the six scam categories with additive risk scoring "
        "(base = 80, +5 per corroborating cluster, spoofed domain, ML agreement, or text evasion; capped at 95).",
    )
    add_bullet(
        doc,
        "4. Dual-Path Calibrated ML v2 Inference: ",
        "Scores NFC-normalized text and, whenever evasion_detected = True, additionally scores deobfuscated/cleaned text "
        "using the maximum scam probability. If no strong rule or spoofed domain fired yet P(scam | x) >= 0.35, the "
        "engine returns WARNING (risk_score 55–80, 'AI Suspicious Message').",
    )

    add_sec2(doc, "2.2.5 Evaluation Metrics, Wilson 95% Confidence Intervals, and Transformer Trade-offs")
    add_body(
        doc,
        "Classification performance is measured via Confusion Matrix counts (TP, TN, FP, FN) yielding Precision, Recall, "
        "Specificity, Accuracy, and F1-score (Equations 2.6–2.8):",
    )
    add_numbered_equation(doc, OMML_EQUATIONS["2.6"], "(2.6)")
    add_numbered_equation(doc, OMML_EQUATIONS["2.7"], "(2.7)")
    add_numbered_equation(doc, OMML_EQUATIONS["2.8"], "(2.8)")
    add_body(
        doc,
        "When an evaluation subgroup is small—such as the 32 normal messages of TEST_B—or when empirical "
        "proportions approach 100%, standard Wald intervals distort uncertainty. Following Wilson [19], asymmetric 95% "
        "Wilson Score Confidence Intervals (z = 1.96) are computed for every binomial proportion p\u0302 = k / n via "
        "Equation (2.9):",
    )
    add_numbered_equation(doc, OMML_EQUATIONS["2.9"], "(2.9)")
    add_body(
        doc,
        "While pre-trained Vietnamese transformers such as PhoBERT [8] (135M parameters) and cloud LLMs offer richer "
        "discourse semantics on subtle conversational scams, PhoBERT demands ~500–1,000 MB RAM and much higher CPU "
        "latency, whereas cloud LLMs require private messages to leave the local machine. Anti-Scam Assistant's TF-IDF + "
        "Calibrated LinearSVC + behavioral hybrid runs fully offline in 1.62–2.18 ms/message on standard laptop CPUs "
        "(< 15 MB model artifact), reserving PhoBERT for optional second-stage future verification.",
    )

    # ------------------------------------------------------------------
    # 2.3 EXPLAINABLE AI (XAI) FOR USER-FACING SCAM WARNINGS
    # ------------------------------------------------------------------
    add_sec1(doc, "2.3 Explainable AI for User-Facing Scam Warnings")

    add_sec2(doc, "2.3.1 Importance of Explainability and Trust Calibration for Non-Technical End Users")
    add_body(
        doc,
        "Explainable Artificial Intelligence (XAI) makes automated verdicts transparent and actionable for human users "
        "[15]. Ribeiro, Singh, and Guestrin [15] established that accurate classifiers are frequently distrusted or ignored "
        "when presented as opaque black boxes. For citizens under acute social-engineering stress (such as the student "
        "facing a VND 58.385 million tutoring-loan trap in Section 2.1.2), raw character n-gram weights or binary labels "
        "are unhelpful; warnings must articulate domain-grounded forensic and psychological evidence in plain Vietnamese.",
    )

    add_sec2(doc, "2.3.2 Four-Component User-Facing Explanation Framework")
    add_body(
        doc,
        "Rather than displaying opaque character n-gram weights suited only to data scientists, Anti-Scam Assistant "
        "organizes every POST /analyze-content response around four plain-Vietnamese explanation layers:",
    )
    add_bullet(
        doc,
        "1. Risk Tier and Calibrated Severity Meter: ",
        "A color-coded verdict (SAFE / green, WARNING / amber, DANGER / red) paired with a 0–100 risk score bar and "
        "severity level (LOW, MEDIUM, CRITICAL).",
    )
    add_bullet(
        doc,
        "2. Explicit Scam Category Attribution: ",
        "Clear classification into one of the six localized Vietnamese fraud taxonomies (Banking, Authority, Phishing, "
        "Prize, Job, or Fake Delivery Scam) or Normal Message / AI Suspicious Message.",
    )
    add_bullet(
        doc,
        "3. Forensic Domain and Psychological Tactic Evidence: ",
        "Dedicated visual callouts displaying every extracted non-whitelisted or spoofed domain (suspicious_domains) "
        "alongside up to five plain-Vietnamese manipulation tactic cards (Urgency/Threat, Authority Impersonation, "
        "Greed/Abnormal Reward, Malicious Link Lure, and OTP/Asset Extraction).",
    )
    add_bullet(
        doc,
        "4. Category-Specific Actionable Recommendations: ",
        "Concrete verification steps tailored to the detected category—for example, reminding citizens that police never "
        "issue arrest warrants or VNeID links via SMS, and instructing bank customers to open official mobile apps "
        "manually rather than dialing unverified numbers.",
    )

    # ------------------------------------------------------------------
    # 2.4 SURVEY OF EXISTING SOLUTIONS & PUBLISHED VIETNAMESE LITERATURE
    # ------------------------------------------------------------------
    add_sec1(doc, "2.4 Survey of Existing Solutions and Published Vietnamese SMS Detection Studies")

    add_sec2(doc, "2.4.1 Built-in Safety Controls in Zalo")
    add_body(
        doc,
        "Zalo [20] provides stranger-account banners, suspicious link warnings, and in-app abuse reporting. However, these "
        "safeguards work only inside Zalo; they are unable to inspect cross-channel SMS or pasted external chats, and they "
        "provide brief generic alerts rather than tactic-level explanations of obfuscated domains.",
    )

    add_sec2(doc, "2.4.2 Link and Message Safety Controls in Facebook Messenger")
    add_body(
        doc,
        "Facebook Messenger [6] deploys Meta's automated spam filtering and global malicious URL blocklists. Nevertheless, "
        "protection is locked to Meta's cloud ecosystem and often trails rapidly mutating localized Vietnamese evasion "
        "templates (VNeID updates, character splitting, and disposable '.top'/'.vip' domains).",
    )

    add_sec2(doc, "2.4.3 Community Platforms: ChongLuaDao and Truecaller")
    add_body(
        doc,
        "ChongLuaDao [3] curates a valuable Vietnamese community anti-phishing database centered on malicious URLs and "
        "websites rather than real-time NLP classification of link-free Vietnamese text messages. Truecaller [17] provides "
        "global caller-ID lookup and spam-call blocking, but relies on expansive cloud contact indexing with privacy "
        "trade-offs and lacks Vietnamese anti-evasion text forensics or moderated message-tactic reporting.",
    )

    add_sec2(doc, "2.4.4 Comparative Analysis of Deployed Platforms")
    add_body(
        doc,
        "Table 2.1 compares these deployed platforms against Anti-Scam Assistant across five operational criteria.",
    )
    add_table_caption(doc, "Table 2.1", "Comparison of Selected Deployed Scam Detection Solutions", bookmark="tbl_2_1")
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
                "Zalo [20]",
                "Partial (in-app cues & links)",
                "Yes (Zalo only)",
                "Low (generic banner)",
                "Platform-managed (closed)",
                "Cannot inspect SMS or external channels; limited tactic breakdown.",
            ],
            [
                "Facebook Messenger [6]",
                "Partial (global spam & URLs)",
                "Yes (Messenger only)",
                "Low (brief notice)",
                "Platform-managed (cloud)",
                "Locked to Meta ecosystem; slower on localized VN evasion wording.",
            ],
            [
                "ChongLuaDao [3] / Truecaller [17]",
                "Low for free-text SMS (URL / caller-ID)",
                "Yes for known URLs / calls",
                "Low–Moderate (tags)",
                "Moderate (phone/contact DB)",
                "No hybrid VN anti-evasion NLP; unmoderated tags risk noise.",
            ],
            [
                "Anti-Scam Assistant (Proposed)",
                "High (6 VN classes, anti-evasion + bare domains + ML v2)",
                "Yes (~1.6–2.2 ms local analysis)",
                "High (score, spoofed domains, 5 tactics, advice)",
                "High (local prototype, <PHONE> mask, keyed HMAC-SHA256, moderated)",
                "Manual paste workflow; local HTTP prototype; URL/file scan planned (501).",
            ],
        ],
        col_widths_cm=[2.6, 2.7, 2.3, 2.5, 2.6, 3.3],
        font_size=9.2,
    )

    add_sec2(doc, "2.4.5 Review of Published Vietnamese SMS Spam and Scam Detection Studies")
    add_body(
        doc,
        "Academic research on SMS spam and scam classification has progressed across three methodological waves—from "
        "classical lexical feature engineering to deep neural networks and pre-trained Vietnamese transformers. Reviewing "
        "published benchmarks clarifies how prior literature informs and contrasts with Anti-Scam Assistant.",
    )
    add_body(
        doc,
        "In the foundational international benchmark, Almeida, Hidalgo, and Yamakami (2011) [1] compiled the UCI SMS Spam "
        "Collection (5,574 English SMS messages) and evaluated classical learners including Support Vector Machines (SVM) "
        "and Naive Bayes over Bag-of-Words and TF-IDF representations. Their results established linear SVMs as a strong, "
        "low-latency baseline on short, sparse SMS vectors [1]; however, English promotional spam corpora do not exhibit "
        "Vietnamese diacritic omission, tonal ambiguity, or localized VNeID and domestic bank impersonation templates.",
    )
    add_body(
        doc,
        "Targeting Vietnamese mobile messaging specifically, Pham and Le-Hong (2016) [12] proposed a content-based "
        "Vietnamese SMS filtering pipeline at IALP 2016 combining custom tokenization, entity normalization, and "
        "message-length features with BoW/TF-IDF and SVM/Naive Bayes classifiers. Their pipeline achieved approximately "
        "94% spam detection rate alongside a ~0.4% false-positive rate on legitimate ham messages [12]. Nevertheless, "
        "their corpus addressed bulk commercial advertising spam rather than adversarial scam evasion (character splitting, "
        "leetspeak, defanged lookalike domains) or user-facing tactic explanations.",
    )
    add_body(
        doc,
        "Following the release of PhoBERT—a RoBERTa-based pre-trained Vietnamese language model by Nguyen and Nguyen "
        "(2020) [8]—Vu, Nguyen, and Tran (2023) [18] compared classical classifiers (SVM, Naive Bayes, Random Forest) "
        "against deep learning and transfer-learning pipelines (CNN, LSTM, and PhoBERT) across full-accent and "
        "non-diacritic Vietnamese SMS dataset variants. They reported top accuracies of 97.77% (LSTM on full-accent SMS) "
        "and 95.56% (CNN/PhoBERT on non-diacritic SMS) [18], demonstrating neural resilience to diacritic loss while "
        "incurring substantially greater compute footprints and omitting explainable behavioral attribution or official "
        "institution domain whitelists.",
    )
    add_body(
        doc,
        "Exploring decentralized training privacy, Hoang, Pham, Pham, and Phan (2024) [4] combined Federated Learning "
        "with pre-trained PhoBERT [8] for Vietnamese SMS spam detection so raw SMS messages remain on edge devices during "
        "collaborative model optimization. While advancing training-time privacy, federated transformer training imposes "
        "heavy edge-device overhead and does not deliver a real-time web checker, deterministic anti-evasion domain "
        "parser, or moderated phone lookup registry. Finally, addressing data quality bottlenecks caused by "
        "machine-translated Kaggle datasets, Tran et al. (2026) [16] published the Quality-Assured Vietnamese SMS Dataset "
        "(vietnamese_sms_dataset, CC BY 4.0) on Hugging Face Datasets using real human-contributed Vietnamese messages, "
        "closed-loop multi-annotator adjudication, near-duplicate template deduplication (Jaccard >= 0.85), and consistent "
        "PII placeholders ([PHONE], [BANK_ACC], [MONEY]) [16]. Table 2.2 compares these published studies with Anti-Scam "
        "Assistant.",
    )
    add_table_caption(
        doc,
        "Table 2.2",
        "Comparative Summary of Published SMS Spam and Scam Detection Studies vs. Anti-Scam Assistant",
        bookmark="tbl_2_2",
    )
    add_styled_table(
        doc,
        headers=[
            "Study / System",
            "Dataset & Scope",
            "Features / Model",
            "Reported Performance",
            "Key Strengths",
            "Limitations vs. Anti-Scam Assistant",
        ],
        rows=[
            [
                "Almeida et al. (2011) [1]",
                "UCI SMS Spam Collection (5,574 English SMS)",
                "BoW / TF-IDF + SVM, Naive Bayes",
                "Strong SVM baseline (>97% acc. on EN spam)",
                "Reproducible benchmark; proved linear SVM efficacy on short SMS.",
                "English promotional spam only; no VN evasion handling or XAI.",
            ],
            [
                "Pham & Le-Hong (2016) [12]",
                "Vietnamese SMS ham/spam corpus",
                "Custom VN tokenization, entity tags, length + BoW/TF-IDF + SVM/NB",
                "~94% spam detection rate; ~0.4% ham FPR",
                "Tailored VN SMS preprocessing; very low ham false-positive rate.",
                "General ad spam; no deobfuscation, domain whitelist, or web app.",
            ],
            [
                "Vu, Nguyen, & Tran (2023) [18]",
                "VN SMS variants (full-accent & non-diacritic)",
                "SVM, NB, RF vs. CNN, LSTM & PhoBERT [8]",
                "Up to 97.77% acc. (LSTM full-accent); 95.56% (non-diacritic)",
                "Quantifies diacritic loss; shows deep/PhoBERT semantic accuracy.",
                "Higher compute cost; black-box output without tactic XAI or DB.",
            ],
            [
                "Hoang et al. (2024) [4]",
                "Decentralized VN SMS spam partitions",
                "Federated Learning + Pre-trained PhoBERT [8]",
                "Competitive federated accuracy vs. centralized PhoBERT",
                "Preserves training-time privacy by keeping raw SMS on edge nodes.",
                "Heavy edge transformer footprint; no real-time web lookup or rules.",
            ],
            [
                "Tran et al. (2026) [16]",
                "VN SMS Dataset (Hugging Face, CC BY 4.0)",
                "Quality-assured corpus (human adjudication, J>=0.85 dedup, PII tags)",
                "Leakage-controlled benchmark resource",
                "Real non-translated VN SMS with rigorous deduplication & masking.",
                "Dataset resource rather than an end-user anti-scam web system.",
            ],
            [
                "Anti-Scam Assistant (This Work)",
                "Spam-free dataset_v2 (from [16]) + TEST_C + Blind TEST_B",
                "Anti-evasion norm + Bare-domain whitelist + Safe-Context Guard + 4-cluster rules + TF-IDF (char_wb) LinearSVC",
                "test_v2 F1 92.89%; TEST_C F1 97.06%; Blind TEST_B F1 91.11% (Prec. 99.19%, 2.18 ms)",
                "Scam-focused; <3 ms CPU latency; 4-layer XAI; keyed HMAC + CSRF + moderated DB.",
                "Lower recall (84.25%) on link-free social scripts vs. future PhoBERT stage.",
            ],
        ],
        col_widths_cm=[2.3, 2.5, 2.8, 2.5, 2.9, 3.0],
        font_size=8.2,
        cell_pad_v=40,
    )
    add_body(
        doc,
        "Table 2.2 compares Anti-Scam Assistant with the published classifiers [4, 12, 18]. The reported figures come from "
        "different datasets and are not directly comparable. The difference lies in scope: the project combines spam-free "
        "real Vietnamese data [16], anti-evasion domain forensics, negation-aware OTP protection, sub-3 ms CPU latency, "
        "plain-Vietnamese XAI, and moderated reporting.",
    )

    # ------------------------------------------------------------------
    # 2.5 PLATFORM ARCHITECTURE, CRYPTOGRAPHIC PRIVACY & WEB SECURITY
    # ------------------------------------------------------------------
    add_sec1(doc, "2.5 Platform Architecture, Cryptographic Privacy, and Web Security Mechanisms")

    add_sec2(doc, "2.5.1 Client-Server Web Architecture and Implemented Technology Stack")
    add_body(
        doc,
        "Anti-Scam Assistant implements a modular Client-Server web architecture modeled via the C4 framework [2]. The "
        "frontend (HTML5, CSS3, Vanilla JS) renders the three-tab user workspace, alert articles modal, and /admin "
        "dashboard, escaping all dynamic DOM strings via escapeHtml() against XSS [9]. The Python Flask backend [10] "
        "serves local HTTP JSON APIs (127.0.0.1:5000) with explicit HTTP 501 responses on out-of-scope /scan-url and "
        "/scan-file stubs and safe defaults (FLASK_DEBUG=false). PostgreSQL 16 [14] persists all four tables via "
        "parameterized psycopg2 SQL (%s) against SQL Injection [9] (Table 2.3).",
    )
    add_table_caption(doc, "Table 2.3", "Implemented and Supporting Technology Stack of Anti-Scam Assistant", bookmark="tbl_2_3")
    add_styled_table(
        doc,
        headers=["Layer / Domain", "Technology / Standard", "Role in Current Prototype & Scope Status"],
        rows=[
            [
                "Web Frontend",
                "HTML5, CSS3, Vanilla JavaScript",
                "Implemented: 3-tab user portal (Check, Lookup, Report), alert articles modal, Admin dashboard with X-CSRF-Token headers, XSS escaping via escapeHtml().",
            ],
            [
                "Backend API",
                "Python 3.14, Flask [10], python-dotenv",
                "Implemented: Local HTTP REST JSON APIs (127.0.0.1:5000), admin session auth + CSRF protection (HTTP 403), IP rate limiting (HTTP 429), Security Headers, HTTP 501 stubs.",
            ],
            [
                "NLP & ML Engine",
                "Scikit-learn 1.8 [11], Joblib, Unicode/Regex",
                "Implemented: Anti-evasion normalization, bare/defanged domain detector, Safe-Context Guard, 4-cluster rules, TF-IDF (char_wb 2–5) + Calibrated LinearSVC (model v2).",
            ],
            [
                "Database",
                "PostgreSQL 16 [14], psycopg2",
                "Implemented: 4 relational tables (scam_categories, checks, reports, admins); all SQL queries parameterized; indexed phone_hmac and keyed HMAC text_hash.",
            ],
            [
                "Security & Privacy",
                "OWASP Cheat Sheet Series [9], RFC 2104 HMAC-SHA256 [5], Werkzeug [10]",
                "Implemented: <PHONE> masking, keyed HMAC-SHA256 for BOTH text_hash (TEXT_HMAC_SECRET) and phone_hmac (PHONE_HMAC_SECRET), salted password hashes, HttpOnly/SameSite cookies, synchronizer CSRF tokens, debug=False.",
            ],
            [
                "Future Roadmap",
                "HTTPS Reverse Proxy, Redis Rate Limiter, OCR, PhoBERT [8]",
                "Planned enhancements for public multi-worker deployment (analyzed in Chapter 4).",
            ],
        ],
        col_widths_cm=[3.1, 4.3, 8.6],
        font_size=9.4,
        cell_pad_v=45,
    )

    add_sec2(doc, "2.5.2 Keyed HMAC-SHA256 Privacy Anonymization (RFC 2104)")
    add_body(
        doc,
        "Privacy-by-design requires that even a read-only PostgreSQL leak must not expose raw citizen messages or "
        "recoverable mobile phone numbers. Because 10-digit Vietnamese phone numbers (< 10^9 values) and short templated "
        "SMS messages have limited entropy, plain unkeyed cryptographic hashes remain vulnerable to offline dictionary or "
        "rainbow-table matching. Anti-Scam Assistant therefore applies Hash-Based Message Authentication Code using "
        "SHA-256 (HMAC-SHA256) per RFC 2104 [5] (Equation 2.10), where K' is the 64-byte block-sized server secret loaded "
        "from environment variables, ipad = 0x36 repeated 64 times, and opad = 0x5C repeated 64 times:",
    )
    add_numbered_equation(doc, OMML_EQUATIONS["2.10"], "(2.10)")
    add_body(
        doc,
        "In the hardened repository (db/db.py), keyed HMAC-SHA256 uniformly protects BOTH 64-character CHAR(64) hash "
        "columns without altering the relational schema:",
    )
    add_bullet(
        doc,
        "Keyed Message Hashing (checks.text_hash and reports.text_hash): ",
        "Normalized messages are hashed via hash_text_hmac() using TEXT_HMAC_SECRET (declared in .env.example). If "
        "TEXT_HMAC_SECRET is unset locally, the helper safely falls back to PHONE_HMAC_SECRET or FLASK_SECRET_KEY while "
        "emitting a security warning—never using any hardcoded default—preserving deterministic HTTP 409 duplicate blocking.",
    )
    add_bullet(
        doc,
        "Keyed Phone Indexing and Masking (reports.phone_hmac and reports.masked_text): ",
        "mask_vietnamese_phones() scrubs every 0xxx/+84xxx/84xxx Vietnamese number into <PHONE> before inserting "
        "reports.masked_text, while hash_phone_hmac() indexes normalized phone numbers with PHONE_HMAC_SECRET so "
        "POST /lookup-phone matches only administrator-approved reports without storing plaintext numbers.",
    )

    add_sec2(doc, "2.5.3 Administrator Authentication, Synchronizer CSRF Protection, and Sliding-Window Rate Limiting")
    add_body(
        doc,
        "Administrative privileges on /admin are protected through layered OWASP access-control and session defenses [9, 10]. "
        "Accounts are provisioned via CLI (scripts/create_admin.py) using Werkzeug salted password hashes [10]; successful "
        "POST /admin/login clears prior session keys against session fixation and issues HttpOnly, SameSite=Lax cookies, "
        "while unauthenticated calls to /api/admin/* return HTTP 401 Unauthorized.",
    )
    add_body(
        doc,
        "Because SameSite=Lax cookies alone provide only partial defense against Cross-Site Request Forgery (for example, "
        "same-site subdomain risks or legacy browser edge cases) [9], Anti-Scam Assistant enforces the OWASP Synchronizer "
        "Token Pattern across every state-changing admin endpoint. Upon login, Flask generates a 256-bit secret token "
        "session['csrf_token'] = secrets.token_urlsafe(32), returning it in the login JSON response, serving it via "
        "GET /api/admin/csrf, and rendering it inside <meta name=\"csrf-token\"> on /admin. Every mutating admin request "
        "(POST /api/admin/reports/<id>/review, POST /api/admin/categories, PUT /api/admin/categories/<id>, and "
        "authenticated POST /admin/logout) must supply the matching X-CSRF-Token header verified in constant time via "
        "hmac.compare_digest(); missing or invalid tokens return HTTP 403 Forbidden.",
    )
    add_body(
        doc,
        "Finally, a thread-safe in-memory Sliding-Window Per-IP Rate Limiter (threading.Lock + time.monotonic() deque "
        "pruning timestamps older than 60s) caps POST /analyze-content at 30 req/min and POST /report at 10 req/min "
        "(HTTP 429 on excess), reinforced by defensive HTTP headers (X-Content-Type-Options: nosniff, X-Frame-Options: "
        "DENY, Referrer-Policy: strict-origin-when-cross-origin) attached on every response via @app.after_request [9].",
    )


# ==========================================================================
# CHAPTER 3. SYSTEM ANALYSIS, DESIGN, AND IMPLEMENTATION
# ==========================================================================
def build_chapter_3(doc: docx.Document):
    add_chapter(doc, "CHAPTER 3. SYSTEM ANALYSIS, DESIGN, AND IMPLEMENTATION", page_break=True)

    # 3.1 Requirements & Use Case Analysis
    add_sec1(doc, "3.1 System Requirements and Use Case Analysis")
    add_body(
        doc,
        "Anti-Scam Assistant supports two primary actors: End Users (citizens checking suspicious messages, reporting scams, "
        "and looking up verified scam phone numbers) and Administrators (moderators authenticating via /admin to review "
        "reports, manage scam categories, and export anonymized approved records). System specifications are structured "
        "into six Functional Requirements (FR1–FR6) and five Non-Functional Requirements (NFR1–NFR5).",
    )
    add_sec2(doc, "3.1.1 Functional Requirements (FR1–FR6)")
    add_bullet(
        doc,
        "FR1 — Real-Time Scam Message Analysis: ",
        "Accept pasted Vietnamese text via POST /analyze-content and return a verdict (SAFE, WARNING, DANGER), risk score "
        "(0–100), scam category, extracted suspicious domains, detected psychological tactics, and Vietnamese guidance.",
    )
    add_bullet(
        doc,
        "FR2 — Anonymized Scam Reporting: ",
        "Submit scam reports via POST /report with category selection (GET /categories) and optional notes, masking "
        "Vietnamese phone numbers into <PHONE>, hashing normalized text with keyed HMAC-SHA256, validating input bounds "
        "(HTTP 400), and rejecting active duplicates (HTTP 409).",
    )
    add_bullet(
        doc,
        "FR3 — Verified Phone Number Lookup: ",
        "Accept flexible Vietnamese phone formats (0xxx, +84xxx, 84xxx) via POST /lookup-phone and return counts and "
        "categories exclusively from administrator-approved reports.",
    )
    add_bullet(
        doc,
        "FR4 — Administrator Authentication and Report Moderation: ",
        "Authenticate administrators on /admin (issuing session-bound CSRF tokens), display summary metrics, filter reports "
        "by status (pending, approved, rejected), and update report statuses with automatic reviewed_at timestamps.",
    )
    add_bullet(
        doc,
        "FR5 — Category Management and Approved Dataset Export: ",
        "Allow administrators to create new categories and rename display labels while preserving foreign-key integrity, "
        "plus export anonymized approved reports to UTF-8-SIG CSV via scripts/export_approved_reports.py.",
    )
    add_bullet(
        doc,
        "FR6 — Scam Awareness Articles and Explicit Scope Signaling: ",
        "Provide educational Vietnamese scam-warning articles via an interactive modal and explicitly return HTTP 501 Not "
        "Implemented on /scan-url and /scan-file.",
    )

    add_sec2(doc, "3.1.2 Non-Functional Requirements (NFR1–NFR5)")
    add_bullet(
        doc,
        "NFR1 — Privacy-by-Design: ",
        "Store zero raw messages or unmasked phone numbers in PostgreSQL, enforcing keyed HMAC-SHA256 content hashing "
        "(TEXT_HMAC_SECRET), automatic <PHONE> masking, and keyed HMAC-SHA256 phone lookup (PHONE_HMAC_SECRET) [5].",
    )
    add_bullet(
        doc,
        "NFR2 — Low Local Latency: ",
        "Complete local hybrid classification in under 5 ms per message on average without external API dependencies.",
    )
    add_bullet(
        doc,
        "NFR3 — Web Application Security: ",
        "Apply OWASP Cheat Sheet practices [9] to mitigate SQL injection, XSS, CSRF (synchronizer X-CSRF-Token verified "
        "via hmac.compare_digest), session fixation, clickjacking, and API flooding.",
    )
    add_bullet(
        doc,
        "NFR4 — Anti-Evasion and False-Positive Resilience: ",
        "Maintain high precision on legitimate banking OTP alerts and public safety advisories while catching accentless "
        "text, character-split tokens, leetspeak, and protocol-free lookalike domains.",
    )
    add_bullet(
        doc,
        "NFR5 — Maintainability and Reproducible Testing: ",
        "Maintain modular separation across frontend, API, scanner, and database repository layers, verified by a 24-case "
        "automated test suite with complete database cleanup.",
    )
    add_body(
        doc,
        "Figure 3.1 depicts the UML Use Case diagram of Anti-Scam Assistant, highlighting the four core end-to-end workflows "
        "covered during live demonstration.",
    )
    add_figure(
        doc,
        FIG_USECASE,
        "Figure 3.1",
        "Use Case Diagram of Anti-Scam Assistant (Gold-bordered ovals highlight the four core live-demo workflows).",
        bookmark="fig_3_1",
        width_cm=15.0,
    )

    # 3.2 System Architecture (C4 Model — C1, C2, AND C3)
    add_sec1(doc, "3.2 System Architecture (C4 Model)")
    add_body(
        doc,
        "Using the C4 architecture modeling methodology [2], Anti-Scam Assistant is documented across three progressive levels "
        "of abstraction: System Context (C1), Container (C2), and Component (C3) zooming inside the Hybrid Anti-Scam Engine.",
    )
    add_body(
        doc,
        "At the C1 System Context level (Figure 3.2), Anti-Scam Assistant operates as a standalone local prototype bound to "
        "http://127.0.0.1:5000 with zero runtime calls to external AI or threat-intelligence APIs. Both End Users and "
        "Administrators interact with the local Flask server over HTTP; for any future public network deployment, placing "
        "the application behind a TLS-terminating reverse proxy (HTTPS) is mandatory.",
    )
    add_figure(
        doc,
        FIG_C1,
        "Figure 3.2",
        "C1 System Context Diagram of Anti-Scam Assistant (Local HTTP deployment on 127.0.0.1:5000).",
        bookmark="fig_3_2",
        width_cm=14.6,
    )
    add_body(
        doc,
        "At the C2 Container level (Figure 3.3), the system decomposes into four flat containers: (1) Web Frontend "
        "(HTML/CSS/JS) rendering the end-user and /admin interfaces; (2) Web & API Backend (Python/Flask on 127.0.0.1:5000) "
        "handling REST JSON endpoints over HTTP, validation, rate limiting, security headers, admin sessions with CSRF "
        "verification, and keyed HMAC-SHA256 hashing; (3) Hybrid Anti-Scam Engine (Rule + ML) invoked via direct in-process "
        "Python calls; and (4) Database (PostgreSQL) storing relational records via parameterized psycopg2 queries.",
    )
    add_figure(
        doc,
        FIG_C2,
        "Figure 3.3",
        "C2 Container Architecture Diagram of Anti-Scam Assistant (Local HTTP transport).",
        bookmark="fig_3_3",
        width_cm=14.8,
    )
    add_body(
        doc,
        "To detail the internal analytical pipeline, Figure 3.4 presents the C3 Component diagram of the Hybrid Anti-Scam "
        "Engine container. When Web & API Backend invokes scan_message(), the raw text first passes through the Anti-Evasion "
        "Text Normalizer, producing standardized NFC, deobfuscated, and accent-stripped ASCII representations. Four "
        "specialized analyzers then evaluate the text in parallel: (1) Domain Spoofing Detector, (2) Safe-Context Guard, "
        "(3) Behavioral Rule Scorer, and (4) Calibrated ML v2 Classifier (TF-IDF char_wb 2–5 + Calibrated LinearSVC at "
        "threshold 0.35). Finally, the Hybrid Decision Aggregator fuses these signals into the explainable JSON verdict "
        "while the backend logs an anonymous keyed HMAC-SHA256 telemetry record.",
    )
    add_figure(
        doc,
        FIG_C3,
        "Figure 3.4",
        "C3 Component Diagram of the Hybrid Anti-Scam Engine Container.",
        bookmark="fig_3_4",
        width_cm=15.4,
    )

    # 3.3 Database, API Design & Project Structure
    add_sec1(doc, "3.3 Database Design, REST API Specification, and Project Structure")
    add_sec2(doc, "3.3.1 Relational Database Schema and Privacy-by-Design")
    add_body(
        doc,
        "Persistent storage resides in PostgreSQL 16 [14] (database anti_scam) across four normalized tables: "
        "scam_categories, checks, reports, and admins (Figure 3.5). The reference table scam_categories links to checks "
        "(predicted_category_id) and reports (category_id) via one-to-many (1 : 0..N) foreign keys, while admins isolates "
        "administrator credentials.",
    )
    add_figure(
        doc,
        FIG_ERD,
        "Figure 3.5",
        "Entity-Relationship Diagram (ERD) of the anti_scam PostgreSQL Database (Keyed HMAC-SHA256 privacy design).",
        bookmark="fig_3_5",
        width_cm=15.2,
    )
    add_body(
        doc,
        "Table 3.1 details the schema constraints and privacy controls per table. Neither raw message texts nor unmasked "
        "phone numbers are ever stored: checks.text_hash and reports.text_hash store 64-character keyed HMAC-SHA256 digests "
        "(TEXT_HMAC_SECRET), reports.masked_text scrubs Vietnamese phone numbers into <PHONE>, and reports.phone_hmac "
        "indexes normalized phone numbers via keyed HMAC-SHA256 (PHONE_HMAC_SECRET) [5].",
    )
    add_table_caption(doc, "Table 3.1", "PostgreSQL Relational Database Schema (anti_scam) and Privacy Controls", bookmark="tbl_3_1")
    add_styled_table(
        doc,
        headers=["Table", "Key Columns & Constraints", "Purpose & Privacy-by-Design Control"],
        rows=[
            [
                "scam_categories",
                "id (PK, SMALLINT), code (UQ, VARCHAR), name_vi (VARCHAR)",
                "Stores the 6 canonical Vietnamese scam categories. Deletion is disabled in the admin API to preserve foreign-key integrity.",
            ],
            [
                "checks",
                "id (PK, BIGSERIAL), text_hash (CHAR(64)), risk_level, risk_score, predicted_category_id (FK), latency_ms, created_at",
                "Logs anonymous message check telemetry without raw text. Stores keyed HMAC-SHA256 text_hash (TEXT_HMAC_SECRET) preventing offline dictionary reversal.",
            ],
            [
                "reports",
                "id (PK, BIGSERIAL), text_hash (CHAR(64)), masked_text (TEXT), phone_hmac (CHAR(64), IDX), category_id (FK), comment, status, created_at, reviewed_at",
                "Stores community reports with automatic <PHONE> masking, keyed HMAC-SHA256 duplicate blocking (HTTP 409), keyed HMAC-SHA256 phone lookup, and mandatory moderation status.",
            ],
            [
                "admins",
                "id (PK, SERIAL), email (UQ, VARCHAR), password_hash (VARCHAR), role (VARCHAR)",
                "Authenticates portal administrators using Werkzeug salted password hashes provisioned via CLI.",
            ],
        ],
        col_widths_cm=[3.0, 5.8, 7.2],
        font_size=9.5,
    )

    add_sec2(doc, "3.3.2 REST API Specification and Source Code Organization")
    add_body(
        doc,
        "Table 3.2 specifies the complete REST JSON interface exposed by the Flask backend (app.py), including input "
        "contracts, authentication guards, synchronizer CSRF token requirements (X-CSRF-Token returning HTTP 403 on missing "
        "or invalid tokens), per-IP rate limits, and explicit HTTP 501 responses for out-of-scope placeholders.",
    )
    add_table_caption(
        doc,
        "Table 3.2",
        "REST API Specification of Anti-Scam Assistant (with CSRF and Rate Limiting)",
        bookmark="tbl_3_2",
    )
    add_styled_table(
        doc,
        headers=["Method", "Endpoint", "Auth / Guard / Limit", "Request Payload / Params", "Success / Error Responses"],
        rows=[
            ["POST", "/analyze-content", "Public / 30/min", "{ message }", "200 { risk_level, risk_score, category, suspicious_domains, scam_tactics, recommendation } | 400, 429"],
            ["GET", "/categories", "Public", "None", "200 { categories: [{ id, code, name_vi }] }"],
            ["POST", "/report", "Public / 10/min", "{ message, category_id, comment? }", "201 { report_id, masked_text, status:'pending' } | 400, 409 (dup), 429"],
            ["POST", "/lookup-phone", "Public", "{ phone }", "200 { approved_count, categories, warning } | 400 (invalid VN phone)"],
            ["POST", "/admin/login", "Public", "{ email, password }", "200 { message, admin, csrf_token } + HttpOnly/Lax cookie | 401"],
            ["GET", "/api/admin/csrf", "Admin Session", "None", "200 { csrf_token } | 401"],
            ["POST", "/admin/logout", "Admin + X-CSRF-Token", "None (header X-CSRF-Token)", "200 { message } (clears session) | 403 (missing/invalid CSRF)"],
            ["GET", "/api/admin/stats", "Admin Session", "None", "200 { total_checks, reports: { pending, approved, rejected } } | 401"],
            ["GET", "/api/admin/reports", "Admin Session", "?status=all|pending|approved|rejected", "200 { reports: [...] } (pending prioritized) | 400, 401"],
            ["POST", "/api/admin/reports/<id>/review", "Admin + X-CSRF-Token", "{ action: 'approve' | 'reject' }", "200 { report_id, status, reviewed_at } | 400, 401, 403, 404"],
            ["POST/PUT", "/api/admin/categories[/<id>]", "Admin + X-CSRF-Token", "{ code, name_vi } / { name_vi }", "201 / 200 { category } | 400, 401, 403, 404, 409"],
            ["POST", "/scan-url & /scan-file", "Public", "Placeholder", "501 { status: 'NOT_IMPLEMENTED' } (explicitly out of scope)"],
        ],
        col_widths_cm=[1.7, 3.6, 2.7, 3.4, 4.6],
        font_size=8.4,
        cell_pad_v=42,
    )
    add_body(
        doc,
        "The codebase is organized by architectural layer (Web UI, API routing, hybrid NLP/ML scanner, relational DB "
        "repository, offline evaluation scripts, and automated tests) as illustrated in Listing 3.1:",
    )
    add_code_block(
        doc,
        """anti-scam-assistant/
├── app.py                        # Flask REST API, CSRF guard, rate limiter & headers
├── db/
│   ├── schema.sql                # PostgreSQL 4-table DDL + 6 scam_categories
│   ├── migrate_v2_phone_hmac.sql # Idempotent migration for phone_hmac & index
│   └── db.py                     # Parameterized SQL, <PHONE> mask, keyed HMAC-SHA256
├── scanner/
│   └── message_scanner.py        # Hybrid Anti-Evasion v2.2 engine (Rule + ML)
├── scripts/
│   ├── text_normalize.py         # NFC, zero-width strip, deobfuscation, ASCII mirror
│   ├── create_admin.py           # CLI admin creation (salted password hashes)
│   ├── export_approved_reports.py# Anonymized UTF-8-SIG CSV approved exporter
│   └── prepare_final_demo_data.py# Idempotent demo seeder/cleaner CLI (keyed HMAC)
├── model/v2/                     # model_v2.joblib + model_v2_info.json (threshold 0.35)
├── templates/ & static/          # HTML5/CSS3/JS portals (escapeHtml + X-CSRF-Token)
└── tests/test_full_system.py     # 24-case automated functional & security test suite""",
        caption="Listing 3.1: Layered project source code directory structure of Anti-Scam Assistant.",
        font_size=8.4,
    )

    # 3.4 Core Module Implementation, Code Snippets & Live Demo Scenarios
    add_sec1(doc, "3.4 Core Implementation, Security Controls, and Live Demonstration Scenarios")
    add_sec2(doc, "3.4.1 Hybrid Anti-Evasion v2.2 Detection Logic")
    add_body(
        doc,
        "A core technical challenge in Vietnamese scam detection is restoring deliberately obfuscated text (such as "
        "'n g a n   h a n g', 'v_c_b', 'kh0a', or 'O.T.P') without corrupting legitimate numbers or embedded URLs needed "
        "for domain-spoofing extraction. Code Snippet 3.1 presents normalize_anti_evasion() in scripts/text_normalize.py, "
        "which applies Unicode NFC normalization, zero-width stripping, URL-protected deobfuscation, token-level leetspeak "
        "restoration, and accent-stripped ASCII generation while setting an evasion_detected flag for downstream fusion.",
    )
    add_code_block(
        doc,
        """def normalize_anti_evasion(text: str) -> dict:
    raw = str(text or "")
    nfc_raw = unicodedata.normalize("NFC", raw)
    no_zw = ZERO_WIDTH_RE.sub("", nfc_raw)
    had_zero_width = no_zw != nfc_raw

    deobf_raw = deobfuscate_separated_chars(no_zw)  # preserves URL spans
    had_char_split = (
        re.sub(r"\\s+", " ", deobf_raw).strip().lower()
        != re.sub(r"\\s+", " ", no_zw).strip().lower()
    )
    leet_fixed = _normalize_leetspeak_tokens(deobf_raw)
    had_leetspeak = leet_fixed.lower() != deobf_raw.lower()

    clean = re.sub(r"[^a-zA-ZÀ-ỹ0-9\\s.:/\\-]", " ", leet_fixed.lower())
    clean = re.sub(r"\\s+", " ", clean).strip()
    ascii_text = re.sub(r"\\s+", " ", strip_vietnamese_accents(clean)).strip()
    return {
        "raw": raw, "nfc": re.sub(r"\\s+", " ", no_zw).strip(),
        "deobfuscated": re.sub(r"\\s+", " ", deobf_raw).strip(),
        "clean": clean, "ascii": ascii_text,
        "evasion_detected": bool(had_zero_width or had_char_split or had_leetspeak),
    }""",
        caption="Code Snippet 3.1: Anti-evasion text normalization pipeline (scripts/text_normalize.py, lines 185–221).",
    )
    add_body(
        doc,
        "Downstream in scanner/message_scanner.py, candidate domains (including protocol-free and defanged variants such as "
        "'vneid-xacminh[.]xyz') are validated against an official Vietnamese whitelist (major commercial banks, telecom "
        "carriers, couriers, and '*.gov.vn'), while the negation-aware Safe-Context Guard suppresses false positives on "
        "authentic OTP alerts ('khong chia se OTP') and official '[TB]' police advisories. Remaining signals are fused with "
        "the calibrated ML v2 probability (TF-IDF char_wb 2–5 + Calibrated LinearSVC at threshold 0.35) to produce the "
        "final risk score, category, suspicious_domains, scam_tactics, and plain-Vietnamese advice.",
    )

    add_sec2(doc, "3.4.2 Keyed HMAC-SHA256 Privacy, CSRF Verification, and Rate Limiting Implementation")
    add_body(
        doc,
        "To ensure that neither raw messages nor raw phone numbers are stored in PostgreSQL while resisting offline "
        "dictionary reversal, db/db.py combines Vietnamese phone regex masking with keyed HMAC-SHA256 [5] for both "
        "phone_hmac (PHONE_HMAC_SECRET) and text_hash (TEXT_HMAC_SECRET, with safe warned fallback and zero hardcoded "
        "secrets), as shown in Code Snippet 3.2. Complementing database privacy, app.py enforces constant-time synchronizer "
        "CSRF token validation (Code Snippet 3.3) on every state-changing admin route (returning HTTP 403 Forbidden on "
        "missing or mismatched X-CSRF-Token headers) alongside a thread-safe 60-second sliding-window per-IP rate limiter "
        "(30/min analyze, 10/min report, HTTP 429) and OWASP security headers [9].",
    )
    add_code_block(
        doc,
        """VN_PHONE_RE = re.compile(r"(?<!\\d)(?:\\+84|84|0)(?:[\\s.\\-]?\\d){9,10}(?!\\d)")

def mask_vietnamese_phones(text: str) -> str:
    return VN_PHONE_RE.sub("<PHONE>", str(text))

def hash_phone_hmac(normalized_phone: str) -> str:
    secret = os.environ.get("PHONE_HMAC_SECRET")
    if not secret:
        raise RuntimeError("PHONE_HMAC_SECRET environment variable is not set.")
    return hmac.new(secret.encode("utf-8"), normalized_phone.encode("utf-8"), hashlib.sha256).hexdigest()

def hash_text_hmac(normalized_text: str) -> str:
    secret = os.environ.get("TEXT_HMAC_SECRET") or os.environ.get("PHONE_HMAC_SECRET") or os.environ.get("FLASK_SECRET_KEY")
    if not secret:
        raise RuntimeError("TEXT_HMAC_SECRET environment variable is not set.")
    return hmac.new(secret.encode("utf-8"), str(normalized_text).encode("utf-8"), hashlib.sha256).hexdigest()""",
        caption="Code Snippet 3.2: Phone masking and keyed HMAC-SHA256 hashing for phones and message text (db/db.py, lines 17–92).",
        font_size=8.6,
    )
    add_code_block(
        doc,
        """def _verify_csrf_token() -> bool:
    expected = session.get("csrf_token")
    provided = request.headers.get("X-CSRF-Token", "")
    if not isinstance(expected, str) or not expected or not isinstance(provided, str) or not provided:
        return False
    return hmac.compare_digest(expected, provided)

def _is_rate_limited(bucket_name: str, limit: int) -> bool:
    if app.config.get("TESTING") and not app.config.get("FORCE_RATE_LIMIT"):
        return False
    now = time.monotonic()
    key = (bucket_name, _get_client_ip())
    with _RATE_LIMIT_LOCK:
        q = _RATE_LIMIT_BUCKETS[key]
        cutoff = now - RATE_LIMIT_WINDOW_SEC   # 60.0s sliding window
        while q and q[0] <= cutoff:
            q.popleft()
        if len(q) >= limit:
            return True
        q.append(now)
        return False""",
        caption="Code Snippet 3.3: Constant-time CSRF validation and sliding-window per-IP rate limiter (app.py).",
        font_size=8.7,
    )

    add_sec2(doc, "3.4.3 User Interface and Five End-to-End Live Demonstration Scenarios")
    add_body(
        doc,
        "Figure 3.6 presents the end-user web workspace of the prototype, featuring three primary tabs "
        "(Message Check, Verified Phone Lookup, and Scam Report), one-click sample messages, and scam awareness articles "
        "without exposing internal technical jargon. Five end-to-end live demonstration scenarios below cover the core "
        "workflows with Vietnamese inputs.",
    )
    add_figure(
        doc,
        FIG_UI_HOME,
        "Figure 3.6",
        "End-User Web Portal — Message Check Workspace and Sample Scenarios.",
        bookmark="fig_3_6",
        width_cm=14.6,
    )

    add_body(
        doc,
        "Scenario 1 — Legitimate Bank OTP Verification (False-Positive Guard): Pasting a realistic bank OTP message "
        "containing a security reminder ('Ma xac thuc OTP cua ban la 482910. Khong chia se ma nay cho bat ky ai ke ca nhan "
        "vien ngan hang.') triggers the negation-aware Safe-Context Guard, returning SAFE (risk_score = 10, Normal "
        "Message) as shown in Figure 3.7.",
    )
    add_figure(
        doc,
        FIG_DEMO_OTP,
        "Figure 3.7",
        "Live Demo Scenario 1 — Legitimate Bank OTP Protected by Safe-Context Guard (SAFE).",
        bookmark="fig_3_7",
        width_cm=14.6,
    )

    add_body(
        doc,
        "Scenario 2 — Authority Impersonation and Bare Domain Spoofing: Pasting a fake Ho Chi Minh City Police / VNeID "
        "suspension threat containing the protocol-free lookalike domain 'vneid-xacminh.xyz' produces DANGER (Authority "
        "Scam), explicitly flagging 'vneid-xacminh.xyz' under Suspicious Domains, enumerating psychological manipulation "
        "tactics, and displaying plain-Vietnamese guidance (Figure 3.8).",
    )
    add_figure(
        doc,
        FIG_DEMO_AUTH,
        "Figure 3.8",
        "Live Demo Scenario 2 — Authority Impersonation and Bare Domain Spoofing (DANGER).",
        bookmark="fig_3_8",
        width_cm=14.6,
    )

    add_body(
        doc,
        "Scenario 3 — Anti-Evasion Detection of Obfuscated Banking Scam: Pasting an adversarial message containing spaced "
        "words ('n g a n   h a n g'), delimiter-split tokens ('v_c_b', 'O.T.P'), leetspeak ('kh0a'), and a defanged domain "
        "('vcb-xacthuc[.]top') still triggers DANGER (Banking Scam, risk_score = 95) and extracts 'vcb-xacthuc.top' cleanly "
        "(Figure 3.9).",
    )
    add_figure(
        doc,
        FIG_DEMO_EVASION,
        "Figure 3.9",
        "Live Demo Scenario 3 — Anti-Evasion Detection of Obfuscated Banking Scam (DANGER).",
        bookmark="fig_3_9",
        width_cm=14.6,
    )

    add_body(
        doc,
        "Scenario 4 — Anonymized Community Scam Reporting: Submitting a realistic Vietcombank scam report containing phone "
        "number '0938 412 679' returns HTTP 201 with status = pending and confirms that the phone number was automatically "
        "masked to <PHONE> prior to database insertion (Figure 3.10). Resubmitting identical content returns HTTP 409 "
        "Conflict via keyed HMAC-SHA256 deduplication.",
    )
    add_figure(
        doc,
        FIG_DEMO_REPORT,
        "Figure 3.10",
        "Live Demo Scenario 4 — Anonymized Scam Report Confirmation with <PHONE> Masking.",
        bookmark="fig_3_10",
        width_cm=14.6,
    )

    add_body(
        doc,
        "Scenario 5 — Moderated Phone Lookup Contrast (Pending vs. Admin Approved): Querying phone number '0974 815 293' "
        "while its BIDV scam report is still pending returns 0 approved reports (Figure 3.11), preventing unverified "
        "defamation. After an authenticated administrator signs into /admin (Figure 3.12)—whose dashboard automatically "
        "attaches the session X-CSRF-Token header—and approves the pending report, re-querying the same phone number "
        "immediately displays 1 verified Banking Scam warning via keyed HMAC-SHA256 lookup (Figure 3.13).",
    )
    add_figure(
        doc,
        FIG_DEMO_LOOKUP_PRE,
        "Figure 3.11",
        "Live Demo Scenario 5a — Phone Lookup Before Admin Approval (0 Approved Reports).",
        bookmark="fig_3_11",
        width_cm=14.4,
    )
    add_figure(
        doc,
        FIG_UI_ADMIN,
        "Figure 3.12",
        "Live Demo Scenario 5b — Administrator Moderation Dashboard (/admin) Approving Pending BIDV Report (#32).",
        bookmark="fig_3_12",
        width_cm=14.4,
    )
    add_figure(
        doc,
        FIG_DEMO_LOOKUP_POST,
        "Figure 3.13",
        "Live Demo Scenario 5c — Phone Lookup Immediately After Admin Approval (1 Verified Warning).",
        bookmark="fig_3_13",
        width_cm=14.4,
    )

    # 3.5 System Verification & Quantitative Evaluation
    add_sec1(doc, "3.5 System Verification and Performance Evaluation")
    add_sec2(doc, "3.5.1 Automated Functional and Security Test Suite (24/24 Passed)")
    add_body(
        doc,
        "End-to-end verification is executed via tests/test_full_system.py using Flask's test_client() against the live "
        "PostgreSQL anti_scam database with automatic deletion of all synthetic test records upon completion. Table 3.3 "
        "lists all 24 automated functional and security test cases (24/24 PASS, 0 FAIL)—including keyed HMAC-SHA256 "
        "verification in TC-06 and synchronizer CSRF token rejection (HTTP 403) in TC-24—while Table 3.4 summarizes "
        "non-functional requirement verification (NFR1–NFR5), supported by the runtime security capture in Figure 3.14.",
    )
    add_table_caption(doc, "Table 3.3", "Automated Functional and Security Test Suite Results (TC-01 to TC-24)", bookmark="tbl_3_3")
    tc_rows = [
        ["TC-01", "FR1 (Check)", "Short normal VN message ('Bạn sống ở số nào?')", "200, SAFE, Normal Message", "200, SAFE, score=10", "PASS"],
        ["TC-02", "FR1 (Check)", "Everyday message ('Mai đi học lúc 7 giờ nhé')", "200, SAFE, Normal Message", "200, SAFE, score=10", "PASS"],
        ["TC-03", "FR1 (Check)", "Prize scam ('Trúng thưởng iPhone click ngay')", "200, DANGER, Prize Scam", "200, DANGER, score=90", "PASS"],
        ["TC-04", "FR1 (Check)", "Fake MB Bank OTP account lock scam", "200, DANGER, Banking Scam", "200, DANGER, score=95", "PASS"],
        ["TC-05", "FR1 (Check)", "Fake unpaid shipping fee delivery scam", "200, DANGER, Fake Delivery", "200, DANGER, score=90", "PASS"],
        ["TC-06", "FR2 / NFR1", "Valid report with phone 0901234567 & keyed HMAC text_hash", "201, pending, <PHONE>, HMAC != SHA256", "201, masked, keyed_hmac_ok=True", "PASS"],
        ["TC-07", "FR2 / NFR3", "Empty report text & invalid category_id=999", "HTTP 400 on both payloads", "400 empty; 400 invalid cat", "PASS"],
        ["TC-08", "FR3 (Lookup)", "Lookup +84 901.234.567 while still pending", "200, approved_count=0", "200, approved_count=0", "PASS"],
        ["TC-09", "FR4 / NFR3", "Unauthenticated GET /api/admin/reports", "HTTP 401 Unauthorized", "HTTP 401 returned", "PASS"],
        ["TC-10", "FR4 (Admin)", "Admin login (hash + CSRF token) & approve report", "200, csrf_token, approved + reviewed_at", "login=200 (csrf OK), review=200", "PASS"],
        ["TC-11", "FR3 (Lookup)", "Lookup 0901234567 after admin approval", "200, approved_count >= 1", "200, count=1, Banking Scam", "PASS"],
        ["TC-12", "NFR3 (Sec.)", "Security headers, cookies & default debug", "3 headers, HttpOnly, Lax, debug=False", "All 6 checks verified", "PASS"],
        ["TC-13", "FR2 / NFR3", "Resubmit duplicate report (extra spaces, HMAC hash)", "HTTP 409 Conflict", "409 existing_status=approved", "PASS"],
        ["TC-14", "FR4 / FR5", "Admin stats, filter & add/dup/edit cat (with CSRF)", "200/201/409/200", "All 5 admin API checks OK", "PASS"],
        ["TC-15", "NFR3 (Rate)", "11 consecutive POST /report within 60s", "First 10 pass, 11th -> 429", "10x 400 (0 writes), 11th 429", "PASS"],
        ["TC-16", "FR6 (Scope)", "Call placeholder /scan-url & /scan-file", "HTTP 501 NOT_IMPLEMENTED", "Both returned 501", "PASS"],
        ["TC-17", "FR1 (Auth.)", "Fake Police / VNeID prosecution threat", "DANGER, Authority Scam + tactics", "DANGER, score=90, 2 tactics", "PASS"],
        ["TC-18", "FR1 (Domain)", "Protocol-free lookalike vietcombank.vn-ms.top", "DANGER + domain flagged", "DANGER, domain extracted", "PASS"],
        ["TC-19", "NFR4 (Guard)", "Real bank OTP with 'Khong gui OTP cho ai'", "200, SAFE, Normal Message", "200, SAFE, score=10", "PASS"],
        ["TC-20", "NFR4 (Evas.)", "Fully accentless VN banking OTP scam", "200, DANGER, Banking Scam", "200, DANGER, score=90", "PASS"],
        ["TC-21", "NFR4 (Evas.)", "Split chars (n g a n h a n g, v_c_b, O.T.P)", "200, DANGER, Banking Scam", "200, DANGER, score=95", "PASS"],
        ["TC-22", "NFR4 (Evas.)", "Spaced Police scam + vneid-xacminh[.]xyz", "DANGER, Authority + domain", "DANGER, domain normalized", "PASS"],
        ["TC-23", "NFR4 (Guard)", "Official Police [TB] anti-scam advisory", "200, SAFE, Normal Message", "200, SAFE, score=10", "PASS"],
        ["TC-24", "NFR3 (CSRF)", "Admin review & logout with missing/invalid X-CSRF-Token", "403 missing/invalid; 200 valid logout", "missing=403, invalid=403, ok=200", "PASS"],
    ]
    add_styled_table(
        doc,
        headers=["TC ID", "Req.", "Test Input / Scenario", "Expected", "Actual", "Status"],
        rows=tc_rows,
        col_widths_cm=[1.45, 1.85, 4.7, 3.3, 3.3, 1.4],
        font_size=8.3,
        center_cols={0, 5},
        cell_pad_v=42,
    )

    add_table_caption(doc, "Table 3.4", "Non-Functional Requirements Verification Matrix (NFR1 to NFR5)", bookmark="tbl_3_4")
    add_styled_table(
        doc,
        headers=["NFR ID", "Criterion", "Target Specification", "Verification Method & Measured Result", "Status"],
        rows=[
            ["NFR1", "Privacy-by-Design", "Zero raw messages or unmasked phones in PostgreSQL", "SQL audit + TC-06/TC-08/TC-11/TC-13: checks & reports store keyed HMAC-SHA256 text_hash (TEXT_HMAC_SECRET); reports masks <PHONE> & stores keyed HMAC-SHA256 phone_hmac.", "PASS"],
            ["NFR2", "Local Latency", "Mean local analysis < 5 ms/message", "Timed evaluation across 3 benchmarks: 1.62 ms (TEST_C), 1.75 ms (test_v2), 2.18 ms (TEST_B).", "PASS"],
            ["NFR3", "Web Security", "OWASP SQLi, XSS, Auth, CSRF, Rate Limit & Headers [9]", "TC-07, TC-09, TC-10, TC-12, TC-13, TC-15, TC-24 (CSRF HTTP 403) + live HTTP capture (Figure 3.14); debug=False default.", "PASS"],
            ["NFR4", "Anti-Evasion & Guard", "Detect obfuscated scams while protecting real OTPs", "TC-17..TC-23 + EV-01..EV-06 (6/6 pass); blind holdout TEST_B Precision = 99.19% [95% CI: 95.57%–99.86%] (1 FP / 32 normal).", "PASS"],
            ["NFR5", "Maintainability", "Modular layered codebase + auto DB cleanup tests", "Clean separation (app/db/scanner/scripts/tests); 24-case test_full_system.py leaves 0 synthetic DB rows.", "PASS"],
        ],
        col_widths_cm=[1.5, 2.5, 4.1, 6.5, 1.4],
        font_size=8.9,
        center_cols={0, 4},
    )
    add_figure(
        doc,
        FIG_SEC_PROOF,
        "Figure 3.14",
        "Runtime Security Check — HTTP Security Headers, Unauthenticated 401 Block, and Per-IP Rate Limiter (HTTP 429).",
        bookmark="fig_3_14",
        width_cm=14.6,
    )

    add_sec2(doc, "3.5.2 Quantitative Evaluation, Wilson 95% Confidence Intervals, and Methodological Limitations")
    add_body(
        doc,
        "The detection engine was evaluated across three distinct datasets drawn from Vietnamese SMS and social-media "
        "sources [16]: (1) TEST_C (dataset_v1/test_real.csv, n = 50: 35 scam / 15 normal), sampled with fixed seed = 42 from "
        "the companion Hugging Face sample subset (trannguyenthaituan/vietnamese_sms_phishing_sample) [16]; (2) test_v2 "
        "(dataset_v2/test_v2.csv, n = 384: 103 scam / 281 normal), a 15% stratified split derived from the Quality-Assured "
        "Vietnamese SMS Dataset (trannguyenthaituan/vietnamese_sms_dataset, CC BY 4.0) [16] plus 24 verbatim Vietnamese "
        "press scam quotes with zero text overlap against train_v2 and TEST_C; and (3) an out-of-domain blind holdout, "
        "TEST_B (dataset_v1/splits.csv, split = test_b, n = 178: 146 scam / 32 normal Vietnamese social-media and "
        "community messages), which has zero overlap with dataset_v2 and was never consulted during v2, v2.1, or v2.2 "
        "rule or threshold refinement.",
    )
    add_body(
        doc,
        "Two methodological limitations must be stated explicitly regarding TEST_C and test_v2. First, TEST_C has a small "
        "sample size (n = 50, containing only 15 normal messages), which produces wide statistical confidence intervals and "
        "limits standalone generalizability. Second, because behavioral rules and anti-evasion heuristics were iteratively "
        "refined across five engine iterations (Hybrid v1 → Anti-Evasion v2.2) while inspecting error cases on TEST_C and "
        "test_v2, those two splits function as iterative development benchmarks subject to potential adaptive optimism "
        "rather than strictly blind tests. Evaluating the frozen Anti-Evasion v2.2 engine on the TEST_B holdout "
        "(n = 178)—accompanied by 95% Wilson Score Confidence Intervals [19]—therefore provides a more reliable "
        "cross-domain check. Table 3.5 and Figure 3.15 report all evaluation results.",
    )
    add_table_caption(
        doc,
        "Table 3.5",
        "Evaluation Metrics Across Iterative Benchmarks (TEST_C, test_v2) and Blind Holdout (TEST_B) with 95% Wilson Confidence Intervals",
        bookmark="tbl_3_5",
    )
    add_styled_table(
        doc,
        headers=["Dataset & Engine Version", "Acc.", "Prec.", "Rec.", "F1", "TP / TN / FP / FN", "Avg Latency"],
        rows=[
            ["TEST_C (n=50, iter.) — Hybrid v1", "44.00%", "59.46%", "62.86%", "61.11%", "22 / 0 / 15 / 13", "0.77 ms"],
            ["TEST_C (n=50, iter.) — ML v2 Only", "86.00%", "100.00%", "80.00%", "88.89%", "28 / 15 / 0 / 7", "1.46 ms"],
            ["TEST_C (n=50, iter.) — Hybrid v2 (OR)", "84.00%", "86.49%", "91.43%", "88.89%", "32 / 10 / 5 / 3", "0.84 ms"],
            ["TEST_C (n=50, iter.) — Hybrid v2.1", "96.00%", "100.00%", "94.29%", "97.06%", "33 / 15 / 0 / 2", "1.54 ms"],
            ["TEST_C (n=50, iter.) — Anti-Evasion v2.2", "96.00%", "100.00%", "94.29%", "97.06%", "33 / 15 / 0 / 2", "1.62 ms"],
            ["test_v2 (n=384, iter.) — Hybrid v1", "36.20%", "24.28%", "65.05%", "35.36%", "67 / 72 / 209 / 36", "0.99 ms"],
            ["test_v2 (n=384, iter.) — ML v2 Only", "96.88%", "93.33%", "95.15%", "94.23%", "98 / 274 / 7 / 5", "1.50 ms"],
            ["test_v2 (n=384, iter.) — Hybrid v2 (OR)", "71.09%", "48.06%", "96.12%", "64.08%", "99 / 174 / 107 / 4", "0.98 ms"],
            ["test_v2 (n=384, iter.) — Hybrid v2.1", "94.79%", "86.09%", "96.12%", "90.83%", "99 / 265 / 16 / 4", "1.93 ms"],
            ["test_v2 (n=384, iter.) — Anti-Evasion v2.2", "96.09%", "90.74%", "95.15%", "92.89%", "98 / 271 / 10 / 5", "1.75 ms"],
            [
                "TEST_B (n=178, BLIND) — ML v2 Only\n[95% Wilson CI, z=1.96; Spec.: 96.88% (84.26%–99.45%)]",
                "82.58%\n[76.34%–87.45%]",
                "99.15%\n[95.32%–99.85%]",
                "79.45%\n[72.18%–85.21%]",
                "88.21%",
                "116 / 31 / 1 / 30",
                "2.05 ms",
            ],
            [
                "TEST_B (n=178, BLIND) — Anti-Evasion v2.2\n[95% Wilson CI, z=1.96; Spec.: 96.88% (84.26%–99.45%)]",
                "86.52%\n[80.72%–90.77%]",
                "99.19%\n[95.57%–99.86%]",
                "84.25%\n[77.47%–89.27%]",
                "91.11%",
                "123 / 31 / 1 / 23",
                "2.18 ms",
            ],
        ],
        col_widths_cm=[5.4, 1.65, 1.75, 1.65, 1.3, 2.7, 1.55],
        font_size=8.3,
        center_cols={1, 2, 3, 4, 5, 6},
        cell_pad_v=36,
    )
    add_body(
        doc,
        "Upgrading from legacy keyword-OR rules (Hybrid v2) to behavioral clustering with the Safe-Context Guard "
        "(Anti-Evasion v2.2) reduced false positives on test_v2 from 107 to 10 and increased F1-score from 64.08% to 92.89%, "
        "while reaching 97.06% F1 (0 FP) on TEST_C at an average latency of 1.62–1.75 ms. On the blind "
        "social-media holdout (TEST_B, n = 178: TP = 123, TN = 31, FP = 1, FN = 23), the 95% Wilson Score "
        "Confidence Intervals [19] are: Precision = 99.19% [95% CI: 95.57% – 99.86%] (123/124), Specificity = 96.88% "
        "[95% CI: 84.26% – 99.45%] (31/32), Recall = 84.25% [95% CI: 77.47% – 89.27%] (123/146), Accuracy = 86.52% "
        "[95% CI: 80.72% – 90.77%] (154/178), and F1-score = 91.11% at 2.18 ms mean latency. Because TEST_B contains only "
        "32 legitimate normal messages (1 FP / 32), reporting the Wilson 95% intervals—especially the wider lower bound of "
        "Specificity (84.26%) and Precision (95.57%)—avoids overstating false-positive immunity of the engine.",
    )
    add_body(
        doc,
        "Table 3.5 also shows that the rules do not improve every metric. On test_v2 the machine-learning model alone "
        "(ML v2 Only) reaches a slightly higher F1-score than Anti-Evasion v2.2 (94.23% against 92.89%), because the rules "
        "add three false positives while recall stays at 95.15%. On TEST_C the hybrid engine is better (97.06% against "
        "88.89%), mainly through higher recall. Similarly, on the blind holdout TEST_B, Anti-Evasion v2.2 improves F1-score "
        "over ML v2 Only (91.11% against 88.21%) by raising recall from 79.45% (116/146) to 84.25% (123/146) while keeping "
        "false positives unchanged at 1/32 (Specificity = 96.88%). The value of the hybrid design therefore lies in handling "
        "obfuscated messages and spoofed domains, recovering recall on out-of-domain scams, and producing explanations, not "
        "in a uniformly higher F1-score on every dataset.",
    )
    add_body(
        doc,
        "At the same time, TEST_B's recall of 84.25% [95% CI: 77.47% – 89.27%] (23 FN) shows the main limit of surface "
        "n-grams and heuristic rules: subtle, link-free social-media persuasion scripts that omit explicit bank/authority "
        "keywords remain harder to catch than direct SMS lures. Inspection of remaining errors on test_v2 indicates that "
        "the 10 False Positives occur primarily on legitimate gaming or e-wallet verification messages containing "
        "third-party URLs, whereas the 5 False Negatives on test_v2 and 2 False Negatives on TEST_C involve indirect "
        "conversational lures or messages whose URLs were stripped to generic placeholders. A dedicated 6-case anti-evasion "
        "unit suite (EV-01–EV-06) confirmed 6/6 passing verdicts across accentless, character-split, defanged-domain, and "
        "official-advisory messages.",
    )
    add_figure(
        doc,
        FIG_CHART,
        "Figure 3.15",
        "Precision, Recall, and F1-Score Progression Across Detection Engine Versions on TEST_C (n=50) and test_v2 (n=384).",
        bookmark="fig_3_15",
        width_cm=15.2,
    )


# ==========================================================================
# CHAPTER 4. CONCLUSION AND FUTURE WORK
# ==========================================================================
def build_chapter_4(doc: docx.Document):
    add_chapter(doc, "CHAPTER 4. CONCLUSION AND FUTURE WORK", page_break=True)

    add_sec1(doc, "4.1 Summary of Achievements")
    add_body(
        doc,
        "This project designed, implemented, and evaluated Anti-Scam Assistant, a local web prototype addressing "
        "Vietnamese scam message detection, anonymized community reporting, and moderated phone lookup. Across the "
        "development lifecycle, the four deliverables stated in Section 1.2 were completed:",
    )
    add_bullet(
        doc,
        "Hybrid Anti-Evasion Classification Engine: ",
        "Built and integrated a modular five-stage Hybrid Anti-Evasion v2.2 engine combining Unicode/leetspeak "
        "deobfuscation, bare and defanged domain spoofing detection against an official Vietnamese whitelist, a "
        "negation-aware Safe-Context Guard, four-cluster behavioral rules covering six scam categories, and a calibrated "
        "TF-IDF (char_wb 2–5) + LinearSVC model trained on spam-free Vietnamese data [16].",
    )
    add_bullet(
        doc,
        "Keyed-HMAC Privacy-Preserving Reporting and Moderated Phone Lookup: ",
        "Implemented a four-table PostgreSQL schema (scam_categories, checks, reports, admins) enforcing automatic <PHONE> "
        "masking, keyed HMAC-SHA256 content hashing (TEXT_HMAC_SECRET) for both checks.text_hash and reports.text_hash "
        "with duplicate submission blocking (HTTP 409), keyed HMAC-SHA256 phone indexing (PHONE_HMAC_SECRET) [5], and "
        "moderation so only administrator-approved reports appear in public phone lookups.",
    )
    add_bullet(
        doc,
        "Explainable User Interface and CSRF-Protected Administrative Portal: ",
        "Delivered a responsive web interface presenting risk scores, spoofed domains, plain-Vietnamese manipulation "
        "tactics, and actionable advice alongside an authenticated /admin moderation, statistics, category-management, and "
        "CSV export workflow protected by constant-time synchronizer CSRF tokens (X-CSRF-Token, HTTP 403).",
    )
    add_bullet(
        doc,
        "OWASP Security Hardening and Verification: ",
        "Applied OWASP Cheat Sheet practices [9] (all SQL queries parameterized, escapeHtml() XSS encoding, salted Werkzeug "
        "password hashes, HttpOnly/SameSite session cookies, synchronizer CSRF tokens, per-IP rate limiting, and HTTP "
        "security headers), passing 24/24 automated system tests (TC-01..TC-24) and achieving 91.11% F1-score with 99.19% "
        "precision [95% Wilson CI: 95.57%–99.86%] on the blind holdout TEST_B (n = 178) at 2.18 ms mean latency.",
    )

    add_sec1(doc, "4.2 Limitations")
    add_body(
        doc,
        "Six limitations of the current local prototype should be addressed before public Internet deployment:",
    )
    add_bullet(
        doc,
        "Evaluation Sample Size and Conversational Scam Recall: ",
        "TEST_C contains only 50 samples (15 normal), and both TEST_C and test_v2 were consulted iteratively across five "
        "engine versions. Although the TEST_B holdout (n = 178, 32 normal) shows high precision "
        "(99.19% [95% CI: 95.57%–99.86%]) and specificity (96.88% [95% CI: 84.26%–99.45%]), its recall of 84.25% "
        "[95% CI: 77.47%–89.27%] demonstrates that subtle, link-free conversational scams remain challenging for surface "
        "character n-grams and behavioral rules.",
    )
    add_bullet(
        doc,
        "Contribution of the Rules: ",
        "On test_v2 the machine-learning model alone has a slightly higher F1-score than the hybrid engine (94.23% "
        "against 92.89%); the rule weights need further tuning on a larger validation set.",
    )
    add_bullet(
        doc,
        "Local HTTP Prototype and In-Memory Rate Limiter: ",
        "The Flask server runs locally over HTTP (127.0.0.1:5000) with an in-memory per-IP rate limiter. Public multi-worker "
        "deployment requires TLS/HTTPS termination via a reverse proxy (e.g., Nginx + Gunicorn), SESSION_COOKIE_SECURE = "
        "True, and shared distributed rate-limit storage.",
    )
    add_bullet(
        doc,
        "Manual Text Paste Without Screenshot OCR: ",
        "Users must copy and paste text manually; extracting text directly from SMS, Zalo, or Messenger screenshots is not "
        "yet supported.",
    )
    add_bullet(
        doc,
        "Placeholder URL and File Scanning Endpoints: ",
        "Deep webpage/SSL inspection (/scan-url) and attachment/APK malware scanning (/scan-file) are outside the current "
        "scope and intentionally return HTTP 501 Not Implemented.",
    )
    add_bullet(
        doc,
        "Community Lookup Cold Start: ",
        "Because public phone lookups aggregate only administrator-approved reports to prevent defamation, initial "
        "lookup coverage depends on ongoing verified community submissions.",
    )

    add_sec1(doc, "4.3 Future Work")
    add_body(
        doc,
        "To evolve Anti-Scam Assistant from a local academic prototype into a public service, four directions are "
        "proposed in order of priority:",
    )
    add_bullet(
        doc,
        "1. Expand Blind Vietnamese Evaluation and Hard Negatives: ",
        "Collect a larger, newly annotated, unseen Vietnamese scam and legitimate-service corpus (especially "
        "increasing legitimate normal messages well beyond TEST_B's 32 normal samples and adding e-wallet, gaming, and "
        "courier Hard Negatives) to tighten Wilson confidence intervals across all classes.",
    )
    add_bullet(
        doc,
        "2. Evaluate Fine-Tuned PhoBERT or Local Privacy-Preserving LLMs: ",
        "Benchmark a fine-tuned Vietnamese transformer such as PhoBERT [8] (or a quantized local LLM) as an optional "
        "second-stage semantic verifier for borderline or indirect conversational scams where lexical cues are sparse, "
        "building upon recent Vietnamese transformer studies [4, 18].",
    )
    add_bullet(
        doc,
        "3. Production Deployment Hardening and Secret Lifecycle Management: ",
        "Containerize the Flask and PostgreSQL stack behind an HTTPS/TLS reverse proxy (Nginx + Gunicorn), enable "
        "SESSION_COOKIE_SECURE = True, add key-rotation support for TEXT_HMAC_SECRET and PHONE_HMAC_SECRET, and replace "
        "in-memory throttling with Redis-backed rate limiting.",
    )
    add_bullet(
        doc,
        "4. Multimodal Input and Sandboxed Active Threat Scanners: ",
        "Integrate Vietnamese Optical Character Recognition (OCR) for direct screenshot analysis and implement isolated "
        "sandboxed workers for /scan-url (redirect chain, WHOIS domain age, and SSL inspection) and /scan-file (static "
        "APK and document malware analysis).",
    )


# ==========================================================================
# REFERENCES (STRICT ALPHABETICAL A–Z, VERIFIED PRIMARY SOURCES — A.3)
# ==========================================================================
def build_references(doc: docx.Document):
    add_chapter(doc, "REFERENCES", page_break=True)

    refs = [
        (
            "[1] ",
            "Almeida, T. A., Hidalgo, J. M. G., & Yamakami, A. (2011). Contributions to the study of SMS spam filtering: "
            "New collection and results. Proceedings of the 11th ACM Symposium on Document Engineering (DocEng '11), "
            "259–262. https://doi.org/10.1145/2034691.2034742",
        ),
        (
            "[2] ",
            "Brown, S. (2024). The C4 Model for Visualising Software Architecture — System Context, Container, and "
            "Component Diagrams. https://c4model.com/diagrams/system-context (Accessed: December 22, 2026).",
        ),
        (
            "[3] ",
            "ChongLuaDao (2024). ChongLuaDao — Mechanism and Community Anti-Phishing Platform in Vietnam. "
            "https://chongluadao.vn/posts/mechanism (Accessed: December 22, 2026).",
        ),
        (
            "[4] ",
            "Hoang, Q. A., Pham, T. A., Pham, S. N., & Phan, D. H. (2024). Federated learning for Vietnamese SMS spam "
            "detection using pre-trained PhoBERT. In Intelligent Data Engineering and Automated Learning – IDEAL 2024 "
            "(Lecture Notes in Computer Science, pp. 254–264). Springer. https://doi.org/10.1007/978-3-031-77731-8_24",
        ),
        (
            "[5] ",
            "Krawczyk, H., Bellare, M., & Canetti, R. (1997). HMAC: Keyed-Hashing for Message Authentication (RFC 2104). "
            "Internet Engineering Task Force (IETF). https://datatracker.ietf.org/doc/html/rfc2104 "
            "(Accessed: December 22, 2026).",
        ),
        (
            "[6] ",
            "Meta Platforms, Inc. (2024). Messenger Privacy and Safety Controls. https://www.messenger.com/privacy "
            "(Accessed: December 22, 2026).",
        ),
        (
            "[7] ",
            "National Cybersecurity Association (NCA) (2024). 2024 Cybersecurity Research and Survey Report "
            "[Báo cáo nghiên cứu, khảo sát an ninh mạng 2024]. Technology Committee, National Cybersecurity Association "
            "of Vietnam (Hiệp hội An ninh mạng Quốc gia), Hanoi, December 2024. https://nca.org.vn/ "
            "(Accessed: December 22, 2026).",
        ),
        (
            "[8] ",
            "Nguyen, D. Q., & Nguyen, A. T. (2020). PhoBERT: Pre-trained language models for Vietnamese. Findings of the "
            "Association for Computational Linguistics: EMNLP 2020, 1037–1042. "
            "https://doi.org/10.18653/v1/2020.findings-emnlp.92",
        ),
        (
            "[9] ",
            "OWASP Foundation (2024). OWASP Cheat Sheet Series: SQL Injection Prevention, Cross Site Scripting Prevention, "
            "Cross-Site Request Forgery Prevention, Password Storage, and Session Management. "
            "https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html "
            "(Accessed: December 22, 2026).",
        ),
        (
            "[10] ",
            "Pallets Projects (2024). Flask Security Considerations and Werkzeug Password Hashing Documentation. "
            "https://flask.palletsprojects.com/en/stable/web-security/ (Accessed: December 22, 2026).",
        ),
        (
            "[11] ",
            "Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., Grisel, O., Blondel, M., Prettenhofer, P., "
            "Weiss, R., Dubourg, V., Vanderplas, J., Passos, A., Cournapeau, D., Brucher, M., Perrot, M., & Duchesnay, E. "
            "(2011). Scikit-learn: Machine Learning in Python. Journal of Machine Learning Research, 12, 2825–2830. "
            "https://jmlr.org/papers/v12/pedregosa11a.html",
        ),
        (
            "[12] ",
            "Pham, T.-H., & Le-Hong, P. (2016). Content-based approach for Vietnamese spam SMS filtering. Proceedings of "
            "the 20th International Conference on Asian Language Processing (IALP 2016), Tainan, Taiwan, 41–44. "
            "https://doi.org/10.1109/IALP.2016.7875930",
        ),
        (
            "[13] ",
            "Platt, J. C. (1999). Probabilistic outputs for support vector machines and comparisons to regularized "
            "likelihood methods. In A. J. Smola, P. Bartlett, B. Schölkopf, & D. Schuurmans (Eds.), Advances in Large "
            "Margin Classifiers (pp. 61–74). MIT Press.",
        ),
        (
            "[14] ",
            "PostgreSQL Global Development Group (2024). PostgreSQL 16 Official Documentation. "
            "https://www.postgresql.org/docs/16/index.html (Accessed: December 22, 2026).",
        ),
        (
            "[15] ",
            "Ribeiro, M. T., Singh, S., & Guestrin, C. (2016). \"Why Should I Trust You?\": Explaining the predictions of "
            "any classifier. Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data "
            "Mining, 1135–1144. https://doi.org/10.1145/2939672.2939778",
        ),
        (
            "[16] ",
            "Tran, N. T. T., Le, H. K., Nguyen, M. T., Nguyen, V. T., & Mai, H. D. (2026). Vietnamese SMS Dataset with "
            "Quality Assurance (trannguyenthaituan/vietnamese_sms_dataset, CC BY 4.0). Hugging Face Datasets. "
            "https://huggingface.co/datasets/trannguyenthaituan/vietnamese_sms_dataset (Accessed: December 22, 2026).",
        ),
        (
            "[17] ",
            "Truecaller (2024). Truecaller Scam Alert and Spam Call Protection. https://www.truecaller.com/scam-alert "
            "(Accessed: December 22, 2026).",
        ),
        (
            "[18] ",
            "Vu, M. T., Nguyen, X. T., & Tran, Q. A. (2023). Evaluating the efficiency of Vietnamese SMS spam detection "
            "techniques. Journal of Science and Technology on Information Security, 1(18), 30–37. "
            "https://doi.org/10.54654/isj.v1i18.932",
        ),
        (
            "[19] ",
            "Wilson, E. B. (1927). Probable inference, the law of succession, and statistical inference. Journal of the "
            "American Statistical Association, 22(158), 209–212. https://doi.org/10.1080/01621459.1927.10502953",
        ),
        (
            "[20] ",
            "Zalo (2024). Zalo Privacy, Safety, and Anti-Scam Support Center. https://help.zalo.me/ "
            "(Accessed: December 22, 2026).",
        ),
    ]

    for num_lbl, ref_txt in refs:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.line_spacing = 1.4
        p.paragraph_format.left_indent = Cm(0.95)
        p.paragraph_format.first_line_indent = Cm(-0.95)
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(6)
        set_run_font(p.add_run(num_lbl), 12.5, bold=True)
        set_run_font(p.add_run(ref_txt), 12.5)


# ==========================================================================
# APPENDIX A: INSTALLATION AND RUNNING GUIDE
# ==========================================================================
def build_appendix_a(doc: docx.Document):
    add_chapter(doc, "APPENDIX A. INSTALLATION AND RUNNING GUIDE", page_break=True)

    add_sec1(doc, "A.1 System Requirements")
    add_bullet(doc, "Operating System: ", "Windows 10/11, Linux, or macOS (tested on Windows 11 64-bit).")
    add_bullet(doc, "Runtime & Database: ", "Python 3.10+ (tested on Python 3.14) and PostgreSQL 15/16.")
    add_bullet(doc, "Hardware Footprint: ", "Standard CPU-only laptop (>= 4 GB RAM, < 250 MB disk space including model v2).")

    add_sec1(doc, "A.2 Step-by-Step Setup and Execution")
    add_body(
        doc,
        "The following commands reproduce the complete local prototype, initialize PostgreSQL, configure keyed HMAC and "
        "Flask session secrets, provision an administrator account, seed optional demo data, start the local server safely "
        "on 127.0.0.1:5000, and execute the 24-case automated verification suite:",
    )
    add_code_block(
        doc,
        """# 1. Clone repository and install Python dependencies
git clone https://github.com/truongkhoi29072005-lab/anti-scam-assistant.git
cd anti-scam-assistant
pip install -r requirements.txt

# 2. Initialize PostgreSQL database 'anti_scam'
psql -U postgres -c "CREATE DATABASE anti_scam;"
psql -U postgres -d anti_scam -f db/schema.sql
psql -U postgres -d anti_scam -f db/migrate_v2_phone_hmac.sql

# 3. Configure secrets in .env (copied from .env.example — never commit .env)
#    Set DATABASE_URL, FLASK_SECRET_KEY (random 32+ bytes),
#    PHONE_HMAC_SECRET (random 32+ bytes), and TEXT_HMAC_SECRET (random 32+ bytes)
#    Safe defaults: FLASK_DEBUG=false, FLASK_HOST=127.0.0.1, FLASK_PORT=5000

# 4. Provision an administrator account (interactive hidden password prompt)
python -X utf8 scripts/create_admin.py --email admin@antiscam.local

# 5. (Optional) Seed 4 realistic demo reports (2 approved + 2 pending)
python -X utf8 scripts/prepare_final_demo_data.py --seed

# 6. Run the local Flask application and verify automated tests (24/24 PASS)
python app.py
# End-User Portal: http://127.0.0.1:5000
# Admin Portal   : http://127.0.0.1:5000/admin
python -X utf8 tests/test_full_system.py""",
        caption="Listing A.1: Reproducible setup, launch, and verification commands for Anti-Scam Assistant.",
        font_size=8.2,
    )


# ==========================================================================
# APPENDIX B: AWS COURSE COMPLETION CERTIFICATES (ITEM B.5)
# ==========================================================================
def build_appendix_b(doc: docx.Document):
    add_chapter(doc, "APPENDIX B. AWS COURSE COMPLETION CERTIFICATES", page_break=True)

    add_body(
        doc,
        "During the execution of this Specialized Project, the student completed three AWS Academy training courses "
        "focused on cloud security, cloud foundations, and cloud architecting (100 total training hours), which cover "
        "the data-protection, access-control, and deployment concepts used in this project. Figures B.1–B.3 present the "
        "official AWS Academy Graduate completion certificates archived in docs/certificates/.",
    )
    add_figure(
        doc,
        FIG_AWS_SEC,
        "Figure B.1",
        "AWS Academy Graduate — Cloud Security Foundations Training Badge (Le Truong Khoi, 20 Hours, Issued 10/20/2026, Credly: https://www.credly.com/go/lHRiwXim).",
        bookmark="fig_b_1",
        width_cm=14.4,
    )
    doc.add_page_break()
    add_figure(
        doc,
        FIG_AWS_CLOUD,
        "Figure B.2",
        "AWS Academy Graduate — Cloud Foundations Training Badge (Le Truong Khoi, 20 Hours, Issued 10/24/2026, Credly: https://www.credly.com/go/4L4fV1w3).",
        bookmark="fig_b_2",
        width_cm=14.4,
    )
    doc.add_page_break()
    add_figure(
        doc,
        FIG_AWS_ARCH,
        "Figure B.3",
        "AWS Academy Graduate — Cloud Architecting Training Badge (Le Truong Khoi, 60 Hours, Issued 12/24/2026, Credly: https://www.credly.com/go/AERJS2v6).",
        bookmark="fig_b_3",
        width_cm=14.4,
    )


# ==========================================================================
# CITATION AUDIT & MICROSOFT WORD COM EXPORT (A.4 — GENUINE OFFICE 16)
# ==========================================================================
def audit_citations(doc: docx.Document, max_ref: int = 20) -> None:
    """Verify every in-text [n] or [n, m] citation matches [1..max_ref] and all references are cited."""
    in_refs = False
    cited: set[int] = set()
    invalid: list[int] = []

    def scan_text(txt: str):
        for m in re.finditer(r"\[(\d+(?:\s*,\s*\d+)*)\]", txt):
            # Ignore Python index access like q[0] and mathematical closed interval [0, 1]
            start = m.start()
            if start > 0 and (txt[start - 1].isalnum() or txt[start - 1] == "_"):
                continue
            if m.group(1).replace(" ", "") == "0,1":
                continue
            for num_str in m.group(1).split(","):
                n = int(num_str.strip())
                if 1 <= n <= max_ref:
                    cited.add(n)
                else:
                    invalid.append(n)

    for p in doc.paragraphs:
        if p.text.strip() == "REFERENCES":
            in_refs = True
            continue
        if p.text.strip().startswith("APPENDIX "):
            in_refs = False
        if not in_refs:
            scan_text(p.text)

    for tbl in doc.tables:
        for row in tbl.rows:
            for cell in row.cells:
                scan_text(cell.text)

    missing = sorted(set(range(1, max_ref + 1)) - cited)
    print(f"[AUDIT] Citations found: {sorted(cited)}")
    if invalid:
        raise ValueError(f"Invalid citation numbers out of [1..{max_ref}]: {invalid}")
    if missing:
        raise ValueError(f"Uncited references in bibliography: {missing}")
    print(f"[AUDIT] All {max_ref}/{max_ref} references verified and cited in text.")


def export_pdf_via_msword_com(docx_path: Path, pdf_path: Path) -> None:
    """Update TOC/LOT/LOF fields and export PDF strictly via genuine Microsoft Word (Office 16).

    Launches WINWORD.EXE /q /n and attaches via the Windows Running Object Table (ROT) so
    even if HKCU hijacks Word.Application ProgID to WPS Office, automation runs exclusively
    inside genuine Microsoft Word.
    """
    winword_exe = Path(r"C:\Program Files\Microsoft Office\Root\Office16\WINWORD.EXE")
    if not winword_exe.exists():
        raise FileNotFoundError(f"Genuine Microsoft Word executable not found at {winword_exe}")

    ps_script = rf"""
$ErrorActionPreference = 'Stop'
$docx = '{str(docx_path.resolve())}'
$pdf  = '{str(pdf_path.resolve())}'
$exe  = '{str(winword_exe)}'

# Ensure no stale Word/WPS COM server is registered on ROT before attaching
Get-Process WINWORD -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
Start-Sleep -Milliseconds 600

$proc = Start-Process -FilePath $exe -ArgumentList '/q','/n' -PassThru
$word = $null
for ($i = 0; $i -lt 30; $i++) {{
    Start-Sleep -Milliseconds 500
    try {{
        $cand = [System.Runtime.InteropServices.Marshal]::GetActiveObject('Word.Application')
        if ($cand -and ($cand.Path -like '*Microsoft Office*')) {{
            $word = $cand
            break
        }}
    }} catch {{}}
}}
if (-not $word) {{
    if ($proc -and -not $proc.HasExited) {{ Stop-Process -Id $proc.Id -Force -ErrorAction SilentlyContinue }}
    throw 'Could not attach to genuine Microsoft Word (Office 16) via ROT.'
}}

Write-Output ("MSWORD_ATTACHED|" + $word.Name + "|" + $word.Version + "|" + $word.Path)
$word.Visible = $false
$word.DisplayAlerts = 0

try {{
    $doc = $word.Documents.Open($docx, $false, $false)
    # Two-pass field & TOC update so pagination stabilizes before PDF export
    for ($pass = 1; $pass -le 2; $pass++) {{
        foreach ($toc in $doc.TablesOfContents) {{
            $toc.Update()
        }}
        $doc.Fields.Update() | Out-Null
        foreach ($sec in $doc.Sections) {{
            $sec.Footers.Item(1).Range.Fields.Update() | Out-Null
        }}
        $doc.Repaginate()
    }}
    $doc.Save()
    # 17 = wdExportFormatPDF
    $doc.ExportAsFixedFormat($pdf, 17, $false, 0, 0, 1, 1, 0, $true, $true, 1, $true, $true, $false)
    $doc.Close($false)
    Write-Output "MSWORD_EXPORT_OK|$pdf"
}} finally {{
    try {{ $word.Quit($false) }} catch {{}}
    [void][System.Runtime.InteropServices.Marshal]::ReleaseComObject($word)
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
        raise RuntimeError(f"Microsoft Word COM export failed (exit code {res.returncode}).")


def main():
    ensure_certificate_pngs()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    doc = docx.Document()
    configure_styles_and_layout(doc)

    build_front_matter(doc)
    build_chapter_1(doc)
    build_chapter_2(doc)
    build_chapter_3(doc)
    build_chapter_4(doc)
    build_references(doc)
    build_appendix_a(doc)
    build_appendix_b(doc)

    audit_citations(doc, max_ref=20)
    doc.save(OUT_DOCX)
    print(f"[OK] Saved Upgraded Final Report DOCX: {OUT_DOCX} ({OUT_DOCX.stat().st_size:,} bytes)")

    export_pdf_via_msword_com(OUT_DOCX, OUT_PDF)
    print(f"[OK] Exported Final Report PDF via Microsoft Word: {OUT_PDF} ({OUT_PDF.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
