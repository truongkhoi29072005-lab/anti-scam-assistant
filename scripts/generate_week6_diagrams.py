"""Generate minimalist, publication-grade Week 6 diagrams (C1, C2, ERD)
for Anti-Scam Assistant in PNG (300 DPI) inside `docs/week6_diagrams/`.

Design goals:
- Strict C4 Model simplicity (no file names, function names, routes, or nested sub-boxes)
- Large, crisp Vietnamese UTF-8 typography legible even at 50% zoom
- Generous whitespace, balanced composition, zero overlapping elements
"""

from pathlib import Path
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, FancyArrowPatch, FancyBboxPatch, Rectangle

PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = PROJECT_ROOT / "docs" / "week6_diagrams"

FONT_SANS = "Segoe UI"
FONT_MONO = "Consolas"

plt.rcParams["font.family"] = FONT_SANS

# Clean C4 + HUTECH Navy/Blue Palette
NAVY = "#0F294D"
GOLD = "#F0A500"
TEXT_DARK = "#0F172A"
TEXT_MUTED = "#475569"
BORDER_LIGHT = "#CBD5E1"
BG_WHITE = "#FFFFFF"
BG_SUBTLE = "#F8FAFC"

ACTOR_FILL = "#08427B"
ACTOR_BORDER = "#052C52"

SYS_FILL = "#1168BD"
SYS_BORDER = "#0B4A8B"

WEB_FILL = "#1D4ED8"
WEB_BORDER = "#1E3A8A"

API_FILL = "#0F4C81"
API_BORDER = "#0A3256"

ENGINE_FILL = "#0E7490"
ENGINE_BORDER = "#155E75"

DB_FILL = "#1E40AF"
DB_TOP = "#3B82F6"
DB_BORDER = "#1E3A8A"

ARROW_COLOR = "#334155"


def setup_canvas(width: float, height: float, title: str, subtitle: str):
    fig, ax = plt.subplots(figsize=(width, height), dpi=300)
    fig.patch.set_facecolor(BG_WHITE)
    ax.set_facecolor(BG_WHITE)
    ax.set_xlim(0, width)
    ax.set_ylim(0, height)
    ax.axis("off")

    header_h = 0.92
    ax.add_patch(Rectangle((0, height - header_h), width, header_h, facecolor=NAVY, edgecolor="none", zorder=1))
    ax.add_patch(Rectangle((0, height - header_h - 0.07), width, 0.07, facecolor=GOLD, edgecolor="none", zorder=2))

    ax.text(0.50, height - 0.34, title, color="#FFFFFF", fontsize=17.5, fontweight="bold", va="center", ha="left", zorder=3)
    ax.text(0.50, height - 0.69, subtitle, color="#CBD5E1", fontsize=10.5, va="center", ha="left", zorder=3)
    ax.text(width - 0.50, height - 0.48, "Anti-Scam Assistant · Week 6", color="#FDE68A", fontsize=10.5, fontweight="bold", va="center", ha="right", zorder=3)
    return fig, ax


def draw_card(
    ax,
    x: float,
    y: float,
    w: float,
    h: float,
    facecolor: str,
    edgecolor: str,
    linewidth: float = 1.8,
    linestyle: str = "-",
    rounding: float = 0.18,
    shadow: bool = True,
    zorder: int = 4,
):
    if shadow:
        ax.add_patch(
            FancyBboxPatch(
                (x + 0.06, y - 0.06),
                w,
                h,
                boxstyle=f"round,pad=0.0,rounding_size={rounding}",
                facecolor="#0F172A",
                alpha=0.08,
                edgecolor="none",
                zorder=zorder - 1,
            )
        )
    ax.add_patch(
        FancyBboxPatch(
            (x, y),
            w,
            h,
            boxstyle=f"round,pad=0.0,rounding_size={rounding}",
            facecolor=facecolor,
            edgecolor=edgecolor,
            linewidth=linewidth,
            linestyle=linestyle,
            zorder=zorder,
        )
    )


def draw_person(ax, x: float, y: float, w: float, h: float, title: str, tag: str, desc: str):
    draw_card(ax, x, y, w, h, ACTOR_FILL, ACTOR_BORDER, linewidth=1.8, rounding=0.22, zorder=5)
    cx = x + w / 2.0
    compact = h < 2.0

    # Person icon
    iy = y + h - (0.34 if compact else 0.48)
    r = 0.14 if compact else 0.18
    sw = 0.46 if compact else 0.58
    sh = 0.18 if compact else 0.23
    ax.add_patch(Circle((cx, iy + (0.09 if compact else 0.12)), r, facecolor="#FFFFFF", edgecolor="none", zorder=6))
    ax.add_patch(
        FancyBboxPatch(
            (cx - sw / 2.0, iy - (0.16 if compact else 0.21)),
            sw,
            sh,
            boxstyle="round,pad=0.0,rounding_size=0.09",
            facecolor="#FFFFFF",
            edgecolor="none",
            zorder=6,
        )
    )

    ax.text(
        cx,
        y + h - (0.72 if compact else 1.00),
        title,
        color="#FFFFFF",
        fontsize=12.8 if compact else 14.0,
        fontweight="bold",
        ha="center",
        va="center",
        zorder=6,
    )
    ax.text(
        cx,
        y + h - (1.02 if compact else 1.32),
        tag,
        color="#BAE6FD",
        fontsize=9.2 if compact else 10.0,
        fontfamily=FONT_MONO,
        ha="center",
        va="center",
        zorder=6,
    )
    ax.text(
        cx,
        y + (0.34 if compact else 0.54),
        desc,
        color="#E2E8F0",
        fontsize=9.2 if compact else 10.4,
        ha="center",
        va="center",
        linespacing=1.35,
        zorder=6,
    )


def draw_container_box(ax, x: float, y: float, w: float, h: float, fc: str, ec: str, title: str, tech: str, desc: str):
    draw_card(ax, x, y, w, h, fc, ec, linewidth=1.8, rounding=0.18, zorder=5)
    cx = x + w / 2.0
    ax.text(cx, y + h - 0.46, title, color="#FFFFFF", fontsize=13.5, fontweight="bold", ha="center", va="center", zorder=6)
    ax.text(cx, y + h - 0.82, tech, color="#DBEAFE", fontsize=10.0, fontfamily=FONT_MONO, ha="center", va="center", zorder=6)
    ax.text(cx, y + (h - 1.05) / 2.0, desc, color="#F1F5F9", fontsize=10.2, ha="center", va="center", linespacing=1.38, zorder=6)


def draw_db_cylinder(ax, x: float, y: float, w: float, h: float, title: str, tech: str, desc: str):
    ell_h = 0.40
    by = y + ell_h / 2.0
    bh = h - ell_h

    ax.add_patch(
        FancyBboxPatch(
            (x + 0.06, y - 0.06),
            w,
            h - 0.08,
            boxstyle="round,pad=0.0,rounding_size=0.20",
            facecolor="#0F172A",
            alpha=0.09,
            edgecolor="none",
            zorder=4,
        )
    )
    ax.add_patch(Ellipse((x + w / 2.0, by), w, ell_h, facecolor=DB_FILL, edgecolor=DB_BORDER, linewidth=1.8, zorder=5))
    ax.add_patch(Rectangle((x, by), w, bh, facecolor=DB_FILL, edgecolor="none", zorder=5))
    ax.plot([x, x], [by, by + bh], color=DB_BORDER, linewidth=1.8, zorder=6)
    ax.plot([x + w, x + w], [by, by + bh], color=DB_BORDER, linewidth=1.8, zorder=6)
    ax.add_patch(Ellipse((x + w / 2.0, by + bh), w, ell_h, facecolor=DB_TOP, edgecolor=DB_BORDER, linewidth=1.8, zorder=7))

    cx = x + w / 2.0
    ax.text(cx, y + h - 0.66, title, color="#FFFFFF", fontsize=13.5, fontweight="bold", ha="center", va="center", zorder=8)
    ax.text(cx, y + h - 1.00, tech, color="#DBEAFE", fontsize=10.0, fontfamily=FONT_MONO, ha="center", va="center", zorder=8)
    ax.text(cx, y + (h - 1.22) / 2.0, desc, color="#EFF6FF", fontsize=10.2, ha="center", va="center", linespacing=1.38, zorder=8)


def draw_arrow(
    ax,
    p1: tuple[float, float],
    p2: tuple[float, float],
    text: str,
    label_pos: tuple[float, float] | None = None,
    rad: float = 0.0,
    fontsize: float = 9.8,
):
    ax.add_patch(
        FancyArrowPatch(
            p1,
            p2,
            connectionstyle=f"arc3,rad={rad}",
            arrowstyle="-|>,head_length=10,head_width=6",
            linewidth=2.0,
            color=ARROW_COLOR,
            zorder=8,
        )
    )
    lx = label_pos[0] if label_pos else (p1[0] + p2[0]) / 2.0
    ly = label_pos[1] if label_pos else (p1[1] + p2[1]) / 2.0
    ax.text(
        lx,
        ly,
        text,
        color=TEXT_DARK,
        fontsize=fontsize,
        fontweight="semibold",
        ha="center",
        va="center",
        linespacing=1.30,
        bbox=dict(
            boxstyle="round,pad=0.36,rounding_size=0.12",
            facecolor="#FFFFFF",
            edgecolor=BORDER_LIGHT,
            linewidth=1.1,
            alpha=0.98,
        ),
        zorder=10,
    )


def draw_legend(ax, width: float, items: list[tuple[str, str, str, str]], footer_note: str = ""):
    bar_x, bar_y, bar_w, bar_h = 0.50, 0.25, width - 1.00, 0.72
    ax.add_patch(
        FancyBboxPatch(
            (bar_x, bar_y),
            bar_w,
            bar_h,
            boxstyle="round,pad=0.0,rounding_size=0.12",
            facecolor=BG_SUBTLE,
            edgecolor=BORDER_LIGHT,
            linewidth=1.1,
            zorder=3,
        )
    )
    cy = bar_y + bar_h / 2.0
    ax.text(bar_x + 0.24, cy, "CHÚ GIẢI:", color=NAVY, fontsize=9.8, fontweight="bold", va="center", ha="left", zorder=4)

    cur_x = bar_x + 1.50
    for kind, fc, ec, lbl in items:
        if kind == "box":
            ax.add_patch(
                FancyBboxPatch(
                    (cur_x, cy - 0.13),
                    0.34,
                    0.26,
                    boxstyle="round,pad=0.0,rounding_size=0.06",
                    facecolor=fc,
                    edgecolor=ec,
                    linewidth=1.3,
                    zorder=4,
                )
            )
        elif kind == "db":
            ax.add_patch(Rectangle((cur_x, cy - 0.10), 0.34, 0.20, facecolor=fc, edgecolor=ec, linewidth=1.1, zorder=4))
            ax.add_patch(Ellipse((cur_x + 0.17, cy + 0.10), 0.34, 0.10, facecolor=DB_TOP, edgecolor=ec, linewidth=1.0, zorder=5))
            ax.add_patch(Ellipse((cur_x + 0.17, cy - 0.10), 0.34, 0.10, facecolor=fc, edgecolor=ec, linewidth=1.0, zorder=4))
        elif kind == "arrow":
            ax.add_patch(
                FancyArrowPatch(
                    (cur_x, cy),
                    (cur_x + 0.40, cy),
                    arrowstyle="-|>,head_length=6,head_width=3.5",
                    linewidth=1.8,
                    color=ec,
                    zorder=4,
                )
            )
        ax.text(cur_x + 0.44, cy, lbl, color=TEXT_DARK, fontsize=9.2, va="center", ha="left", zorder=4)
        gap = 0.24 if len(lbl) <= 3 else 0.42
        cur_x += 0.44 + len(lbl) * 0.105 + gap

    if footer_note:
        ax.text(
            bar_x + bar_w - 0.22,
            cy,
            footer_note,
            color=TEXT_MUTED,
            fontsize=8.6,
            fontweight="semibold",
            va="center",
            ha="right",
            zorder=4,
        )


def save_png(fig, filename: str) -> Path:
    out_path = OUT_DIR / filename
    fig.savefig(out_path, dpi=300, bbox_inches="tight", pad_inches=0.14, facecolor=BG_WHITE)
    plt.close(fig)
    return out_path


# ==========================================================================
# 1. C1 — SYSTEM CONTEXT DIAGRAM (MINIMALIST C4)
# ==========================================================================
def build_c1() -> Path:
    W, H = 14.5, 8.4
    fig, ax = setup_canvas(
        W,
        H,
        "C1 — SYSTEM CONTEXT DIAGRAM",
        "Anti-Scam Assistant — Ngữ cảnh hệ thống và các tác nhân chính",
    )

    # Left: 2 Actors
    draw_person(
        ax,
        0.75,
        4.65,
        3.55,
        2.35,
        "Người dùng cuối",
        "[Person]",
        "Kiểm tra tin nhắn nghi ngờ,\nbáo cáo và tra cứu số điện thoại.",
    )
    draw_person(
        ax,
        0.75,
        1.55,
        3.55,
        2.35,
        "Quản trị viên",
        "[Person]",
        "Kiểm duyệt báo cáo lừa đảo\nvà quản lý nhóm cảnh báo.",
    )

    # Right: Central System Box
    sx, sy, sw, sh = 8.45, 2.25, 5.25, 4.10
    draw_card(ax, sx, sy, sw, sh, SYS_FILL, SYS_BORDER, linewidth=2.0, rounding=0.22, zorder=5)
    scx = sx + sw / 2.0
    ax.text(scx, sy + sh - 0.72, "Anti-Scam Assistant", color="#FFFFFF", fontsize=17.5, fontweight="bold", ha="center", va="center", zorder=6)
    ax.text(scx, sy + sh - 1.18, "[Software System]", color="#BAE6FD", fontsize=11.0, fontfamily=FONT_MONO, ha="center", va="center", zorder=6)
    ax.text(
        scx,
        sy + 1.48,
        "Hệ thống web phát hiện tin nhắn lừa đảo\ntiếng Việt và quản lý cảnh báo.",
        color="#F8FAFC",
        fontsize=11.5,
        ha="center",
        va="center",
        linespacing=1.45,
        zorder=6,
    )

    # 2 Clean Arrows with Verb + Protocol
    draw_arrow(
        ax,
        (4.35, 5.82),
        (8.40, 5.05),
        "Kiểm tra tin nhắn, báo cáo & tra cứu SĐT\n[HTTPS]",
        label_pos=(6.35, 5.95),
        rad=-0.06,
    )
    draw_arrow(
        ax,
        (4.35, 2.72),
        (8.40, 3.50),
        "Đăng nhập, duyệt báo cáo & quản lý nhóm\n[HTTPS]",
        label_pos=(6.35, 2.55),
        rad=0.06,
    )

    draw_legend(
        ax,
        W,
        [
            ("box", ACTOR_FILL, ACTOR_BORDER, "Tác nhân (Person)"),
            ("box", SYS_FILL, SYS_BORDER, "Hệ thống (Software System)"),
            ("arrow", "", ARROW_COLOR, "Luồng tương tác"),
        ],
    )
    return save_png(fig, "C1_System_Context.png")


# ==========================================================================
# 2. C2 — CONTAINER DIAGRAM (MINIMALIST C4 — 4 FLAT CONTAINERS)
# ==========================================================================
def build_c2() -> Path:
    W, H = 15.2, 10.0
    fig, ax = setup_canvas(
        W,
        H,
        "C2 — CONTAINER DIAGRAM",
        "Anti-Scam Assistant — Kiến trúc 4 Container chính bên trong hệ thống",
    )

    # Top Row: 2 Actors
    draw_person(
        ax,
        1.15,
        7.12,
        3.60,
        1.72,
        "Người dùng cuối",
        "[Person]",
        "Kiểm tra tin nhắn, báo cáo & tra cứu.",
    )
    draw_person(
        ax,
        5.55,
        7.12,
        3.60,
        1.72,
        "Quản trị viên",
        "[Person]",
        "Đăng nhập & kiểm duyệt báo cáo.",
    )

    # System Boundary Frame
    draw_card(
        ax,
        0.55,
        1.16,
        14.10,
        5.32,
        facecolor=BG_SUBTLE,
        edgecolor="#334155",
        linewidth=1.8,
        linestyle="--",
        rounding=0.20,
        shadow=False,
        zorder=2,
    )
    ax.text(
        0.82,
        1.40,
        "Anti-Scam Assistant [Software System]",
        color="#334155",
        fontsize=9.8,
        fontweight="bold",
        ha="left",
        va="center",
        zorder=3,
    )

    # Container 1: Web Frontend (Top-Left)
    draw_container_box(
        ax,
        0.95,
        4.42,
        5.45,
        1.80,
        WEB_FILL,
        WEB_BORDER,
        "Web Frontend",
        "[HTML / CSS / JS]",
        "Giao diện kiểm tra tin nhắn, báo cáo,\ntra cứu SĐT và quản trị.",
    )

    # Container 2: Web & API Backend (Bottom-Left)
    draw_container_box(
        ax,
        0.95,
        1.74,
        5.45,
        1.76,
        API_FILL,
        API_BORDER,
        "Web & API Backend",
        "[Python / Flask]",
        "Xử lý API, xác thực quản trị\nvà bảo mật ẩn danh dữ liệu.",
    )

    # Container 3: Hybrid Anti-Scam Engine (Top-Right)
    draw_container_box(
        ax,
        9.15,
        4.42,
        5.10,
        1.80,
        ENGINE_FILL,
        ENGINE_BORDER,
        "Hybrid Anti-Scam Engine",
        "[Rule + ML]",
        "Chuẩn hóa văn bản, phân tích dấu hiệu/\ntên miền lừa đảo và phân loại AI.",
    )

    # Container 4: Database (Bottom-Right)
    draw_db_cylinder(
        ax,
        9.35,
        1.68,
        4.70,
        1.92,
        "Database",
        "[PostgreSQL]",
        "Lưu nhóm lừa đảo, lịch sử kiểm tra,\nbáo cáo và tài khoản quản trị.",
    )

    # Arrows (Zero crossings, generous clearance for arrowheads & labels)
    draw_arrow(
        ax,
        (2.85, 7.08),
        (2.85, 6.26),
        "Sử dụng giao diện [HTTPS]",
        label_pos=(2.85, 6.70),
        fontsize=9.2,
    )
    draw_arrow(
        ax,
        (7.35, 7.08),
        (5.50, 6.26),
        "Quản trị hệ thống [HTTPS]",
        label_pos=(7.35, 6.70),
        rad=-0.10,
        fontsize=9.2,
    )
    draw_arrow(
        ax,
        (3.68, 4.38),
        (3.68, 3.54),
        "Gửi yêu cầu & nhận kết quả [HTTPS / JSON]",
        label_pos=(3.68, 3.98),
        fontsize=9.2,
    )
    draw_arrow(
        ax,
        (6.45, 3.10),
        (9.10, 5.15),
        "Phân tích tin nhắn\n[Internal Call]",
        label_pos=(7.75, 4.68),
        rad=-0.10,
        fontsize=9.4,
    )
    draw_arrow(
        ax,
        (6.45, 2.55),
        (9.30, 2.55),
        "Đọc / ghi dữ liệu\n[SQL / psycopg2]",
        label_pos=(7.88, 2.55),
        fontsize=9.4,
    )

    draw_legend(
        ax,
        W,
        [
            ("box", ACTOR_FILL, ACTOR_BORDER, "Tác nhân (Person)"),
            ("box", WEB_FILL, WEB_BORDER, "Web / API Container"),
            ("box", ENGINE_FILL, ENGINE_BORDER, "Engine Phân tích AI"),
            ("db", DB_FILL, DB_BORDER, "Cơ sở dữ liệu (PostgreSQL)"),
        ],
    )
    return save_png(fig, "C2_Container.png")


# ==========================================================================
# 3. ERD — CLEAN 4-TABLE SCHEMA DIAGRAM
# ==========================================================================
def draw_erd_table(
    ax,
    x: float,
    y: float,
    w: float,
    header_color: str,
    table_name: str,
    rows: list[tuple[str, str, str]],
    type_x_offset: float,
):
    header_h = 0.58
    row_h = 0.39
    total_h = header_h + len(rows) * row_h

    draw_card(ax, x, y, w, total_h, BG_WHITE, header_color, linewidth=1.8, rounding=0.12, zorder=4)
    ax.add_patch(
        FancyBboxPatch(
            (x, y + total_h - header_h),
            w,
            header_h,
            boxstyle="round,pad=0.0,rounding_size=0.12",
            facecolor=header_color,
            edgecolor=header_color,
            linewidth=1.0,
            zorder=5,
        )
    )
    ax.add_patch(Rectangle((x, y + total_h - header_h), w, 0.16, facecolor=header_color, edgecolor="none", zorder=5))
    ax.text(
        x + w / 2.0,
        y + total_h - header_h / 2.0,
        table_name,
        color="#FFFFFF",
        fontsize=12.0,
        fontweight="bold",
        fontfamily=FONT_MONO,
        va="center",
        ha="center",
        zorder=6,
    )

    badge_colors = {
        "PK": ("#FEF3C7", "#B45309"),
        "FK": ("#DBEAFE", "#1D4ED8"),
        "UQ": ("#EDE9FE", "#6D28D9"),
        "IX": ("#CCFBF1", "#0F766E"),
        "CK": ("#FEE2E2", "#B91C1C"),
    }

    row_y_map = {}
    for idx, (badge, col_name, col_type) in enumerate(rows):
        ry = y + total_h - header_h - (idx + 1) * row_h
        row_y_map[col_name] = ry + row_h / 2.0
        if idx % 2 == 1:
            ax.add_patch(Rectangle((x + 0.03, ry), w - 0.06, row_h, facecolor="#F8FAFC", edgecolor="none", zorder=4.5))
        ax.plot([x, x + w], [ry, ry], color="#E2E8F0", linewidth=0.8, zorder=5)

        if badge in badge_colors:
            bg_c, fg_c = badge_colors[badge]
            ax.add_patch(
                FancyBboxPatch(
                    (x + 0.12, ry + 0.07),
                    0.42,
                    row_h - 0.14,
                    boxstyle="round,pad=0.0,rounding_size=0.05",
                    facecolor=bg_c,
                    edgecolor=fg_c,
                    linewidth=0.8,
                    zorder=6,
                )
            )
            ax.text(
                x + 0.33,
                ry + row_h / 2.0,
                badge,
                color=fg_c,
                fontsize=7.8,
                fontweight="bold",
                fontfamily=FONT_MONO,
                va="center",
                ha="center",
                zorder=7,
            )

        ax.text(
            x + 0.66,
            ry + row_h / 2.0,
            col_name,
            color=TEXT_DARK,
            fontsize=9.4,
            fontweight="bold" if badge in ("PK", "FK") else "normal",
            fontfamily=FONT_MONO,
            va="center",
            ha="left",
            zorder=6,
        )
        ax.text(
            x + type_x_offset,
            ry + row_h / 2.0,
            col_type,
            color="#0F4C81",
            fontsize=8.8,
            fontfamily=FONT_MONO,
            va="center",
            ha="left",
            zorder=6,
        )

    return {
        "x": x,
        "y": y,
        "w": w,
        "h": total_h,
        "cx": x + w / 2.0,
        "top": y + total_h,
        "bottom": y,
        "left": x,
        "right": x + w,
        "rows": row_y_map,
    }


def draw_one_to_many(ax, pts: list[tuple[float, float]], label: str, label_pos: tuple[float, float]):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    ax.plot(xs, ys, color=NAVY, linewidth=2.0, zorder=7)

    # Parent "1" double tick
    x0, y0 = pts[0]
    x1, y1 = pts[1]
    if abs(x1 - x0) >= abs(y1 - y0):
        s = 1 if x1 > x0 else -1
        for d in (0.18, 0.28):
            ax.plot([x0 + s * d, x0 + s * d], [y0 - 0.12, y0 + 0.12], color=NAVY, linewidth=2.0, zorder=8)
    else:
        s = 1 if y1 > y0 else -1
        for d in (0.18, 0.28):
            ax.plot([x0 - 0.12, x0 + 0.12], [y0 + s * d, y0 + s * d], color=NAVY, linewidth=2.0, zorder=8)

    # Child "0..N" crow's foot + circle
    xp, yp = pts[-2]
    xe, ye = pts[-1]
    if abs(xe - xp) >= abs(ye - yp):
        s = 1 if xe > xp else -1
        bx = xe - s * 0.26
        ax.plot([bx, xe], [ye, ye + 0.15], color=NAVY, linewidth=2.0, zorder=8)
        ax.plot([bx, xe], [ye, ye - 0.15], color=NAVY, linewidth=2.0, zorder=8)
        ax.add_patch(Circle((bx - s * 0.12, ye), 0.08, facecolor=BG_WHITE, edgecolor=NAVY, linewidth=1.6, zorder=9))
    else:
        s = 1 if ye > yp else -1
        by = ye - s * 0.26
        ax.plot([xe, xe + 0.15], [by, ye], color=NAVY, linewidth=2.0, zorder=8)
        ax.plot([xe, xe - 0.15], [by, ye], color=NAVY, linewidth=2.0, zorder=8)
        ax.add_patch(Circle((xe, by - s * 0.12), 0.08, facecolor=BG_WHITE, edgecolor=NAVY, linewidth=1.6, zorder=9))

    ax.text(
        label_pos[0],
        label_pos[1],
        label,
        color=NAVY,
        fontsize=9.4,
        fontweight="bold",
        ha="center",
        va="center",
        bbox=dict(boxstyle="round,pad=0.32,rounding_size=0.10", facecolor="#FFFFFF", edgecolor=BORDER_LIGHT, linewidth=1.1),
        zorder=10,
    )


def build_erd() -> Path:
    W, H = 16.0, 9.7
    fig, ax = setup_canvas(
        W,
        H,
        "ENTITY-RELATIONSHIP DIAGRAM (ERD) — anti_scam",
        "4 bảng PostgreSQL thực tế: scam_categories, checks, reports, admins",
    )

    # Top-Center: scam_categories (raised for generous 1:0..N label space)
    t_cat = draw_erd_table(
        ax,
        x=4.95,
        y=6.68,
        w=5.05,
        header_color=NAVY,
        table_name="scam_categories",
        rows=[
            ("PK", "id", "SMALLINT"),
            ("UQ", "code", "VARCHAR(40) NOT NULL"),
            ("  ", "name_vi", "VARCHAR(100) NOT NULL"),
        ],
        type_x_offset=2.15,
    )

    # Bottom-Left: checks
    t_chk = draw_erd_table(
        ax,
        x=0.50,
        y=1.72,
        w=5.20,
        header_color=WEB_FILL,
        table_name="checks",
        rows=[
            ("PK", "id", "BIGSERIAL"),
            ("  ", "text_hash", "CHAR(64) NOT NULL"),
            ("  ", "risk_level", "VARCHAR(10)"),
            ("FK", "predicted_category_id", "SMALLINT NULL"),
            ("  ", "risk_score", "INT"),
            ("  ", "latency_ms", "NUMERIC(8,3)"),
            ("  ", "created_at", "TIMESTAMPTZ"),
        ],
        type_x_offset=2.98,
    )

    # Bottom-Center: reports
    t_rep = draw_erd_table(
        ax,
        x=6.20,
        y=1.32,
        w=5.00,
        header_color=ENGINE_FILL,
        table_name="reports",
        rows=[
            ("PK", "id", "BIGSERIAL"),
            ("  ", "text_hash", "CHAR(64) NOT NULL"),
            ("  ", "masked_text", "TEXT NOT NULL"),
            ("IX", "phone_hmac", "CHAR(64) NULL"),
            ("FK", "category_id", "SMALLINT"),
            ("  ", "comment", "TEXT NULL"),
            ("CK", "status", "VARCHAR(10) NOT NULL"),
            ("  ", "created_at", "TIMESTAMPTZ"),
            ("  ", "reviewed_at", "TIMESTAMPTZ NULL"),
        ],
        type_x_offset=2.48,
    )

    # Right: admins (wider for crisp column separation)
    t_adm = draw_erd_table(
        ax,
        x=11.75,
        y=4.20,
        w=3.75,
        header_color="#334155",
        table_name="admins",
        rows=[
            ("PK", "id", "SERIAL"),
            ("UQ", "email", "VARCHAR(255)"),
            ("  ", "password_hash", "VARCHAR(255)"),
            ("  ", "role", "VARCHAR(20)"),
        ],
        type_x_offset=2.16,
    )

    # Relationships (1 : 0..N)
    draw_one_to_many(
        ax,
        pts=[
            (t_cat["left"], t_cat["rows"]["id"]),
            (t_chk["cx"], t_cat["rows"]["id"]),
            (t_chk["cx"], t_chk["top"]),
        ],
        label="1 : 0..N",
        label_pos=(3.10, 6.42),
    )

    draw_one_to_many(
        ax,
        pts=[
            (8.35, t_cat["bottom"]),
            (8.35, t_rep["top"]),
        ],
        label="1 : 0..N",
        label_pos=(8.35, 6.08),
    )

    # Single concise privacy footer + key legend (generous gap between badges and footer note)
    draw_legend(
        ax,
        W,
        [
            ("box", "#FEF3C7", "#B45309", "PK"),
            ("box", "#DBEAFE", "#1D4ED8", "FK"),
            ("box", "#EDE9FE", "#6D28D9", "UQ"),
            ("box", "#CCFBF1", "#0F766E", "IX"),
            ("box", "#FEE2E2", "#B91C1C", "CK"),
        ],
        footer_note="Ẩn danh: SHA-256 (text_hash) · che SĐT <PHONE> (masked_text) · HMAC-SHA256 (phone_hmac)",
    )
    return save_png(fig, "ERD_Preliminary.png")


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for name, path in [
        ("C1 System Context", build_c1()),
        ("C2 Container", build_c2()),
        ("ERD Preliminary", build_erd()),
    ]:
        print(f"[OK] {name}: {path} ({path.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
