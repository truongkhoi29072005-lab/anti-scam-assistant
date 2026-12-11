"""Xây dựng bộ dữ liệu sạch Spam, tập trung 100% vào bài toán Scam tiếng Việt (`dataset_v2/`).

Quy trình:
1. Đọc `dataset_candidate/scam/tin_nhan_lua_dao_vi_full.jsonl`:
   - Chỉ giữ 2 nguồn Việt Nam thật: `hf_vietnamese_sms_dataset` và `web_canh_bao` (loại `kaggle_vi_sms`).
   - Loại toàn bộ `quang_cao_rac` và tin khuyến mãi/quảng cáo thuần túy khỏi nhãn `scam`.
2. Đồng bộ chuẩn thẻ ẩn danh:
   `[PHONE]`/`[SDT]` -> `<PHONE>`, `[NUMBER]` -> `<NUMBER>`, `[MONEY]` -> `<MONEY>`,
   `[BANK_ACC]`/`[STK]` -> `<BANK_ACC>`, `[TEN]`/`[NAME]` -> `<NAME>`,
   `[TIME]` -> `<TIME>`, `[DATE]` -> `<DATE>`, `[POINT]` -> `<POINT>`, `[OTP]` -> `<OTP>`.
3. Gộp thêm các trích dẫn hợp lệ từ `dataset_v2/crawled_scam_quotes.csv` (nếu có).
4. Khử trùng 100% theo `norm_for_comp` và LOẠI BỎ toàn bộ mẫu trùng khớp với `dataset_v1/test_real.csv` (`TEST_C`).
5. Chia phân tầng (`seed=42`) thành 3 tệp độc lập (0% trùng nhau):
   - `dataset_v2/train_v2.csv` (70%)
   - `dataset_v2/val_v2.csv` (15%)
   - `dataset_v2/test_v2.csv` (15%)
"""

import csv
import json
import random
import re
import sys
from collections import Counter
from pathlib import Path

from sklearn.model_selection import train_test_split

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from scripts.text_normalize import norm, norm_for_comp

CANDIDATE_JSONL = BASE_DIR / "dataset_candidate" / "scam" / "tin_nhan_lua_dao_vi_full.jsonl"
CRAWLED_CSV = BASE_DIR / "dataset_v2" / "crawled_scam_quotes.csv"
SPLITS_V1_CSV = BASE_DIR / "dataset_v1" / "splits.csv"
TEST_C_CSV = BASE_DIR / "dataset_v1" / "test_real.csv"
OUT_DIR = BASE_DIR / "dataset_v2"
STATS_JSON = OUT_DIR / "dataset_v2_stats.json"

ALLOWED_SOURCES = {"hf_vietnamese_sms_dataset", "web_canh_bao"}
RANDOM_SEED = 42
CASUAL_NORMAL_LIMIT = 500

# Lọc bỏ các mẩu tiếng Anh/Singlish dịch máy vỡ cấu trúc khi bổ sung tin giao tiếp ngắn
CASUAL_NOISE_RE = re.compile(
    r"(?i)\b(?:lar|meh|lor|wan|leh|liao|wat|u|ur|im|lol|wtf|plz|pls|ì_|thk|msg|txt|da|dat|dis|jus|dun|coz|b4|2moro|tmr|okie|faglord|tomo|ish)\b|[0-9]{2,}|[_~]"
)
VI_ACCENT_RE = re.compile(r"[àáảãạăằắẳẵặâầấẩẫậèéẻẽẹêềếểễệìíỉĩịòóỏõọôồốổỗộơờớởỡợùúủũụưừứửữựỳýỷỹỵđ]")

PLACEHOLDER_MAP = {
    "[PHONE]": "<PHONE>",
    "[SDT]": "<PHONE>",
    "[NUMBER]": "<NUMBER>",
    "[MONEY]": "<MONEY>",
    "[BANK_ACC]": "<BANK_ACC>",
    "[STK]": "<BANK_ACC>",
    "[TEN]": "<NAME>",
    "[NAME]": "<NAME>",
    "[TIME]": "<TIME>",
    "[DATE]": "<DATE>",
    "[POINT]": "<POINT>",
    "[OTP]": "<OTP>",
}

PLACEHOLDER_RE = re.compile(
    r"\[(?:PHONE|SDT|NUMBER|MONEY|BANK_ACC|STK|TEN|NAME|TIME|DATE|POINT|OTP)\]",
    flags=re.IGNORECASE,
)

# Dấu hiệu tin quảng cáo / khuyến mãi thuần túy cần loại khỏi lớp `scam`
PURE_PROMO_SCAM_RE = re.compile(
    r"(?i)(?:^\s*[\[\(]\s*qc\s*[\]\)]|"
    r"sale\s*l[ơớ]n|freeship\s*to[aà]n\s*qu[ôố]c|"
    r"gi[aả]m\s*(?:t[ơớ]i\s*)?\d+%\s*(?:to[aà]n\s*b[ôộ]|cho\s*kh[aá]ch)|"
    r"ch[ăa]m\s*s[oó]c\s*da|combo\s*ch[ăa]m\s*s[oó]c|"
    r"easy\s*credit\s*\(evn\s*finance\)|"
    r"khuy[êế]n\s*m[aãạ]i\s*th[eẻ]\s*n[aạ]p|"
    r"so[aạ]n\s+(?:dk|y|st\w+)\s+g[ưử]i\s+(?:191|8x\d+|\<number\>))",
)


def unify_placeholders(text: str) -> str:
    s = PLACEHOLDER_RE.sub(lambda m: PLACEHOLDER_MAP.get(m.group(0).upper(), m.group(0)), str(text or ""))
    return norm(s)


def is_pure_promo_ad(row: dict, unified_text: str) -> tuple[bool, str]:
    """Kiểm tra xem một dòng gắn nhãn `scam` có phải quảng cáo rác / khuyến mãi thuần túy không."""
    if (row.get("loai_lua_dao") or "").strip().lower() == "quang_cao_rac":
        return True, "quang_cao_rac"
    if PURE_PROMO_SCAM_RE.search(unified_text):
        # Giữ lại nếu thực sự chứa tên miền lừa đảo rõ ràng (.top, .vip, .icu, .xyz)
        if not re.search(r"\.(?:top|vip|icu|xyz|cc)\b", unified_text, re.I):
            return True, "pure_promo_ad"
    return False, ""


def load_test_c_keys() -> set[str]:
    keys: set[str] = set()
    if not TEST_C_CSV.exists():
        return keys
    with open(TEST_C_CSV, "r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            raw_t = row.get("text") or ""
            keys.add(norm_for_comp(raw_t))
            keys.add(norm_for_comp(unify_placeholders(raw_t)))
    keys.discard("")
    return keys


def build_dataset_v2() -> dict:
    if not CANDIDATE_JSONL.exists():
        raise FileNotFoundError(f"Không tìm thấy nguồn dữ liệu: {CANDIDATE_JSONL}")

    stats = {
        "raw_total": 0,
        "dropped_kaggle": 0,
        "kept_vn_sources": 0,
        "dropped_quang_cao_rac": 0,
        "dropped_pure_promo_ad": 0,
        "crawled_loaded": 0,
        "dropped_internal_dups": 0,
        "dropped_label_conflicts": 0,
        "dropped_test_c_overlap": 0,
        "final_total": 0,
        "final_scam": 0,
        "final_normal": 0,
    }

    candidates: list[dict] = []

    with open(CANDIDATE_JSONL, "r", encoding="utf-8-sig") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            row = json.loads(line)
            stats["raw_total"] += 1

            nguon = (row.get("nguon") or "").strip()
            if nguon not in ALLOWED_SOURCES:
                stats["dropped_kaggle"] += 1
                continue

            stats["kept_vn_sources"] += 1
            unified = unify_placeholders(row.get("text") or "")
            if len(unified) < 5:
                continue

            raw_label = (row.get("label") or "").strip().lower()
            label = "scam" if raw_label == "scam" else "normal"

            if label == "scam":
                drop_flag, reason = is_pure_promo_ad(row, unified)
                if drop_flag:
                    if reason == "quang_cao_rac":
                        stats["dropped_quang_cao_rac"] += 1
                    else:
                        stats["dropped_pure_promo_ad"] += 1
                    continue

            candidates.append(
                {
                    "orig_id": row.get("id") or "",
                    "text": unified,
                    "label": label,
                    "label_int": 1 if label == "scam" else 0,
                    "loai_lua_dao": (row.get("loai_lua_dao") or "") if label == "scam" else "normal",
                    "nguon": nguon,
                    "source_url": row.get("nguon_url") or (
                        "https://huggingface.co/datasets/trannguyenthaituan/vietnamese_sms_dataset"
                        if nguon == "hf_vietnamese_sms_dataset"
                        else ""
                    ),
                }
            )

    # Gộp phần crawl hợp lệ từ Bước 2 (nếu có)
    if CRAWLED_CSV.exists():
        with open(CRAWLED_CSV, "r", encoding="utf-8-sig", newline="") as f:
            for row in csv.DictReader(f):
                unified = unify_placeholders(row.get("text") or "")
                if len(unified) < 10:
                    continue
                stats["crawled_loaded"] += 1
                candidates.append(
                    {
                        "orig_id": row.get("id") or "",
                        "text": unified,
                        "label": "scam",
                        "label_int": 1,
                        "loai_lua_dao": "web_crawl_new",
                        "nguon": "crawled_scam_quotes",
                        "source_url": row.get("source_url") or "",
                    }
                )

    # Kiểm tra mâu thuẫn nhãn & khử trùng 100% theo norm_for_comp
    labels_by_key: dict[str, set[str]] = {}
    for item in candidates:
        k = norm_for_comp(item["text"])
        labels_by_key.setdefault(k, set()).add(item["label"])

    test_c_keys = load_test_c_keys()
    seen_keys: set[str] = set()
    clean_rows: list[dict] = []

    for item in candidates:
        k = norm_for_comp(item["text"])
        if not k:
            continue
        if len(labels_by_key[k]) > 1:
            stats["dropped_label_conflicts"] += 1
            continue
        if k in seen_keys:
            stats["dropped_internal_dups"] += 1
            continue
        if k in test_c_keys:
            stats["dropped_test_c_overlap"] += 1
            seen_keys.add(k)
            continue
        seen_keys.add(k)
        clean_rows.append(item)

    # Đánh ID sạch & chia phân tầng 70 / 15 / 15 (seed=42)
    for idx, item in enumerate(clean_rows, start=1):
        item["id"] = f"V2_{idx:05d}"

    y_all = [r["label_int"] for r in clean_rows]
    train_rows, temp_rows = train_test_split(
        clean_rows,
        test_size=0.30,
        random_state=RANDOM_SEED,
        stratify=y_all,
    )
    y_temp = [r["label_int"] for r in temp_rows]
    val_rows, test_rows = train_test_split(
        temp_rows,
        test_size=0.50,
        random_state=RANDOM_SEED,
        stratify=y_temp,
    )

    # Bổ sung 500 câu giao tiếp ngắn bình thường sạch từ splits.csv (CHỈ lấy split == 'train', label == '0')
    # vào riêng `train_v2` để cân bằng ngữ cảnh giao tiếp hằng ngày (tránh bias chỉ biết tin nhà mạng),
    # đảm bảo 0% trùng lặp với val_v2, test_v2, TEST_A, TEST_B và TEST_C.
    forbidden_eval_keys = (
        {norm_for_comp(r["text"]) for r in val_rows}
        | {norm_for_comp(r["text"]) for r in test_rows}
        | test_c_keys
    )
    existing_train_keys = {norm_for_comp(r["text"]) for r in train_rows}
    if SPLITS_V1_CSV.exists():
        with open(SPLITS_V1_CSV, "r", encoding="utf-8-sig", newline="") as f:
            for r in csv.DictReader(f):
                if (r.get("split") or "").strip().lower() in ("test_a", "test_b"):
                    forbidden_eval_keys.add(norm_for_comp(r.get("text") or ""))

    casual_pool: list[str] = []
    seen_casual: set[str] = set()
    if SPLITS_V1_CSV.exists():
        with open(SPLITS_V1_CSV, "r", encoding="utf-8-sig", newline="") as f:
            for r in csv.DictReader(f):
                if (r.get("split") or "").strip().lower() != "train" or (r.get("label") or "").strip() != "0":
                    continue
                t = norm(r.get("text") or "")
                k = norm_for_comp(t)
                if not (8 <= len(t) <= 120):
                    continue
                if CASUAL_NOISE_RE.search(t) or not VI_ACCENT_RE.search(t.lower()):
                    continue
                if k in forbidden_eval_keys or k in existing_train_keys or k in seen_casual:
                    continue
                seen_casual.add(k)
                casual_pool.append(t)

    rng = random.Random(RANDOM_SEED)
    rng.shuffle(casual_pool)
    casual_selected = casual_pool[:CASUAL_NORMAL_LIMIT]
    next_id = len(clean_rows) + 1
    for t in casual_selected:
        train_rows.append(
            {
                "id": f"V2_{next_id:05d}",
                "text": t,
                "label": "normal",
                "label_int": 0,
                "loai_lua_dao": "normal",
                "nguon": "splits_train_casual_normal",
                "source_url": "dataset_v1/splits.csv#train",
            }
        )
        next_id += 1
    stats["added_casual_normal_train_only"] = len(casual_selected)

    # Kiểm chứng tuyệt đối 0% rò rỉ giữa train/val/test và TEST_C
    train_keys = {norm_for_comp(r["text"]) for r in train_rows}
    val_keys = {norm_for_comp(r["text"]) for r in val_rows}
    test_keys = {norm_for_comp(r["text"]) for r in test_rows}

    assert len(train_keys & val_keys) == 0, "Rò rỉ train vs val!"
    assert len(train_keys & test_keys) == 0, "Rò rỉ train vs test!"
    assert len(val_keys & test_keys) == 0, "Rò rỉ val vs test!"
    assert len((train_keys | val_keys | test_keys) & test_c_keys) == 0, "Rò rỉ với TEST_C!"

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    fieldnames = ["id", "text", "label", "label_int", "loai_lua_dao", "nguon", "source_url"]

    for fname, subset in [
        ("train_v2.csv", train_rows),
        ("val_v2.csv", val_rows),
        ("test_v2.csv", test_rows),
    ]:
        with open(OUT_DIR / fname, "w", encoding="utf-8-sig", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for r in subset:
                writer.writerow({k: r[k] for k in fieldnames})

    def split_summary(subset: list[dict]) -> dict:
        c = Counter(r["label"] for r in subset)
        src = Counter(r["nguon"] for r in subset)
        return {"total": len(subset), "scam": c["scam"], "normal": c["normal"], "sources": dict(src)}

    all_final_rows = train_rows + val_rows + test_rows
    stats["final_total"] = len(all_final_rows)
    stats["final_scam"] = sum(1 for r in all_final_rows if r["label"] == "scam")
    stats["final_normal"] = sum(1 for r in all_final_rows if r["label"] == "normal")
    stats["splits"] = {
        "train_v2": split_summary(train_rows),
        "val_v2": split_summary(val_rows),
        "test_v2": split_summary(test_rows),
    }
    stats["overlap_check"] = {
        "train_val": 0,
        "train_test": 0,
        "val_test": 0,
        "all_v2_vs_test_c": 0,
    }

    with open(STATS_JSON, "w", encoding="utf-8") as f:
        json.dump(stats, f, ensure_ascii=False, indent=2)

    print("=== THỐNG KÊ XÂY DỰNG DATASET_V2 (SẠCH SPAM, CHỐNG RÒ RỈ) ===")
    print(f"- Tổng dòng thô từ VNSCAM full       : {stats['raw_total']:,}")
    print(f"- Đã loại nguồn `kaggle_vi_sms`      : -{stats['dropped_kaggle']:,}")
    print(f"- Còn lại nguồn VN thật (HF + web)   : {stats['kept_vn_sources']:,}")
    print(f"- Đã loại `quang_cao_rac`            : -{stats['dropped_quang_cao_rac']:,}")
    print(f"- Đã loại quảng cáo/KM thuần túy     : -{stats['dropped_pure_promo_ad']:,}")
    print(f"- Bổ sung từ crawl báo cảnh báo mới  : +{stats['crawled_loaded']:,}")
    print(f"- Đã loại trùng nội bộ / mâu thuẫn   : -{stats['dropped_internal_dups']} / -{stats['dropped_label_conflicts']}")
    print(f"- Đã loại trùng với TEST_C           : -{stats['dropped_test_c_overlap']:,}")
    print(f"=> TỔNG SẠCH CUỐI CÙNG (`dataset_v2`): {stats['final_total']:,} (scam={stats['final_scam']}, normal={stats['final_normal']})")
    for name, info in stats["splits"].items():
        print(f"   • {name:10s}: {info['total']:4d} mẫu (scam={info['scam']:3d}, normal={info['normal']:4d})")
    print("Kiểm tra rò rỉ (train/val/test_v2 & TEST_C): 0 dòng trùng lặp.")
    return stats


if __name__ == "__main__":
    build_dataset_v2()
