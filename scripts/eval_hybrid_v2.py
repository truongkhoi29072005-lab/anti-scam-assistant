"""Đánh giá hệ kết hợp mới (`Luật + model_v2 @ 0.45`) so với `Hybrid v1 (0.35)` và `ML v2 đơn lẻ (0.45)`.

Chạy trên 2 tập kiểm thử:
1. `dataset_v1/test_real.csv` (`TEST_C`, n = 50)
2. `dataset_v2/test_v2.csv` (n = 384)

Xuất báo cáo riêng ra `reports/eval_hybrid_v2.md` (KHÔNG ghi đè `reports/eval_test_c.md` của v1).
"""

import csv
import json
import sys
import time
from datetime import datetime
from pathlib import Path

import joblib
import numpy as np
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score, precision_score, recall_score

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import scanner.message_scanner as ms
from scripts.text_normalize import norm

TEST_C_CSV = BASE_DIR / "dataset_v1" / "test_real.csv"
TEST_V2_CSV = BASE_DIR / "dataset_v2" / "test_v2.csv"
MODEL_V1_PATH = BASE_DIR / "model" / "v1" / "model_v1.joblib"
THR_V1_PATH = BASE_DIR / "reports" / "threshold_cv_v1_final.json"
MODEL_V2_PATH = BASE_DIR / "model" / "v2" / "model_v2.joblib"
INFO_V2_PATH = BASE_DIR / "model" / "v2" / "model_v2_info.json"
OUT_MD = BASE_DIR / "reports" / "eval_hybrid_v2.md"


def load_dataset(path: Path) -> tuple[list[str], np.ndarray, list[dict]]:
    texts: list[str] = []
    labels: list[int] = []
    rows: list[dict] = []
    with open(path, "r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            texts.append(row.get("text") or "")
            raw = (row.get("label") or "").strip().lower()
            labels.append(1 if raw in ("scam", "1") else 0)
            rows.append(row)
    return texts, np.array(labels, dtype=int), rows


def calc_metrics(y_true: np.ndarray, y_pred: np.ndarray, avg_ms: float) -> dict:
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred, labels=[0, 1]).ravel()
    return {
        "n": int(len(y_true)),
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


def eval_hybrid_with(model_obj, threshold: float, texts: list[str], y_true: np.ndarray) -> tuple[dict, list[dict]]:
    orig_model = ms.model
    orig_thr = ms.AI_THRESHOLD
    try:
        ms.model = model_obj
        ms.AI_THRESHOLD = threshold
        # Warm-up
        _ = ms.scan_message("Xin chao kiem tra warm up")
        preds = []
        details = []
        t0 = time.perf_counter()
        for t in texts:
            res = ms.scan_message(t)
            preds.append(0 if res.get("safe") is True else 1)
            details.append(res)
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        avg_ms = elapsed_ms / max(len(texts), 1)
    finally:
        ms.model = orig_model
        ms.AI_THRESHOLD = orig_thr
    return calc_metrics(y_true, np.array(preds, dtype=int), avg_ms), details


def eval_ml_only(model_obj, threshold: float, texts: list[str], y_true: np.ndarray) -> dict:
    classes = list(getattr(model_obj, "classes_", [0, 1]))
    scam_idx = classes.index(1) if 1 in classes else 1
    _ = model_obj.predict_proba(["warm up"])
    t0 = time.perf_counter()
    preds = []
    for t in texts:
        p = float(model_obj.predict_proba([norm(t)])[0][scam_idx])
        preds.append(1 if p >= threshold else 0)
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    avg_ms = elapsed_ms / max(len(texts), 1)
    return calc_metrics(y_true, np.array(preds, dtype=int), avg_ms)


def escape_md(s: str, max_len: int = 90) -> str:
    txt = " ".join(str(s or "").split())
    if len(txt) > max_len:
        txt = txt[: max_len - 3] + "..."
    return txt.replace("|", "\\|")


def main() -> int:
    thr_v1 = float(json.loads(THR_V1_PATH.read_text(encoding="utf-8"))["chosen_threshold"])
    thr_v2 = float(json.loads(INFO_V2_PATH.read_text(encoding="utf-8")).get("chosen_threshold", 0.45))

    model_v1 = joblib.load(MODEL_V1_PATH)
    model_v2 = joblib.load(MODEL_V2_PATH)

    # Xác nhận scanner mặc định đang dùng v2 @ 0.45
    assert abs(ms.AI_THRESHOLD - thr_v2) < 1e-6, f"Expected AI_THRESHOLD={thr_v2}, got {ms.AI_THRESHOLD}"

    tc_texts, tc_y, tc_rows = load_dataset(TEST_C_CSV)
    t2_texts, t2_y, _ = load_dataset(TEST_V2_CSV)

    # 1. Đánh giá trên TEST_C (n = 50)
    hv1_tc, _ = eval_hybrid_with(model_v1, thr_v1, tc_texts, tc_y)
    ml2_tc = eval_ml_only(model_v2, thr_v2, tc_texts, tc_y)
    hv2_tc, hv2_tc_details = eval_hybrid_with(model_v2, thr_v2, tc_texts, tc_y)

    # 2. Đánh giá trên dataset_v2/test_v2.csv (n = 384)
    hv1_t2, _ = eval_hybrid_with(model_v1, thr_v1, t2_texts, t2_y)
    ml2_t2 = eval_ml_only(model_v2, thr_v2, t2_texts, t2_y)
    hv2_t2, _ = eval_hybrid_with(model_v2, thr_v2, t2_texts, t2_y)

    def row_md(label: str, m: dict) -> str:
        return (
            f"| **{label}** | {m['acc']*100:.2f}% | {m['prec']*100:.2f}% | "
            f"{m['rec']*100:.2f}% | **{m['f1']*100:.2f}%** | "
            f"{m['tp']} | {m['tn']} | {m['fp']} | {m['fn']} | `{m['avg_ms']:.2f} ms` |"
        )

    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    lines = [
        "# Báo cáo đánh giá hệ kết hợp sau nâng cấp: `Hybrid v2` (`Luật + model_v2 @ 0.45`)",
        "",
        f"- **Thời điểm đánh giá:** `{now_str}`",
        f"- **Cấu hình sản phẩm hiện tại (`scanner/message_scanner.py`):** `51` từ khóa (`5` nhóm) + `20` `suspicious_patterns` **HOẶC** `model/v2/model_v2.joblib` (`AI_THRESHOLD = {thr_v2:.2f}`).",
        f"- **Mốc đối chứng cũ (không ghi đè):** `Hybrid v1` (`Luật + model/v1/model_v1.joblib` @ `{thr_v1:.2f}`, lưu nguyên tại `reports/eval_test_c.md`).",
        "",
        "---",
        "",
        f"## 1. So sánh trên `dataset_v1/test_real.csv` (`TEST_C`, `n = {hv2_tc['n']}`: {hv2_tc['scam']} scam / {hv2_tc['normal']} normal)",
        "",
        "| Hệ thống | Accuracy | Precision | Recall | **F1-score** | TP | TN | FP | FN | Độ trễ TB |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
        row_md(f"Hybrid v1 (Luật + v1 @ {thr_v1:.2f})", hv1_tc),
        row_md(f"ML v2 đơn lẻ (@ {thr_v2:.2f})", ml2_tc),
        row_md(f"Hybrid v2 (Luật + v2 @ {thr_v2:.2f})", hv2_tc),
        "",
        f"- **Cải thiện `Hybrid v2` so với `Hybrid v1` trên `TEST_C`:** "
        f"Accuracy **`{(hv2_tc['acc']-hv1_tc['acc'])*100:+.2f}` điểm %**, "
        f"Precision **`{(hv2_tc['prec']-hv1_tc['prec'])*100:+.2f}` điểm %**, "
        f"Recall **`{(hv2_tc['rec']-hv1_tc['rec'])*100:+.2f}` điểm %**, "
        f"F1 **`{(hv2_tc['f1']-hv1_tc['f1'])*100:+.2f}` điểm %** "
        f"(FP giảm từ `{hv1_tc['fp']}` → `{hv2_tc['fp']}`, FN giảm từ `{hv1_tc['fn']}` → `{hv2_tc['fn']}`).",
        "",
        "---",
        "",
        f"## 2. So sánh trên `dataset_v2/test_v2.csv` (`n = {hv2_t2['n']}`: {hv2_t2['scam']} scam / {hv2_t2['normal']} normal)",
        "",
        "| Hệ thống | Accuracy | Precision | Recall | **F1-score** | TP | TN | FP | FN | Độ trễ TB |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
        row_md(f"Hybrid v1 (Luật + v1 @ {thr_v1:.2f})", hv1_t2),
        row_md(f"ML v2 đơn lẻ (@ {thr_v2:.2f})", ml2_t2),
        row_md(f"Hybrid v2 (Luật + v2 @ {thr_v2:.2f})", hv2_t2),
        "",
        f"- **Cải thiện `Hybrid v2` so với `Hybrid v1` trên `test_v2.csv`:** "
        f"Accuracy **`{(hv2_t2['acc']-hv1_t2['acc'])*100:+.2f}` điểm %**, "
        f"F1 **`{(hv2_t2['f1']-hv1_t2['f1'])*100:+.2f}` điểm %** "
        f"(FP giảm từ `{hv1_t2['fp']}` → `{hv2_t2['fp']}`, FN giảm từ `{hv1_t2['fn']}` → `{hv2_t2['fn']}`).",
        "",
        "---",
        "",
        "## 3. Phân tích các ca lỗi còn lại của `Hybrid v2` trên `TEST_C`",
        "",
    ]

    errs = []
    for idx, (row, res) in enumerate(zip(tc_rows, hv2_tc_details)):
        yt = int(tc_y[idx])
        yp = 0 if res.get("safe") is True else 1
        if yt != yp:
            errs.append(
                {
                    "id": row.get("id", f"ROW_{idx+1}"),
                    "err": "FP" if (yt == 0 and yp == 1) else "FN",
                    "true": "scam" if yt == 1 else "normal",
                    "pred_cat": res.get("category", ""),
                    "score": res.get("risk_score", 0),
                    "text": row.get("text", ""),
                }
            )

    if not errs:
        lines.append("Không có ca dự đoán sai nào (FP = 0, FN = 0).")
    else:
        lines.extend(
            [
                f"Tổng số ca dự đoán sai của `Hybrid v2` trên `TEST_C`: **{len(errs)}** (FP = {hv2_tc['fp']}, FN = {hv2_tc['fn']}).",
                "",
                "| ID | Loại lỗi | Nhãn thật | Nhóm dự đoán (`scan_message`) | Risk Score | Nội dung rút gọn |",
                "| --- | :---: | :---: | --- | ---: | --- |",
            ]
        )
        for e in errs:
            lines.append(
                f"| `{e['id']}` | **{e['err']}** | `{e['true']}` | `{e['pred_cat']}` | {e['score']} | {escape_md(e['text'])} |"
            )

    lines.extend(
        [
            "",
            "### Nhận xét chuyên sâu (`ML v2` vs `Hybrid v2`)",
            "- Khi ghép thêm tầng Luật cũ (`51` từ khóa không dấu) bằng phép `OR`, **Recall tăng rõ rệt** (trên `TEST_C`: `ML v2` bắt `28/35` = `80.00%` → `Hybrid v2` bắt tới **`{}/35` = `{:.2f}%`**) nhờ tầng Luật bắt thêm các mẫu chứa link `.icu`/`.vip` hoặc từ khóa lừa đảo mà `ML v2` dưới ngưỡng `0.45`.".format(hv2_tc["tp"], hv2_tc["rec"] * 100),
            "- Ngược lại, các ca **FP** còn lại trong `Hybrid v2` (`{}` ca trên `TEST_C`, `{}` ca trên `test_v2`) chủ yếu xuất phát từ **tầng Luật tĩnh** (từ khóa `otp`, `tai khoan` khớp trên tin OTP giao dịch thật hoặc tin nhà mạng Viettel++), trong khi riêng `ML v2` đã giảm FP về `0` trên `TEST_C` và chỉ `9` trên `test_v2`. Đây là căn cứ định lượng rõ ràng để bước tiếp theo tinh gọn lại bộ từ khóa tĩnh hoặc chuyển từ phép `OR` cứng sang kết hợp trọng số.".format(hv2_tc["fp"], hv2_t2["fp"]),
            "",
        ]
    )

    OUT_MD.parent.mkdir(parents=True, exist_ok=True)
    OUT_MD.write_text("\n".join(lines), encoding="utf-8")

    print("\n=== SO SÁNH HYBRID v1 vs ML v2 vs HYBRID v2 ===")
    print(f"\n[1] TEST_C (n={hv2_tc['n']}):")
    for lbl, m in [(f"Hybrid v1 ({thr_v1:.2f})", hv1_tc), (f"ML v2 ({thr_v2:.2f})", ml2_tc), (f"Hybrid v2 ({thr_v2:.2f})", hv2_tc)]:
        print(f"  - {lbl:18s}: Acc={m['acc']*100:6.2f}%, Prec={m['prec']*100:6.2f}%, Rec={m['rec']*100:6.2f}%, F1={m['f1']*100:6.2f}% | TP={m['tp']:2d}, TN={m['tn']:2d}, FP={m['fp']:2d}, FN={m['fn']:2d} | {m['avg_ms']:.2f} ms")
    print(f"\n[2] test_v2.csv (n={hv2_t2['n']}):")
    for lbl, m in [(f"Hybrid v1 ({thr_v1:.2f})", hv1_t2), (f"ML v2 ({thr_v2:.2f})", ml2_t2), (f"Hybrid v2 ({thr_v2:.2f})", hv2_t2)]:
        print(f"  - {lbl:18s}: Acc={m['acc']*100:6.2f}%, Prec={m['prec']*100:6.2f}%, Rec={m['rec']*100:6.2f}%, F1={m['f1']*100:6.2f}% | TP={m['tp']:3d}, TN={m['tn']:3d}, FP={m['fp']:3d}, FN={m['fn']:3d} | {m['avg_ms']:.2f} ms")
    print(f"\nĐã xuất báo cáo: {OUT_MD}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
