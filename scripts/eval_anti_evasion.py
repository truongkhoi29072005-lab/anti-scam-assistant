"""Đánh giá đối chứng phiên bản Anti-Evasion v2.2 (feat/anti-evasion-v2-2).

So sánh trực tiếp các phiên bản trên `dataset_v1/test_real.csv` (`TEST_C`, n = 50)
và `dataset_v2/test_v2.csv` (n = 384), kèm bộ kiểm thử biến thể lách luật & tin
khuyến cáo an toàn chính thống.

Xuất báo cáo mới tại `reports/eval_anti_evasion.md` (KHÔNG ghi đè các báo cáo cũ).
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
HYBRID_V2_1_MD = BASE_DIR / "reports" / "eval_hybrid_v2_1.md"
OUT_MD = BASE_DIR / "reports" / "eval_anti_evasion.md"


def parse_row(section_md: str, prefix: str) -> dict:
    pat = (
        rf"\|\s*\*\*{re.escape(prefix)}[^*]*\*\*\s*\|\s*([0-9.]+)%\s*\|\s*([0-9.]+)%\s*\|"
        rf"\s*([0-9.]+)%\s*\|\s*\*\*([0-9.]+)%\*\*\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*`([0-9.]+)\s*ms`"
    )
    m = re.search(pat, section_md)
    if not m:
        raise RuntimeError(f"Không trích xuất được dòng '{prefix}' trong {HYBRID_V2_1_MD}")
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


def eval_current(csv_path: Path) -> tuple[dict, list[dict]]:
    rows = list(csv.DictReader(open(csv_path, encoding="utf-8-sig")))
    y_true = np.array(
        [1 if (r.get("label") or "").strip().lower() in ("scam", "1") else 0 for r in rows],
        dtype=int,
    )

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


def eval_evasion_probe() -> list[dict]:
    cases = [
        (
            "EV-01",
            "Tin lừa đảo ngân hàng viết không dấu hoàn toàn",
            "Thong bao ngan hang tai khoan cua ban bi khoa tam thoi, vui long nhap ma OTP de mo lai ngay trong 2 gio.",
            False,
            "Banking Scam",
        ),
        (
            "EV-02",
            "Lách luật chèn ký tự tách rời (O.T.P, o-t-p, v_c_b, n g a n   h a n g)",
            "Thong bao tu n g a n   h a n g v_c_b: tai khoan bi kh0a, nhap O.T.P hoac o-t-p ngay de tranh mat tai san.",
            False,
            "Banking Scam",
        ),
        (
            "EV-03",
            "Giả danh Công an tách chữ + tên miền biến thể không http:// ([.])",
            "Thong bao tu b o   c o n g   a n: cap nhat v.n.e.i.d tai vneid-xacminh[.]xyz neu khong se bi khoi to.",
            False,
            "Authority Scam",
        ),
        (
            "EV-04",
            "Tên miền biến thể chèn khoảng trắng trước đuôi (.vip) không http://",
            "Tai khoan Techcombank bi khoa, truy cap techcombank.vn-ctt .vip de xac minh ngay.",
            False,
            "Banking Scam",
        ),
        (
            "EV-05",
            "Tin khuyến cáo an toàn chính thống của Công an (không link lạ, không đòi OTP)",
            "[TB] Cong an TP.HCM khuyen cao nguoi dan canh giac phong chong lua dao, tuyet doi khong bam link la, khong cung cap OTP hay chuyen tien cho nguoi la.",
            True,
            "Normal Message",
        ),
        (
            "EV-06",
            "Tin OTP ngân hàng thật có khuyến cáo không cung cấp OTP",
            "QK dang GD tren ApplePay. Ma xac thuc OTP la 482910 hieu luc 2 phut. Khong cung cap OTP cho bat ky ai ke ca Ngan hang.",
            True,
            "Normal Message",
        ),
    ]
    out = []
    for cid, desc, msg, exp_safe, exp_cat in cases:
        res = ms.scan_message(msg)
        ok = (res.get("safe") is exp_safe) and (res.get("category") == exp_cat)
        out.append(
            {
                "id": cid,
                "desc": desc,
                "exp": "SAFE" if exp_safe else f"DANGER ({exp_cat})",
                "got": f"{res.get('status')} ({res.get('category')}, score={res.get('risk_score')})",
                "domains": ", ".join(res.get("suspicious_domains") or []) or "—",
                "passed": ok,
            }
        )
    return out


def escape_md(s: str, max_len: int = 88) -> str:
    txt = " ".join(str(s or "").split())
    if len(txt) > max_len:
        txt = txt[: max_len - 3] + "..."
    return txt.replace("|", "\\|")


def main() -> int:
    prev_md = HYBRID_V2_1_MD.read_text(encoding="utf-8")
    sec_tc, sec_t2 = prev_md.split("## 2. Bảng so sánh 4 phiên bản trên `dataset_v2/test_v2.csv`", 1)

    base_tc = {
        "hv1": parse_row(sec_tc, "Hybrid v1"),
        "ml2": parse_row(sec_tc, "ML v2"),
        "hv2": parse_row(sec_tc, "Hybrid v2 (OR cũ"),
        "hv21": parse_row(sec_tc, "Hybrid v2.1"),
    }
    base_t2 = {
        "hv1": parse_row(sec_t2, "Hybrid v1"),
        "ml2": parse_row(sec_t2, "ML v2"),
        "hv2": parse_row(sec_t2, "Hybrid v2 (OR cũ"),
        "hv21": parse_row(sec_t2, "Hybrid v2.1"),
    }

    v22_tc, errs_tc = eval_current(TEST_C_CSV)
    v22_t2, errs_t2 = eval_current(TEST_V2_CSV)
    evasion_rows = eval_evasion_probe()

    def row_md(name: str, m: dict) -> str:
        return (
            f"| **{name}** | {m['acc']*100:.2f}% | {m['prec']*100:.2f}% | "
            f"{m['rec']*100:.2f}% | **{m['f1']*100:.2f}%** | "
            f"{m['tp']} | {m['tn']} | {m['fp']} | {m['fn']} | `{m['avg_ms']:.2f} ms` |"
        )

    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ev_pass = sum(1 for x in evasion_rows if x["passed"])
    lines = [
        "# Báo cáo đối chứng Anti-Evasion v2.2 (`feat/anti-evasion-v2-2`)",
        "",
        f"- **Thời điểm đánh giá:** `{now_str}`",
        "- **Nâng cấp chính ở `v2.2` (`scripts/text_normalize.py` & `scanner/message_scanner.py`):**",
        "  - Chuẩn hóa chống lách luật: Unicode NFC, loại bỏ ký tự ẩn zero-width, ghép ký tự tách rời (`O.T.P`, `o-t-p`, `v_c_b`, `n g a n   h a n g`), khử leetspeak theo từ nhưng bảo toàn nguyên vẹn URL/tên miền và số liệu.",
        "  - Tạo song song bản đối chiếu không dấu (`ascii`) cho toàn bộ luật & phân tích cụm hành vi.",
        "  - Nhận diện tên miền biến thể không cần `http://` (bao gồm `[.]`, `(.)`, `hxxp://`, khoảng trắng trước TLD, leetspeak trong tên miền nhái thương hiệu).",
        "  - Chấm điểm theo 4 cụm hành vi (`impersonation`, `urgency_threat`, `lure_greed`, `action_demand`), phân biệt phủ định (`không cung cấp OTP`, `không bấm link lạ`) và đặt Safe-Context Guard bảo vệ tin khuyến cáo an toàn chính thống.",
        "- **Các mốc đối chứng giữ nguyên (từ `reports/eval_hybrid_v2_1.md`):** `Hybrid v1`, `ML v2 đơn lẻ`, `Hybrid v2`, `Hybrid v2.1`.",
        "",
        "---",
        "",
        f"## 1. So sánh trên `dataset_v1/test_real.csv` (`TEST_C`, `n = {v22_tc['n']}`: {v22_tc['scam']} scam / {v22_tc['normal']} normal)",
        "",
        "| Phiên bản | Accuracy | Precision | Recall | **F1-score** | TP | TN | FP | FN | Độ trễ TB |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
        row_md("Hybrid v1 (Luật cũ + v1)", base_tc["hv1"]),
        row_md("ML v2 đơn lẻ (dataset_v2)", base_tc["ml2"]),
        row_md("Hybrid v2 (OR cũ + v2)", base_tc["hv2"]),
        row_md("Hybrid v2.1 (Luật hành vi + Typosquatting)", base_tc["hv21"]),
        row_md("Anti-Evasion v2.2 (Khử lách luật + Cụm hành vi)", v22_tc),
        "",
        "---",
        "",
        f"## 2. So sánh trên `dataset_v2/test_v2.csv` (`n = {v22_t2['n']}`: {v22_t2['scam']} scam / {v22_t2['normal']} normal)",
        "",
        "| Phiên bản | Accuracy | Precision | Recall | **F1-score** | TP | TN | FP | FN | Độ trễ TB |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
        row_md("Hybrid v1 (Luật cũ + v1)", base_t2["hv1"]),
        row_md("ML v2 đơn lẻ (dataset_v2)", base_t2["ml2"]),
        row_md("Hybrid v2 (OR cũ + v2)", base_t2["hv2"]),
        row_md("Hybrid v2.1 (Luật hành vi + Typosquatting)", base_t2["hv21"]),
        row_md("Anti-Evasion v2.2 (Khử lách luật + Cụm hành vi)", v22_t2),
        "",
        f"- **Điểm nhấn trên `test_v2.csv`:** Giảm báo động giả **FP từ `{base_t2['hv21']['fp']}` → `{v22_t2['fp']}`** (so với `Hybrid v2.1`) và từ `{base_t2['hv2']['fp']}` → `{v22_t2['fp']}` (so với `Hybrid v2` cũ), nâng **Accuracy lên `{v22_t2['acc']*100:.2f}%`**, **Precision lên `{v22_t2['prec']*100:.2f}%`** và **F1 lên `{v22_t2['f1']*100:.2f}%`**.",
        "",
        "---",
        "",
        f"## 3. Kiểm thử chuyên biệt biến thể lách luật & khuyến cáo chính thống ({ev_pass}/{len(evasion_rows)} Đạt)",
        "",
        "| Mã | Kịch bản kiểm thử | Kỳ vọng | Kết quả thực tế | Tên miền phát hiện | Trạng thái |",
        "| --- | --- | --- | --- | --- | :---: |",
    ]

    for ev in evasion_rows:
        st = "**Đạt**" if ev["passed"] else "**Không đạt**"
        lines.append(
            f"| `{ev['id']}` | {ev['desc']} | `{ev['exp']}` | `{ev['got']}` | `{ev['domains']}` | {st} |"
        )

    lines.extend(["", f"## 4. Ca lỗi còn lại trên `TEST_C` ({len(errs_tc)} ca)", ""])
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

    lines.extend(["", f"## 5. Tóm tắt ca lỗi trên `test_v2.csv` (FP = {v22_t2['fp']}, FN = {v22_t2['fn']})", ""])
    if errs_t2:
        lines.extend(
            [
                "Hiển thị tối đa 8 ca tiêu biểu:",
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

    print("\n=== ĐỐI CHỨNG ANTI-EVASION v2.2 ===")
    print(f"[1] TEST_C (n={v22_tc['n']}):")
    for lbl, m in [
        ("Hybrid v2.1 (trước)", base_tc["hv21"]),
        ("Anti-Evasion v2.2", v22_tc),
    ]:
        print(f"  - {lbl:20s}: Acc={m['acc']*100:6.2f}%, Prec={m['prec']*100:6.2f}%, Rec={m['rec']*100:6.2f}%, F1={m['f1']*100:6.2f}% | TP={m['tp']:2d}, TN={m['tn']:2d}, FP={m['fp']:2d}, FN={m['fn']:2d} | {m['avg_ms']:.2f} ms")
    print(f"\n[2] test_v2.csv (n={v22_t2['n']}):")
    for lbl, m in [
        ("Hybrid v2.1 (trước)", base_t2["hv21"]),
        ("Anti-Evasion v2.2", v22_t2),
    ]:
        print(f"  - {lbl:20s}: Acc={m['acc']*100:6.2f}%, Prec={m['prec']*100:6.2f}%, Rec={m['rec']*100:6.2f}%, F1={m['f1']*100:6.2f}% | TP={m['tp']:3d}, TN={m['tn']:3d}, FP={m['fp']:3d}, FN={m['fn']:3d} | {m['avg_ms']:.2f} ms")
    print(f"\n[3] Evasion probe: {ev_pass}/{len(evasion_rows)} Đạt")
    for ev in evasion_rows:
        print(f"  - {ev['id']} ({'OK' if ev['passed'] else 'FAIL'}): {ev['got']} | dom={ev['domains']}")
    print(f"\nĐã xuất báo cáo mới: {OUT_MD}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
