"""Tải và chuẩn hóa tập dữ liệu mở từ Hugging Face sang định dạng TEST_C.

Nguồn: https://huggingface.co/datasets/trannguyenthaituan/vietnamese_sms_phishing_sample
Xuất tệp CSV mã hóa `utf-8-sig` đúng 7 cột chuẩn `dataset_v1/test_real_template.csv`.
Chỉ dùng thư viện chuẩn Python (`urllib.request`, `csv`, `random`, `re`).
"""

import argparse
import csv
import io
import random
import re
import sys
import urllib.request
from collections import Counter
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

HF_DATASET_URL = "https://huggingface.co/datasets/trannguyenthaituan/vietnamese_sms_phishing_sample"
HF_RAW_CSV_URL = (
    "https://huggingface.co/datasets/trannguyenthaituan/"
    "vietnamese_sms_phishing_sample/resolve/main/sample_300.csv"
)
COLLECTED_DATE = "2026-12-03"
RANDOM_SEED = 42

REQUIRED_COLUMNS = [
    "id",
    "text",
    "label",
    "category",
    "source_url",
    "collected_date",
    "notes",
]

# Chuyển các thẻ ẩn danh dạng [TAG] của nguồn sang chuẩn <TAG> của dự án.
# Giữ nguyên tiền tố nhà mạng [TB], [QC] vì đây là ký hiệu bản tin SMS thực tế.
PLACEHOLDER_MAP = {
    "[PHONE]": "<PHONE>",
    "[BANK_ACC]": "<BANK_ACC>",
    "[NAME]": "<NAME>",
    "[MONEY]": "<MONEY>",
    "[NUMBER]": "<NUMBER>",
    "[TIME]": "<TIME>",
    "[DATE]": "<DATE>",
    "[POINT]": "<POINT>",
    "[OTP]": "<OTP>",
}

PLACEHOLDER_RE = re.compile(
    r"\[(?:PHONE|BANK_ACC|NAME|MONEY|NUMBER|TIME|DATE|POINT|OTP)\]",
    flags=re.IGNORECASE,
)

# Các dấu hiệu rõ ràng của tin nhắn lừa đảo / spam độc hại trong sample_300.csv
SCAM_DOMAIN_RE = re.compile(
    r"(?:\.(?:top|vip|icu|xyz|cc|me|link|tech|club|site|buzz|cyou|cfd|shop)\b|"
    r"vietinbamk\.com|tech-com-?\s*priority\.com|icloud\.co/|tnews\.to/|vn-gll|vn-ctt|vn-mtt|i-pay\.)",
    flags=re.IGNORECASE,
)

SCAM_KEYWORD_PATTERNS = [
    "tuyen dung nhan vien",
    "ban thoi gian",
    "lam viec tai nha",
    "xu ly don hang",
    "cong viec online",
    "nhiem vu",
    "hoa hong",
    "nhan loc",
    "tan thu",
    "nap dau",
    "nap lan dau",
    "song bac",
    "quy-bhtn",
    "quy b/h/t/n",
    "qua han tai khoan se bi khoa",
    "dang nhap tren thiet bi khac",
    "dang tieu dung o nuoc ngoai",
    "dich vu tai chinh toan cau",
    "chuong trinh quang cao tren tiktok",
    "phi giao thong",
    "tri-benh",
    "phap luan cong",
    "trung thuong",
    "giai dac biet",
    "phieu qua tang",
    "nhan ngay phan thuong",
    "sap het han",
    "het han hom nay",
    "doi diem ngay",
]

# Các dấu hiệu rõ ràng của tin nhắn hợp lệ (HAM) từ nhà mạng, ngân hàng, trường học
HAM_PATTERNS = [
    "[tb]",
    "[qc]",
    "(qc)",
    "viettel++",
    "my viettel",
    "viettel.vn/",
    "momo.vn",
    "vndirect kinh chuc",
    "truong dh fpt",
    "trường đh fpt",
    "dat hang thanh cong",
    "chuyen tien nhanh 247",
    "thanh toan qr",
    "ma otp xac thuc gd",
    "da duoc thanh toan",
    "bam goi *098",
    "soan qua gui 191",
    "thong tu 08/",
    "thông tư 08/",
]


def resolve_path(raw_path: str) -> Path:
    p = Path(raw_path)
    return p if p.is_absolute() else (BASE_DIR / p)


def normalize_text(text: str) -> str:
    cleaned = PLACEHOLDER_RE.sub(
        lambda m: PLACEHOLDER_MAP.get(m.group(0).upper(), m.group(0)),
        str(text or ""),
    )
    cleaned = " ".join(cleaned.split())
    return cleaned


def strip_accents_light(text: str) -> str:
    """Chuyển sơ bộ về chữ thường không dấu để đối chiếu từ khóa ổn định."""
    table = str.maketrans(
        "àáảãạăằắẳẵặâầấẩẫậèéẻẽẹêềếểễệìíỉĩịòóỏõọôồốổỗộơờớởỡợùúủũụưừứửữựỳýỷỹỵđ"
        "ÀÁẢÃẠĂẰẮẲẴẶÂẦẤẨẪẬÈÉẺẼẸÊỀẾỂỄỆÌÍỈĨỊÒÓỎÕỌÔỒỐỔỖỘƠỜỚỞỠỢÙÚỦŨỤƯỪỨỬỮỰỲÝỶỸỴĐ",
        "aaaaaaaaaaaaaaaaaeeeeeeeeeeeiiiiiooooooooooooooooouuuuuuuuuuuyyyyyd"
        "aaaaaaaaaaaaaaaaaeeeeeeeeeeeiiiiiooooooooooooooooouuuuuuuuuuuyyyyyd",
    )
    return text.translate(table).lower()


def infer_binary_label(raw_row: dict, normalized_text: str) -> tuple[str | None, bool]:
    """Xác định nhãn `scam` / `normal`.

    Trả về `(label, is_from_upstream_col)`.
    - Nếu tệp nguồn có sẵn cột `label`, ưu tiên ánh xạ trực tiếp (HAM->normal, SPAM->scam).
    - Nếu tệp nguồn chỉ có `(message_id, text)` (như `sample_300.csv`), phân loại sơ bộ
      bằng luật độc lập dựa trên tên miền giả mạo / mẫu tin hợp lệ rõ ràng.
    """
    raw_label = (raw_row.get("label") or "").strip().lower()
    if raw_label in ("ham", "normal", "0"):
        return "normal", True
    if raw_label in ("spam", "scam", "phishing", "1"):
        return "scam", True

    low = strip_accents_light(normalized_text)

    # Ưu tiên nhận diện tên miền giả mạo / scam rõ ràng trước
    is_spoofed_scam = bool(
        re.search(
            r"(?:\.(?:top|vip|icu|xyz|cc|me|tech|club|site|buzz|cyou|cfd|shop)\b|"
            r"vietinbamk\.com|tech-com-?\s*priority\.com|vietcompriority\.com|v-c-b-priority\.com|"
            r"icloud\.co/|tnews\.to/|vn-gll|vn-ctt|vn-mtt|i-pay\.|saqew\.link|expertinvisalign\.online)",
            normalized_text,
            flags=re.IGNORECASE,
        )
    )
    if is_spoofed_scam:
        return "scam", False

    # Nhận diện các bản tin hợp lệ rõ ràng từ nhà mạng/ngân hàng/trường học
    # (bao gồm link chính thức myvt.page.link, viettel.vn, myclip.vn, momo.vn)
    if any(k in low for k in HAM_PATTERNS) or "myvt.page.link" in low or "myclip.vn" in low:
        return "normal", False

    if SCAM_DOMAIN_RE.search(normalized_text) or any(k in low for k in SCAM_KEYWORD_PATTERNS):
        return "scam", False

    return None, False


def assign_scam_category(normalized_text: str) -> str:
    """Gán sơ bộ 1 trong 5 nhóm lừa đảo hợp lệ của dự án."""
    low = strip_accents_light(normalized_text)

    # 1. Job Scam
    if any(
        k in low
        for k in (
            "tuyen dung",
            "tuyen nhan vien",
            "ban thoi gian",
            "lam viec tai nha",
            "cong viec online",
            "part time",
            "thu nhap",
            "hoa hong",
            "tien luong",
            "xu ly don hang",
        )
    ):
        return "Job Scam"

    # 2. Fake Delivery Scam
    if any(
        k in low
        for k in (
            "phi ship",
            "giao hang",
            "shipper",
            "buu dien",
            "van chuyen",
            "don hang cua ban",
        )
    ):
        return "Fake Delivery Scam"

    # 3. Prize Scam
    if any(
        k in low
        for k in (
            "trung thuong",
            "trung giai",
            "giai dac biet",
            "phieu qua tang",
            "nhan ngay phan thuong",
            "tang qua tan thu",
            "nhan loc",
            "doi diem ngay",
            "vietcom priority",
            "sap het han",
            "het han hom nay",
        )
    ):
        return "Prize Scam"

    # 4. Banking Scam
    if any(
        k in low
        for k in (
            "vietcombank",
            "vietinbank",
            "vietinbamk",
            "techcombank",
            "techcom",
            "tech-com",
            "mb bank",
            "(acb)",
            "acb.",
            "shb.",
            "bidv",
            "agribank",
            "sacombank",
            "vpbank",
            "ngan hang",
            "tai khoan cua ban",
            "the tin dung",
            "so du",
            "chuyen khoan",
        )
    ):
        return "Banking Scam"

    # 5. Mặc định: Phishing Scam (link lạ, giả mạo chung, BHTN, iCloud, dịch vụ công...)
    return "Phishing Scam"


def fetch_hf_rows(url: str = HF_RAW_CSV_URL) -> list[dict]:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "AntiScamAssistant-PrepareTestC/1.0"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        raw_text = resp.read().decode("utf-8-sig")
    return list(csv.DictReader(io.StringIO(raw_text)))


def build_dataset(raw_rows: list[dict], limit: int, seed: int = RANDOM_SEED) -> list[dict]:
    scam_pool: list[dict] = []
    normal_pool: list[dict] = []
    seen_texts: set[str] = set()

    for idx, row in enumerate(raw_rows, start=1):
        msg_id = (row.get("message_id") or f"ROW_{idx:03d}").strip()
        norm_text = normalize_text(row.get("text") or "")
        if len(norm_text) < 10:
            continue

        dedup_key = norm_text.lower()
        if dedup_key in seen_texts:
            continue

        label, from_upstream = infer_binary_label(row, norm_text)
        if label is None:
            continue

        seen_texts.add(dedup_key)
        category = "Normal Message" if label == "normal" else assign_scam_category(norm_text)

        if from_upstream:
            note = f"HF vietnamese_sms_phishing_sample ({msg_id}; can ra soat lai category neu can)"
        else:
            note = f"HF vietnamese_sms_phishing_sample ({msg_id}; gan nhan so bo tu text, can ra soat lai)"

        item = {
            "orig_id": msg_id,
            "text": norm_text,
            "label": label,
            "category": category,
            "source_url": HF_DATASET_URL,
            "collected_date": COLLECTED_DATE,
            "notes": note,
        }

        if label == "scam":
            scam_pool.append(item)
        else:
            normal_pool.append(item)

    rng = random.Random(seed)
    rng.shuffle(scam_pool)
    rng.shuffle(normal_pool)

    # Tỷ lệ mặc định 70% scam / 30% normal (với limit=50 -> 35 scam + 15 normal)
    target_scam = round(limit * 0.7)
    target_normal = limit - target_scam

    take_scam = min(target_scam, len(scam_pool))
    take_normal = min(target_normal, len(normal_pool))

    # Nếu 1 nhóm không đủ, bù từ nhóm còn lại để đạt đủ `--limit` nếu có thể
    remaining = limit - (take_scam + take_normal)
    if remaining > 0 and len(scam_pool) > take_scam:
        add_s = min(remaining, len(scam_pool) - take_scam)
        take_scam += add_s
        remaining -= add_s
    if remaining > 0 and len(normal_pool) > take_normal:
        add_n = min(remaining, len(normal_pool) - take_normal)
        take_normal += add_n

    selected = scam_pool[:take_scam] + normal_pool[:take_normal]
    rng.shuffle(selected)

    output_rows: list[dict] = []
    for i, item in enumerate(selected, start=1):
        output_rows.append(
            {
                "id": f"REAL_{i:03d}",
                "text": item["text"],
                "label": item["label"],
                "category": item["category"],
                "source_url": item["source_url"],
                "collected_date": item["collected_date"],
                "notes": item["notes"],
            }
        )

    return output_rows


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Tải và chuẩn hóa tập dữ liệu mở Hugging Face "
            "`trannguyenthaituan/vietnamese_sms_phishing_sample` "
            "sang định dạng chuẩn 7 cột `dataset_v1/test_real.csv`."
        )
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=50,
        help="Tổng số mẫu cần trích xuất (mặc định: 50, tỷ lệ ~35 scam / 15 normal).",
    )
    parser.add_argument(
        "--out",
        default="dataset_v1/test_real.csv",
        help="Đường dẫn tệp CSV đầu ra (mặc định: dataset_v1/test_real.csv).",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_arg_parser()
    args = parser.parse_args(argv)

    if args.limit <= 0:
        print("[LỖI] Tham số --limit phải là số nguyên dương.", file=sys.stderr)
        return 1

    out_path = resolve_path(args.out)

    print(f"Đang tải dữ liệu từ: {HF_RAW_CSV_URL}")
    try:
        raw_rows = fetch_hf_rows(HF_RAW_CSV_URL)
    except Exception as exc:
        print(f"[LỖI MẠNG] Không thể tải dữ liệu từ Hugging Face: {exc}", file=sys.stderr)
        return 1

    print(f"Đã tải {len(raw_rows)} dòng thô từ Hugging Face.")
    output_rows = build_dataset(raw_rows, limit=args.limit, seed=RANDOM_SEED)

    if not output_rows:
        print("[LỖI] Không trích xuất được mẫu hợp lệ nào.", file=sys.stderr)
        return 1

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=REQUIRED_COLUMNS)
        writer.writeheader()
        writer.writerows(output_rows)

    label_counts = Counter(r["label"] for r in output_rows)
    cat_counts = Counter(r["category"] for r in output_rows)

    print(f"\nĐã xuất {len(output_rows)} mẫu chuẩn UTF-8-SIG tại: {out_path}")
    print("Phân bố theo `label`:")
    for lbl, cnt in sorted(label_counts.items()):
        print(f"  - {lbl:10s}: {cnt}")
    print("Phân bố theo `category`:")
    for cat, cnt in sorted(cat_counts.items()):
        print(f"  - {cat:20s}: {cnt}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
