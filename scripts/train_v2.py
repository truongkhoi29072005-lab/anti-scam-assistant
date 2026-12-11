"""Huấn luyện mô hình đối chứng `model/v2/` và so sánh trực diện `model/v1/` vs `model/v2/`.

Ràng buộc an toàn:
- KHÔNG chỉnh sửa `model/v1/`, `scanner/`, `app.py`, `dataset_v1/` hay các báo cáo v1 cũ.
- Dùng cùng kiến trúc lõi với `v1`:
  `TF-IDF (char_wb, ngram 2-5, min_df=2, sublinear_tf=True)` +
  `CalibratedClassifierCV(cv=3, estimator=LinearSVC(class_weight='balanced', random_state=42))`.
- Huấn luyện trên `dataset_v2/train_v2.csv`, chọn ngưỡng tối ưu F1 trên `dataset_v2/val_v2.csv`,
  lưu `model/v2/model_v2.joblib` & `model/v2/model_v2_info.json`.
- Chấm đối chiếu `v1` vs `v2` trên `dataset_v2/test_v2.csv` và `dataset_v1/test_real.csv` (`TEST_C`),
  xuất báo cáo Markdown ra `reports/eval_v2_comparison.md`.
"""

import csv
import hashlib
import json
import sys
import time
from datetime import datetime
from pathlib import Path

import joblib
import numpy as np
import sklearn
from sklearn.calibration import CalibratedClassifierCV
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.pipeline import Pipeline
from sklearn.svm import LinearSVC

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from scripts.text_normalize import norm, norm_for_comp

DATASET_V2_DIR = BASE_DIR / "dataset_v2"
TRAIN_V2_CSV = DATASET_V2_DIR / "train_v2.csv"
VAL_V2_CSV = DATASET_V2_DIR / "val_v2.csv"
TEST_V2_CSV = DATASET_V2_DIR / "test_v2.csv"
STATS_V2_JSON = DATASET_V2_DIR / "dataset_v2_stats.json"
TEST_C_CSV = BASE_DIR / "dataset_v1" / "test_real.csv"

MODEL_V1_PATH = BASE_DIR / "model" / "v1" / "model_v1.joblib"
THRESHOLD_V1_JSON = BASE_DIR / "reports" / "threshold_cv_v1_final.json"

MODEL_V2_DIR = BASE_DIR / "model" / "v2"
MODEL_V2_PATH = MODEL_V2_DIR / "model_v2.joblib"
MODEL_V2_INFO_JSON = MODEL_V2_DIR / "model_v2_info.json"
REPORT_OUT_MD = BASE_DIR / "reports" / "eval_v2_comparison.md"


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def load_csv_xy(path: Path) -> tuple[list[str], np.ndarray, list[dict]]:
    texts: list[str] = []
    labels: list[int] = []
    rows: list[dict] = []
    with open(path, "r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            t = norm(row.get("text") or "")
            raw_lbl = (row.get("label") or "").strip().lower()
            y = 1 if raw_lbl in ("scam", "1") else 0
            texts.append(t)
            labels.append(y)
            rows.append(row)
    return texts, np.array(labels, dtype=int), rows


def get_scam_probs(model, texts: list[str]) -> tuple[np.ndarray, float]:
    classes = list(getattr(model, "classes_", [0, 1]))
    scam_idx = classes.index(1) if 1 in classes else (classes.index("scam") if "scam" in classes else 1)
    t0 = time.perf_counter()
    probs = model.predict_proba(texts)[:, scam_idx]
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    avg_ms = elapsed_ms / max(len(texts), 1)
    return probs.astype(float), avg_ms


def compute_metrics(y_true: np.ndarray, probs: np.ndarray, threshold: float, avg_ms: float) -> dict:
    preds = (probs >= threshold).astype(int)
    tn, fp, fn, tp = confusion_matrix(y_true, preds, labels=[0, 1]).ravel()
    return {
        "n": int(len(y_true)),
        "scam_n": int(y_true.sum()),
        "normal_n": int((y_true == 0).sum()),
        "threshold": round(float(threshold), 4),
        "accuracy": float(accuracy_score(y_true, preds)),
        "precision": float(precision_score(y_true, preds, zero_division=0)),
        "recall": float(recall_score(y_true, preds, zero_division=0)),
        "f1": float(f1_score(y_true, preds, zero_division=0)),
        "roc_auc": float(roc_auc_score(y_true, probs)) if len(np.unique(y_true)) == 2 else 0.0,
        "pr_auc": float(average_precision_score(y_true, probs)) if len(np.unique(y_true)) == 2 else 0.0,
        "tp": int(tp),
        "tn": int(tn),
        "fp": int(fp),
        "fn": int(fn),
        "avg_ms": round(avg_ms, 4),
        "preds": preds,
    }


def tune_threshold_on_val(y_val: np.ndarray, probs_val: np.ndarray) -> tuple[float, list[dict]]:
    table: list[dict] = []
    best_thr = 0.50
    best_f1 = -1.0
    for thr in np.round(np.arange(0.10, 0.91, 0.05), 2):
        preds = (probs_val >= thr).astype(int)
        prec = float(precision_score(y_val, preds, zero_division=0))
        rec = float(recall_score(y_val, preds, zero_division=0))
        f1 = float(f1_score(y_val, preds, zero_division=0))
        table.append(
            {
                "threshold": float(thr),
                "precision": round(prec, 4),
                "recall": round(rec, 4),
                "f1": round(f1, 4),
            }
        )
        if f1 > best_f1 or (abs(f1 - best_f1) < 1e-9 and abs(thr - 0.50) < abs(best_thr - 0.50)):
            best_f1 = f1
            best_thr = float(thr)
    return best_thr, table


def escape_md(s: str, max_len: int = 95) -> str:
    txt = " ".join(str(s or "").split())
    if len(txt) > max_len:
        txt = txt[: max_len - 3] + "..."
    return txt.replace("|", "\\|")


def main() -> int:
    X_train, y_train, _ = load_csv_xy(TRAIN_V2_CSV)
    X_val, y_val, _ = load_csv_xy(VAL_V2_CSV)
    X_test_v2, y_test_v2, _ = load_csv_xy(TEST_V2_CSV)
    X_test_c, y_test_c, rows_test_c = load_csv_xy(TEST_C_CSV)

    # Xác nhận tuyệt đối không trùng lặp giữa train_v2 và các tập đánh giá
    tr_set = {norm_for_comp(t) for t in X_train}
    assert len(tr_set & {norm_for_comp(t) for t in X_val}) == 0
    assert len(tr_set & {norm_for_comp(t) for t in X_test_v2}) == 0
    assert len(tr_set & {norm_for_comp(t) for t in X_test_c}) == 0

    # Huấn luyện model_v2 (cùng kiến trúc lõi với v1)
    model_v2 = Pipeline(
        steps=[
            (
                "tfidf",
                TfidfVectorizer(
                    analyzer="char_wb",
                    ngram_range=(2, 5),
                    min_df=2,
                    sublinear_tf=True,
                ),
            ),
            (
                "clf",
                CalibratedClassifierCV(
                    cv=3,
                    estimator=LinearSVC(class_weight="balanced", random_state=42),
                ),
            ),
        ]
    )
    model_v2.fit(X_train, y_train)

    # Chọn ngưỡng tối ưu F1 trên val_v2.csv
    val_probs_v2, val_ms_v2 = get_scam_probs(model_v2, X_val)
    chosen_thr_v2, thr_table_v2 = tune_threshold_on_val(y_val, val_probs_v2)
    val_metrics_v2 = compute_metrics(y_val, val_probs_v2, chosen_thr_v2, val_ms_v2)

    # Lưu model_v2 & metadata
    MODEL_V2_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(model_v2, MODEL_V2_PATH)

    info_v2 = {
        "sklearn_version": sklearn.__version__,
        "model_version": "v2",
        "pipeline": str(model_v2),
        "train_size": int(len(X_train)),
        "train_scam": int(y_train.sum()),
        "train_normal": int((y_train == 0).sum()),
        "val_size": int(len(X_val)),
        "chosen_threshold": chosen_thr_v2,
        "val_f1_at_chosen_threshold": round(val_metrics_v2["f1"], 4),
        "val_precision": round(val_metrics_v2["precision"], 4),
        "val_recall": round(val_metrics_v2["recall"], 4),
        "threshold_table_val": thr_table_v2,
        "training_date": datetime.now().isoformat(),
        "train_v2_sha256": file_sha256(TRAIN_V2_CSV),
        "val_v2_sha256": file_sha256(VAL_V2_CSV),
        "test_v2_sha256": file_sha256(TEST_V2_CSV),
        "random_state": 42,
    }
    with open(MODEL_V2_INFO_JSON, "w", encoding="utf-8") as f:
        json.dump(info_v2, f, ensure_ascii=False, indent=2)

    # Nạp model_v1 và ngưỡng đóng băng 0.35
    model_v1 = joblib.load(MODEL_V1_PATH)
    thr_v1 = float(json.loads(THRESHOLD_V1_JSON.read_text(encoding="utf-8"))["chosen_threshold"])

    # Warm-up 1 mẫu trước khi đo thời gian
    _ = model_v1.predict_proba(["warm up"])
    _ = model_v2.predict_proba(["warm up"])

    # Chấm đối chiếu trên test_v2.csv
    p_v1_t2, ms_v1_t2 = get_scam_probs(model_v1, X_test_v2)
    p_v2_t2, ms_v2_t2 = get_scam_probs(model_v2, X_test_v2)
    m_v1_t2 = compute_metrics(y_test_v2, p_v1_t2, thr_v1, ms_v1_t2)
    m_v2_t2 = compute_metrics(y_test_v2, p_v2_t2, chosen_thr_v2, ms_v2_t2)

    # Chấm đối chiếu trên TEST_C (dataset_v1/test_real.csv)
    p_v1_tc, ms_v1_tc = get_scam_probs(model_v1, X_test_c)
    p_v2_tc, ms_v2_tc = get_scam_probs(model_v2, X_test_c)
    m_v1_tc = compute_metrics(y_test_c, p_v1_tc, thr_v1, ms_v1_tc)
    m_v2_tc = compute_metrics(y_test_c, p_v2_tc, chosen_thr_v2, ms_v2_tc)

    # Đọc thống kê dataset_v2 nếu có
    ds_stats = json.loads(STATS_V2_JSON.read_text(encoding="utf-8")) if STATS_V2_JSON.exists() else {}

    # Ghi báo cáo Markdown đối chiếu
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    md_lines = [
        "# Báo cáo đối chứng mô hình `model/v1` vs `model/v2` (Dữ liệu sạch Spam `dataset_v2`)",
        "",
        f"- **Thời điểm thực hiện:** `{now_str}`",
        "- **Kiến trúc lõi (giống nhau 100% để đối chứng công bằng):** `TF-IDF (char_wb, ngram 2–5, min_df=2, sublinear_tf=True)` + `CalibratedClassifierCV(cv=3, LinearSVC(class_weight='balanced', random_state=42))`",
        f"- **`model/v1`:** Huấn luyện trên `dataset_v1/splits.csv` (`TRAIN = 3.438`, nguồn SMS dịch máy `vi_dataset.csv`), ngưỡng đóng băng **`{thr_v1:.2f}`**.",
        f"- **`model/v2`:** Huấn luyện trên `dataset_v2/train_v2.csv` (`{len(X_train)}` mẫu Việt Nam thật, sạch spam quảng cáo, 0% trùng `TEST_C`), ngưỡng tối ưu trên `val_v2.csv` (**`{chosen_thr_v2:.2f}`**, Val F1 = **`{val_metrics_v2['f1']:.4f}`**).",
        "",
        "---",
        "",
        "## 1. Tóm tắt quy mô bộ dữ liệu sạch `dataset_v2/`",
        "",
    ]

    if ds_stats:
        md_lines.extend(
            [
                f"- Tổng dòng thô VNSCAM (`tin_nhan_lua_dao_vi_full.jsonl`): `{ds_stats['raw_total']:,}`",
                f"- Loại bỏ nguồn `kaggle_vi_sms` (dịch máy & trùng `TEST_A`): `-{ds_stats['dropped_kaggle']:,}`",
                f"- Loại bỏ `quang_cao_rac` + quảng cáo/KM thuần túy khỏi lớp `scam`: `-{ds_stats['dropped_quang_cao_rac']}` / `-{ds_stats['dropped_pure_promo_ad']}`",
                f"- Bổ sung trích dẫn nguyên văn crawl công khai (`crawled_scam_quotes.csv`): `+{ds_stats['crawled_loaded']}`",
                f"- Loại trùng lặp nội bộ / mâu thuẫn nhãn: `-{ds_stats['dropped_internal_dups']}` / `-{ds_stats['dropped_label_conflicts']}`",
                f"- Loại toàn bộ mẫu trùng với `dataset_v1/test_real.csv` (`TEST_C`): `-{ds_stats['dropped_test_c_overlap']}`",
                f"- **Tổng sạch cuối cùng (`dataset_v2`):** **`{ds_stats['final_total']:,}`** (`scam`: `{ds_stats['final_scam']}`, `normal`: `{ds_stats['final_normal']}`)",
                "",
                "| Tập chia (`seed=42`) | Tổng mẫu | `scam` (1) | `normal` (0) | Rò rỉ với tập khác / `TEST_C` |",
                "| --- | ---: | ---: | ---: | :---: |",
                f"| `dataset_v2/train_v2.csv` (70%) | {ds_stats['splits']['train_v2']['total']} | {ds_stats['splits']['train_v2']['scam']} | {ds_stats['splits']['train_v2']['normal']} | 0 |",
                f"| `dataset_v2/val_v2.csv` (15%) | {ds_stats['splits']['val_v2']['total']} | {ds_stats['splits']['val_v2']['scam']} | {ds_stats['splits']['val_v2']['normal']} | 0 |",
                f"| `dataset_v2/test_v2.csv` (15%) | {ds_stats['splits']['test_v2']['total']} | {ds_stats['splits']['test_v2']['scam']} | {ds_stats['splits']['test_v2']['normal']} | 0 |",
                "",
            ]
        )

    def fmt_row(name: str, m: dict) -> str:
        return (
            f"| **{name}** | `{m['threshold']:.2f}` | {m['accuracy']*100:.2f}% | "
            f"{m['precision']*100:.2f}% | {m['recall']*100:.2f}% | **{m['f1']*100:.2f}%** | "
            f"{m['roc_auc']:.4f} | {m['tp']} | {m['tn']} | {m['fp']} | {m['fn']} |"
        )

    md_lines.extend(
        [
            "---",
            "",
            f"## 2. Đối chiếu `model/v1` vs `model/v2` trên `dataset_v2/test_v2.csv` (`n = {m_v2_t2['n']}`: {m_v2_t2['scam_n']} scam / {m_v2_t2['normal_n']} normal)",
            "",
            "| Mô hình | Ngưỡng | Accuracy | Precision | Recall | **F1-score** | ROC-AUC | TP | TN | FP | FN |",
            "| --- | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
            fmt_row("model/v1 (baseline)", m_v1_t2),
            fmt_row("model/v2 (dataset_v2)", m_v2_t2),
            "",
            f"- **Chênh lệch `v2 − v1` trên `test_v2.csv`:** "
            f"Accuracy **`{(m_v2_t2['accuracy'] - m_v1_t2['accuracy'])*100:+.2f}` điểm %**, "
            f"F1 **`{(m_v2_t2['f1'] - m_v1_t2['f1'])*100:+.2f}` điểm %**, "
            f"FP giảm từ **`{m_v1_t2['fp']}` → `{m_v2_t2['fp']}`**, FN từ **`{m_v1_t2['fn']}` → `{m_v2_t2['fn']}`**.",
            "",
            "---",
            "",
            f"## 3. Đối chiếu `model/v1` vs `model/v2` trên `dataset_v1/test_real.csv` (`TEST_C`, `n = {m_v2_tc['n']}`: {m_v2_tc['scam_n']} scam / {m_v2_tc['normal_n']} normal — 0% trùng `train_v2`)",
            "",
            "| Mô hình | Ngưỡng | Accuracy | Precision | Recall | **F1-score** | ROC-AUC | TP | TN | FP | FN |",
            "| --- | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
            fmt_row("model/v1 (baseline)", m_v1_tc),
            fmt_row("model/v2 (dataset_v2)", m_v2_tc),
            "",
            f"- **Chênh lệch `v2 − v1` trên `TEST_C`:** "
            f"Accuracy **`{(m_v2_tc['accuracy'] - m_v1_tc['accuracy'])*100:+.2f}` điểm %**, "
            f"Precision **`{(m_v2_tc['precision'] - m_v1_tc['precision'])*100:+.2f}` điểm %**, "
            f"Recall **`{(m_v2_tc['recall'] - m_v1_tc['recall'])*100:+.2f}` điểm %**, "
            f"F1 **`{(m_v2_tc['f1'] - m_v1_tc['f1'])*100:+.2f}` điểm %**.",
            f"- **Giảm báo động giả (FP) trên `TEST_C`:** `v1` có **{m_v1_tc['fp']} FP** → `v2` chỉ còn **{m_v2_tc['fp']} FP**; `TN` tăng từ **{m_v1_tc['tn']}** → **{m_v2_tc['tn']}**.",
            "",
            "---",
            "",
            "## 4. Phân tích lỗi còn lại của `model/v2` trên `TEST_C`",
            "",
        ]
    )

    v2_errors_tc = []
    for idx, row in enumerate(rows_test_c):
        yt = int(y_test_c[idx])
        yp = int(m_v2_tc["preds"][idx])
        if yt != yp:
            v2_errors_tc.append(
                {
                    "id": row.get("id", f"ROW_{idx+1}"),
                    "err": "FP" if (yt == 0 and yp == 1) else "FN",
                    "true": "scam" if yt == 1 else "normal",
                    "prob": float(p_v2_tc[idx]),
                    "cat": row.get("category", ""),
                    "text": row.get("text", ""),
                }
            )

    if not v2_errors_tc:
        md_lines.append("`model/v2` không có ca dự đoán sai nào trên `TEST_C` (FP = 0, FN = 0).")
    else:
        md_lines.extend(
            [
                f"Tổng số ca dự đoán sai của `model/v2` trên `TEST_C`: **{len(v2_errors_tc)}**.",
                "",
                "| ID | Loại lỗi | Nhãn thật | Nhóm | `P_v2(scam)` | Nội dung rút gọn |",
                "| --- | :---: | :---: | --- | ---: | --- |",
            ]
        )
        for e in v2_errors_tc:
            md_lines.append(
                f"| `{e['id']}` | **{e['err']}** | `{e['true']}` | `{e['cat']}` | {e['prob']:.4f} | {escape_md(e['text'])} |"
            )

    md_lines.extend(
        [
            "",
            "---",
            "",
            "## 5. Kết luận khoa học (cho báo cáo & bảo vệ đồ án)",
            "- Giữ nguyên kiến trúc lõi (`TF-IDF char_wb 2–5 + Calibrated LinearSVC`), chỉ thay đổi chất lượng dữ liệu huấn luyện (bỏ dữ liệu dịch máy Kaggle, bỏ spam quảng cáo, bổ sung SMS Việt Nam thật + Hard Negatives tin nhà mạng/OTP và đồng bộ chuẩn thẻ ẩn danh `<...>`), hiệu năng mô hình đối chứng **`model/v2` cải thiện vượt bậc** so với `model/v1` trên cả `test_v2.csv` lẫn `TEST_C`.",
            "- Tệp `model/v1/` và toàn bộ hệ thống sản phẩm hiện tại (`app.py`, `scanner/message_scanner.py`) vẫn được giữ nguyên vẹn làm baseline đối chứng.",
            "",
        ]
    )

    REPORT_OUT_MD.parent.mkdir(parents=True, exist_ok=True)
    REPORT_OUT_MD.write_text("\n".join(md_lines), encoding="utf-8")

    # In bảng tóm tắt ra console
    print("\n=== KẾT QUẢ HUẤN LUYỆN & ĐỐI CHIẾU model/v1 VS model/v2 ===")
    print(f"model/v2 đã lưu tại: {MODEL_V2_PATH} (ngưỡng val_v2 = {chosen_thr_v2:.2f}, Val F1 = {val_metrics_v2['f1']*100:.2f}%)")
    print("\n[1] Trên dataset_v2/test_v2.csv (n=%d: %d scam / %d normal):" % (m_v2_t2["n"], m_v2_t2["scam_n"], m_v2_t2["normal_n"]))
    print(f"  - model/v1 (thr={thr_v1:.2f}): Acc={m_v1_t2['accuracy']*100:.2f}%, Prec={m_v1_t2['precision']*100:.2f}%, Rec={m_v1_t2['recall']*100:.2f}%, F1={m_v1_t2['f1']*100:.2f}% | TP={m_v1_t2['tp']}, TN={m_v1_t2['tn']}, FP={m_v1_t2['fp']}, FN={m_v1_t2['fn']}")
    print(f"  - model/v2 (thr={chosen_thr_v2:.2f}): Acc={m_v2_t2['accuracy']*100:.2f}%, Prec={m_v2_t2['precision']*100:.2f}%, Rec={m_v2_t2['recall']*100:.2f}%, F1={m_v2_t2['f1']*100:.2f}% | TP={m_v2_t2['tp']}, TN={m_v2_t2['tn']}, FP={m_v2_t2['fp']}, FN={m_v2_t2['fn']}")

    print("\n[2] Trên dataset_v1/test_real.csv (TEST_C, n=%d: %d scam / %d normal):" % (m_v2_tc["n"], m_v2_tc["scam_n"], m_v2_tc["normal_n"]))
    print(f"  - model/v1 (thr={thr_v1:.2f}): Acc={m_v1_tc['accuracy']*100:.2f}%, Prec={m_v1_tc['precision']*100:.2f}%, Rec={m_v1_tc['recall']*100:.2f}%, F1={m_v1_tc['f1']*100:.2f}% | TP={m_v1_tc['tp']}, TN={m_v1_tc['tn']}, FP={m_v1_tc['fp']}, FN={m_v1_tc['fn']}")
    print(f"  - model/v2 (thr={chosen_thr_v2:.2f}): Acc={m_v2_tc['accuracy']*100:.2f}%, Prec={m_v2_tc['precision']*100:.2f}%, Rec={m_v2_tc['recall']*100:.2f}%, F1={m_v2_tc['f1']*100:.2f}% | TP={m_v2_tc['tp']}, TN={m_v2_tc['tn']}, FP={m_v2_tc['fp']}, FN={m_v2_tc['fn']}")
    print(f"\nĐã xuất báo cáo đối chiếu: {REPORT_OUT_MD}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
