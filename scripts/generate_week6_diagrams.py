"""Generate ultra-clean, minimalist Week 6 architecture diagrams (C1, C2, ERD)
in English at 300 DPI inside `docs/week6_diagrams/`.

Design principles:
- Crisp white background (#FFFFFF) with ~35-40% open whitespace
- Modern Navy (#13315C) / Royal Blue (#2563EB) / Neutral Slate (#64748B) palette
- Large, high-contrast typography readable even at 40% zoom
- Strictly C4-compliant: no filenames, endpoint lists, HTTP error codes,
  nested sub-boxes, or crossing arrows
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

# Core Palette
NAVY = "#13315C"
NAVY_BORDER = "#0B203F"
BLUE = "#2563EB"
BLUE_BORDER = "#1D4ED8"
BLUE_TOP = "#60A5FA"
SLATE = "#64748B"
SLATE_DARK = "#334155"
TEXT_DARK = "#0F172A"
TEXT_MUTED = "#475569"
BORDER_LIGHT = "#CBD5E1"
BG_WHITE = "#FFFFFF"
BG_SOFT = "#F8FAFC"
GOLD = "#F0A500"


def setup_canvas(width: float, height: float, title: str, subtitle: str):
    fig, ax = plt.subplots(figsize=(width, height), dpi=300)
    fig.patch.set_facecolor(BG_WHITE)
    ax.set_facecolor(BG_WHITE)
    ax.set_xlim(0, width)
    ax.set_ylim(0, height)
    ax.axis("off")

    # Minimalist airy white header with subtle Navy + Gold accent bar
    ax.text(0.60, height - 0.44, title, color=NAVY, fontsize=21.5, fontweight="bold", va="center", ha="left", zorder=5)
    ax.text(width - 0.60, height - 0.46, subtitle, color=SLATE, fontsize=12.0, fontweight="semibold", va="center", ha="right", zorder=5)
    ax.plot([0.60, width - 0.60], [height - 0.80, height - 0.80], color="#E2E8F0", linewidth=1.4, zorder=4)
    ax.plot([0.60, 2.35], [height - 0.80, height - 0.80], color=GOLD, linewidth=3.2, solid_capstyle="round", zorder=5)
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
    rounding: float = 0.22,
    shadow: bool = True,
    zorder: int = 4,
):
    if shadow:
        ax.add_patch(
            FancyBboxPatch(
                (x + 0.05, y - 0.06),
                w,
                h,
                boxstyle=f"round,pad=0.0,rounding_size={rounding}",
                facecolor="#0F172A",
                alpha=0.07,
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


def draw_person(ax, x: float, y: float, w: float, h: float, title: str):
    draw_card(ax, x, y, w, h, NAVY, NAVY_BORDER, linewidth=1.8, rounding=0.22, zorder=5)
    cx = x + w / 2.0
    compact = h < 1.55

    # Minimalist white person glyph
    iy = y + h - (0.36 if compact else 0.48)
    r = 0.13 if compact else 0.16
    sw = 0.44 if compact else 0.54
    sh = 0.17 if compact else 0.21
    ax.add_patch(Circle((cx, iy + (0.09 if compact else 0.12)), r, facecolor="#FFFFFF", edgecolor="none", zorder=6))
    ax.add_patch(
        FancyBboxPatch(
            (cx - sw / 2.0, iy - (0.14 if compact else 0.18)),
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
        y + (0.52 if compact else 0.72),
        title,
        color="#FFFFFF",
        fontsize=15.0 if compact else 16.5,
        fontweight="bold",
        ha="center",
        va="center",
        zorder=6,
    )
    ax.text(
        cx,
        y + (0.22 if compact else 0.34),
        "[Person]",
        color="#BFDBFE",
        fontsize=10.8 if compact else 11.5,
        fontfamily=FONT_MONO,
        ha="center",
        va="center",
        zorder=6,
    )


def draw_container(ax, x: float, y: float, w: float, h: float, title: str, tech: str, desc: str):
    draw_card(ax, x, y, w, h, BLUE, BLUE_BORDER, linewidth=1.8, rounding=0.20, zorder=5)
    cx = x + w / 2.0
    ax.text(cx, y + h - 0.36, title, color="#FFFFFF", fontsize=15.0, fontweight="bold", ha="center", va="center", zorder=6)
    ax.text(cx, y + h - 0.72, tech, color="#DBEAFE", fontsize=11.0, fontfamily=FONT_MONO, ha="center", va="center", zorder=6)
    ax.text(cx, y + 0.30, desc, color="#F8FAFC", fontsize=11.6, ha="center", va="center", zorder=6)


def draw_database(ax, x: float, y: float, w: float, h: float, title: str, tech: str, desc: str):
    ell_h = 0.36
    by = y + ell_h / 2.0
    bh = h - ell_h

    # Subtle drop shadow
    ax.add_patch(
        FancyBboxPatch(
            (x + 0.05, y - 0.05),
            w,
            h - 0.06,
            boxstyle="round,pad=0.0,rounding_size=0.20",
            facecolor="#0F172A",
            alpha=0.08,
            edgecolor="none",
            zorder=4,
        )
    )
    ax.add_patch(Ellipse((x + w / 2.0, by), w, ell_h, facecolor=BLUE, edgecolor=BLUE_BORDER, linewidth=1.8, zorder=5))
    ax.add_patch(Rectangle((x, by), w, bh, facecolor=BLUE, edgecolor="none", zorder=5))
    ax.plot([x, x], [by, by + bh], color=BLUE_BORDER, linewidth=1.8, zorder=6)
    ax.plot([x + w, x + w], [by, by + bh], color=BLUE_BORDER, linewidth=1.8, zorder=6)
    ax.add_patch(Ellipse((x + w / 2.0, by + bh), w, ell_h, facecolor=BLUE_TOP, edgecolor=BLUE_BORDER, linewidth=1.8, zorder=7))

    cx = x + w / 2.0
    ax.text(cx, y + h - 0.56, title, color="#FFFFFF", fontsize=15.0, fontweight="bold", ha="center", va="center", zorder=8)
    ax.text(cx, y + h - 0.90, tech, color="#DBEAFE", fontsize=11.0, fontfamily=FONT_MONO, ha="center", va="center", zorder=8)
    ax.text(cx, y + 0.28, desc, color="#F8FAFC", fontsize=11.6, ha="center", va="center", zorder=8)


def draw_arrow(
    ax,
    p1: tuple[float, float],
    p2: tuple[float, float],
    label: str,
    label_pos: tuple[float, float],
    fontsize: float = 11.2,
):
    ax.add_patch(
        FancyArrowPatch(
            p1,
            p2,
            arrowstyle="-|>,head_length=10,head_width=6",
            linewidth=2.1,
            color=SLATE,
            zorder=7,
        )
    )
    ax.text(
        label_pos[0],
        label_pos[1],
        label,
        color=TEXT_DARK,
        fontsize=fontsize,
        fontweight="semibold",
        ha="center",
        va="center",
        linespacing=1.30,
        bbox=dict(
            boxstyle="round,pad=0.38,rounding_size=0.14",
            facecolor="#FFFFFF",
            edgecolor=BORDER_LIGHT,
            linewidth=1.1,
            alpha=0.98,
        ),
        zorder=10,
    )


def draw_centered_legend(ax, width: float, y: float, items: list[tuple[str, str, str, str]]):
    # Compute total width dynamically for clean centered pill
    item_widths = [0.44 + len(lbl) * 0.125 for _, _, _, lbl in items]
    gap = 0.65
    total_w = 0.60 + sum(item_widths) + gap * (len(items) - 1)
    bar_x = (width - total_w) / 2.0
    bar_h = 0.58

    ax.add_patch(
        FancyBboxPatch(
            (bar_x, y),
            total_w,
            bar_h,
            boxstyle="round,pad=0.0,rounding_size=0.14",
            facecolor=BG_SOFT,
            edgecolor=BORDER_LIGHT,
            linewidth=1.1,
            zorder=3,
        )
    )

    cy = y + bar_h / 2.0
    cur_x = bar_x + 0.30
    for (kind, fc, ec, lbl), iw in zip(items, item_widths):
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
            ax.add_patch(Ellipse((cur_x + 0.17, cy + 0.10), 0.34, 0.10, facecolor=BLUE_TOP, edgecolor=ec, linewidth=1.0, zorder=5))
            ax.add_patch(Ellipse((cur_x + 0.17, cy - 0.10), 0.34, 0.10, facecolor=fc, edgecolor=ec, linewidth=1.0, zorder=4))
        ax.text(cur_x + 0.44, cy, lbl, color=TEXT_DARK, fontsize=11.0, fontweight="semibold", va="center", ha="left", zorder=4)
        cur_x += iw + gap


def save_png(fig, filename: str) -> Path:
    out_path = OUT_DIR / filename
    fig.savefig(out_path, dpi=300, bbox_inches="tight", pad_inches=0.14, facecolor=BG_WHITE)
    plt.close(fig)
    return out_path


# ==========================================================================
# 1. C1 — SYSTEM CONTEXT DIAGRAM (MINIMALIST ENGLISH)
# ==========================================================================
def build_c1() -> Path:
    W, H = 14.4, 8.6
    fig, ax = setup_canvas(W, H, "C1 — System Context Diagram", "Anti-Scam Assistant")

    # Two actors on top
    draw_person(ax, 1.95, 5.25, 3.80, 1.80, "End User")
    draw_person(ax, 8.65, 5.25, 3.80, 1.80, "Administrator")

    # Single central Software System block below
    sx, sy, sw, sh = 2.30, 1.35, 9.80, 2.00
    draw_card(ax, sx, sy, sw, sh, BLUE, BLUE_BORDER, linewidth=2.0, rounding=0.22, zorder=5)
    scx = sx + sw / 2.0
    ax.text(scx, sy + sh - 0.45, "Anti-Scam Assistant", color="#FFFFFF", fontsize=18.5, fontweight="bold", ha="center", va="center", zorder=6)
    ax.text(scx, sy + sh - 0.88, "[Software System]", color="#DBEAFE", fontsize=12.0, fontfamily=FONT_MONO, ha="center", va="center", zorder=6)
    ax.text(
        scx,
        sy + 0.46,
        "Vietnamese scam message detection, anonymized reporting & phone lookup",
        color="#F8FAFC",
        fontsize=12.8,
        ha="center",
        va="center",
        zorder=6,
    )

    # Two straight vertical arrows with clear labels
    draw_arrow(
        ax,
        (3.85, 5.21),
        (3.85, 3.39),
        "Check message, report scam &\nlook up phone [HTTPS]",
        label_pos=(3.85, 4.30),
        fontsize=11.4,
    )
    draw_arrow(
        ax,
        (10.55, 5.21),
        (10.55, 3.39),
        "Log in, review reports &\nmanage categories [HTTPS]",
        label_pos=(10.55, 4.30),
        fontsize=11.4,
    )

    # Minimalist 2-item legend
    draw_centered_legend(
        ax,
        W,
        0.28,
        [
            ("box", NAVY, NAVY_BORDER, "Person"),
            ("box", BLUE, BLUE_BORDER, "Software System"),
        ],
    )
    return save_png(fig, "C1_System_Context.png")


# ==========================================================================
# 2. C2 — CONTAINER DIAGRAM (MINIMALIST 4 FLAT CONTAINERS, ZERO CROSSINGS)
# ==========================================================================
def build_c2() -> Path:
    W, H = 15.2, 11.3
    fig, ax = setup_canvas(W, H, "C2 — Container Diagram", "Anti-Scam Assistant")

    # Row 1: 2 Actors on top
    draw_person(ax, 3.05, 8.95, 3.70, 1.28, "End User")
    draw_person(ax, 8.45, 8.95, 3.70, 1.28, "Administrator")

    # System Boundary (dashed container)
    bx, by, bw, bh = 0.70, 1.00, 13.80, 6.95
    draw_card(
        ax,
        bx,
        by,
        bw,
        bh,
        facecolor=BG_SOFT,
        edgecolor=SLATE,
        linewidth=1.8,
        linestyle="--",
        rounding=0.22,
        shadow=False,
        zorder=2,
    )
    ax.text(
        bx + 0.30,
        by + 0.24,
        "Anti-Scam Assistant  [Software System]",
        color=SLATE_DARK,
        fontsize=11.2,
        fontweight="bold",
        ha="left",
        va="center",
        zorder=3,
    )

    # Tier 1: Web Frontend (top-center)
    draw_container(
        ax,
        4.10,
        6.28,
        7.00,
        1.36,
        "Web Frontend",
        "[HTML / CSS / JS]",
        "User & admin web interface",
    )

    # Tier 2: Web & API Backend (mid-center)
    draw_container(
        ax,
        4.10,
        4.00,
        7.00,
        1.36,
        "Web & API Backend",
        "[Python / Flask]",
        "REST API, authentication & privacy hashing",
    )

    # Tier 3 Left: Hybrid Anti-Scam Engine
    draw_container(
        ax,
        1.15,
        1.52,
        5.90,
        1.36,
        "Hybrid Anti-Scam Engine",
        "[Rule + ML]",
        "Text normalization, behavioral rules & LinearSVC",
    )

    # Tier 3 Right: Database (PostgreSQL cylinder)
    draw_database(
        ax,
        8.15,
        1.46,
        5.90,
        1.48,
        "Database",
        "[PostgreSQL]",
        "Categories, checks, reports & admin accounts",
    )

    # 5 crisp non-crossing arrows
    draw_arrow(ax, (5.20, 8.91), (5.20, 7.68), "Uses web UI [HTTPS]", label_pos=(5.20, 8.34), fontsize=11.0)
    draw_arrow(ax, (10.00, 8.91), (10.00, 7.68), "Uses /admin portal [HTTPS]", label_pos=(10.00, 8.34), fontsize=11.0)
    draw_arrow(ax, (7.60, 6.24), (7.60, 5.40), "Calls REST API [JSON / HTTPS]", label_pos=(7.60, 5.82), fontsize=11.0)
    draw_arrow(ax, (5.55, 3.96), (4.10, 2.92), "Analyzes message [Python Call]", label_pos=(4.25, 3.44), fontsize=11.0)
    draw_arrow(ax, (9.65, 3.96), (11.10, 2.96), "Reads / writes data [SQL / psycopg2]", label_pos=(10.95, 3.44), fontsize=11.0)

    # Minimalist 3-item legend
    draw_centered_legend(
        ax,
        W,
        0.18,
        [
            ("box", NAVY, NAVY_BORDER, "Person"),
            ("box", BLUE, BLUE_BORDER, "Container"),
            ("db", BLUE, BLUE_BORDER, "Database"),
        ],
    )
    return save_png(fig, "C2_Container.png")


# ==========================================================================
# 3. ERD — CLEAN 4-TABLE SCHEMA DIAGRAM (MINIMALIST ENGLISH)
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
    row_h = 0.44
    total_h = header_h + len(rows) * row_h

    draw_card(ax, x, y, w, total_h, BG_WHITE, header_color, linewidth=1.8, rounding=0.14, zorder=4)
    ax.add_patch(
        FancyBboxPatch(
            (x, y + total_h - header_h),
            w,
            header_h,
            boxstyle="round,pad=0.0,rounding_size=0.14",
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
        fontsize=13.4,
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
        "IDX": ("#CCFBF1", "#0F766E"),
    }

    row_y_map = {}
    for idx, (badge, col_name, col_type) in enumerate(rows):
        ry = y + total_h - header_h - (idx + 1) * row_h
        row_y_map[col_name] = ry + row_h / 2.0
        if idx % 2 == 1:
            ax.add_patch(Rectangle((x + 0.03, ry), w - 0.06, row_h, facecolor=BG_SOFT, edgecolor="none", zorder=4.5))
        ax.plot([x, x + w], [ry, ry], color="#E2E8F0", linewidth=0.85, zorder=5)

        if badge in badge_colors:
            bg_c, fg_c = badge_colors[badge]
            bw_badge = 0.50 if len(badge) == 3 else 0.44
            ax.add_patch(
                FancyBboxPatch(
                    (x + 0.12, ry + 0.08),
                    bw_badge,
                    row_h - 0.16,
                    boxstyle="round,pad=0.0,rounding_size=0.06",
                    facecolor=bg_c,
                    edgecolor=fg_c,
                    linewidth=0.9,
                    zorder=6,
                )
            )
            ax.text(
                x + 0.12 + bw_badge / 2.0,
                ry + row_h / 2.0,
                badge,
                color=fg_c,
                fontsize=8.4,
                fontweight="bold",
                fontfamily=FONT_MONO,
                va="center",
                ha="center",
                zorder=7,
            )

        ax.text(
            x + 0.72,
            ry + row_h / 2.0,
            col_name,
            color=TEXT_DARK,
            fontsize=10.5,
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
            color=SLATE_DARK,
            fontsize=10.0,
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
    ax.plot(xs, ys, color=NAVY, linewidth=2.2, zorder=7)

    # "1" side (double tick)
    x0, y0 = pts[0]
    x1, y1 = pts[1]
    if abs(x1 - x0) >= abs(y1 - y0):
        s = 1 if x1 > x0 else -1
        for d in (0.18, 0.29):
            ax.plot([x0 + s * d, x0 + s * d], [y0 - 0.13, y0 + 0.13], color=NAVY, linewidth=2.1, zorder=8)
    else:
        s = 1 if y1 > y0 else -1
        for d in (0.18, 0.29):
            ax.plot([x0 - 0.13, x0 + 0.13], [y0 + s * d, y0 + s * d], color=NAVY, linewidth=2.1, zorder=8)

    # "0..N" side (optional circle + crow's foot)
    xp, yp = pts[-2]
    xe, ye = pts[-1]
    if abs(xe - xp) >= abs(ye - yp):
        s = 1 if xe > xp else -1
        bx = xe - s * 0.28
        ax.plot([bx, xe], [ye, ye + 0.16], color=NAVY, linewidth=2.1, zorder=8)
        ax.plot([bx, xe], [ye, ye - 0.16], color=NAVY, linewidth=2.1, zorder=8)
        ax.add_patch(Circle((bx - s * 0.13, ye), 0.085, facecolor=BG_WHITE, edgecolor=NAVY, linewidth=1.7, zorder=9))
    else:
        s = 1 if ye > yp else -1
        by = ye - s * 0.28
        ax.plot([xe, xe + 0.16], [by, ye], color=NAVY, linewidth=2.1, zorder=8)
        ax.plot([xe, xe - 0.16], [by, ye], color=NAVY, linewidth=2.1, zorder=8)
        ax.add_patch(Circle((xe, by - s * 0.13), 0.085, facecolor=BG_WHITE, edgecolor=NAVY, linewidth=1.7, zorder=9))

    ax.text(
        label_pos[0],
        label_pos[1],
        label,
        color=NAVY,
        fontsize=10.5,
        fontweight="bold",
        ha="center",
        va="center",
        linespacing=1.28,
        bbox=dict(boxstyle="round,pad=0.34,rounding_size=0.12", facecolor="#FFFFFF", edgecolor=BORDER_LIGHT, linewidth=1.1),
        zorder=10,
    )


def build_erd() -> Path:
    W, H = 16.6, 10.1
    fig, ax = setup_canvas(W, H, "Entity-Relationship Diagram (ERD)", "PostgreSQL: anti_scam")

    # 1. scam_categories (top-center)
    t_cat = draw_erd_table(
        ax,
        x=4.45,
        y=7.08,
        w=4.90,
        header_color=NAVY,
        table_name="scam_categories",
        rows=[
            ("PK", "id", "SMALLINT"),
            ("UQ", "code", "VARCHAR"),
            ("  ", "name_vi", "VARCHAR"),
        ],
        type_x_offset=2.65,
    )

    # 2. checks (bottom-left)
    t_chk = draw_erd_table(
        ax,
        x=0.55,
        y=1.42,
        w=5.55,
        header_color=BLUE,
        table_name="checks",
        rows=[
            ("PK", "id", "BIGSERIAL"),
            ("  ", "text_hash", "CHAR(64)"),
            ("  ", "risk_level", "VARCHAR"),
            ("  ", "risk_score", "INT"),
            ("FK", "predicted_category_id", "SMALLINT"),
            ("  ", "latency_ms", "NUMERIC"),
            ("  ", "created_at", "TIMESTAMPTZ"),
        ],
        type_x_offset=3.75,
    )

    # 3. reports (bottom-middle)
    t_rep = draw_erd_table(
        ax,
        x=6.65,
        y=1.22,
        w=5.10,
        header_color=BLUE,
        table_name="reports",
        rows=[
            ("PK", "id", "BIGSERIAL"),
            ("  ", "text_hash", "CHAR(64)"),
            ("  ", "masked_text", "TEXT"),
            ("IDX", "phone_hmac", "CHAR(64)"),
            ("FK", "category_id", "SMALLINT"),
            ("  ", "status", "VARCHAR"),
            ("  ", "created_at", "TIMESTAMPTZ"),
            ("  ", "reviewed_at", "TIMESTAMPTZ"),
        ],
        type_x_offset=3.10,
    )

    # 4. admins (right)
    t_adm = draw_erd_table(
        ax,
        x=12.30,
        y=4.15,
        w=3.75,
        header_color=SLATE_DARK,
        table_name="admins",
        rows=[
            ("PK", "id", "SERIAL"),
            ("UQ", "email", "VARCHAR"),
            ("  ", "password_hash", "VARCHAR"),
            ("  ", "role", "VARCHAR"),
        ],
        type_x_offset=2.45,
    )

    # Concise caption below admins
    ax.text(
        t_adm["cx"],
        t_adm["bottom"] - 0.42,
        "Admin authentication table\n(moderates reports)",
        color=TEXT_MUTED,
        fontsize=10.4,
        style="italic",
        ha="center",
        va="center",
        linespacing=1.32,
        zorder=6,
    )

    # Compact key legend pill neatly aligned above admins (top-right)
    key_x, key_y, key_w, key_h = 12.30, 7.65, 3.75, 1.10
    ax.add_patch(
        FancyBboxPatch(
            (key_x, key_y),
            key_w,
            key_h,
            boxstyle="round,pad=0.0,rounding_size=0.14",
            facecolor=BG_SOFT,
            edgecolor=BORDER_LIGHT,
            linewidth=1.1,
            zorder=3,
        )
    )
    key_items = [
        ("PK", "#FEF3C7", "#B45309", "Primary Key", 0, 0),
        ("FK", "#DBEAFE", "#1D4ED8", "Foreign Key", 1, 0),
        ("UQ", "#EDE9FE", "#6D28D9", "Unique", 0, 1),
        ("IDX", "#CCFBF1", "#0F766E", "Indexed", 1, 1),
    ]
    for code, bg_c, fg_c, desc, col_i, row_i in key_items:
        kx = key_x + 0.20 + col_i * 1.85
        ky = key_y + key_h - 0.34 - row_i * 0.44
        bw_b = 0.46 if len(code) == 3 else 0.40
        ax.add_patch(
            FancyBboxPatch(
                (kx, ky - 0.13),
                bw_b,
                0.26,
                boxstyle="round,pad=0.0,rounding_size=0.05",
                facecolor=bg_c,
                edgecolor=fg_c,
                linewidth=0.9,
                zorder=4,
            )
        )
        ax.text(kx + bw_b / 2.0, ky, code, color=fg_c, fontsize=8.2, fontweight="bold", fontfamily=FONT_MONO, va="center", ha="center", zorder=5)
        ax.text(kx + bw_b + 0.10, ky, desc, color=TEXT_DARK, fontsize=9.4, va="center", ha="left", zorder=5)

    # 2 clean 1 : 0..N relationships
    draw_one_to_many(
        ax,
        pts=[
            (t_cat["left"], t_cat["rows"]["id"]),
            (t_chk["cx"], t_cat["rows"]["id"]),
            (t_chk["cx"], t_chk["top"]),
        ],
        label="1 : 0..N\npredicted_category_id",
        label_pos=(t_chk["cx"], 6.26),
    )

    draw_one_to_many(
        ax,
        pts=[
            (8.25, t_cat["bottom"]),
            (8.25, t_rep["top"]),
        ],
        label="1 : 0..N  (category_id)",
        label_pos=(8.25, 6.22),
    )

    # Single Privacy-by-Design footer note at the bottom
    ax.add_patch(
        FancyBboxPatch(
            (0.55, 0.22),
            W - 1.10,
            0.62,
            boxstyle="round,pad=0.0,rounding_size=0.14",
            facecolor="#EFF6FF",
            edgecolor="#BFDBFE",
            linewidth=1.2,
            zorder=3,
        )
    )
    ax.text(
        W / 2.0,
        0.53,
        "Privacy-by-Design: Raw messages & phone numbers are never stored (SHA-256 text_hash, <PHONE> masking, HMAC-SHA256 phone_hmac).",
        color=NAVY,
        fontsize=11.0,
        fontweight="semibold",
        va="center",
        ha="center",
        zorder=4,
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
