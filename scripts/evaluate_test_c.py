"""Đánh giá hệ thống Anti-Scam Assistant trên tập dữ liệu thực tế độc lập TEST_C.

Sử dụng trực tiếp hàm `scan_message` trong `scanner/message_scanner.py`
(không thay đổi logic scanner hay mô hình AI) và xuất báo cáo Markdown.
"""

import argparse
import csv
import os
import re
import sys
import time
from datetime import datetime
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

REQUIRED_COLUMNS = [
    "id",
    "text",
    "label",
    "category",
    "source_url",
    "collected_date",
    "notes",
]

VALID_LABELS = ("scam", "normal")

VALID_CATEGORIES = (
    "Normal Message",
    "Banking Scam",
    "Job Scam",
    "Fake Delivery Scam",
    "Phishing Scam",
    "Prize Scam",
)

DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def resolve_path(raw_path: str) -> Path:
    p = Path(raw_path)
    return p if p.is_absolute() else (BASE_DIR / p)


def escape_md_cell(value: str, max_len: int = 120) -> str:
    text = " ".join(str(value or "").split())
    if len(text) > max_len:
        text = text[: max_len - 3] + "..."
    return text.replace("|", "\\|")


def load_and_validate_csv(csv_path: Path) -> list[dict]:
    if not csv_path.exists():
        raise ValueError(
            f"Không tìm thấy tệp dữ liệu: {csv_path}\n"
            "Hướng dẫn: Sao chép `dataset_v1/test_real_template.csv` thành "
            "`dataset_v1/test_real.csv`, nhập dữ liệu thực tế đã ẩn danh theo "
            "`dataset_v1/README_TEST_C.md`, sau đó chạy lại script này."
        )

    with open(csv_path, "r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames or []
        missing_cols = [c for c in REQUIRED_COLUMNS if c not in fieldnames]
        if missing_cols:
            raise ValueError(
                f"Tệp {csv_path} thiếu các cột bắt buộc: {', '.join(missing_cols)}.\n"
                f"Các cột hiện có: {', '.join(fieldnames) if fieldnames else '(trống)'}.\n"
                "Hãy dùng mẫu chuẩn 7 cột tại `dataset_v1/test_real_template.csv` "
                "(dấu phân cách là dấu phẩy `,`, xem thêm `dataset_v1/README_TEST_C.md`)."
            )

        rows = list(reader)

    if not rows:
        raise ValueError(
            f"Tệp {csv_path} hiện chưa có dòng dữ liệu nào (chỉ có dòng tiêu đề).\n"
            "Vui lòng thu thập tin nhắn thực tế, ẩn danh (<PHONE>, <NAME>, <BANK_ACC>) "
            "và điền vào `dataset_v1/test_real.csv` theo hướng dẫn trong "
            "`dataset_v1/README_TEST_C.md` rồi chạy lại."
        )

    errors: list[str] = []
    seen_ids: set[str] = set()
    cleaned_rows: list[dict] = []

    for idx, row in enumerate(rows, start=2):  # dòng 1 là tiêu đề
        row_id = (row.get("id") or "").strip()
        text = (row.get("text") or "").strip()
        label = (row.get("label") or "").strip().lower()
        category = (row.get("category") or "").strip()
        source_url = (row.get("source_url") or "").strip()
        collected_date = (row.get("collected_date") or "").strip()
        notes = (row.get("notes") or "").strip()

        if not row_id:
            errors.append(f"Dòng {idx}: cột `id` không được để trống.")
        elif row_id in seen_ids:
            errors.append(f"Dòng {idx}: `id` bị trùng lặp ('{row_id}').")
        else:
            seen_ids.add(row_id)

        if not text:
            errors.append(f"Dòng {idx} (id={row_id or '?'}): cột `text` không được để trống.")

        if label not in VALID_LABELS:
            errors.append(
                f"Dòng {idx} (id={row_id or '?'}): `label` không hợp lệ ('{label}'). "
                f"Chỉ chấp nhận: {', '.join(VALID_LABELS)}."
            )

        if category not in VALID_CATEGORIES:
            errors.append(
                f"Dòng {idx} (id={row_id or '?'}): `category` không hợp lệ ('{category}'). "
                f"Chỉ chấp nhận: {', '.join(VALID_CATEGORIES)}."
            )
        elif label == "normal" and category != "Normal Message":
            errors.append(
                f"Dòng {idx} (id={row_id or '?'}): `label=normal` phải đi với "
                f"`category=Normal Message` (hiện tại: '{category}')."
            )
        elif label == "scam" and category == "Normal Message":
            errors.append(
                f"Dòng {idx} (id={row_id or '?'}): `label=scam` không được dùng "
                "`category=Normal Message`."
            )

        if not source_url:
            errors.append(f"Dòng {idx} (id={row_id or '?'}): cột `source_url` không được để trống.")

        if not collected_date or not DATE_RE.match(collected_date):
            errors.append(
                f"Dòng {idx} (id={row_id or '?'}): `collected_date` phải có dạng YYYY-MM-DD "
                f"(hiện tại: '{collected_date}')."
            )
        else:
            try:
                datetime.strptime(collected_date, "%Y-%m-%d")
            except ValueError:
                errors.append(
                    f"Dòng {idx} (id={row_id or '?'}): `collected_date` không phải ngày hợp lệ ('{collected_date}')."
                )

        cleaned_rows.append(
            {
                "id": row_id,
                "text": text,
                "label": label,
                "category": category,
                "source_url": source_url,
                "collected_date": collected_date,
                "notes": notes,
            }
        )

    if errors:
        joined = "\n  - ".join(errors[:25])
        extra = f"\n  ... và còn {len(errors) - 25} lỗi khác." if len(errors) > 25 else ""
        raise ValueError(
            f"Dữ liệu trong {csv_path} có {len(errors)} lỗi hợp lệ:\n  - {joined}{extra}"
        )

    return cleaned_rows


def safe_div(num: float, den: float) -> float:
    return (num / den) if den else 0.0


def evaluate_rows(rows: list[dict]) -> dict:
    if str(BASE_DIR) not in sys.path:
        sys.path.insert(0, str(BASE_DIR))

    from scanner.message_scanner import AI_THRESHOLD, scan_message

    tp = tn = fp = fn = 0
    exact_cat_correct = 0

    cat_stats = {
        cat: {"total": 0, "binary_correct": 0, "cat_correct": 0}
        for cat in VALID_CATEGORIES
    }
    binary_errors: list[dict] = []
    category_mismatches: list[dict] = []
    latencies_ms: list[float] = []

    for row in rows:
        t0 = time.perf_counter()
        result = scan_message(row["text"])
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        latencies_ms.append(elapsed_ms)

        true_label = row["label"]
        true_cat = row["category"]

        pred_label = "normal" if result.get("safe") is True else "scam"
        pred_cat = str(result.get("category") or "Unknown")
        risk_score = result.get("risk_score", 0)
        status = str(result.get("status") or "UNKNOWN")

        is_bin_correct = pred_label == true_label
        is_cat_correct = pred_cat == true_cat

        if true_label == "scam" and pred_label == "scam":
            tp += 1
        elif true_label == "normal" and pred_label == "normal":
            tn += 1
        elif true_label == "normal" and pred_label == "scam":
            fp += 1
        else:
            fn += 1

        if is_cat_correct:
            exact_cat_correct += 1

        st = cat_stats[true_cat]
        st["total"] += 1
        if is_bin_correct:
            st["binary_correct"] += 1
        if is_cat_correct:
            st["cat_correct"] += 1

        record = {
            "id": row["id"],
            "text": row["text"],
            "true_label": true_label,
            "pred_label": pred_label,
            "error_type": (
                "FP" if (true_label == "normal" and pred_label == "scam")
                else ("FN" if (true_label == "scam" and pred_label == "normal") else "CAT_MISMATCH")
            ),
            "true_category": true_cat,
            "pred_category": pred_cat,
            "status": status,
            "risk_score": risk_score,
            "source_url": row["source_url"],
            "notes": row["notes"],
        }

        if not is_bin_correct:
            binary_errors.append(record)
        elif not is_cat_correct:
            category_mismatches.append(record)

    total = len(rows)
    accuracy = safe_div(tp + tn, total)
    precision = safe_div(tp, tp + fp)
    recall = safe_div(tp, tp + fn)
    f1 = safe_div(2 * precision * recall, precision + recall)
    exact_cat_acc = safe_div(exact_cat_correct, total)
    avg_latency_ms = safe_div(sum(latencies_ms), total)

    return {
        "total": total,
        "scam_count": tp + fn,
        "normal_count": tn + fp,
        "ai_threshold": AI_THRESHOLD,
        "tp": tp,
        "tn": tn,
        "fp": fp,
        "fn": fn,
        "accuracy": accuracy,
        "precision": precision,
        "recall": recall,
        "f1": f1,
        "exact_cat_correct": exact_cat_correct,
        "exact_cat_acc": exact_cat_acc,
        "avg_latency_ms": avg_latency_ms,
        "cat_stats": cat_stats,
        "binary_errors": binary_errors,
        "category_mismatches": category_mismatches,
    }


def render_markdown(metrics: dict, input_path: Path) -> str:
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    lines = [
        "# Báo cáo đánh giá tập dữ liệu thực tế độc lập (TEST_C)",
        "",
        f"- **Thời điểm đánh giá:** `{now_str}`",
        f"- **Tệp dữ liệu đầu vào:** `{input_path}`",
        "- **Bộ phân tích:** `scanner/message_scanner.py` (Luật kết hợp AI v1)",
        f"- **Ngưỡng AI (`AI_THRESHOLD`):** `{metrics['ai_threshold']}`",
        f"- **Tổng số mẫu:** **{metrics['total']}** (`scam`: {metrics['scam_count']}, `normal`: {metrics['normal_count']})",
        f"- **Độ trễ trung bình:** `{metrics['avg_latency_ms']:.2f} ms/mẫu`",
        "",
        "---",
        "",
        "## 1. Chỉ số phân loại nhị phân (`scam` vs `normal`)",
        "",
        "| Chỉ số | Giá trị |",
        "| --- | ---: |",
        f"| **Accuracy** | {metrics['accuracy'] * 100:.2f}% ({metrics['tp'] + metrics['tn']}/{metrics['total']}) |",
        f"| **Precision (lớp `scam`)** | {metrics['precision'] * 100:.2f}% |",
        f"| **Recall (lớp `scam`)** | {metrics['recall'] * 100:.2f}% |",
        f"| **F1-score (lớp `scam`)** | {metrics['f1'] * 100:.2f}% |",
        f"| **Độ chính xác phân nhóm chính xác (6 nhóm)** | {metrics['exact_cat_acc'] * 100:.2f}% ({metrics['exact_cat_correct']}/{metrics['total']}) |",
        "",
        "### Ma trận nhầm lẫn (Confusion Matrix)",
        "",
        "| Thực tế \\ Dự đoán | Dự đoán `scam` | Dự đoán `normal` |",
        "| --- | ---: | ---: |",
        f"| **Thực tế `scam`** | **TP = {metrics['tp']}** | **FN = {metrics['fn']}** |",
        f"| **Thực tế `normal`** | **FP = {metrics['fp']}** | **TN = {metrics['tn']}** |",
        "",
        "---",
        "",
        "## 2. Độ chính xác theo từng nhóm (`category`)",
        "",
        "| Nhóm (`category`) | Số mẫu | Đúng nhị phân | Tỷ lệ đúng nhị phân | Đúng đúng nhóm | Tỷ lệ đúng nhóm |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ]

    for cat in VALID_CATEGORIES:
        st = metrics["cat_stats"][cat]
        tot = st["total"]
        if tot == 0:
            lines.append(f"| `{cat}` | 0 | — | — | — | — |")
        else:
            bin_pct = safe_div(st["binary_correct"], tot) * 100.0
            cat_pct = safe_div(st["cat_correct"], tot) * 100.0
            lines.append(
                f"| `{cat}` | {tot} | {st['binary_correct']}/{tot} | {bin_pct:.2f}% "
                f"| {st['cat_correct']}/{tot} | {cat_pct:.2f}% |"
            )

    lines.extend(["", "---", "", "## 3. Phân tích lỗi dự đoán nhị phân (FP / FN)", ""])

    if not metrics["binary_errors"]:
        lines.append("Không có ca dự đoán sai nhị phân nào (FP = 0, FN = 0).")
    else:
        lines.extend(
            [
                f"Tổng số ca dự đoán sai nhị phân: **{len(metrics['binary_errors'])}**.",
                "",
                "| ID | Loại lỗi | Nhãn thực tế | Nhãn dự đoán | Nhóm thực tế | Nhóm dự đoán | Risk Score | Nội dung rút gọn |",
                "| --- | :---: | :---: | :---: | --- | --- | ---: | --- |",
            ]
        )
        for err in metrics["binary_errors"]:
            lines.append(
                f"| `{escape_md_cell(err['id'], 32)}` | **{err['error_type']}** "
                f"| `{err['true_label']}` | `{err['pred_label']}` "
                f"| `{escape_md_cell(err['true_category'], 40)}` "
                f"| `{escape_md_cell(err['pred_category'], 40)}` "
                f"| {err['risk_score']} "
                f"| {escape_md_cell(err['text'], 100)} |"
            )

    lines.extend(["", "## 4. Các ca bắt đúng `scam` nhưng khác tên nhóm (`category`)", ""])

    if not metrics["category_mismatches"]:
        lines.append("Không có ca lệch tên nhóm nào trong các mẫu đã bắt đúng `scam`.")
    else:
        lines.extend(
            [
                f"Tổng số ca đúng nhị phân nhưng lệch nhóm: **{len(metrics['category_mismatches'])}** "
                "(bao gồm các ca AI v1 hoặc điểm mẫu bắt được và gán `AI Suspicious Message` / `Suspicious Message`).",
                "",
                "| ID | Nhóm thực tế | Nhóm dự đoán | Risk Score | Nội dung rút gọn |",
                "| --- | --- | --- | ---: | --- |",
            ]
        )
        for mis in metrics["category_mismatches"]:
            lines.append(
                f"| `{escape_md_cell(mis['id'], 32)}` "
                f"| `{escape_md_cell(mis['true_category'], 40)}` "
                f"| `{escape_md_cell(mis['pred_category'], 40)}` "
                f"| {mis['risk_score']} "
                f"| {escape_md_cell(mis['text'], 100)} |"
            )

    lines.append("")
    return "\n".join(lines)


def print_console_summary(metrics: dict, out_path: Path) -> None:
    print("\n=== KẾT QUẢ ĐÁNH GIÁ TẬP THỰC TẾ TEST_C ===")
    print(
        f"Tổng mẫu: {metrics['total']} "
        f"(scam={metrics['scam_count']}, normal={metrics['normal_count']})"
    )
    print(
        f"Confusion Matrix: TP={metrics['tp']}, TN={metrics['tn']}, "
        f"FP={metrics['fp']}, FN={metrics['fn']}"
    )
    print(f"Accuracy : {metrics['accuracy'] * 100:.2f}%")
    print(f"Precision: {metrics['precision'] * 100:.2f}%")
    print(f"Recall   : {metrics['recall'] * 100:.2f}%")
    print(f"F1-score : {metrics['f1'] * 100:.2f}%")
    print(
        f"Độ chính xác phân nhóm (6 nhóm): {metrics['exact_cat_acc'] * 100:.2f}% "
        f"({metrics['exact_cat_correct']}/{metrics['total']})"
    )
    print("\n--- Theo từng nhóm (category) ---")
    for cat in VALID_CATEGORIES:
        st = metrics["cat_stats"][cat]
        tot = st["total"]
        if tot == 0:
            print(f"  - {cat:20s}: 0 mẫu")
        else:
            b_pct = safe_div(st["binary_correct"], tot) * 100.0
            c_pct = safe_div(st["cat_correct"], tot) * 100.0
            print(
                f"  - {cat:20s}: {tot:3d} mẫu | Đúng nhị phân: {st['binary_correct']}/{tot} ({b_pct:6.2f}%) "
                f"| Đúng nhóm: {st['cat_correct']}/{tot} ({c_pct:6.2f}%)"
            )
    print(
        f"\nLỗi nhị phân (FP/FN): {len(metrics['binary_errors'])} | "
        f"Lệch tên nhóm trên ca scam: {len(metrics['category_mismatches'])}"
    )
    print(f"Đã xuất báo cáo Markdown: {out_path}")


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Đánh giá hệ thống Anti-Scam Assistant (scanner/message_scanner.py) "
            "trên tập dữ liệu thực tế độc lập TEST_C và xuất báo cáo Markdown."
        )
    )
    parser.add_argument(
        "--input",
        default="dataset_v1/test_real.csv",
        help="Đường dẫn tới tệp CSV dữ liệu TEST_C (mặc định: dataset_v1/test_real.csv).",
    )
    parser.add_argument(
        "--out",
        default="reports/eval_test_c.md",
        help="Đường dẫn tệp báo cáo Markdown đầu ra (mặc định: reports/eval_test_c.md).",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_arg_parser()
    args = parser.parse_args(argv)

    input_path = resolve_path(args.input)
    out_path = resolve_path(args.out)

    try:
        rows = load_and_validate_csv(input_path)
    except ValueError as exc:
        print(f"[LỖI DỮ LIỆU] {exc}", file=sys.stderr)
        return 1

    metrics = evaluate_rows(rows)
    md_content = render_markdown(metrics, input_path)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(md_content)

    print_console_summary(metrics, out_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
