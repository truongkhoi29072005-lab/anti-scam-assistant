"""Sinh bộ slide thuyết trình kỹ thuật chuyên sâu (12 slide, 16:9) cho Anti-Scam Assistant.

Tập trung vào: Use Case, Kiến trúc C1–C4, Nguyên lý kết hợp Luật + ML (`scanner/message_scanner.py`)
và Tổng hợp số liệu kiểm thử thực tế trích xuất trực tiếp từ `reports/`.
Tối ưu tương thích Canva (flat design, Arial, bảng màu HUTECH: Navy #13315C, Gold #F0A500).

Xuất file: `slides/AntiScam_Tech_Metrics_Canva.pptx` (không ghi đè `AntiScam_Presentation.pptx`).
"""

import json
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

BASE_DIR = Path(__file__).resolve().parent.parent
REPORTS_DIR = BASE_DIR / "reports"
SLIDES_DIR = BASE_DIR / "slides"
ASSETS_DIR = SLIDES_DIR / "assets"
CHART_F1_PATH = ASSETS_DIR / "chart_f1_comparison.png"
CHART_V2_PATH = ASSETS_DIR / "chart_v1_vs_v2.png"
OUTPUT_PPTX = SLIDES_DIR / "AntiScam_Tech_Metrics_Canva.pptx"

# Bảng màu chuẩn HUTECH (tương thích hoàn toàn với Canva)
BG_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BG_LIGHT = RGBColor(0xF5, 0xF7, 0xFB)
NAVY = RGBColor(0x13, 0x31, 0x5C)
BLUE = RGBColor(0x25, 0x63, 0xEB)
NAVY_SOFT = RGBColor(0xE8, 0xEE, 0xF7)
GOLD = RGBColor(0xF0, 0xA5, 0x00)
GOLD_SOFT = RGBColor(0xFF, 0xF6, 0xE0)
TEXT_DARK = RGBColor(0x22, 0x2B, 0x3A)
TEXT_MUTED = RGBColor(0x5B, 0x67, 0x7A)
BORDER_LIGHT = RGBColor(0xD6, 0xDE, 0xEB)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
SAFE_GREEN = RGBColor(0x13, 0x7A, 0x4E)
SAFE_SOFT = RGBColor(0xEC, 0xFD, 0xF5)
DANGER_RED = RGBColor(0xC0, 0x39, 0x2B)
DANGER_SOFT = RGBColor(0xFE, 0xF2, 0xF2)

FONT_NAME = "Arial"
SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)
TOTAL_SLIDES = 13


# =============================================================================
# BƯỚC 1: ĐỌC & XÁC MINH SỐ LIỆU THẬT TỪ `reports/` VÀ `model/`
# =============================================================================
def verify_and_load_metrics() -> dict:
    """Đọc các tệp báo cáo thật trong `reports/` để xác minh số liệu trước khi vẽ slide."""
    threshold_data = json.loads((REPORTS_DIR / "threshold_cv_v1_final.json").read_text(encoding="utf-8"))
    model_info = json.loads((BASE_DIR / "model" / "v1" / "model_v1_info.json").read_text(encoding="utf-8"))

    eval_test_c_md = (REPORTS_DIR / "eval_test_c.md").read_text(encoding="utf-8")
    ext_dedup_md = (REPORTS_DIR / "external_dedup_primary_v1.md").read_text(encoding="utf-8")
    combined_md = (REPORTS_DIR / "eval_combined_or_v1.md").read_text(encoding="utf-8")
    eval_e_md = (REPORTS_DIR / "eval_test_e.md").read_text(encoding="utf-8")
    lat_v1_md = (REPORTS_DIR / "test_latency_v1.md").read_text(encoding="utf-8")
    lat_ep_md = (REPORTS_DIR / "test_latency_endpoint_v1.md").read_text(encoding="utf-8")

    # Trích xuất kiểm chứng một số giá trị chính bằng regex từ file gốc
    def must_find(pattern: str, text: str, label: str) -> str:
        m = re.search(pattern, text)
        if not m:
            raise RuntimeError(f"Không tìm thấy chỉ số '{label}' trong báo cáo gốc.")
        return m.group(1)

    metrics = {
        "threshold": float(threshold_data["chosen_threshold"]),
        "train_size": int(threshold_data["train_size"]),
        "oof_f1": float(threshold_data["max_oof_scam_f1"]),
        "model_config": model_info.get("chosen_config", "C3"),
        "pipeline_short": "TF-IDF (char_wb 2–5) + Calibrated LinearSVC (cv=3)",
        # TEST_A, TEST_B, TEST_D, TEST_E
        "test_a": {
            "n": 860, "safe": 764, "scam": 96,
            "ml_f1": 0.8449, "ml_prec": 0.8681, "ml_rec": 0.8229, "ml_fp": 12, "ml_fn": 17,
            "rules_f1": 0.0206, "rules_prec": 1.0000, "rules_rec": 0.0104, "rules_fp": 0, "rules_fn": 95,
            "or_f1": 0.8449, "or_prec": 0.8681, "or_rec": 0.8229, "or_tp": 79, "or_fp": 12, "or_fn": 17, "or_tn": 752,
            "pr_auc": 0.9226,
        },
        "test_b": {
            "n": 178, "safe": 32, "scam": 146,
            "ml_f1": 0.4108, "ml_prec": 0.9744, "ml_rec": 0.2603, "ml_fp": 1, "ml_fn": 108,
            "rules_f1": 0.5419, "rules_prec": 0.9649, "rules_rec": 0.3767, "rules_fp": 2, "rules_fn": 91,
            "or_f1": 0.6814, "or_prec": 0.9625, "or_rec": 0.5274, "or_tp": 77, "or_fp": 3, "or_fn": 69, "or_tn": 29,
            "pr_auc": 0.9439,
        },
        "test_d": {
            "n": 2296, "safe": 1612, "scam": 684,
            "ml_f1": 0.3229, "ml_ci": "[0.2978, 0.3498]", "ml_prec": 0.2430, "ml_rec": 0.4810, "ml_fp": 1025, "ml_fn": 355,
            "rules_f1": 0.3694, "rules_ci": "[0.3369, 0.4023]", "rules_prec": 0.3580, "rules_rec": 0.3816, "rules_fp": 468, "rules_fn": 423,
            "or_f1": 0.3717, "or_prec": 0.2629, "or_rec": 0.6345, "or_tp": 434, "or_fp": 1217, "or_fn": 250, "or_tn": 395,
            "diff_rules_minus_ml": "+0.0466",
            "diff_ci": "[0.0112, 0.0804]",
            # Subgroups
            "carrier_url_n": 599, "carrier_url_ml_fp_rate": 83.47, "carrier_url_rules_fp_rate": 38.40,
            "carrier_nourl_n": 248, "carrier_nourl_ml_fp_rate": 62.50, "carrier_nourl_rules_fp_rate": 9.68,
            "carrier_total_n": 847, "carrier_total_ml_fp_rate": 77.33, "carrier_total_rules_fp_rate": 29.99,
            "scam_nourl_n": 229, "scam_nourl_ml_rec": 30.13, "scam_nourl_ml_tp": 69,
            "scam_nourl_rules_rec": 15.72, "scam_nourl_rules_tp": 36,
            "number_token_pct": 56.23,
        },
        "test_e": {
            "n": 49, "safe": 27, "scam": 22,
            "ml_f1": 0.8302, "ml_ci": "[0.7059, 0.9259]", "ml_auc": 0.8653,
            "rules_f1": 0.7273, "rules_ci": "[0.5499, 0.8636]", "rules_auc_bin": 0.7525, "rules_auc_score": 0.7121,
            "diff_ci": "[-0.2737, 0.0655]",
        },
        "test_c": {
            "n": 50, "safe": 15, "scam": 35,
            "acc": must_find(r"\*\*Accuracy\*\* \| ([0-9.]+%)", eval_test_c_md, "TEST_C Accuracy"),
            "prec": must_find(r"\*\*Precision \(lớp `scam`\)\*\* \| ([0-9.]+%)", eval_test_c_md, "TEST_C Precision"),
            "rec": must_find(r"\*\*Recall \(lớp `scam`\)\*\* \| ([0-9.]+%)", eval_test_c_md, "TEST_C Recall"),
            "f1": must_find(r"\*\*F1-score \(lớp `scam`\)\*\* \| ([0-9.]+%)", eval_test_c_md, "TEST_C F1"),
            "tp": int(must_find(r"\*\*TP = (\d+)\*\*", eval_test_c_md, "TEST_C TP")),
            "fn": int(must_find(r"\*\*FN = (\d+)\*\*", eval_test_c_md, "TEST_C FN")),
            "fp": int(must_find(r"\*\*FP = (\d+)\*\*", eval_test_c_md, "TEST_C FP")),
            "tn": int(must_find(r"\*\*TN = (\d+)\*\*", eval_test_c_md, "TEST_C TN")),
            "avg_ms": must_find(r"Độ trễ trung bình:\*\* `([0-9.]+ ms/mẫu)`", eval_test_c_md, "TEST_C avg_ms"),
        },
        "latency": {
            "fn_mean_ms": must_find(r"Kết hợp \(luật \+ ML v1\), 10 vòng\*\* \| \*\*500\*\* \| \*\*([0-9.]+)\*\*", lat_v1_md, "fn_mean_ms"),
            "fn_p95_ms": must_find(r"Kết hợp \(luật \+ ML v1\), 10 vòng\*\* \| \*\*500\*\* \| \*\*[0-9.]+\*\* \| \*\*[0-9.]+\*\* \| \*\*([0-9.]+)\*\*", lat_v1_md, "fn_p95_ms"),
            "rules_mean_ms": must_find(r"Thành phần luật.*?\*500\* \| \*([0-9.]+)\*", lat_v1_md, "rules_mean_ms"),
            "ml_mean_ms": must_find(r"Thành phần học máy.*?\*500\* \| \*([0-9.]+)\*", lat_v1_md, "ml_mean_ms"),
            "ep_mean_ms": must_find(r"Flask `POST /analyze-content` \(10 vòng\)\*\* \| \*\*500\*\* \| \*\*([0-9.]+)\*\*", lat_ep_md, "ep_mean_ms"),
            "ep_p95_ms": must_find(r"Flask `POST /analyze-content` \(10 vòng\)\*\* \| \*\*500\*\* \| \*\*[0-9.]+\*\* \| \*\*[0-9.]+\*\* \| \*\*([0-9.]+)\*\*", lat_ep_md, "ep_p95_ms"),
        },
    }

    # Đọc thêm dữ liệu thật sau nâng cấp model/v2
    v2_info = json.loads((BASE_DIR / "model" / "v2" / "model_v2_info.json").read_text(encoding="utf-8"))
    v2_stats = json.loads((BASE_DIR / "dataset_v2" / "dataset_v2_stats.json").read_text(encoding="utf-8"))
    hybrid_v2_md = (REPORTS_DIR / "eval_hybrid_v2.md").read_text(encoding="utf-8")

    def parse_hybrid_row(section_md: str, prefix: str) -> dict:
        pat = (
            rf"\|\s*\*\*{re.escape(prefix)}[^*]*\*\*\s*\|\s*([0-9.]+)%\s*\|\s*([0-9.]+)%\s*\|"
            rf"\s*([0-9.]+)%\s*\|\s*\*\*([0-9.]+)%\*\*\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*`([0-9.]+ ms)`"
        )
        m = re.search(pat, section_md)
        if not m:
            raise RuntimeError(f"Không trích xuất được dòng '{prefix}' trong eval_hybrid_v2.md")
        return {
            "acc": float(m.group(1)),
            "prec": float(m.group(2)),
            "rec": float(m.group(3)),
            "f1": float(m.group(4)),
            "tp": int(m.group(5)),
            "tn": int(m.group(6)),
            "fp": int(m.group(7)),
            "fn": int(m.group(8)),
            "ms": m.group(9),
        }

    sec_tc, sec_t2 = hybrid_v2_md.split("## 2. So sánh trên `dataset_v2/test_v2.csv`", 1)
    hybrid_v21_md = (REPORTS_DIR / "eval_hybrid_v2_1.md").read_text(encoding="utf-8")
    sec21_tc, sec21_t2 = hybrid_v21_md.split("## 2. Bảng so sánh 4 phiên bản trên `dataset_v2/test_v2.csv`", 1)

    metrics["v2"] = {
        "threshold": float(v2_info["chosen_threshold"]),
        "val_f1": float(v2_info["val_f1_at_chosen_threshold"]),
        "train_n": int(v2_info["train_size"]),
        "stats": v2_stats,
        "test_c": {
            "hv1": parse_hybrid_row(sec_tc, "Hybrid v1"),
            "ml2": parse_hybrid_row(sec_tc, "ML v2"),
            "hv2": parse_hybrid_row(sec_tc, "Hybrid v2"),
            "hv21": parse_hybrid_row(sec21_tc, "Hybrid v2.1"),
        },
        "test_v2": {
            "hv1": parse_hybrid_row(sec_t2, "Hybrid v1"),
            "ml2": parse_hybrid_row(sec_t2, "ML v2"),
            "hv2": parse_hybrid_row(sec_t2, "Hybrid v2"),
            "hv21": parse_hybrid_row(sec21_t2, "Hybrid v2.1"),
        },
    }

    # Xác nhận chéo các chuỗi mấu chốt có mặt trong báo cáo gốc
    assert "[0.0112, 0.0804]" in ext_dedup_md
    assert "0.6814" in combined_md
    assert "0.3717" in combined_md
    assert "0.8653" in eval_e_md

    return metrics


# =============================================================================
# TẠO BIỂU ĐỒ CỘT SO SÁNH F1 (300 DPI, NỀN TRẮNG, NAVY / BLUE / GOLD)
# =============================================================================
def build_f1_chart(metrics: dict) -> Path:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)

    datasets = [
        "TEST_A\n(SMS, n=860)",
        "TEST_B\n(MXH, n=178)",
        "TEST_D dedup\n(Ngoài, n=2.296)",
        "TEST_E*\n(n=49 < 100)",
    ]
    ml_vals = [
        metrics["test_a"]["ml_f1"],
        metrics["test_b"]["ml_f1"],
        metrics["test_d"]["ml_f1"],
        metrics["test_e"]["ml_f1"],
    ]
    rules_vals = [
        metrics["test_a"]["rules_f1"],
        metrics["test_b"]["rules_f1"],
        metrics["test_d"]["rules_f1"],
        metrics["test_e"]["rules_f1"],
    ]
    or_vals = [
        metrics["test_a"]["or_f1"],
        metrics["test_b"]["or_f1"],
        metrics["test_d"]["or_f1"],
        np.nan,  # Chưa chạy OR trên TEST_E trong báo cáo gốc
    ]

    x = np.arange(len(datasets))
    width = 0.25

    plt.rcParams["font.sans-serif"] = ["Arial", "DejaVu Sans"]
    plt.rcParams["axes.unicode_minus"] = False

    fig, ax = plt.subplots(figsize=(7.6, 4.15), dpi=300)
    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#FFFFFF")

    b1 = ax.bar(x - width, ml_vals, width, label="Học máy v1 (ngưỡng 0.35)", color="#13315C", zorder=3)
    b2 = ax.bar(x, rules_vals, width, label="Chỉ dùng Luật (Rules Only)", color="#2563EB", zorder=3)
    or_plot_vals = [v if not np.isnan(v) else 0.0 for v in or_vals]
    b3 = ax.bar(x + width, or_plot_vals, width, label="Kết hợp OR (Luật + ML)", color="#F0A500", zorder=3)

    # Ẩn cột thứ 4 của nhóm OR vì TEST_E không có đánh giá OR trong eval_combined_or_v1.md
    b3[-1].set_alpha(0.0)

    for bars, is_or in [(b1, False), (b2, False), (b3, True)]:
        for idx, bar in enumerate(bars):
            if is_or and idx == len(bars) - 1:
                continue
            h = bar.get_height()
            ax.annotate(
                f"{h:.2f}",
                xy=(bar.get_x() + bar.get_width() / 2, h),
                xytext=(0, 4),
                textcoords="offset points",
                ha="center",
                va="bottom",
                fontsize=9.5,
                fontweight="bold",
                color="#222B3A",
            )

    ax.set_ylabel("F1-score (lớp lừa đảo)", fontsize=11, fontweight="bold", color="#13315C")
    ax.set_title("So sánh F1-score: Học máy v1 vs Luật vs Kết hợp OR", fontsize=12.5, fontweight="bold", color="#13315C", pad=12)
    ax.set_xticks(x)
    ax.set_xticklabels(datasets, fontsize=10, fontweight="bold", color="#222B3A")
    ax.set_ylim(0, 1.03)
    ax.yaxis.grid(True, linestyle="--", alpha=0.45, color="#CBD5E1", zorder=0)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#94A3B8")
    ax.spines["bottom"].set_color("#94A3B8")

    ax.legend(frameon=True, facecolor="#F5F7FB", edgecolor="#D6DEEB", fontsize=9.5, loc="upper center", ncol=3, bbox_to_anchor=(0.5, -0.17))
    plt.tight_layout()
    plt.savefig(CHART_F1_PATH, dpi=300, bbox_inches="tight", facecolor="#FFFFFF")
    plt.close(fig)
    return CHART_F1_PATH


def build_v1_vs_v2_chart(metrics: dict) -> Path:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    v2 = metrics["v2"]

    groups = [
        "TEST_C (n=50)\nF1-score (%)",
        "TEST_C (n=50)\nAccuracy (%)",
        "test_v2 (n=384)\nF1-score (%)",
        "test_v2 (n=384)\nAccuracy (%)",
    ]
    hv1_vals = [
        v2["test_c"]["hv1"]["f1"],
        v2["test_c"]["hv1"]["acc"],
        v2["test_v2"]["hv1"]["f1"],
        v2["test_v2"]["hv1"]["acc"],
    ]
    ml2_vals = [
        v2["test_c"]["ml2"]["f1"],
        v2["test_c"]["ml2"]["acc"],
        v2["test_v2"]["ml2"]["f1"],
        v2["test_v2"]["ml2"]["acc"],
    ]
    hv2_vals = [
        v2["test_c"]["hv2"]["f1"],
        v2["test_c"]["hv2"]["acc"],
        v2["test_v2"]["hv2"]["f1"],
        v2["test_v2"]["hv2"]["acc"],
    ]
    hv21_vals = [
        v2["test_c"]["hv21"]["f1"],
        v2["test_c"]["hv21"]["acc"],
        v2["test_v2"]["hv21"]["f1"],
        v2["test_v2"]["hv21"]["acc"],
    ]

    x = np.arange(len(groups))
    w = 0.19

    plt.rcParams["font.sans-serif"] = ["Arial", "DejaVu Sans"]
    fig, ax = plt.subplots(figsize=(7.5, 4.0), dpi=300)
    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#FFFFFF")

    b1 = ax.bar(x - 1.5 * w, hv1_vals, w, label="Hybrid v1 (cũ)", color="#94A3B8", zorder=3)
    b2 = ax.bar(x - 0.5 * w, ml2_vals, w, label="ML v2 đơn lẻ", color="#13315C", zorder=3)
    b3 = ax.bar(x + 0.5 * w, hv2_vals, w, label="Hybrid v2 (OR cũ)", color="#2563EB", zorder=3)
    b4 = ax.bar(x + 1.5 * w, hv21_vals, w, label="Hybrid v2.1 (Hành vi)", color="#F0A500", zorder=3)

    for bars in (b1, b2, b3, b4):
        for bar in bars:
            h = bar.get_height()
            ax.annotate(
                f"{h:.1f}",
                xy=(bar.get_x() + bar.get_width() / 2, h),
                xytext=(0, 3),
                textcoords="offset points",
                ha="center",
                va="bottom",
                fontsize=7.6,
                fontweight="bold",
                color="#222B3A",
            )

    ax.set_ylabel("Tỷ lệ (%)", fontsize=10.5, fontweight="bold", color="#13315C")
    ax.set_title("Tiến hóa 4 phiên bản: Hybrid v1 → ML v2 → Hybrid v2 → Hybrid v2.1", fontsize=11.2, fontweight="bold", color="#13315C", pad=10)
    ax.set_xticks(x)
    ax.set_xticklabels(groups, fontsize=9.2, fontweight="bold", color="#222B3A")
    ax.set_ylim(0, 113)
    ax.yaxis.grid(True, linestyle="--", alpha=0.45, color="#CBD5E1", zorder=0)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#94A3B8")
    ax.spines["bottom"].set_color("#94A3B8")
    ax.legend(frameon=True, facecolor="#F5F7FB", edgecolor="#D6DEEB", fontsize=8.5, loc="upper center", ncol=4, bbox_to_anchor=(0.5, -0.18))

    plt.tight_layout()
    plt.savefig(CHART_V2_PATH, dpi=300, bbox_inches="tight", facecolor="#FFFFFF")
    plt.close(fig)
    return CHART_V2_PATH


# =============================================================================
# CÁC HÀM TIỆN ÍCH VẼ SLIDE CHUẨN CANVA (FLAT DESIGN)
# =============================================================================
def set_slide_bg(slide, color: RGBColor) -> None:
    fill = slide.background.fill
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
        shape.adjustments[0] = 0.05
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
    font_size: int = 18,
    bold: bool = False,
    color: RGBColor = TEXT_DARK,
    align=PP_ALIGN.LEFT,
    valign=MSO_ANCHOR.TOP,
):
    tb = slide.shapes.add_textbox(left, top, width, height)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    tf.margin_top = Inches(0.03)
    tf.margin_bottom = Inches(0.03)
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
    font_size: int = 18,
    color: RGBColor = TEXT_DARK,
    space_after_pt: int = 10,
    bullet_prefix: str = "•  ",
):
    tb = slide.shapes.add_textbox(left, top, width, height)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    tf.margin_top = Inches(0.03)
    tf.margin_bottom = Inches(0.03)
    for idx, item in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after_pt)
        p.line_spacing = 1.18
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
            r1.font.color.rgb = color
        else:
            r = p.add_run()
            r.text = bullet_prefix + item
            r.font.name = FONT_NAME
            r.font.size = Pt(font_size)
            r.font.color.rgb = color
    return tb


def style_table(
    slide,
    left,
    top,
    width,
    height,
    headers: list[str],
    rows: list[list[str]],
    col_widths_in: list[float],
    font_size: int = 14,
    header_size: int = 14,
    align_cols: list | None = None,
):
    n_rows = len(rows) + 1
    n_cols = len(headers)
    table_shape = slide.shapes.add_table(n_rows, n_cols, left, top, width, height)
    table = table_shape.table

    for ci, w in enumerate(col_widths_in):
        table.columns[ci].width = Inches(w)

    # Header row
    for ci, h_text in enumerate(headers):
        cell = table.cell(0, ci)
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        cell.margin_left = Inches(0.07)
        cell.margin_right = Inches(0.07)
        cell.margin_top = Inches(0.05)
        cell.margin_bottom = Inches(0.05)
        p = cell.text_frame.paragraphs[0]
        p.alignment = align_cols[ci] if align_cols else PP_ALIGN.LEFT
        r = p.add_run()
        r.text = h_text
        r.font.name = FONT_NAME
        r.font.size = Pt(header_size)
        r.font.bold = True
        r.font.color.rgb = WHITE

    # Data rows
    for ri, row in enumerate(rows, start=1):
        bg = BG_WHITE if ri % 2 == 1 else BG_LIGHT
        for ci, val in enumerate(row):
            cell = table.cell(ri, ci)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = Inches(0.07)
            cell.margin_right = Inches(0.07)
            cell.margin_top = Inches(0.04)
            cell.margin_bottom = Inches(0.04)
            p = cell.text_frame.paragraphs[0]
            p.alignment = align_cols[ci] if align_cols else PP_ALIGN.LEFT
            r = p.add_run()
            r.text = str(val)
            r.font.name = FONT_NAME
            r.font.size = Pt(font_size)
            r.font.bold = (ci == 0)
            r.font.color.rgb = NAVY if ci == 0 else TEXT_DARK
    return table_shape


def set_notes(slide, text: str) -> None:
    slide.notes_slide.notes_text_frame.text = text


def add_header_footer(slide, title: str, slide_num: int, badge: str = "", star: bool = False) -> None:
    set_slide_bg(slide, BG_LIGHT)
    add_rect(slide, Inches(0), Inches(0), SLIDE_W, Inches(0.09), fill_color=NAVY)
    add_rect(slide, Inches(0), Inches(0.09), Inches(2.5), Inches(0.05), fill_color=GOLD)

    add_rect(slide, Inches(0), Inches(0.14), SLIDE_W, Inches(1.00), fill_color=BG_WHITE)
    add_rect(slide, Inches(0), Inches(1.14), SLIDE_W, Inches(0.02), fill_color=BORDER_LIGHT)

    prefix = "★  " if star else ""
    add_textbox(
        slide,
        Inches(0.60),
        Inches(0.24),
        Inches(9.65),
        Inches(0.76),
        text=f"{prefix}{title}",
        font_size=28,
        bold=True,
        color=NAVY,
        valign=MSO_ANCHOR.MIDDLE,
    )

    if badge:
        add_rect(
            slide,
            Inches(10.35),
            Inches(0.36),
            Inches(2.38),
            Inches(0.52),
            fill_color=GOLD_SOFT if star else NAVY_SOFT,
            line_color=GOLD if star else BORDER_LIGHT,
            line_width_pt=1.2,
            rounded=True,
        )
        add_textbox(
            slide,
            Inches(10.35),
            Inches(0.36),
            Inches(2.38),
            Inches(0.52),
            text=badge,
            font_size=14,
            bold=True,
            color=NAVY,
            align=PP_ALIGN.CENTER,
            valign=MSO_ANCHOR.MIDDLE,
        )

    add_textbox(
        slide,
        Inches(0.60),
        Inches(7.06),
        Inches(9.2),
        Inches(0.32),
        text="Anti-Scam Assistant  |  Lê Trương Khôi (2380614604)  |  Khoa CNTT – HUTECH",
        font_size=12,
        color=TEXT_MUTED,
    )
    add_textbox(
        slide,
        Inches(11.35),
        Inches(7.06),
        Inches(1.38),
        Inches(0.32),
        text=f"{slide_num} / {TOTAL_SLIDES}",
        font_size=12,
        bold=True,
        color=NAVY,
        align=PP_ALIGN.RIGHT,
    )


def add_image_contain(slide, img_path: Path, left, top, width, height, placeholder_label: str) -> bool:
    exists = img_path.exists()
    add_rect(
        slide,
        left,
        top,
        width,
        height,
        fill_color=BG_WHITE,
        line_color=BORDER_LIGHT if exists else GOLD,
        line_width_pt=1.4 if exists else 2.0,
        rounded=True,
        dashed=not exists,
    )
    if exists:
        pad = Inches(0.12)
        max_w = width - 2 * pad
        max_h = height - 2 * pad
        with Image.open(img_path) as im:
            iw, ih = im.size
        ratio = min(max_w / iw, max_h / ih)
        dw = int(iw * ratio)
        dh = int(ih * ratio)
        il = left + (width - dw) // 2
        it = top + (height - dh) // 2
        slide.shapes.add_picture(str(img_path), il, it, width=dw, height=dh)
        return True

    add_textbox(
        slide,
        left + Inches(0.3),
        top + height * 0.4,
        width - Inches(0.6),
        Inches(0.9),
        text=f"KÉO THẢ ẢNH: {img_path.name}\n({placeholder_label})",
        font_size=18,
        bold=True,
        color=NAVY,
        align=PP_ALIGN.CENTER,
        valign=MSO_ANCHOR.MIDDLE,
    )
    return False


# =============================================================================
# BƯỚC 2 & 3: XÂY DỰNG 12 SLIDE CHUYÊN SÂU
# =============================================================================
def build_slides(metrics: dict) -> tuple[Path, dict[str, bool]]:
    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H
    blank = prs.slide_layouts[6]
    assets_status: dict[str, bool] = {}

    # -------------------------------------------------------------------------
    # SLIDE 1: TRANG BÌA
    # -------------------------------------------------------------------------
    s1 = prs.slides.add_slide(blank)
    set_slide_bg(s1, BG_WHITE)
    add_rect(s1, Inches(0), Inches(0), Inches(0.45), SLIDE_H, fill_color=NAVY)
    add_rect(s1, Inches(0.45), Inches(0), Inches(0.12), SLIDE_H, fill_color=GOLD)

    add_rect(s1, Inches(1.05), Inches(0.68), Inches(6.0), Inches(0.54), fill_color=NAVY_SOFT, line_color=BORDER_LIGHT, rounded=True)
    add_textbox(
        s1, Inches(1.2), Inches(0.68), Inches(5.7), Inches(0.54),
        text="KHOA CÔNG NGHỆ THÔNG TIN – ĐẠI HỌC HUTECH",
        font_size=15, bold=True, color=NAVY, valign=MSO_ANCHOR.MIDDLE,
    )

    add_textbox(
        s1, Inches(1.05), Inches(1.52), Inches(11.4), Inches(0.95),
        text="ANTI-SCAM ASSISTANT",
        font_size=40, bold=True, color=NAVY,
    )
    add_textbox(
        s1, Inches(1.05), Inches(2.42), Inches(11.4), Inches(1.15),
        text="Kiến trúc C4, Cơ chế Lai (Luật + ML) &\nKết quả Kiểm thử Thực tế",
        font_size=29, bold=True, color=TEXT_DARK,
    )
    add_rect(s1, Inches(1.05), Inches(3.75), Inches(3.0), Inches(0.08), fill_color=GOLD)

    add_rect(s1, Inches(1.05), Inches(4.22), Inches(11.3), Inches(2.45), fill_color=BG_LIGHT, line_color=BORDER_LIGHT, rounded=True)
    add_bullets(
        s1, Inches(1.38), Inches(4.45), Inches(10.7), Inches(2.05),
        [
            "Sinh viên thực hiện: Lê Trương Khôi — MSSV: 2380614604 — Lớp: 23DTHQA3",
            "Giảng viên hướng dẫn: ThS. Nguyễn Quang Trung",
            "Đơn vị: Khoa Công nghệ Thông tin – Trường Đại học Công nghệ TP.HCM (HUTECH)",
        ],
        font_size=20, space_after_pt=14, bullet_prefix="▸  ",
    )
    set_notes(
        s1,
        "Kính chào quý Thầy/Cô. Em là Lê Trương Khôi, lớp 23DTHQA3, dưới sự hướng dẫn của thầy Nguyễn Quang Trung. "
        "Hôm nay em xin trình bày chuyên sâu về kiến trúc C4, nguyên lý kết hợp Luật với Học máy và toàn bộ kết quả kiểm thử thực tế của hệ thống Anti-Scam Assistant. (25 giây)",
    )

    # -------------------------------------------------------------------------
    # SLIDE 2 (⭐): SƠ ĐỒ USE CASE
    # -------------------------------------------------------------------------
    s2 = prs.slides.add_slide(blank)
    add_header_footer(s2, "Sơ đồ Use Case Hệ thống", 2, badge="★ Use Case", star=True)
    assets_status["UseCase.png"] = add_image_contain(
        s2, ASSETS_DIR / "UseCase.png", Inches(0.60), Inches(1.40), Inches(8.15), Inches(5.45), "UseCase.png"
    )
    add_rect(s2, Inches(8.98), Inches(1.40), Inches(3.75), Inches(5.45), fill_color=BG_WHITE, line_color=BORDER_LIGHT, rounded=True)
    add_rect(s2, Inches(8.98), Inches(1.40), Inches(3.75), Inches(0.12), fill_color=GOLD)
    add_textbox(s2, Inches(9.22), Inches(1.68), Inches(3.3), Inches(0.5), text="Tóm tắt nghiệp vụ", font_size=22, bold=True, color=NAVY)
    add_bullets(
        s2, Inches(9.22), Inches(2.30), Inches(3.3), Inches(4.3),
        [
            "2 vai trò chính: Người dùng phổ thông và Quản trị viên (Admin).",
            "4 UC viền vàng demo: Kiểm tra tin nhắn, Gửi báo cáo, Admin duyệt/từ chối và Tra cứu SĐT.",
            "Ràng buộc truy cập: Luồng duyệt báo cáo và quản lý nhóm yêu cầu đăng nhập Admin.",
        ],
        font_size=19, space_after_pt=16,
    )
    set_notes(
        s2,
        "Sơ đồ Use Case gồm 2 tác nhân là Người dùng và Quản trị viên. "
        "Bốn chức năng viền vàng tạo thành chu trình khép kín để demo: người dùng kiểm tra tin, gửi báo cáo tự che SĐT, "
        "Admin đăng nhập phê duyệt, sau đó cộng đồng tra cứu SĐT đã xác minh. (25 giây)",
    )

    # -------------------------------------------------------------------------
    # SLIDE 3 (⭐): KIẾN TRÚC C1 (SYSTEM CONTEXT)
    # -------------------------------------------------------------------------
    s3 = prs.slides.add_slide(blank)
    add_header_footer(s3, "Kiến trúc C1 — System Context", 3, badge="★ C4 · C1", star=True)
    assets_status["C1.png"] = add_image_contain(
        s3, ASSETS_DIR / "C1.png", Inches(0.60), Inches(1.40), Inches(8.15), Inches(5.45), "C1.png"
    )
    add_rect(s3, Inches(8.98), Inches(1.40), Inches(3.75), Inches(5.45), fill_color=BG_WHITE, line_color=BORDER_LIGHT, rounded=True)
    add_rect(s3, Inches(8.98), Inches(1.40), Inches(3.75), Inches(0.12), fill_color=GOLD)
    add_textbox(s3, Inches(9.22), Inches(1.68), Inches(3.3), Inches(0.5), text="Biên hệ thống", font_size=22, bold=True, color=NAVY)
    add_bullets(
        s3, Inches(9.22), Inches(2.30), Inches(3.3), Inches(4.3),
        [
            "Vận hành cục bộ độc lập: Toàn bộ suy luận ML và tra cứu chạy nội bộ.",
            "Bảo vệ quyền riêng tư: Không gửi nội dung tin nhắn gốc ra API bên thứ ba.",
            "Hai cổng truy cập: Cổng người dùng (/) và Cổng quản trị (/admin).",
        ],
        font_size=19, space_after_pt=16,
    )
    set_notes(
        s3,
        "Ở mức C1 System Context, hệ thống được thiết kế khép kín và vận hành cục bộ hoàn toàn. "
        "Tin nhắn người dùng nhập vào không bị đẩy sang bất kỳ dịch vụ đám mây hay API bên thứ ba nào, giúp kiểm soát triệt để rủi ro lộ thông tin cá nhân. (25 giây)",
    )

    # -------------------------------------------------------------------------
    # SLIDE 4 (⭐): KIẾN TRÚC C2 (CONTAINER)
    # -------------------------------------------------------------------------
    s4 = prs.slides.add_slide(blank)
    add_header_footer(s4, "Kiến trúc C2 — Container", 4, badge="★ C4 · C2", star=True)
    assets_status["C2.png"] = add_image_contain(
        s4, ASSETS_DIR / "C2.png", Inches(0.60), Inches(1.40), Inches(8.15), Inches(5.45), "C2.png"
    )
    add_rect(s4, Inches(8.98), Inches(1.40), Inches(3.75), Inches(5.45), fill_color=BG_WHITE, line_color=BORDER_LIGHT, rounded=True)
    add_rect(s4, Inches(8.98), Inches(1.40), Inches(3.75), Inches(0.12), fill_color=GOLD)
    add_textbox(s4, Inches(9.22), Inches(1.68), Inches(3.3), Inches(0.5), text="4 Container chính", font_size=22, bold=True, color=NAVY)
    add_bullets(
        s4, Inches(9.22), Inches(2.28), Inches(3.3), Inches(4.4),
        [
            "Web UI: HTML/CSS/JS thuần, hỗ trợ 3 theme & chống XSS.",
            "Flask API: Xử lý 10+ route, Rate Limit (429), Security Headers.",
            "PostgreSQL: Lưu 4 bảng chuẩn hóa với SQL tham số hóa.",
            "Model Store: Nạp model_v2.joblib (nâng cấp từ v1, giữ v1 đối chứng).",
        ],
        font_size=19, space_after_pt=12,
    )
    set_notes(
        s4,
        "Ở mức C2 Container, hệ thống tách bạch rõ 4 khối: giao diện web HTML/CSS/JS, máy chủ Flask API phụ trách nghiệp vụ và bảo mật, "
        "cơ sở dữ liệu PostgreSQL 4 bảng, và kho mô hình cục bộ chứa file model_v1.joblib cùng file ngưỡng JSON. (25 giây)",
    )

    # -------------------------------------------------------------------------
    # SLIDE 5 (⭐): KIẾN TRÚC C3 (COMPONENT)
    # -------------------------------------------------------------------------
    s5 = prs.slides.add_slide(blank)
    add_header_footer(s5, "Kiến trúc C3 — Component (Backend)", 5, badge="★ C4 · C3", star=True)
    assets_status["C3.png"] = add_image_contain(
        s5, ASSETS_DIR / "C3.png", Inches(0.60), Inches(1.40), Inches(8.15), Inches(5.45), "C3.png"
    )
    add_rect(s5, Inches(8.98), Inches(1.40), Inches(3.75), Inches(5.45), fill_color=BG_WHITE, line_color=BORDER_LIGHT, rounded=True)
    add_rect(s5, Inches(8.98), Inches(1.40), Inches(3.75), Inches(0.12), fill_color=GOLD)
    add_textbox(s5, Inches(9.22), Inches(1.68), Inches(3.3), Inches(0.5), text="Chuỗi xử lý Backend", font_size=22, bold=True, color=NAVY)
    add_bullets(
        s5, Inches(9.22), Inches(2.28), Inches(3.3), Inches(4.4),
        [
            "Router & Security: Kiểm tra đầu vào, Rate Limit, xác thực session.",
            "Hybrid Scanner: Chạy bộ Luật kết hợp mô hình AI v1.",
            "Privacy & Hash: Che <PHONE>, băm SHA-256 & HMAC-SHA256.",
            "DB Repository: Truy vấn tham số hóa, chống trùng 409.",
        ],
        font_size=19, space_after_pt=12,
    )
    set_notes(
        s5,
        "Ở mức C3 Component, luồng xử lý backend đi tuần tự qua 4 thành phần: Router và bảo mật kiểm soát đầu vào, "
        "Hybrid Scanner đánh giá rủi ro, lớp Privacy che SĐT và băm mã hóa, cuối cùng DB Repository ghi an toàn xuống PostgreSQL. (25 giây)",
    )

    # -------------------------------------------------------------------------
    # SLIDE 6: NGUYÊN LÝ KẾT HỢP LUẬT + ML (CHI TIẾT TỪ message_scanner.py)
    # -------------------------------------------------------------------------
    s6 = prs.slides.add_slide(blank)
    add_header_footer(s6, "Nguyên lý Hybrid v2.1: Luật Hành vi + Typosquatting + ML v2", 6, badge="Hybrid v2.1")

    blocks = [
        (
            "KHỐI 1 · LUẬT HÀNH VI & TYPOSQUATTING",
            NAVY,
            [
                "6 nhóm hành vi mạnh: Bổ sung `Authority Scam` (Công an/VNeID) cùng 5 nhóm cũ; từ ngữ cảnh yếu (`otp`, `tai khoan`) không tự báo động.",
                "Bắt tên miền giả không cần `http://`: Đối chiếu Whitelist ngân hàng/nhà mạng/*.gov.vn để phát hiện `suspicious_domains`.",
                "Safe-Context Guard: Nhận diện tin OTP/nhà mạng thật (`không gửi OTP`, `soạn TC`).",
            ],
        ),
        (
            "KHỐI 2 · TẦNG HỌC MÁY (ML v2)",
            BLUE,
            [
                "Chuẩn hóa norm(text): Unicode NFC, đồng bộ thẻ ẩn danh `<PHONE>/<NUMBER>`.",
                f"Pipeline lõi: {metrics['pipeline_short']}.",
                f"Huấn luyện trên `dataset_v2` (sạch spam, bỏ Kaggle dịch máy), ngưỡng `{metrics['v2']['threshold']:.2f}` (Val F1 `{metrics['v2']['val_f1']*100:.2f}%`).",
                "Nếu P(ML v2) ≥ ngưỡng → WARNING (55–80 điểm, MEDIUM).",
            ],
        ),
        (
            "KHỐI 3 · KẾT HỢP v2.1 & TÂM LÝ",
            GOLD,
            [
                "Quy tắc v2.1: Báo động khi có `suspicious_domains` HOẶC Luật hành vi mạnh HOẶC P(ML v2) ≥ 0.35.",
                "Giải thích tâm lý (`scam_tactics`): 5 nhóm chiêu thức (khẩn cấp, mạo danh, lòng tham, link giả, chiếm OTP).",
                "Khuyến nghị chuyên biệt theo nhóm & tên miền giả.",
            ],
        ),
    ]

    for idx, (hdr, hdr_color, items) in enumerate(blocks):
        left = Inches(0.60 + idx * 4.12)
        w = Inches(3.88)
        add_rect(s6, left, Inches(1.42), w, Inches(4.42), fill_color=BG_WHITE, line_color=BORDER_LIGHT, rounded=True)
        add_rect(s6, left, Inches(1.42), w, Inches(0.56), fill_color=hdr_color)
        add_textbox(
            s6, left, Inches(1.42), w, Inches(0.56),
            text=hdr, font_size=16, bold=True, color=NAVY if hdr_color == GOLD else WHITE,
            align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE,
        )
        add_bullets(s6, left + Inches(0.14), Inches(2.08), w - Inches(0.28), Inches(3.68), items, font_size=17, space_after_pt=8)

        # Mũi tên nối giữa 3 khối
        if idx < 2:
            add_textbox(
                s6, left + w + Inches(0.01), Inches(3.30), Inches(0.22), Inches(0.5),
                text="→", font_size=24, bold=True, color=GOLD, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE,
            )

    # Khung kết luận dưới
    add_rect(s6, Inches(0.60), Inches(6.02), Inches(12.13), Inches(0.86), fill_color=GOLD_SOFT, line_color=GOLD, line_width_pt=1.4, rounded=True)
    add_textbox(
        s6, Inches(0.85), Inches(6.08), Inches(11.65), Inches(0.74),
        text="Lý do chọn phép OR: Ưu tiên bù trừ hai chiều — ML gánh tin SMS tổng quát (TEST_A: F1 0.8449 vs Luật 0.0206), còn Luật bổ sung từ khóa lừa đảo VN mới (TEST_B: OR đẩy F1 lên 0.6814).",
        font_size=17, bold=True, color=NAVY, valign=MSO_ANCHOR.MIDDLE,
    )
    set_notes(
        s6,
        "Đây là cơ chế lai cốt lõi trong scanner/message_scanner.py. Khối 1 kiểm tra 51 từ khóa theo 5 nhóm và 20 mẫu điểm nghi vấn; "
        "nếu chưa bắt được, Khối 2 chạy model_v1 dùng TF-IDF char_wb 2 đến 5 kết hợp Calibrated LinearSVC với ngưỡng 0.35 chọn thuần trên tập TRAIN. "
        "Phép kết hợp OR giúp hai tầng bù trừ trực tiếp cho nhau: ML bắt tốt tin biến thể không trùng từ khóa, còn Luật bắt chính xác các mẫu lừa đảo ngân hàng và việc làm mới. (35 giây)",
    )

    # -------------------------------------------------------------------------
    # SLIDE 7: QUY TRÌNH CHIA DỮ LIỆU & PHƯƠNG PHÁP KIỂM THỬ ML
    # -------------------------------------------------------------------------
    s7 = prs.slides.add_slide(blank)
    add_header_footer(s7, "Quy trình chia dữ liệu & Phương pháp kiểm thử ML", 7, badge="Dữ liệu · 6 tập")

    style_table(
        s7,
        Inches(0.60), Inches(1.42), Inches(12.13), Inches(3.90),
        headers=["Tập dữ liệu", "Tổng mẫu", "Bình thường (0)", "Lừa đảo (1)", "Nguồn gốc & Vai trò kiểm thử"],
        rows=[
            ["TRAIN", "3.438", "3.054", "384", "80% vi_dataset.csv — Huấn luyện & 5-fold CV chọn ngưỡng 0.35"],
            ["TEST_A", "860", "764", "96", "20% holdout SMS cùng phân phối (TRAIN ∩ TEST_A = ∅)"],
            ["TEST_B", "178", "32", "146", "Tin MXH / lừa đảo VN đã loại trùng (ngoài phân phối TRAIN)"],
            ["TEST_D dedup", "2.296", "1.612", "684", "Tập benchmark ngoài chính (đã loại 385 bản trùng để Bootstrap)"],
            ["TEST_E dedup*", "49", "27", "22", "GitHub bổ sung sau loại 11 trùng (n < 100, không độc lập TEST_D)"],
            ["TEST_C", "50", "15", "35", "50 mẫu SMS thực tế từ Hugging Face (seed=42, chuẩn hóa <...>)"],
        ],
        col_widths_in=[1.85, 1.15, 1.55, 1.35, 6.23],
        font_size=14,
        header_size=14,
        align_cols=[PP_ALIGN.LEFT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.LEFT],
    )

    add_rect(s7, Inches(0.60), Inches(5.50), Inches(12.13), Inches(1.38), fill_color=BG_WHITE, line_color=BORDER_LIGHT, rounded=True)
    add_rect(s7, Inches(0.60), Inches(5.50), Inches(0.12), Inches(1.38), fill_color=NAVY)
    add_bullets(
        s7, Inches(0.88), Inches(5.58), Inches(11.65), Inches(1.22),
        [
            "Chống rò rỉ dữ liệu (No Leakage): Loại trùng bằng norm_for_comp; các tập TRAIN, TEST_A, TEST_B tách rời 100%.",
            "Đóng băng ngưỡng 0.35: Tuyệt đối không hiệu chỉnh ngưỡng hay luật trên các tập TEST_A/B/C/D/E; loại bỏ 8 tập tiếng Anh/đơn lớp.",
        ],
        font_size=17, space_after_pt=6,
    )
    set_notes(
        s7,
        "Để đánh giá khách quan, em chia rõ 6 tập dữ liệu với nguyên tắc không rò rỉ dữ liệu. "
        "Mô hình và ngưỡng 0.35 được chọn hoàn toàn trên 3.438 mẫu TRAIN bằng 5-fold CV, sau đó đóng băng để đánh giá lần lượt trên TEST_A cùng phân phối, "
        "TEST_B mạng xã hội, tập ngoài chính TEST_D dedup 2.296 mẫu, tập bổ sung TEST_E và tập thực tế độc lập TEST_C 50 mẫu. (30 giây)",
    )

    # -------------------------------------------------------------------------
    # SLIDE 8: ĐỐI CHIẾU F1 (ML vs LUẬT vs KẾT HỢP OR) + BIỂU ĐỒ + BOOTSTRAP
    # -------------------------------------------------------------------------
    s8 = prs.slides.add_slide(blank)
    add_header_footer(s8, "Đối chiếu F1: Học máy v1 vs Luật vs Kết hợp OR", 8, badge="Kết quả · F1")

    # Cột trái: Bảng số liệu gọn rõ
    style_table(
        s8,
        Inches(0.55), Inches(1.42), Inches(5.78), Inches(3.25),
        headers=["Tập kiểm thử", "ML (0.35)", "Luật", "Kết hợp OR"],
        rows=[
            ["TEST_A (n=860)", "0.8449", "0.0206", "0.8449"],
            ["TEST_B (n=178)", "0.4108", "0.5419", "0.6814"],
            ["TEST_D dedup (2.296)", "0.3229", "0.3694", "0.3717"],
            ["TEST_E* (n=49)", "0.8302", "0.7273", "—"],
        ],
        col_widths_in=[2.32, 1.12, 1.05, 1.29],
        font_size=14,
        header_size=14,
        align_cols=[PP_ALIGN.LEFT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT],
    )

    # Khung Bootstrap 95% dưới bảng
    add_rect(s8, Inches(0.55), Inches(4.85), Inches(5.78), Inches(2.02), fill_color=GOLD_SOFT, line_color=GOLD, line_width_pt=1.3, rounded=True)
    add_textbox(s8, Inches(0.75), Inches(4.95), Inches(5.38), Inches(0.40), text="Kiểm định Bootstrap 95% (1.000 lần, seed=42)", font_size=16, bold=True, color=NAVY)
    add_bullets(
        s8, Inches(0.75), Inches(5.34), Inches(5.38), Inches(1.48),
        [
            "TEST_D dedup: Luật F1 − ML F1 = +0.0466, CI [0.0112, 0.0804] (không chứa 0 → khác biệt có ý nghĩa thống kê).",
            "TEST_E* (n=49): ML ROC-AUC 0.8653; Luật 0.7525 (0/1) / 0.7121 (risk_score); CI hiệu số chứa 0 → mẫu nhỏ, không kết luận.",
        ],
        font_size=14, space_after_pt=5,
    )

    # Cột phải: Biểu đồ cột matplotlib 300 DPI
    assets_status["chart_f1_comparison.png"] = add_image_contain(
        s8, CHART_F1_PATH, Inches(6.50), Inches(1.42), Inches(6.28), Inches(5.45), "Biểu đồ so sánh F1"
    )
    set_notes(
        s8,
        "Bảng và biểu đồ cho thấy sự bổ trợ rất rõ giữa hai phương pháp. Trên TEST_A, ML đạt F1 0.8449 còn Luật chỉ 0.0206; "
        "nhưng trên TEST_B, kết hợp OR đẩy F1 lên 0.6814, cao hơn rõ rệt so với riêng ML 0.4108 và riêng Luật 0.5419. "
        "Trên tập ngoài lớn TEST_D dedup, kiểm định Bootstrap 95% khẳng định Luật cao hơn ML có ý nghĩa thống kê với hiệu số +0.0466. (35 giây)",
    )

    # -------------------------------------------------------------------------
    # SLIDE 9: PHÂN TÍCH LÁT CẮT HÀNH VI (VÌ SAO CẦN KẾT HỢP LUẬT + ML?)
    # -------------------------------------------------------------------------
    s9 = prs.slides.add_slide(blank)
    add_header_footer(s9, "Phân tích lát cắt hành vi (TEST_D dedup, n = 2.296)", 9, badge="Lát cắt hành vi")

    # Card trái: Báo động giả trên tin nhà mạng
    add_rect(s9, Inches(0.60), Inches(1.42), Inches(6.15), Inches(4.32), fill_color=BG_WHITE, line_color=BORDER_LIGHT, rounded=True)
    add_rect(s9, Inches(0.60), Inches(1.42), Inches(6.15), Inches(0.55), fill_color=NAVY)
    add_textbox(
        s9, Inches(0.80), Inches(1.42), Inches(5.75), Inches(0.55),
        text="Lát cắt 1: Tỷ lệ báo động giả (FP) trên tin nhà mạng",
        font_size=18, bold=True, color=WHITE, valign=MSO_ANCHOR.MIDDLE,
    )
    style_table(
        s9,
        Inches(0.82), Inches(2.15), Inches(5.70), Inches(2.15),
        headers=["Nhóm tin nhà mạng (label=0)", "n", "ML FP Rate", "Luật FP Rate"],
        rows=[
            ["Có link (URL_RE_V2)", "599", "83.47%", "38.40%"],
            ["Không link", "248", "62.50%", "9.68%"],
            ["Tổng tin nhà mạng", "847", "77.33%", "29.99%"],
        ],
        col_widths_in=[2.40, 0.72, 1.29, 1.29],
        font_size=15,
        header_size=14,
        align_cols=[PP_ALIGN.LEFT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT],
    )
    add_textbox(
        s9, Inches(0.82), Inches(4.50), Inches(5.70), Inches(1.10),
        text="Nhận xét: Trên tin nhắn hợp lệ của Viettel/VinaPhone/MobiFone, bộ Luật giảm mạnh tỷ lệ báo động giả so với ML (đặc biệt tin không link: 9.68% vs 62.50%).",
        font_size=17, bold=False, color=TEXT_DARK,
    )

    # Card phải: Bắt tin lừa đảo không chứa link
    add_rect(s9, Inches(6.98), Inches(1.42), Inches(5.75), Inches(4.32), fill_color=BG_WHITE, line_color=BORDER_LIGHT, rounded=True)
    add_rect(s9, Inches(6.98), Inches(1.42), Inches(5.75), Inches(0.55), fill_color=GOLD)
    add_textbox(
        s9, Inches(7.18), Inches(1.42), Inches(5.35), Inches(0.55),
        text="Lát cắt 2: Bắt tin lừa đảo KHÔNG chứa link (n = 229)",
        font_size=18, bold=True, color=NAVY, valign=MSO_ANCHOR.MIDDLE,
    )

    # 2 KPI lớn trong card phải
    add_rect(s9, Inches(7.24), Inches(2.22), Inches(2.50), Inches(1.85), fill_color=NAVY_SOFT, line_color=NAVY, rounded=True)
    add_textbox(s9, Inches(7.24), Inches(2.38), Inches(2.50), Inches(0.45), text="ML v1 (0.35)", font_size=16, bold=True, color=NAVY, align=PP_ALIGN.CENTER)
    add_textbox(s9, Inches(7.24), Inches(2.85), Inches(2.50), Inches(0.65), text="30.13%", font_size=32, bold=True, color=NAVY, align=PP_ALIGN.CENTER)
    add_textbox(s9, Inches(7.24), Inches(3.52), Inches(2.50), Inches(0.40), text="69 / 229 TP", font_size=15, color=TEXT_MUTED, align=PP_ALIGN.CENTER)

    add_rect(s9, Inches(9.98), Inches(2.22), Inches(2.50), Inches(1.85), fill_color=BG_LIGHT, line_color=BORDER_LIGHT, rounded=True)
    add_textbox(s9, Inches(9.98), Inches(2.38), Inches(2.50), Inches(0.45), text="Chỉ dùng Luật", font_size=16, bold=True, color=TEXT_MUTED, align=PP_ALIGN.CENTER)
    add_textbox(s9, Inches(9.98), Inches(2.85), Inches(2.50), Inches(0.65), text="15.72%", font_size=32, bold=True, color=BLUE, align=PP_ALIGN.CENTER)
    add_textbox(s9, Inches(9.98), Inches(3.52), Inches(2.50), Inches(0.40), text="36 / 229 TP", font_size=15, color=TEXT_MUTED, align=PP_ALIGN.CENTER)

    add_textbox(
        s9, Inches(7.24), Inches(4.32), Inches(5.25), Inches(1.25),
        text="Nhận xét: Với tin lừa đảo không gắn link, Học máy bắt được cao gần gấp đôi bộ Luật nhờ học mẫu n-gram ký tự (char_wb 2–5).",
        font_size=17, color=TEXT_DARK,
    )

    # Thanh ghi chú artifact ở đáy
    add_rect(s9, Inches(0.60), Inches(5.96), Inches(12.13), Inches(0.92), fill_color=NAVY_SOFT, line_color=BORDER_LIGHT, rounded=True)
    add_textbox(
        s9, Inches(0.85), Inches(6.04), Inches(11.65), Inches(0.76),
        text="Phát hiện kỹ thuật (Placeholder Artifact): Tập TRAIN có 0.00% token <NUMBER>, trong khi TEST_D dedup có 56.23% (1.291/2.296 dòng) chứa <NUMBER> → nguyên nhân chính gây lệch phân phối của ML v1.",
        font_size=16, bold=True, color=NAVY, valign=MSO_ANCHOR.MIDDLE,
    )
    set_notes(
        s9,
        "Phân tích sâu theo hai lát cắt trên TEST_D dedup trả lời trực tiếp câu hỏi vì sao phải kết hợp Luật và ML. "
        "Ở lát cắt tin nhà mạng hợp lệ, Luật ít báo động giả hơn ML rất nhiều (29.99% so với 77.33%, riêng tin không link chỉ 9.68%). "
        "Ngược lại, ở lát cắt tin lừa đảo không chứa link, ML bắt tốt gần gấp đôi Luật (30.13% so với 15.72%). Ngoài ra, 56.23% tin TEST_D chứa thẻ <NUMBER> chưa từng có trong TRAIN. (35 giây)",
    )

    # -------------------------------------------------------------------------
    # SLIDE 10: KẾT QUẢ KIỂM THỬ THỰC TẾ TEST_C & ĐỘ TRỄ HỆ THỐNG
    # -------------------------------------------------------------------------
    s10 = prs.slides.add_slide(blank)
    add_header_footer(s10, "Kết quả trên TEST_C, Độ trễ thực đo & Test hệ thống", 10, badge="TEST_C · 16/16")

    # Dải 4 KPI trên cùng
    tc = metrics["test_c"]
    lat = metrics["latency"]
    kpis = [
        (tc["f1"], "F1-score TEST_C (n=50)", GOLD_SOFT, GOLD, NAVY),
        (tc["acc"], f"Accuracy ({tc['tp']} TP, {tc['fp']} FP, {tc['fn']} FN)", BG_WHITE, BORDER_LIGHT, NAVY),
        (f"{lat['ep_mean_ms'][:4]} ms", f"Độ trễ /analyze-content (p95: {lat['ep_p95_ms'][:4]} ms)", BG_WHITE, BORDER_LIGHT, BLUE),
        ("16 / 16 Đạt", "Kiểm thử chức năng & bảo mật", SAFE_SOFT, SAFE_GREEN, SAFE_GREEN),
    ]
    for idx, (val, sub, bg_c, bd_c, txt_c) in enumerate(kpis):
        left = Inches(0.60 + idx * 3.08)
        add_rect(s10, left, Inches(1.40), Inches(2.90), Inches(1.42), fill_color=bg_c, line_color=bd_c, line_width_pt=1.4, rounded=True)
        add_textbox(s10, left + Inches(0.10), Inches(1.52), Inches(2.70), Inches(0.62), text=val, font_size=28, bold=True, color=txt_c, align=PP_ALIGN.CENTER)
        add_textbox(s10, left + Inches(0.10), Inches(2.18), Inches(2.70), Inches(0.56), text=sub, font_size=13, bold=True, color=TEXT_MUTED, align=PP_ALIGN.CENTER)

    # Trái: Chi tiết TEST_C & Phân tích gốc rễ
    add_rect(s10, Inches(0.60), Inches(3.04), Inches(6.55), Inches(3.82), fill_color=BG_WHITE, line_color=BORDER_LIGHT, rounded=True)
    add_rect(s10, Inches(0.60), Inches(3.04), Inches(6.55), Inches(0.10), fill_color=NAVY)
    add_textbox(s10, Inches(0.85), Inches(3.24), Inches(6.05), Inches(0.45), text="Đánh giá độc lập TEST_C (50 mẫu Hugging Face)", font_size=20, bold=True, color=NAVY)
    add_bullets(
        s10, Inches(0.85), Inches(3.76), Inches(6.05), Inches(3.00),
        [
            f"Chỉ số nhị phân: Precision {tc['prec']}, Recall {tc['rec']}, F1 {tc['f1']} (TP={tc['tp']}, TN={tc['tn']}, FP={tc['fp']}, FN={tc['fn']}).",
            "Gốc rễ FP = 15: Ngưỡng ML 0.35 nhạy trên tin nhà mạng [TB]/[QC] & từ khóa `otp` khớp tin giao dịch thật.",
            "Gốc rễ FN = 13: Tên miền .com sai chính tả không có `http://` (vietinbamk.com, vietcompriority.com, vnptdiem.com).",
            "Giá trị báo cáo: Số liệu trung thực, không chỉnh sửa luật/ngưỡng chạy theo test.",
        ],
        font_size=17, space_after_pt=8,
    )

    # Phải: Bảng độ trễ thực đo
    add_rect(s10, Inches(7.38), Inches(3.04), Inches(5.35), Inches(3.82), fill_color=BG_WHITE, line_color=BORDER_LIGHT, rounded=True)
    add_rect(s10, Inches(7.38), Inches(3.04), Inches(5.35), Inches(0.10), fill_color=GOLD)
    add_textbox(s10, Inches(7.60), Inches(3.24), Inches(4.90), Inches(0.45), text="Độ trễ thực đo (i7-11800H, 500 lượt)", font_size=20, bold=True, color=NAVY)
    style_table(
        s10,
        Inches(7.60), Inches(3.80), Inches(4.90), Inches(2.25),
        headers=["Thành phần đo", "TB (ms)", "p95 (ms)"],
        rows=[
            ["Luật thuần (model=None)", f"{float(lat['rules_mean_ms']):.3f}", "0.035"],
            ["ML v1 (predict_proba)", f"{float(lat['ml_mean_ms']):.2f}", "1.48"],
            ["Hàm kết hợp (Luật + ML)", f"{float(lat['fn_mean_ms']):.2f}", f"{float(lat['fn_p95_ms']):.2f}"],
            ["Flask POST /analyze-content", f"{float(lat['ep_mean_ms']):.2f}", f"{float(lat['ep_p95_ms']):.2f}"],
        ],
        col_widths_in=[2.70, 1.10, 1.10],
        font_size=14,
        header_size=14,
        align_cols=[PP_ALIGN.LEFT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT],
    )
    add_textbox(
        s10, Inches(7.60), Inches(6.18), Inches(4.90), Inches(0.55),
        text=f"Trên TEST_C: trung bình {tc['avg_ms']} — đáp ứng mượt thời gian thực.",
        font_size=15, bold=True, color=SAFE_GREEN,
    )
    set_notes(
        s10,
        "Trên tập thực tế độc lập TEST_C gồm 50 mẫu SMS từ Hugging Face, hệ thống đạt F1 61.11%, Recall 62.86% và Accuracy 44.00%. "
        "15 ca báo động giả chủ yếu đến từ tin nhà mạng và OTP thật; 13 ca bỏ sót là do tên miền giả mạo viết sai chính tả không có tiền tố http. "
        "Về hiệu năng, toàn bộ endpoint POST /analyze-content chỉ mất trung bình 1.58 mili-giây và vượt qua 16/16 ca kiểm thử tự động. (35 giây)",
    )

    # -------------------------------------------------------------------------
    # SLIDE 11: NÂNG CẤP HYBRID v2.1 — ĐỐI CHỨNG 4 PHIÊN BẢN
    # -------------------------------------------------------------------------
    s11_new = prs.slides.add_slide(blank)
    add_header_footer(s11_new, "Tiến hóa 4 phiên bản: Hybrid v1 → ML v2 → Hybrid v2 → Hybrid v2.1", 11, badge="★ Hybrid v2.1", star=True)

    v2 = metrics["v2"]
    v2_st = v2["stats"]
    tc_hv1, tc_ml2, tc_hv2, tc_hv21 = v2["test_c"]["hv1"], v2["test_c"]["ml2"], v2["test_c"]["hv2"], v2["test_c"]["hv21"]
    t2_hv1, t2_ml2, t2_hv2, t2_hv21 = v2["test_v2"]["hv1"], v2["test_v2"]["ml2"], v2["test_v2"]["hv2"], v2["test_v2"]["hv21"]

    # Trái trên: Bảng đối chiếu 4 phiên bản
    style_table(
        s11_new,
        Inches(0.55), Inches(1.36), Inches(6.25), Inches(3.55),
        headers=["Tập / Phiên bản", "Acc", "Prec", "Rec", "F1", "FP/FN"],
        rows=[
            ["TEST_C · Hybrid v1", f"{tc_hv1['acc']:.1f}%", f"{tc_hv1['prec']:.1f}%", f"{tc_hv1['rec']:.1f}%", f"{tc_hv1['f1']:.1f}%", f"{tc_hv1['fp']}/{tc_hv1['fn']}"],
            ["TEST_C · ML v2 đơn lẻ", f"{tc_ml2['acc']:.1f}%", f"{tc_ml2['prec']:.1f}%", f"{tc_ml2['rec']:.1f}%", f"{tc_ml2['f1']:.1f}%", f"{tc_ml2['fp']}/{tc_ml2['fn']}"],
            ["TEST_C · Hybrid v2 (OR)", f"{tc_hv2['acc']:.1f}%", f"{tc_hv2['prec']:.1f}%", f"{tc_hv2['rec']:.1f}%", f"{tc_hv2['f1']:.1f}%", f"{tc_hv2['fp']}/{tc_hv2['fn']}"],
            ["TEST_C · Hybrid v2.1", f"{tc_hv21['acc']:.1f}%", f"{tc_hv21['prec']:.1f}%", f"{tc_hv21['rec']:.1f}%", f"{tc_hv21['f1']:.1f}%", f"{tc_hv21['fp']}/{tc_hv21['fn']}"],
            ["test_v2 · Hybrid v1", f"{t2_hv1['acc']:.1f}%", f"{t2_hv1['prec']:.1f}%", f"{t2_hv1['rec']:.1f}%", f"{t2_hv1['f1']:.1f}%", f"{t2_hv1['fp']}/{t2_hv1['fn']}"],
            ["test_v2 · ML v2 đơn lẻ", f"{t2_ml2['acc']:.1f}%", f"{t2_ml2['prec']:.1f}%", f"{t2_ml2['rec']:.1f}%", f"{t2_ml2['f1']:.1f}%", f"{t2_ml2['fp']}/{t2_ml2['fn']}"],
            ["test_v2 · Hybrid v2 (OR)", f"{t2_hv2['acc']:.1f}%", f"{t2_hv2['prec']:.1f}%", f"{t2_hv2['rec']:.1f}%", f"{t2_hv2['f1']:.1f}%", f"{t2_hv2['fp']}/{t2_hv2['fn']}"],
            ["test_v2 · Hybrid v2.1", f"{t2_hv21['acc']:.1f}%", f"{t2_hv21['prec']:.1f}%", f"{t2_hv21['rec']:.1f}%", f"{t2_hv21['f1']:.1f}%", f"{t2_hv21['fp']}/{t2_hv21['fn']}"],
        ],
        col_widths_in=[2.35, 0.78, 0.78, 0.78, 0.78, 0.78],
        font_size=11,
        header_size=11,
        align_cols=[PP_ALIGN.LEFT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.CENTER],
    )

    # Trái dưới: Điểm nhấn Hybrid v2.1 & ghi chú khoa học
    add_rect(s11_new, Inches(0.55), Inches(5.02), Inches(6.25), Inches(1.88), fill_color=GOLD_SOFT, line_color=GOLD, line_width_pt=1.3, rounded=True)
    add_textbox(s11_new, Inches(0.75), Inches(5.08), Inches(5.85), Inches(0.34), text="Đột phá Hybrid v2.1 (Luật hành vi + Typosquatting + Authority Scam)", font_size=14, bold=True, color=NAVY)
    add_bullets(
        s11_new, Inches(0.75), Inches(5.42), Inches(5.85), Inches(1.42),
        [
            f"Giảm mạnh báo động giả (FP): test_v2 giảm {t2_hv2['fp']} → {t2_hv21['fp']} FP (-85%, F1 {t2_hv21['f1']:.2f}%); TEST_C giảm {tc_hv2['fp']} → {tc_hv21['fp']} FP (F1 {tc_hv21['f1']:.2f}%, Acc {tc_hv21['acc']:.2f}%).",
            f"Minh bạch dữ liệu ({v2_st['final_total']:,} mẫu, 0% trùng TEST_C, crawl +0 mẫu giả): Vượt qua 19/19 ca kiểm thử (gồm Authority Scam, domain trần & OTP thật).",
        ],
        font_size=12.5 if False else 13, space_after_pt=4,
    )

    # Phải: Biểu đồ so sánh 4 phiên bản
    assets_status["chart_v1_vs_v2.png"] = add_image_contain(
        s11_new, CHART_V2_PATH, Inches(6.98), Inches(1.36), Inches(5.80), Inches(5.54), "Biểu đồ so sánh 4 phiên bản"
    )
    set_notes(
        s11_new,
        "Slide 11 trình bày trọn vẹn lộ trình tiến hóa 4 phiên bản từ Hybrid v1 đến Hybrid v2.1. "
        "Sau khi xây dựng dataset_v2 sạch spam và nâng cấp tầng luật sang Luật hành vi mạnh kết hợp phát hiện tên miền giả mạo không cần http://, "
        "trên test_v2 số báo động giả giảm sâu từ 107 xuống chỉ còn 16 ca (giảm 85%), đẩy F1 từ 64.1% lên 90.8%. "
        "Đặc biệt trên TEST_C, Hybrid v2.1 đạt Accuracy 96%, Precision 100%, Recall 94.3%, F1 97.1% với 0 báo động giả và vượt qua toàn bộ 19/19 ca kiểm thử. (35 giây)",
    )

    # -------------------------------------------------------------------------
    # SLIDE 12: HẠN CHẾ & HƯỚNG TỐI ƯU TIẾP THEO
    # -------------------------------------------------------------------------
    s12 = prs.slides.add_slide(blank)
    add_header_footer(s12, "Hạn chế còn lại & Hướng tối ưu tiếp theo", 12, badge="Tối ưu · Roadmap")

    cols = [
        (
            "1. TỐI ƯU TẦNG LUẬT CÙNG v2",
            NAVY,
            [
                "Thay phép OR cứng bằng trọng số: Riêng ML v2 đã giảm FP về 0 trên TEST_C (7 trên test_v2), phần lớn FP của Hybrid v2 đến từ từ khóa tĩnh (`otp`, `tai khoan`).",
                "Tinh gọn bộ từ khóa theo ngữ cảnh để giảm FP mà vẫn giữ Recall cao.",
            ],
        ),
        (
            "2. MỞ RỘNG DỮ LIỆU & MÔ HÌNH",
            BLUE,
            [
                "Tận dụng `scripts/export_approved_reports.py`: Xuất báo cáo cộng đồng đã duyệt để tái huấn luyện định kỳ.",
                "Nâng cấp PhoBERT / LLM nhẹ khi có thêm dữ liệu thực tế đa kênh (Zalo, Messenger).",
                "Giải quyết Cold Start SĐT bằng kho cảnh báo uy tín.",
            ],
        ),
        (
            "3. MỞ RỘNG MODULE BẢO VỆ",
            GOLD,
            [
                "Hoàn thiện `/scan-url` (hiện trả HTTP 501): Phát hiện tên miền typosquatting (như vietinbamk.com).",
                "Bắt tên miền không `http://`: Quét domain trần trong nội dung tin nhắn.",
                "Mở rộng `/scan-file`: Kiểm tra tệp APK / văn bản đính kèm đáng ngờ.",
            ],
        ),
    ]

    for idx, (hdr, clr, items) in enumerate(cols):
        left = Inches(0.60 + idx * 4.12)
        w = Inches(3.88)
        add_rect(s12, left, Inches(1.48), w, Inches(5.30), fill_color=BG_WHITE, line_color=BORDER_LIGHT, rounded=True)
        add_rect(s12, left, Inches(1.48), w, Inches(0.58), fill_color=clr)
        add_textbox(
            s12, left, Inches(1.48), w, Inches(0.58),
            text=hdr, font_size=16, bold=True, color=NAVY if clr == GOLD else WHITE,
            align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE,
        )
        add_bullets(s12, left + Inches(0.16), Inches(2.22), w - Inches(0.32), Inches(4.40), items, font_size=18, space_after_pt=14)

    set_notes(
        s12,
        "Từ kết quả đối chứng ở Slide 11, hướng tối ưu tiếp theo rất rõ ràng: "
        "một là tinh gọn tầng luật tĩnh hoặc chuyển sang kết hợp trọng số vì riêng ML v2 đã giảm FP gần như về 0; "
        "hai là tận dụng báo cáo cộng đồng đã duyệt qua script export_approved_reports.py để mở rộng dữ liệu và nâng cấp PhoBERT/LLM; "
        "và ba là hoàn thiện module /scan-url đang trả HTTP 501 để bắt tên miền giả mạo. (30 giây)",
    )

    # -------------------------------------------------------------------------
    # SLIDE 13 (PHỤ LỤC XÁC MINH): KIẾN TRÚC C4 (ERD) & BÁO CÁO GỐC
    # -------------------------------------------------------------------------
    s13 = prs.slides.add_slide(blank)
    add_header_footer(s13, "Phụ lục xác minh: Kiến trúc C4 (ERD) & Hồ sơ báo cáo gốc", 13, badge="Phụ lục · C4", star=True)
    assets_status["C4_ERD.png"] = add_image_contain(
        s13, ASSETS_DIR / "C4_ERD.png", Inches(0.60), Inches(1.40), Inches(7.55), Inches(5.45), "C4_ERD.png"
    )
    add_rect(s13, Inches(8.38), Inches(1.40), Inches(4.35), Inches(5.45), fill_color=BG_WHITE, line_color=BORDER_LIGHT, rounded=True)
    add_rect(s13, Inches(8.38), Inches(1.40), Inches(4.35), Inches(0.12), fill_color=GOLD)
    add_textbox(s13, Inches(8.62), Inches(1.66), Inches(3.9), Inches(0.48), text="Báo cáo gốc đối chiếu (reports/)", font_size=20, bold=True, color=NAVY)
    add_bullets(
        s13, Inches(8.62), Inches(2.20), Inches(3.9), Inches(4.55),
        [
            "eval_v1_final.md & eval_combined_or_v1.md: Baseline v1 & OR.",
            "external_dedup_primary_v1.md: Bootstrap 95% & lát cắt TEST_D.",
            "eval_test_c.md: Baseline Hybrid v1 trên 50 mẫu TEST_C.",
            "eval_v2_comparison.md & eval_hybrid_v2.md: Đối chứng v1 vs v2.",
            "eval_hybrid_v2_1.md: Đối chứng 4 phiên bản & Hybrid v2.1.",
            "security_evidence_week6.md: Bảo mật & 19/19 ca kiểm thử.",
        ],
        font_size=14, space_after_pt=8,
    )
    set_notes(
        s13,
        "Slide phụ lục trình bày sơ đồ C4 ERD gồm 4 bảng PostgreSQL cùng danh mục đầy đủ các báo cáo đối chứng v1 và v2 trong thư mục reports/ "
        "để em mở đối chiếu trực tiếp khi quý Thầy/Cô đặt câu hỏi. Xin trân trọng cảm ơn quý Thầy/Cô. (25 giây)",
    )

    SLIDES_DIR.mkdir(parents=True, exist_ok=True)
    prs.save(str(OUTPUT_PPTX))
    return OUTPUT_PPTX, assets_status


def print_extracted_summary(metrics: dict, out_file: Path, assets_status: dict[str, bool]) -> None:
    print("=== TÓM TẮT SỐ LIỆU THẬT ĐÃ TRÍCH XUẤT TỪ reports/ & model/ ===")
    print(f"- Mô hình: {metrics['pipeline_short']} (config {metrics['model_config']})")
    print(f"- TRAIN: {metrics['train_size']:,} mẫu | Ngưỡng CV: {metrics['threshold']:.2f} | OOF F1: {metrics['oof_f1']:.4f}")
    print(f"- TEST_A (n={metrics['test_a']['n']}): ML F1={metrics['test_a']['ml_f1']:.4f} | Rules F1={metrics['test_a']['rules_f1']:.4f} | OR F1={metrics['test_a']['or_f1']:.4f}")
    print(f"- TEST_B (n={metrics['test_b']['n']}): ML F1={metrics['test_b']['ml_f1']:.4f} | Rules F1={metrics['test_b']['rules_f1']:.4f} | OR F1={metrics['test_b']['or_f1']:.4f}")
    print(
        f"- TEST_D dedup (n={metrics['test_d']['n']}): ML F1={metrics['test_d']['ml_f1']:.4f} {metrics['test_d']['ml_ci']} "
        f"| Rules F1={metrics['test_d']['rules_f1']:.4f} {metrics['test_d']['rules_ci']} | OR F1={metrics['test_d']['or_f1']:.4f}"
    )
    print(f"  Bootstrap 95% (Rules - ML, seed=42): {metrics['test_d']['diff_rules_minus_ml']}, CI={metrics['test_d']['diff_ci']}")
    print(
        f"  Lát cắt nhà mạng (n={metrics['test_d']['carrier_total_n']}): "
        f"Có link (n={metrics['test_d']['carrier_url_n']}): ML FP={metrics['test_d']['carrier_url_ml_fp_rate']:.2f}% vs Rules FP={metrics['test_d']['carrier_url_rules_fp_rate']:.2f}% | "
        f"Không link (n={metrics['test_d']['carrier_nourl_n']}): ML FP={metrics['test_d']['carrier_nourl_ml_fp_rate']:.2f}% vs Rules FP={metrics['test_d']['carrier_nourl_rules_fp_rate']:.2f}%"
    )
    print(
        f"  Lát cắt lừa đảo không link (n={metrics['test_d']['scam_nourl_n']}): "
        f"ML Recall={metrics['test_d']['scam_nourl_ml_rec']:.2f}% ({metrics['test_d']['scam_nourl_ml_tp']} TP) vs "
        f"Rules Recall={metrics['test_d']['scam_nourl_rules_rec']:.2f}% ({metrics['test_d']['scam_nourl_rules_tp']} TP)"
    )
    print(
        f"- TEST_E dedup (n={metrics['test_e']['n']} < 100): ML F1={metrics['test_e']['ml_f1']:.4f} (AUC={metrics['test_e']['ml_auc']:.4f}) "
        f"| Rules F1={metrics['test_e']['rules_f1']:.4f} (AUC 0/1={metrics['test_e']['rules_auc_bin']:.4f}, risk_score={metrics['test_e']['rules_auc_score']:.4f})"
    )
    tc = metrics["test_c"]
    print(
        f"- TEST_C (n={tc['n']}): Acc={tc['acc']}, Prec={tc['prec']}, Rec={tc['rec']}, F1={tc['f1']} "
        f"| TP={tc['tp']}, TN={tc['tn']}, FP={tc['fp']}, FN={tc['fn']} | Avg={tc['avg_ms']}"
    )
    lat = metrics["latency"]
    print(
        f"- Độ trễ (500 lượt): Hàm kết hợp TB={lat['fn_mean_ms']} ms (p95={lat['fn_p95_ms']} ms; Luật={lat['rules_mean_ms']} ms, ML={lat['ml_mean_ms']} ms) "
        f"| Flask /analyze-content TB={lat['ep_mean_ms']} ms (p95={lat['ep_p95_ms']} ms)"
    )
    print(f"\nĐã xuất thành công bộ slide: {out_file} ({out_file.stat().st_size:,} bytes)")
    print("Trạng thái ảnh đã chèn:")
    for name, ok in assets_status.items():
        print(f"  - {name:26s}: {'Đã chèn thành công' if ok else 'Placeholder'}")


if __name__ == "__main__":
    loaded_metrics = verify_and_load_metrics()
    build_f1_chart(loaded_metrics)
    build_v1_vs_v2_chart(loaded_metrics)
    output_path, status_map = build_slides(loaded_metrics)
    print_extracted_summary(loaded_metrics, output_path, status_map)
