"""Sinh bộ slide thuyết trình PowerPoint (.pptx) tỷ lệ 16:9 cho đồ án Anti-Scam Assistant.

Thiết kế chuẩn Cẩm nang HUTECH, tối ưu tương thích khi import trực tiếp vào Canva:
- Nền sáng (#FFFFFF / #F5F7FB), Xanh Navy (#13315C), Vàng nhấn (#F0A500), Chữ tối (#222B3A).
- Font không chân Arial, tiêu đề >= 28pt, nội dung >= 20pt, quy tắc 6x6.
- Tự động chèn ảnh từ `slides/assets/` (UseCase.png, C1.png, C2.png, C3.png, C4_ERD.png)
  nếu tồn tại; nếu chưa có sẽ vẽ khung placeholder gọn đẹp cho Canva.
- Kèm Speaker Notes ~20-30 giây/slide khớp tổng 7 phút trình bày.
"""

from pathlib import Path
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

BASE_DIR = Path(__file__).resolve().parent.parent
SLIDES_DIR = BASE_DIR / "slides"
ASSETS_DIR = SLIDES_DIR / "assets"
OUTPUT_PPTX = SLIDES_DIR / "AntiScam_Presentation.pptx"

# Bảng màu chuẩn HUTECH (tương thích hoàn toàn với Canva)
BG_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BG_LIGHT = RGBColor(0xF5, 0xF7, 0xFB)
NAVY = RGBColor(0x13, 0x31, 0x5C)
NAVY_SOFT = RGBColor(0xE8, 0xEE, 0xF7)
GOLD = RGBColor(0xF0, 0xA5, 0x00)
GOLD_SOFT = RGBColor(0xFF, 0xF6, 0xE0)
TEXT_DARK = RGBColor(0x22, 0x2B, 0x3A)
TEXT_MUTED = RGBColor(0x5B, 0x67, 0x7A)
BORDER_LIGHT = RGBColor(0xD6, 0xDE, 0xEB)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

FONT_NAME = "Arial"
SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)


def set_slide_bg(slide, color: RGBColor) -> None:
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(
    slide,
    left,
    top,
    width,
    height,
    fill_color: RGBColor | None = None,
    line_color: RGBColor | None = None,
    line_width_pt: float = 1.0,
    rounded: bool = False,
    dashed: bool = False,
):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shape = slide.shapes.add_shape(shape_type, left, top, width, height)
    if rounded:
        shape.adjustments[0] = 0.06
    if fill_color is not None:
        shape.fill.solid()
        shape.fill.fore_color.rgb = fill_color
    else:
        shape.fill.background()
    if line_color is not None:
        shape.line.color.rgb = line_color
        shape.line.width = Pt(line_width_pt)
        if dashed:
            shape.line.dash_style = MSO_LINE_DASH_STYLE.DASH
    else:
        shape.line.fill.background()
    return shape


def add_textbox(
    slide,
    left,
    top,
    width,
    height,
    text: str = "",
    font_size: int = 20,
    bold: bool = False,
    color: RGBColor = TEXT_DARK,
    align=PP_ALIGN.LEFT,
    valign=MSO_ANCHOR.TOP,
):
    tb = slide.shapes.add_textbox(left, top, width, height)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(0.06)
    tf.margin_right = Inches(0.06)
    tf.margin_top = Inches(0.04)
    tf.margin_bottom = Inches(0.04)
    if text:
        p = tf.paragraphs[0]
        p.alignment = align
        run = p.add_run()
        run.text = text
        run.font.name = FONT_NAME
        run.font.size = Pt(font_size)
        run.font.bold = bold
        run.font.color.rgb = color
    return tb


def add_bullets(
    slide,
    left,
    top,
    width,
    height,
    items: list[str],
    font_size: int = 20,
    color: RGBColor = TEXT_DARK,
    space_after_pt: int = 12,
    bullet_prefix: str = "•  ",
):
    tb = slide.shapes.add_textbox(left, top, width, height)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.06)
    tf.margin_right = Inches(0.06)
    tf.margin_top = Inches(0.04)
    tf.margin_bottom = Inches(0.04)
    for idx, item in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after_pt)
        p.line_spacing = 1.2
        if ":" in item and not item.startswith("http"):
            lead, rest = item.split(":", 1)
            r0 = p.add_run()
            r0.text = bullet_prefix + lead + ":"
            r0.font.name = FONT_NAME
            r0.font.size = Pt(font_size)
            r0.font.bold = True
            r0.font.color.rgb = NAVY if color == TEXT_DARK else color

            r1 = p.add_run()
            r1.text = rest
            r1.font.name = FONT_NAME
            r1.font.size = Pt(font_size)
            r1.font.bold = False
            r1.font.color.rgb = color
        else:
            r = p.add_run()
            r.text = bullet_prefix + item
            r.font.name = FONT_NAME
            r.font.size = Pt(font_size)
            r.font.color.rgb = color
    return tb


def set_notes(slide, notes_text: str) -> None:
    notes_slide = slide.notes_slide
    tf = notes_slide.notes_text_frame
    tf.text = notes_text


def add_header_footer(
    slide,
    title: str,
    slide_num: int,
    total_slides: int = 15,
    badge: str = "",
    star: bool = False,
) -> None:
    set_slide_bg(slide, BG_LIGHT)
    # Thanh nhấn trên cùng
    add_rect(slide, Inches(0), Inches(0), SLIDE_W, Inches(0.1), fill_color=NAVY)
    add_rect(slide, Inches(0), Inches(0.1), Inches(2.6), Inches(0.05), fill_color=GOLD)

    # Vùng tiêu đề trắng sạch
    add_rect(slide, Inches(0), Inches(0.15), SLIDE_W, Inches(1.08), fill_color=BG_WHITE)
    add_rect(slide, Inches(0), Inches(1.23), SLIDE_W, Inches(0.02), fill_color=BORDER_LIGHT)

    title_prefix = "★  " if star else ""
    add_textbox(
        slide,
        Inches(0.65),
        Inches(0.32),
        Inches(9.6),
        Inches(0.75),
        text=f"{title_prefix}{title}",
        font_size=30,
        bold=True,
        color=NAVY,
        valign=MSO_ANCHOR.MIDDLE,
    )

    if badge:
        pill_fill = GOLD_SOFT if star else NAVY_SOFT
        pill_border = GOLD if star else BORDER_LIGHT
        pill_text_color = NAVY
        add_rect(
            slide,
            Inches(10.35),
            Inches(0.42),
            Inches(2.35),
            Inches(0.52),
            fill_color=pill_fill,
            line_color=pill_border,
            line_width_pt=1.2,
            rounded=True,
        )
        add_textbox(
            slide,
            Inches(10.35),
            Inches(0.42),
            Inches(2.35),
            Inches(0.52),
            text=badge,
            font_size=14,
            bold=True,
            color=pill_text_color,
            align=PP_ALIGN.CENTER,
            valign=MSO_ANCHOR.MIDDLE,
        )

    # Chân trang tối giản
    add_textbox(
        slide,
        Inches(0.65),
        Inches(7.04),
        Inches(8.5),
        Inches(0.34),
        text="Anti-Scam Assistant  |  Khoa Công nghệ Thông tin – HUTECH",
        font_size=12,
        color=TEXT_MUTED,
    )
    add_textbox(
        slide,
        Inches(11.3),
        Inches(7.04),
        Inches(1.4),
        Inches(0.34),
        text=f"{slide_num} / {total_slides}",
        font_size=12,
        bold=True,
        color=NAVY,
        align=PP_ALIGN.RIGHT,
    )


def add_image_or_placeholder(
    slide,
    asset_name: str,
    left,
    top,
    width,
    height,
    caption: str,
) -> bool:
    """Chèn ảnh từ `slides/assets/<asset_name>` giữ đúng tỷ lệ; nếu chưa có thì vẽ placeholder."""
    img_path = ASSETS_DIR / asset_name
    add_rect(
        slide,
        left,
        top,
        width,
        height,
        fill_color=BG_WHITE,
        line_color=BORDER_LIGHT if img_path.exists() else GOLD,
        line_width_pt=1.5 if img_path.exists() else 2.0,
        rounded=True,
        dashed=not img_path.exists(),
    )

    if img_path.exists():
        pad = Inches(0.14)
        max_w = width - 2 * pad
        max_h = height - 2 * pad
        with Image.open(img_path) as im:
            iw, ih = im.size
        ratio = min(max_w / iw, max_h / ih)
        draw_w = int(iw * ratio)
        draw_h = int(ih * ratio)
        img_left = left + (width - draw_w) // 2
        img_top = top + (height - draw_h) // 2
        slide.shapes.add_picture(str(img_path), img_left, img_top, width=draw_w, height=draw_h)
        return True

    # Placeholder gọn đẹp cho Canva
    add_rect(
        slide,
        left + Inches(0.35),
        top + Inches(0.35),
        width - Inches(0.7),
        height - Inches(0.7),
        fill_color=BG_LIGHT,
        line_color=BORDER_LIGHT,
        line_width_pt=1.0,
        rounded=True,
    )
    add_textbox(
        slide,
        left + Inches(0.6),
        top + height * 0.30,
        width - Inches(1.2),
        Inches(0.65),
        text=f"KÉO THẢ ẢNH TẠI ĐÂY:  {asset_name}",
        font_size=22,
        bold=True,
        color=NAVY,
        align=PP_ALIGN.CENTER,
        valign=MSO_ANCHOR.MIDDLE,
    )
    add_textbox(
        slide,
        left + Inches(0.6),
        top + height * 0.48,
        width - Inches(1.2),
        Inches(1.1),
        text=f"{caption}\n(Đặt file vào slides/assets/{asset_name} rồi chạy lại script hoặc kéo thả trực tiếp trên Canva)",
        font_size=16,
        color=TEXT_MUTED,
        align=PP_ALIGN.CENTER,
        valign=MSO_ANCHOR.TOP,
    )
    return False


def build_deck() -> tuple[Path, dict[str, bool]]:
    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H
    blank_layout = prs.slide_layouts[6]
    inserted_assets: dict[str, bool] = {}

    # =========================================================================
    # SLIDE 1: TRANG BÌA
    # =========================================================================
    s1 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s1, BG_WHITE)
    add_rect(s1, Inches(0), Inches(0), Inches(0.45), SLIDE_H, fill_color=NAVY)
    add_rect(s1, Inches(0.45), Inches(0), Inches(0.12), SLIDE_H, fill_color=GOLD)

    # Nhãn trường
    add_rect(
        s1,
        Inches(1.05),
        Inches(0.75),
        Inches(5.6),
        Inches(0.55),
        fill_color=NAVY_SOFT,
        line_color=BORDER_LIGHT,
        rounded=True,
    )
    add_textbox(
        s1,
        Inches(1.2),
        Inches(0.75),
        Inches(5.3),
        Inches(0.55),
        text="KHOA CÔNG NGHỆ THÔNG TIN – ĐẠI HỌC HUTECH",
        font_size=15,
        bold=True,
        color=NAVY,
        valign=MSO_ANCHOR.MIDDLE,
    )

    add_textbox(
        s1,
        Inches(1.05),
        Inches(1.70),
        Inches(11.3),
        Inches(1.1),
        text="ANTI-SCAM ASSISTANT",
        font_size=44,
        bold=True,
        color=NAVY,
    )
    add_textbox(
        s1,
        Inches(1.05),
        Inches(2.68),
        Inches(11.3),
        Inches(1.05),
        text="Hệ thống phát hiện tin nhắn & tra cứu số điện thoại lừa đảo",
        font_size=28,
        bold=True,
        color=TEXT_DARK,
    )
    add_rect(s1, Inches(1.05), Inches(3.78), Inches(2.8), Inches(0.08), fill_color=GOLD)

    # Thẻ thông tin sinh viên / GVHD
    add_rect(
        s1,
        Inches(1.05),
        Inches(4.30),
        Inches(11.2),
        Inches(2.25),
        fill_color=BG_LIGHT,
        line_color=BORDER_LIGHT,
        rounded=True,
    )
    add_bullets(
        s1,
        Inches(1.35),
        Inches(4.52),
        Inches(10.6),
        Inches(1.9),
        [
            "Sinh viên thực hiện: [Điền Họ tên & MSSV]",
            "Giảng viên hướng dẫn: [Điền Họ tên GVHD]",
            "Đơn vị: Khoa Công nghệ Thông tin – Trường Đại học Công nghệ TP.HCM (HUTECH)",
        ],
        font_size=20,
        space_after_pt=14,
        bullet_prefix="▸  ",
    )
    set_notes(
        s1,
        "Kính chào quý Thầy/Cô hội đồng. Em xin trình bày đồ án Anti-Scam Assistant — "
        "hệ thống hỗ trợ phát hiện tin nhắn và tra cứu số điện thoại lừa đảo tại Việt Nam, "
        "tập trung vào tính thực tiễn và bảo vệ quyền riêng tư người dùng. (20 giây)",
    )

    # =========================================================================
    # SLIDE 2: VẤN ĐỀ & CÂU ĐỊNH VỊ
    # =========================================================================
    s2 = prs.slides.add_slide(blank_layout)
    add_header_footer(s2, "Vấn đề thực tiễn & Câu định vị", 2, badge="01 · Bối cảnh")

    add_rect(s2, Inches(0.65), Inches(1.58), Inches(6.7), Inches(5.1), fill_color=BG_WHITE, line_color=BORDER_LIGHT, rounded=True)
    add_textbox(s2, Inches(0.95), Inches(1.82), Inches(6.1), Inches(0.5), text="Thực trạng lừa đảo tại Việt Nam", font_size=24, bold=True, color=NAVY)
    add_bullets(
        s2,
        Inches(0.95),
        Inches(2.45),
        Inches(6.1),
        Inches(3.9),
        [
            "Giả mạo ngân hàng: Dọa khóa tài khoản, yêu cầu nhập OTP.",
            "Việc nhẹ lương cao: Dẫn dụ cộng tác viên nạp tiền làm nhiệm vụ.",
            "Giao hàng & trúng thưởng giả: Thúc giục bấm link lạ, đóng phí.",
            "Thủ đoạn đổi mới liên tục: Pha trộn tiếng Việt có/không dấu.",
        ],
        font_size=20,
        space_after_pt=16,
    )

    add_rect(s2, Inches(7.65), Inches(1.58), Inches(5.05), Inches(5.1), fill_color=NAVY, rounded=True)
    add_rect(s2, Inches(7.65), Inches(1.58), Inches(5.05), Inches(0.14), fill_color=GOLD)
    add_textbox(s2, Inches(8.0), Inches(1.98), Inches(4.35), Inches(0.55), text="CÂU ĐỊNH VỊ GIẢI PHÁP", font_size=20, bold=True, color=GOLD)
    add_textbox(
        s2,
        Inches(8.0),
        Inches(2.68),
        Inches(4.35),
        Inches(3.6),
        text="Anti-Scam Assistant là trợ lý web giúp người dùng kiểm tra nhanh tin nhắn và tra cứu SĐT lừa đảo đã kiểm duyệt, nhưng không lưu văn bản hay SĐT gốc.",
        font_size=22,
        bold=False,
        color=WHITE,
    )
    set_notes(
        s2,
        "Lừa đảo qua SMS, Zalo và điện thoại tại Việt Nam ngày càng tinh vi, trải rộng từ giả mạo ngân hàng, "
        "tuyển dụng online đến giao hàng và trúng thưởng. Câu định vị của đồ án là xây dựng trợ lý web giúp kiểm tra nhanh "
        "tin nhắn và tra cứu số điện thoại đã kiểm duyệt mà vẫn bảo vệ tối đa quyền riêng tư. (25 giây)",
    )

    # =========================================================================
    # SLIDE 3: NGƯỜI DÙNG & NỖI ĐAU
    # =========================================================================
    s3 = prs.slides.add_slide(blank_layout)
    add_header_footer(s3, "Người dùng mục tiêu & Nỗi đau cốt lõi", 3, badge="02 · Người dùng")

    # Card trái: Người dùng
    add_rect(s3, Inches(0.65), Inches(1.62), Inches(5.8), Inches(5.0), fill_color=BG_WHITE, line_color=BORDER_LIGHT, rounded=True)
    add_rect(s3, Inches(0.65), Inches(1.62), Inches(5.8), Inches(0.12), fill_color=NAVY)
    add_textbox(s3, Inches(0.95), Inches(1.95), Inches(5.2), Inches(0.5), text="Đối tượng người dùng", font_size=24, bold=True, color=NAVY)
    add_bullets(
        s3,
        Inches(0.95),
        Inches(2.62),
        Inches(5.2),
        Inches(3.6),
        [
            "Người dùng phổ thông: Sinh viên, nhân viên văn phòng, người lớn tuổi.",
            "Tần suất tiếp xúc cao: Nhận SMS, Zalo, cuộc gọi lạ hằng ngày.",
            "Quản trị viên cộng đồng: Tiếp nhận và sàng lọc báo cáo lừa đảo.",
        ],
        font_size=20,
        space_after_pt=18,
    )

    # Card phải: Nỗi đau
    add_rect(s3, Inches(6.85), Inches(1.62), Inches(5.85), Inches(5.0), fill_color=BG_WHITE, line_color=BORDER_LIGHT, rounded=True)
    add_rect(s3, Inches(6.85), Inches(1.62), Inches(5.85), Inches(0.12), fill_color=GOLD)
    add_textbox(s3, Inches(7.15), Inches(1.95), Inches(5.25), Inches(0.5), text="Nỗi đau thực tế", font_size=24, bold=True, color=NAVY)
    add_bullets(
        s3,
        Inches(7.15),
        Inches(2.62),
        Inches(5.25),
        Inches(3.6),
        [
            "Khó phân biệt thật – giả: Tin lừa đảo gây áp lực thời gian khẩn cấp.",
            "Sợ lộ thông tin cá nhân: Ngại dán tin chứa SĐT, số tài khoản lên mạng.",
            "Thiếu kênh cảnh báo tin cậy: Không biết SĐT lạ đã từng lừa ai chưa.",
        ],
        font_size=20,
        space_after_pt=18,
    )
    set_notes(
        s3,
        "Người dùng phổ thông thường xuyên nhận tin nhắn lạ nhưng rất khó kiểm chứng trong vài giây khi kẻ gian tạo áp lực khẩn cấp. "
        "Đồng thời, họ lo ngại lộ số điện thoại hoặc thông tin cá nhân nếu gửi tin nhắn gốc lên các trang kiểm tra bên ngoài. (25 giây)",
    )

    # =========================================================================
    # SLIDE 4: GIẢI PHÁP HIỆN CÓ & HẠN CHẾ
    # =========================================================================
    s4 = prs.slides.add_slide(blank_layout)
    add_header_footer(s4, "Giải pháp hiện có & Hạn chế", 4, badge="03 · Hiện trạng")

    # Card 1
    add_rect(s4, Inches(0.65), Inches(1.62), Inches(5.85), Inches(5.0), fill_color=BG_WHITE, line_color=BORDER_LIGHT, rounded=True)
    add_rect(s4, Inches(0.65), Inches(1.62), Inches(5.85), Inches(0.12), fill_color=NAVY)
    add_textbox(s4, Inches(0.95), Inches(1.95), Inches(5.25), Inches(0.55), text="Tra cứu cộng đồng tự phát", font_size=24, bold=True, color=NAVY)
    add_bullets(
        s4,
        Inches(0.95),
        Inches(2.65),
        Inches(5.25),
        Inches(3.6),
        [
            "Cách làm: Tìm SĐT trên Facebook, diễn đàn hoặc web báo cáo mở.",
            "Thiếu kiểm duyệt: Ai cũng có thể tố cáo, dễ bị lợi dụng vu khống SĐT.",
            "Dữ liệu phân mảnh: Khó tra cứu nhanh và dễ trùng lặp báo cáo.",
        ],
        font_size=20,
        space_after_pt=18,
    )

    # Card 2
    add_rect(s4, Inches(6.83), Inches(1.62), Inches(5.85), Inches(5.0), fill_color=BG_WHITE, line_color=BORDER_LIGHT, rounded=True)
    add_rect(s4, Inches(6.83), Inches(1.62), Inches(5.85), Inches(0.12), fill_color=GOLD)
    add_textbox(s4, Inches(7.13), Inches(1.95), Inches(5.25), Inches(0.55), text="Gửi tin lên bên thứ ba / AI công cộng", font_size=24, bold=True, color=NAVY)
    add_bullets(
        s4,
        Inches(7.13),
        Inches(2.65),
        Inches(5.25),
        Inches(3.6),
        [
            "Rủi ro quyền riêng tư: Lưu nguyên văn tin nhắn và SĐT gốc lên máy chủ ngoài.",
            "Phụ thuộc mạng & chi phí: Cần gọi API bên thứ ba, khó kiểm soát dữ liệu.",
            "Thiếu quy trình nội bộ: Không liên kết trực tiếp với kho SĐT đã xác minh.",
        ],
        font_size=20,
        space_after_pt=18,
    )
    set_notes(
        s4,
        "Hiện nay người dùng thường chọn hai cách: tra cứu thủ công trên mạng xã hội — vốn thiếu kiểm duyệt nên rất dễ bị vu khống số điện thoại; "
        "hoặc dán trực tiếp tin nhắn gốc vào các công cụ bên thứ ba, gây rủi ro rò rỉ dữ liệu cá nhân. (25 giây)",
    )

    # =========================================================================
    # SLIDE 5: GIẢI PHÁP CỦA ĐỒ ÁN
    # =========================================================================
    s5 = prs.slides.add_slide(blank_layout)
    add_header_footer(s5, "Giải pháp của Anti-Scam Assistant", 5, badge="04 · Giải pháp")

    pillars = [
        (
            "01",
            "Phân tích lai: Bộ luật + AI v1",
            [
                "Kết hợp luật nhận diện 5 nhóm lừa đảo và mô hình học máy v1 (ngưỡng 0.35).",
                "Trả điểm rủi ro, phân loại nhóm và khuyến nghị xử lý tức thì.",
            ],
        ),
        (
            "02",
            "Tra cứu SĐT ẩn danh bằng HMAC-SHA256",
            [
                "Chuẩn hóa SĐT Việt Nam và băm khóa bí mật HMAC-SHA256.",
                "Chỉ đối chiếu báo cáo đã duyệt, không lưu SĐT gốc.",
            ],
        ),
        (
            "03",
            "Báo cáo tự che <PHONE> & Admin kiểm duyệt",
            [
                "Tự động che SĐT thành <PHONE>, chống báo cáo trùng (HTTP 409).",
                "Admin duyệt (approved) hoặc từ chối (rejected) để chống vu khống.",
            ],
        ),
    ]

    for idx, (num, heading, bullets) in enumerate(pillars):
        top = Inches(1.55 + idx * 1.78)
        add_rect(s5, Inches(0.65), top, Inches(12.03), Inches(1.58), fill_color=BG_WHITE, line_color=BORDER_LIGHT, rounded=True)
        add_rect(s5, Inches(0.90), top + Inches(0.28), Inches(0.92), Inches(1.02), fill_color=NAVY, rounded=True)
        add_textbox(
            s5,
            Inches(0.90),
            top + Inches(0.28),
            Inches(0.92),
            Inches(1.02),
            text=num,
            font_size=26,
            bold=True,
            color=GOLD,
            align=PP_ALIGN.CENTER,
            valign=MSO_ANCHOR.MIDDLE,
        )
        add_textbox(s5, Inches(2.05), top + Inches(0.14), Inches(10.4), Inches(0.42), text=heading, font_size=22, bold=True, color=NAVY)
        add_bullets(s5, Inches(2.05), top + Inches(0.56), Inches(10.4), Inches(0.95), bullets, font_size=19 if False else 20, space_after_pt=4)

    set_notes(
        s5,
        "Để giải quyết cả hai hạn chế trên, đồ án đề xuất 3 trụ cột: thứ nhất là phân tích lai giữa bộ luật và mô hình AI v1; "
        "thứ hai là tra cứu số điện thoại ẩn danh bằng HMAC-SHA256 không lưu số gốc; "
        "và thứ ba là cơ chế tự động che số điện thoại kết hợp Admin kiểm duyệt trước khi hiển thị cảnh báo. (30 giây)",
    )

    # =========================================================================
    # SLIDE 6 (⭐): SƠ ĐỒ USE CASE
    # =========================================================================
    s6 = prs.slides.add_slide(blank_layout)
    add_header_footer(s6, "Sơ đồ Use Case hệ thống", 6, badge="★ Kiến trúc · UC", star=True)

    inserted_assets["UseCase.png"] = add_image_or_placeholder(
        s6,
        "UseCase.png",
        Inches(0.65),
        Inches(1.50),
        Inches(8.15),
        Inches(5.30),
        "Sơ đồ Use Case (2 tác nhân: Người dùng & Quản trị viên)",
    )
    add_rect(s6, Inches(9.05), Inches(1.50), Inches(3.63), Inches(5.30), fill_color=BG_WHITE, line_color=BORDER_LIGHT, rounded=True)
    add_rect(s6, Inches(9.05), Inches(1.50), Inches(3.63), Inches(0.12), fill_color=GOLD)
    add_textbox(s6, Inches(9.28), Inches(1.78), Inches(3.2), Inches(0.5), text="Điểm nhấn Demo", font_size=22, bold=True, color=NAVY)
    add_bullets(
        s6,
        Inches(9.28),
        Inches(2.38),
        Inches(3.2),
        Inches(4.2),
        [
            "2 vai trò: Người dùng phổ thông & Quản trị viên.",
            "4 UC viền vàng: Kiểm tra tin, Gửi báo cáo, Admin duyệt, Tra cứu SĐT.",
            "Kiểm soát truy cập: Chức năng quản trị yêu cầu đăng nhập.",
        ],
        font_size=20,
        space_after_pt=14,
    )
    set_notes(
        s6,
        "Đây là sơ đồ Use Case tổng quát với 2 vai trò chính là Người dùng và Quản trị viên. "
        "Bốn chức năng viền vàng gồm Kiểm tra tin nhắn, Gửi báo cáo, Quản trị viên duyệt báo cáo và Tra cứu SĐT "
        "chính là luồng khép kín mà em sẽ trình diễn trực tiếp ở phần Demo. (25 giây)",
    )

    # =========================================================================
    # SLIDE 7 (⭐): KIẾN TRÚC C1 (SYSTEM CONTEXT)
    # =========================================================================
    s7 = prs.slides.add_slide(blank_layout)
    add_header_footer(s7, "Kiến trúc C1 — System Context", 7, badge="★ Kiến trúc · C1", star=True)

    inserted_assets["C1.png"] = add_image_or_placeholder(
        s7,
        "C1.png",
        Inches(0.65),
        Inches(1.50),
        Inches(8.15),
        Inches(5.30),
        "Sơ đồ C1 System Context — Vận hành độc lập cục bộ",
    )
    add_rect(s7, Inches(9.05), Inches(1.50), Inches(3.63), Inches(5.30), fill_color=BG_WHITE, line_color=BORDER_LIGHT, rounded=True)
    add_rect(s7, Inches(9.05), Inches(1.50), Inches(3.63), Inches(0.12), fill_color=GOLD)
    add_textbox(s7, Inches(9.28), Inches(1.78), Inches(3.2), Inches(0.5), text="Phạm vi hệ thống", font_size=22, bold=True, color=NAVY)
    add_bullets(
        s7,
        Inches(9.28),
        Inches(2.38),
        Inches(3.2),
        Inches(4.2),
        [
            "Vận hành độc lập cục bộ: Không gửi tin nhắn ra API bên ngoài.",
            "Người dùng: Tương tác qua trình duyệt web trên cổng chính.",
            "Quản trị viên: Kiểm duyệt báo cáo & xem thống kê qua /admin.",
        ],
        font_size=20,
        space_after_pt=14,
    )
    set_notes(
        s7,
        "Ở mức C1 System Context, hệ thống Anti-Scam Assistant vận hành độc lập cục bộ, không gọi dịch vụ bên thứ ba "
        "khi phân tích tin nhắn, nhờ đó kiểm soát hoàn toàn dữ liệu đầu vào của người dùng. (20 giây)",
    )

    # =========================================================================
    # SLIDE 8 (⭐): KIẾN TRÚC C2 (CONTAINER)
    # =========================================================================
    s8 = prs.slides.add_slide(blank_layout)
    add_header_footer(s8, "Kiến trúc C2 — Container", 8, badge="★ Kiến trúc · C2", star=True)

    inserted_assets["C2.png"] = add_image_or_placeholder(
        s8,
        "C2.png",
        Inches(0.65),
        Inches(1.50),
        Inches(8.15),
        Inches(5.30),
        "Sơ đồ C2 Container (Web UI, Flask API, PostgreSQL, Model Store)",
    )
    add_rect(s8, Inches(9.05), Inches(1.50), Inches(3.63), Inches(5.30), fill_color=BG_WHITE, line_color=BORDER_LIGHT, rounded=True)
    add_rect(s8, Inches(9.05), Inches(1.50), Inches(3.63), Inches(0.12), fill_color=GOLD)
    add_textbox(s8, Inches(9.28), Inches(1.78), Inches(3.2), Inches(0.5), text="4 Container chính", font_size=22, bold=True, color=NAVY)
    add_bullets(
        s8,
        Inches(9.28),
        Inches(2.38),
        Inches(3.2),
        Inches(4.2),
        [
            "Web UI: HTML/CSS/JS thuần, hỗ trợ 3 giao diện trực tiếp.",
            "Flask API: Xử lý nghiệp vụ, xác thực session & bảo mật.",
            "PostgreSQL: Lưu 4 bảng chuẩn hóa.",
            "Model Store: Nạp model_v1.joblib & ngưỡng 0.35.",
        ],
        font_size=20,
        space_after_pt=12,
    )
    set_notes(
        s8,
        "Đi sâu vào mức C2, hệ thống gồm 4 container: giao diện Web HTML/CSS/JS, máy chủ Flask API, "
        "cơ sở dữ liệu PostgreSQL 4 bảng và kho mô hình cục bộ chứa file model_v1 cùng cấu hình ngưỡng AI. (25 giây)",
    )

    # =========================================================================
    # SLIDE 9 (⭐): KIẾN TRÚC C3 (COMPONENT)
    # =========================================================================
    s9 = prs.slides.add_slide(blank_layout)
    add_header_footer(s9, "Kiến trúc C3 — Component (Backend)", 9, badge="★ Kiến trúc · C3", star=True)

    inserted_assets["C3.png"] = add_image_or_placeholder(
        s9,
        "C3.png",
        Inches(0.65),
        Inches(1.50),
        Inches(8.15),
        Inches(5.30),
        "Sơ đồ C3 Component (Router & Security → Hybrid Scanner → Privacy & Hash → DB Repository)",
    )
    add_rect(s9, Inches(9.05), Inches(1.50), Inches(3.63), Inches(5.30), fill_color=BG_WHITE, line_color=BORDER_LIGHT, rounded=True)
    add_rect(s9, Inches(9.05), Inches(1.50), Inches(3.63), Inches(0.12), fill_color=GOLD)
    add_textbox(s9, Inches(9.28), Inches(1.78), Inches(3.2), Inches(0.5), text="Luồng xử lý nội bộ", font_size=22, bold=True, color=NAVY)
    add_bullets(
        s9,
        Inches(9.28),
        Inches(2.38),
        Inches(3.2),
        Inches(4.2),
        [
            "Router & Security: Validate, Rate Limit (429), Headers.",
            "Hybrid Scanner: Luật từ khóa kết hợp AI v1.",
            "Privacy & Hash: Che <PHONE>, SHA-256, HMAC-SHA256.",
            "DB Repository: SQL tham số hóa chống SQL Injection.",
        ],
        font_size=20,
        space_after_pt=12,
    )
    set_notes(
        s9,
        "Ở mức C3 Component, mọi yêu cầu đi qua lớp Router và bảo mật trước khi vào bộ phân tích lai Hybrid Scanner. "
        "Trước khi ghi xuống PostgreSQL, lớp Privacy tự động che số điện thoại và băm SHA-256 hoặc HMAC-SHA256. (25 giây)",
    )

    # =========================================================================
    # SLIDE 10: KỊCH BẢN DEMO TRỰC TIẾP
    # =========================================================================
    s10 = prs.slides.add_slide(blank_layout)
    add_header_footer(s10, "Kịch bản Demo trực tiếp (4 bước)", 10, badge="05 · Live Demo")

    demo_steps = [
        ("BƯỚC 1", "Kiểm tra tin nhắn", "Dán tin giả ngân hàng → trả DANGER, điểm rủi ro 85/100 và khuyến nghị."),
        ("BƯỚC 2", "Báo cáo & chống trùng", "Gửi tin có SĐT → tự che <PHONE>; gửi trùng trả HTTP 409."),
        ("BƯỚC 3", "Admin duyệt (/admin)", "Đăng nhập Admin, xem thống kê và chuyển báo cáo sang approved."),
        ("BƯỚC 4", "Tra cứu SĐT đã duyệt", "Tra cứu lại SĐT qua HMAC-SHA256 → hiện cảnh báo nhóm lừa đảo."),
    ]

    for idx, (step_tag, title_s, desc_s) in enumerate(demo_steps):
        left = Inches(0.65 + idx * 3.06)
        add_rect(s10, left, Inches(1.62), Inches(2.86), Inches(3.85), fill_color=BG_WHITE, line_color=BORDER_LIGHT, rounded=True)
        add_rect(s10, left, Inches(1.62), Inches(2.86), Inches(0.55), fill_color=NAVY)
        add_textbox(
            s10,
            left,
            Inches(1.62),
            Inches(2.86),
            Inches(0.55),
            text=step_tag,
            font_size=18,
            bold=True,
            color=GOLD,
            align=PP_ALIGN.CENTER,
            valign=MSO_ANCHOR.MIDDLE,
        )
        add_textbox(s10, left + Inches(0.18), Inches(2.34), Inches(2.5), Inches(0.65), text=title_s, font_size=21, bold=True, color=NAVY)
        add_textbox(s10, left + Inches(0.18), Inches(3.08), Inches(2.5), Inches(2.2), text=desc_s, font_size=20, color=TEXT_DARK)

    # Thanh dưới: kiểm thử tự động 16/16
    add_rect(s10, Inches(0.65), Inches(5.78), Inches(12.03), Inches(0.95), fill_color=GOLD_SOFT, line_color=GOLD, line_width_pt=1.5, rounded=True)
    add_textbox(
        s10,
        Inches(0.90),
        Inches(5.86),
        Inches(11.5),
        Inches(0.78),
        text="Kiểm chứng tự động: Chạy trực tiếp `tests/test_full_system.py` — Xác nhận 16/16 ca chức năng & bảo mật Đạt.",
        font_size=20,
        bold=True,
        color=NAVY,
        valign=MSO_ANCHOR.MIDDLE,
    )
    set_notes(
        s10,
        "Phần Demo trực tiếp gồm 4 bước nối tiếp: kiểm tra tin nhắn lừa đảo, gửi báo cáo tự che số điện thoại và kiểm tra chống trùng 409, "
        "đăng nhập cổng Admin phê duyệt, sau đó tra cứu lại số điện thoại để thấy cảnh báo xuất hiện; cuối cùng chạy bộ test tự động 16/16 ca. (30 giây)",
    )

    # =========================================================================
    # SLIDE 11: CÔNG NGHỆ & BẢO MẬT
    # =========================================================================
    s11 = prs.slides.add_slide(blank_layout)
    add_header_footer(s11, "Công nghệ & Biện pháp bảo mật", 11, badge="06 · Bảo mật")

    # Trái: Công nghệ
    add_rect(s11, Inches(0.65), Inches(1.58), Inches(5.1), Inches(5.1), fill_color=BG_WHITE, line_color=BORDER_LIGHT, rounded=True)
    add_rect(s11, Inches(0.65), Inches(1.58), Inches(5.1), Inches(0.12), fill_color=NAVY)
    add_textbox(s11, Inches(0.95), Inches(1.88), Inches(4.5), Inches(0.5), text="Ngăn xếp công nghệ", font_size=24, bold=True, color=NAVY)
    add_bullets(
        s11,
        Inches(0.95),
        Inches(2.52),
        Inches(4.5),
        Inches(3.9),
        [
            "Backend: Python 3 & Flask.",
            "CSDL: PostgreSQL (SQL tham số hóa).",
            "AI/NLP: scikit-learn (model_v1) + chuẩn hóa tiếng Việt.",
            "Frontend: HTML5, CSS3, JS thuần (3 theme).",
        ],
        font_size=20,
        space_after_pt=16,
    )

    # Phải: Bảo mật
    add_rect(s11, Inches(6.05), Inches(1.58), Inches(6.63), Inches(5.1), fill_color=BG_WHITE, line_color=BORDER_LIGHT, rounded=True)
    add_rect(s11, Inches(6.05), Inches(1.58), Inches(6.63), Inches(0.12), fill_color=GOLD)
    add_textbox(s11, Inches(6.35), Inches(1.88), Inches(6.0), Inches(0.5), text="Các lớp bảo mật đã cài đặt & kiểm chứng", font_size=24, bold=True, color=NAVY)
    add_bullets(
        s11,
        Inches(6.35),
        Inches(2.52),
        Inches(6.05),
        Inches(4.0),
        [
            "Không lưu tin gốc: Chỉ lưu SHA-256 trong bảng checks.",
            "Ẩn danh SĐT: Tự che <PHONE> và tra cứu bằng HMAC-SHA256.",
            "Chống lạm dụng: Rate Limiting theo IP (trả HTTP 429).",
            "HTTP Security Headers: nosniff, DENY, Referrer-Policy.",
            "Siết vận hành: Tắt debug mặc định, HttpOnly + SameSite=Lax.",
        ],
        font_size=20,
        space_after_pt=12,
    )
    set_notes(
        s11,
        "Hệ thống sử dụng Python Flask và PostgreSQL với truy vấn tham số hóa chống SQL Injection. "
        "Về bảo mật, đồ án không lưu văn bản gốc, tự che số điện thoại, dùng HMAC-SHA256, bật Rate Limiting trả 429, "
        "gắn đầy đủ Security Headers và tắt chế độ debug mặc định. (30 giây)",
    )

    # =========================================================================
    # SLIDE 12: KẾT QUẢ & HẠN CHẾ
    # =========================================================================
    s12 = prs.slides.add_slide(blank_layout)
    add_header_footer(s12, "Kết quả kiểm thử & Hạn chế thực tế", 12, badge="07 · Đánh giá")

    kpis = [
        ("16 / 16 Đạt", "Kiểm thử hệ thống & bảo mật"),
        ("44.00%", "Accuracy trên TEST_C (50 mẫu HF)"),
        ("61.11%", "F1-score lớp scam (TP=22, FP=15, FN=13)"),
    ]
    for idx, (val, lbl) in enumerate(kpis):
        left = Inches(0.65 + idx * 4.10)
        add_rect(s12, left, Inches(1.52), Inches(3.83), Inches(1.55), fill_color=NAVY if idx == 0 else BG_WHITE, line_color=NAVY if idx == 0 else BORDER_LIGHT, rounded=True)
        if idx > 0:
            add_rect(s12, left, Inches(1.52), Inches(3.83), Inches(0.10), fill_color=GOLD)
        add_textbox(
            s12,
            left + Inches(0.18),
            Inches(1.72),
            Inches(3.47),
            Inches(0.68),
            text=val,
            font_size=32,
            bold=True,
            color=GOLD if idx == 0 else NAVY,
            align=PP_ALIGN.CENTER,
        )
        add_textbox(
            s12,
            left + Inches(0.18),
            Inches(2.42),
            Inches(3.47),
            Inches(0.52),
            text=lbl,
            font_size=16,
            bold=True,
            color=WHITE if idx == 0 else TEXT_MUTED,
            align=PP_ALIGN.CENTER,
        )

    # 2 khung phân tích dưới
    add_rect(s12, Inches(0.65), Inches(3.32), Inches(6.25), Inches(3.45), fill_color=BG_WHITE, line_color=BORDER_LIGHT, rounded=True)
    add_textbox(s12, Inches(0.92), Inches(3.52), Inches(5.7), Inches(0.48), text="Phân tích lỗi trên tập thực tế TEST_C", font_size=22, bold=True, color=NAVY)
    add_bullets(
        s12,
        Inches(0.92),
        Inches(4.08),
        Inches(5.7),
        Inches(2.5),
        [
            "FP = 15: Ngưỡng AI 0.35 nhạy với tin nhà mạng [TB]/[QC] và OTP thật.",
            "FN = 13: Tên miền giả mạo sai chính tả không có http:// (vietinbamk.com).",
            "Giá trị đánh giá: Phản ánh trung thực độ khó ngoài tập huấn luyện.",
        ],
        font_size=20,
        space_after_pt=10,
    )

    add_rect(s12, Inches(7.15), Inches(3.32), Inches(5.53), Inches(3.45), fill_color=BG_WHITE, line_color=BORDER_LIGHT, rounded=True)
    add_textbox(s12, Inches(7.42), Inches(3.52), Inches(5.0), Inches(0.48), text="Hạn chế vận hành khác", font_size=22, bold=True, color=NAVY)
    add_bullets(
        s12,
        Inches(7.42),
        Inches(4.08),
        Inches(5.0),
        Inches(2.5),
        [
            "Cold Start dữ liệu SĐT: Ban đầu cần nguồn báo cáo đã duyệt đủ lớn.",
            "Phạm vi quét: `/scan-url` và `/scan-file` chưa triển khai (trả HTTP 501).",
        ],
        font_size=20,
        space_after_pt=14,
    )
    set_notes(
        s12,
        "Về kết quả, hệ thống vượt qua toàn bộ 16/16 ca kiểm thử chức năng và bảo mật. "
        "Khi đánh giá độc lập trên 50 mẫu SMS thực tế từ Hugging Face (TEST_C), Accuracy đạt 44% và F1 đạt 61.11%. "
        "Phân tích lỗi cho thấy 15 ca dương tính giả do ngưỡng AI 0.35 nhạy với tin nhà mạng, và 13 ca âm tính giả do tên miền sai chính tả. "
        "Ngoài ra hệ thống còn gặp bài toán Cold Start cho kho số điện thoại mới. (35 giây)",
    )

    # =========================================================================
    # SLIDE 13: HƯỚNG PHÁT TRIỂN
    # =========================================================================
    s13 = prs.slides.add_slide(blank_layout)
    add_header_footer(s13, "Hướng phát triển tiếp theo", 13, badge="08 · Roadmap")

    roadmap = [
        (
            "NGẮN HẠN",
            "Tối ưu mô hình & ngưỡng AI",
            [
                "Hiệu chỉnh lại ngưỡng AI và bổ sung mẫu tin nhà mạng/OTP thật để giảm FP.",
                "Nâng cấp bộ phân loại lên PhoBERT hoặc LLM nhẹ hiểu ngữ cảnh tốt hơn.",
            ],
        ),
        (
            "TRUNG HẠN",
            "Hoàn thiện module /scan-url",
            [
                "Triển khai kiểm tra tên miền giả mạo (typosquatting) cho route `/scan-url` (hiện trả HTTP 501).",
                "Phát hiện link rút gọn và tên miền mới đăng ký.",
            ],
        ),
        (
            "DÀI HẠN",
            "Kết nối kho cảnh báo uy tín",
            [
                "Tích hợp API nguồn cảnh báo chính thống để giải quyết bài toán Cold Start.",
                "Tận dụng script xuất dữ liệu đã duyệt để tái huấn luyện định kỳ.",
            ],
        ),
    ]

    for idx, (tag, title_r, items_r) in enumerate(roadmap):
        left = Inches(0.65 + idx * 4.10)
        add_rect(s13, left, Inches(1.62), Inches(3.83), Inches(5.0), fill_color=BG_WHITE, line_color=BORDER_LIGHT, rounded=True)
        add_rect(s13, left, Inches(1.62), Inches(3.83), Inches(0.58), fill_color=NAVY)
        add_textbox(
            s13,
            left,
            Inches(1.62),
            Inches(3.83),
            Inches(0.58),
            text=tag,
            font_size=18,
            bold=True,
            color=GOLD,
            align=PP_ALIGN.CENTER,
            valign=MSO_ANCHOR.MIDDLE,
        )
        add_textbox(s13, left + Inches(0.22), Inches(2.38), Inches(3.4), Inches(0.68), text=title_r, font_size=22, bold=True, color=NAVY)
        add_bullets(s13, left + Inches(0.22), Inches(3.15), Inches(3.4), Inches(3.2), items_r, font_size=20, space_after_pt=14)

    set_notes(
        s13,
        "Từ phân tích lỗi trên TEST_C, hướng phát triển rõ ràng gồm 3 chặng: tinh chỉnh ngưỡng và nâng cấp PhoBERT hoặc LLM "
        "để giảm dương tính giả, hoàn thiện module kiểm tra URL giả mạo cho route /scan-url hiện đang trả 501, "
        "và kết nối API kho cảnh báo uy tín để giải quyết Cold Start. (25 giây)",
    )

    # =========================================================================
    # SLIDE 14: CẢM ƠN & HỎI ĐÁP (Q&A)
    # =========================================================================
    s14 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s14, NAVY)
    add_rect(s14, Inches(0), Inches(0), SLIDE_W, Inches(0.14), fill_color=GOLD)
    add_rect(s14, Inches(0), Inches(7.36), SLIDE_W, Inches(0.14), fill_color=GOLD)

    add_textbox(
        s14,
        Inches(1.0),
        Inches(1.85),
        Inches(11.333),
        Inches(1.1),
        text="TRÂN TRỌNG CẢM ƠN",
        font_size=44,
        bold=True,
        color=WHITE,
        align=PP_ALIGN.CENTER,
    )
    add_rect(s14, Inches(5.15), Inches(3.05), Inches(3.0), Inches(0.08), fill_color=GOLD)
    add_textbox(
        s14,
        Inches(1.2),
        Inches(3.45),
        Inches(10.933),
        Inches(0.9),
        text="HỎI ĐÁP & GÓP Ý TỪ HỘI ĐỒNG (Q&A)",
        font_size=28,
        bold=True,
        color=GOLD,
        align=PP_ALIGN.CENTER,
    )
    add_textbox(
        s14,
        Inches(1.2),
        Inches(4.75),
        Inches(10.933),
        Inches(1.2),
        text="Anti-Scam Assistant — Hệ thống phát hiện tin nhắn & SĐT lừa đảo\nKhoa Công nghệ Thông tin – Trường Đại học Công nghệ TP.HCM (HUTECH)",
        font_size=20,
        color=RGBColor(0xD6, 0xE2, 0xF5),
        align=PP_ALIGN.CENTER,
    )
    add_textbox(
        s14,
        Inches(11.3),
        Inches(6.85),
        Inches(1.4),
        Inches(0.35),
        text="14 / 15",
        font_size=12,
        bold=True,
        color=GOLD,
        align=PP_ALIGN.RIGHT,
    )
    set_notes(
        s14,
        "Phần trình bày của em đến đây là kết thúc. Em xin trân trọng cảm ơn quý Thầy/Cô đã lắng nghe "
        "và rất mong nhận được câu hỏi, góp ý từ Hội đồng. (15 giây — tổng 14 slide ~6 phút 30 đến 7 phút)",
    )

    # =========================================================================
    # SLIDE 15 (PHỤ LỤC DỰ PHÒNG): SƠ ĐỒ C4 — ERD 4 BẢNG POSTGRESQL
    # =========================================================================
    s15 = prs.slides.add_slide(blank_layout)
    add_header_footer(s15, "Phụ lục: Kiến trúc C4 — ERD 4 bảng PostgreSQL", 15, badge="Phụ lục · C4", star=True)

    inserted_assets["C4_ERD.png"] = add_image_or_placeholder(
        s15,
        "C4_ERD.png",
        Inches(0.65),
        Inches(1.50),
        Inches(8.15),
        Inches(5.30),
        "Sơ đồ C4 ERD (4 bảng: checks, reports, scam_categories, admins)",
    )
    add_rect(s15, Inches(9.05), Inches(1.50), Inches(3.63), Inches(5.30), fill_color=BG_WHITE, line_color=BORDER_LIGHT, rounded=True)
    add_rect(s15, Inches(9.05), Inches(1.50), Inches(3.63), Inches(0.12), fill_color=GOLD)
    add_textbox(s15, Inches(9.28), Inches(1.78), Inches(3.2), Inches(0.5), text="4 bảng dữ liệu", font_size=22, bold=True, color=NAVY)
    add_bullets(
        s15,
        Inches(9.28),
        Inches(2.38),
        Inches(3.2),
        Inches(4.2),
        [
            "checks: Lưu SHA-256, risk_score, latency (không lưu tin gốc).",
            "reports: Lưu masked_text, text_hash, phone_hmac, status.",
            "scam_categories: Danh mục 5+ nhóm lừa đảo.",
            "admins: Tài khoản quản trị băm mật khẩu an toàn.",
        ],
        font_size=20,
        space_after_pt=12,
    )
    set_notes(
        s15,
        "Slide phụ lục dự phòng cho phần Q&A: thiết kế CSDL PostgreSQL gồm 4 bảng chuẩn hóa. "
        "Bảng checks chỉ lưu mã băm SHA-256, còn bảng reports lưu nội dung đã che <PHONE> và cột phone_hmac có đánh index để tra cứu nhanh. (Dự phòng Q&A)",
    )

    SLIDES_DIR.mkdir(parents=True, exist_ok=True)
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    prs.save(str(OUTPUT_PPTX))
    return OUTPUT_PPTX, inserted_assets


if __name__ == "__main__":
    out_file, assets_status = build_deck()
    print(f"Đã tạo thành công bộ slide: {out_file} ({out_file.stat().st_size:,} bytes)")
    print("Trạng thái ảnh trong slides/assets/:")
    for name, found in assets_status.items():
        status = "Đã chèn tự động" if found else "Đã tạo khung placeholder (chưa có file ảnh)"
        print(f"  - {name:14s}: {status}")
