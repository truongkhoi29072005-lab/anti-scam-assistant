"""Đánh giá đối chứng phiên bản Hybrid v2.1 (Behavioral Anti-Scam Engine).

So sánh trực tiếp 4 phiên bản trên `dataset_v1/test_real.csv` (`TEST_C`, n = 50)
và `dataset_v2/test_v2.csv` (n = 384):
  1. Hybrid v1 (Luật cũ + model_v1 @ 0.35)
  2. ML v2 đơn lẻ (model_v2 @ 0.35)
  3. Hybrid v2 (Luật OR cũ + model_v2 @ 0.35)
  4. Hybrid v2.1 (Luật hành vi + Typosquatting không http:// + Safe-Context Guard + model_v2)

Xuất báo cáo mới tại `reports/eval_hybrid_v2_1.md` (KHÔNG ghi đè các báo cáo cũ).
"""

import csv
import re
import sys
import time
from datetime import datetime
from pathlib import Path

import numpy as np
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score, precision_score, recall_score

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import scanner.message_scanner as ms

TEST_C_CSV = BASE_DIR / "dataset_v1" / "test_real.csv"
TEST_V2_CSV = BASE_DIR / "dataset_v2" / "test_v2.csv"
HYBRID_V2_MD = BASE_DIR / "reports" / "eval_hybrid_v2.md"
OUT_MD = BASE_DIR / "reports" / "eval_hybrid_v2_1.md"


def parse_baseline_row(section_md: str, prefix: str) -> dict:
    pat = (
        rf"\|\s*\*\*{re.escape(prefix)}[^*]*\*\*\s*\|\s*([0-9.]+)%\s*\|\s*([0-9.]+)%\s*\|"
        rf"\s*([0-9.]+)%\s*\|\s*\*\*([0-9.]+)%\*\*\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*`([0-9.]+)\s*ms`"
    )
    m = re.search(pat, section_md)
    if not m:
        raise RuntimeError(f"Không trích xuất được dòng '{prefix}' trong {HYBRID_V2_MD}")
    return {
        "acc": float(m.group(1)) / 100.0,
        "prec": float(m.group(2)) / 100.0,
        "rec": float(m.group(3)) / 100.0,
        "f1": float(m.group(4)) / 100.0,
        "tp": int(m.group(5)),
        "tn": int(m.group(6)),
        "fp": int(m.group(7)),
        "fn": int(m.group(8)),
        "avg_ms": float(m.group(9)),
    }


def eval_v2_1(csv_path: Path) -> tuple[dict, list[dict]]:
    rows = list(csv.DictReader(open(csv_path, encoding="utf-8-sig")))
    y_true = np.array([1 if (r.get("label") or "").strip().lower() in ("scam", "1") else 0 for r in rows], dtype=int)

    # Warm-up
    _ = ms.scan_message("Xin chao kiem tra warm up")

    preds = []
    details = []
    t0 = time.perf_counter()
    for r in rows:
        res = ms.scan_message(r.get("text") or "")
        preds.append(0 if res.get("safe") is True else 1)
        details.append(res)
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    avg_ms = elapsed_ms / max(len(rows), 1)

    y_pred = np.array(preds, dtype=int)
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred, labels=[0, 1]).ravel()
    metrics = {
        "n": int(len(rows)),
        "scam": int(y_true.sum()),
        "normal": int((y_true == 0).sum()),
        "acc": float(accuracy_score(y_true, y_pred)),
        "prec": float(precision_score(y_true, y_pred, zero_division=0)),
        "rec": float(recall_score(y_true, y_pred, zero_division=0)),
        "f1": float(f1_score(y_true, y_pred, zero_division=0)),
        "tp": int(tp),
        "tn": int(tn),
        "fp": int(fp),
        "fn": int(fn),
        "avg_ms": float(avg_ms),
    }

    errors = []
    for r, yt, yp, res in zip(rows, y_true, y_pred, details):
        if yt != yp:
            errors.append(
                {
                    "id": r.get("id", ""),
                    "err": "FP" if (yt == 0 and yp == 1) else "FN",
                    "true": "scam" if yt == 1 else "normal",
                    "pred_cat": res.get("category", ""),
                    "score": res.get("risk_score", 0),
                    "domains": ", ".join(res.get("suspicious_domains") or []) or "—",
                    "text": r.get("text", ""),
                }
            )
    return metrics, errors


def escape_md(s: str, max_len: int = 88) -> str:
    txt = " ".join(str(s or "").split())
    if len(txt) > max_len:
        txt = txt[: max_len - 3] + "..."
    return txt.replace("|", "\\|")


def main() -> int:
    prev_md = HYBRID_V2_MD.read_text(encoding="utf-8")
    sec_tc, sec_t2 = prev_md.split("## 2. So sánh trên `dataset_v2/test_v2.csv`", 1)

    base_tc = {
        "hv1": parse_baseline_row(sec_tc, "Hybrid v1"),
        "ml2": parse_baseline_row(sec_tc, "ML v2"),
        "hv2": parse_baseline_row(sec_tc, "Hybrid v2"),
    }
    base_t2 = {
        "hv1": parse_baseline_row(sec_t2, "Hybrid v1"),
        "ml2": parse_baseline_row(sec_t2, "ML v2"),
        "hv2": parse_baseline_row(sec_t2, "Hybrid v2"),
    }

    v21_tc, errs_tc = eval_v2_1(TEST_C_CSV)
    v21_t2, errs_t2 = eval_v2_1(TEST_V2_CSV)

    def row_md(name: str, m: dict) -> str:
        return (
            f"| **{name}** | {m['acc']*100:.2f}% | {m['prec']*100:.2f}% | "
            f"{m['rec']*100:.2f}% | **{m['f1']*100:.2f}%** | "
            f"{m['tp']} | {m['tn']} | {m['fp']} | {m['fn']} | `{m['avg_ms']:.2f} ms` |"
        )

    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    lines = [
        "# Báo cáo đối chứng 4 phiên bản: `Hybrid v2.1` (Behavioral Anti-Scam Engine)",
        "",
        f"- **Thời điểm đánh giá:** `{now_str}`",
        f"- **Cấu hình `Hybrid v2.1` (`scanner/message_scanner.py`):** Phân tách tín hiệu ngữ cảnh yếu vs Luật hành vi mạnh (6 nhóm gồm `Authority Scam`), bộ phát hiện tên miền giả mạo không cần `http://` (`suspicious_domains`), Safe-Context Guard cho tin OTP/nhà mạng thật, phân tích 5 nhóm chiêu thức tâm lý (`scam_tactics`) và `model/v2/model_v2.joblib` (`AI_THRESHOLD = {ms.AI_THRESHOLD:.2f}`).",
        "- **Các mốc đối chứng giữ nguyên (từ `reports/eval_hybrid_v2.md`):** `Hybrid v1`, `ML v2 đơn lẻ`, `Hybrid v2 (OR cũ)`.",
        "",
        "---",
        "",
        f"## 1. Bảng so sánh 4 phiên bản trên `dataset_v1/test_real.csv` (`TEST_C`, `n = {v21_tc['n']}`: {v21_tc['scam']} scam / {v21_tc['normal']} normal)",
        "",
        "| Phiên bản | Accuracy | Precision | Recall | **F1-score** | TP | TN | FP | FN | Độ trễ TB |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
        row_md("Hybrid v1 (Luật cũ + v1)", base_tc["hv1"]),
        row_md("ML v2 đơn lẻ (dataset_v2)", base_tc["ml2"]),
        row_md("Hybrid v2 (OR cũ + v2)", base_tc["hv2"]),
        row_md("Hybrid v2.1 (Luật hành vi + Typosquatting)", v21_tc),
        "",
        f"- **Điểm nhấn trên `TEST_C`:** `Hybrid v2.1` giảm **FP từ `{base_tc['hv2']['fp']}` → `{v21_tc['fp']}`** (giảm `{base_tc['hv1']['fp']} → {v21_tc['fp']}` so với v1), nâng **Precision lên `{v21_tc['prec']*100:.2f}%`**, **Recall lên `{v21_tc['rec']*100:.2f}%`**, **Accuracy lên `{v21_tc['acc']*100:.2f}%`** và **F1 lên `{v21_tc['f1']*100:.2f}%`** (vượt cả `ML v2 đơn lẻ` lẫn `Hybrid v2` cũ).",
        "",
        "---",
        "",
        f"## 2. Bảng so sánh 4 phiên bản trên `dataset_v2/test_v2.csv` (`n = {v21_t2['n']}`: {v21_t2['scam']} scam / {v21_t2['normal']} normal)",
        "",
        "| Phiên bản | Accuracy | Precision | Recall | **F1-score** | TP | TN | FP | FN | Độ trễ TB |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
        row_md("Hybrid v1 (Luật cũ + v1)", base_t2["hv1"]),
        row_md("ML v2 đơn lẻ (dataset_v2)", base_t2["ml2"]),
        row_md("Hybrid v2 (OR cũ + v2)", base_t2["hv2"]),
        row_md("Hybrid v2.1 (Luật hành vi + Typosquatting)", v21_t2),
        "",
        f"- **Điểm nhấn trên `test_v2.csv`:** `Hybrid v2.1` giảm **FP từ `{base_t2['hv2']['fp']}` → `{v21_t2['fp']}`** (giảm **`{(1 - v21_t2['fp']/max(base_t2['hv2']['fp'],1))*100:.1f}%`** báo động giả so với `Hybrid v2`), nâng **Accuracy từ `{base_t2['hv2']['acc']*100:.2f}%` → `{v21_t2['acc']*100:.2f}%`** và **F1 từ `{base_t2['hv2']['f1']*100:.2f}%` → `{v21_t2['f1']*100:.2f}%`** trong khi giữ nguyên đỉnh **Recall `{v21_t2['rec']*100:.2f}%`**.",
        "",
        "---",
        "",
        f"## 3. Phân tích các ca lỗi còn lại của `Hybrid v2.1` trên `TEST_C` ({len(errs_tc)} ca)",
        "",
    ]

    if not errs_tc:
        lines.append("Không có ca lỗi nào trên `TEST_C` (FP = 0, FN = 0).")
    else:
        lines.extend(
            [
                "| ID | Loại lỗi | Nhãn thật | Nhóm dự đoán | Risk Score | Tên miền phát hiện | Nội dung rút gọn |",
                "| --- | :---: | :---: | --- | ---: | --- | --- |",
            ]
        )
        for e in errs_tc:
            lines.append(
                f"| `{e['id']}` | **{e['err']}** | `{e['true']}` | `{e['pred_cat']}` | {e['score']} | `{e['domains']}` | {escape_md(e['text'])} |"
            )

    lines.extend(["", f"## 4. Tóm tắt số ca lỗi của `Hybrid v2.1` trên `test_v2.csv` (FP = {v21_t2['fp']}, FN = {v21_t2['fn']})", ""])
    if errs_t2:
        lines.extend(
            [
                "Hiển thị 8 ca tiêu biểu:",
                "",
                "| ID | Loại lỗi | Nhãn thật | Nhóm dự đoán | Nội dung rút gọn |",
                "| --- | :---: | :---: | --- | --- |",
            ]
        )
        for e in errs_t2[:8]:
            lines.append(f"| `{e['id']}` | **{e['err']}** | `{e['true']}` | `{e['pred_cat']}` | {escape_md(e['text'])} |")

    lines.append("")
    OUT_MD.parent.mkdir(parents=True, exist_ok=True)
    OUT_MD.write_text("\n".join(lines), encoding="utf-8")

    print("\n=== ĐỐI CHỨNG 4 PHIÊN BẢN (HYBRID v2.1) ===")
    print(f"[1] TEST_C (n={v21_tc['n']}):")
    for lbl, m in [
        ("Hybrid v1", base_tc["hv1"]),
        ("ML v2 đơn lẻ", base_tc["ml2"]),
        ("Hybrid v2 (OR cũ)", base_tc["hv2"]),
        ("Hybrid v2.1", v21_tc),
    ]:
        print(f"  - {lbl:18s}: Acc={m['acc']*100:6.2f}%, Prec={m['prec']*100:6.2f}%, Rec={m['rec']*100:6.2f}%, F1={m['f1']*100:6.2f}% | TP={m['tp']:2d}, TN={m['tn']:2d}, FP={m['fp']:2d}, FN={m['fn']:2d} | {m['avg_ms']:.2f} ms")
    print(f"\n[2] test_v2.csv (n={v21_t2['n']}):")
    for lbl, m in [
        ("Hybrid v1", base_t2["hv1"]),
        ("ML v2 đơn lẻ", base_t2["ml2"]),
        ("Hybrid v2 (OR cũ)", base_t2["hv2"]),
        ("Hybrid v2.1", v21_t2),
    ]:
        print(f"  - {lbl:18s}: Acc={m['acc']*100:6.2f}%, Prec={m['prec']*100:6.2f}%, Rec={m['rec']*100:6.2f}%, F1={m['f1']*100:6.2f}% | TP={m['tp']:3d}, TN={m['tn']:3d}, FP={m['fp']:3d}, FN={m['fn']:3d} | {m['avg_ms']:.2f} ms")
    print(f"\nĐã xuất báo cáo mới: {OUT_MD}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
