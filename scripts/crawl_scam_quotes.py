"""Thu thập có chọn lọc các đoạn trích dẫn nguyên văn tin nhắn lừa đảo từ nguồn cảnh báo công khai.

Nguyên tắc trung thực:
- Chỉ lấy các trích dẫn nguyên văn nằm trong ngoặc kép ("..." / “...”), độ dài 40–500 ký tự,
  có dấu hiệu kịch bản tin nhắn lừa đảo thực tế (loại bỏ văn phong kể chuyện/khuyến cáo của nhà báo).
- Tự động ẩn danh SĐT (<PHONE>), STK (<BANK_ACC>), số tiền (<MONEY>).
- Lưu kết quả kèm `source_url` và `collected_date` vào `dataset_v2/crawled_scam_quotes.csv` (UTF-8-SIG).
- Nếu nguồn chặn hoặc chỉ lọc được ít mẫu nguyên văn, ghi nhận đúng số lượng thực tế, KHÔNG sinh dữ liệu giả.
"""

import argparse
import csv
import html
import re
import sys
import time
import unicodedata
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import date
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from scripts.text_normalize import norm, norm_for_comp

DEFAULT_OUT = BASE_DIR / "dataset_v2" / "crawled_scam_quotes.csv"

RSS_SOURCES = [
    "https://vnexpress.net/rss/phap-luat.rss",
    "https://dantri.com.vn/rss/phap-luat.rss",
    "https://tuoitre.vn/rss/phap-luat.rss",
    "https://thanhnien.vn/rss/thoi-su/phap-luat.rss",
]

HTML_LISTING_SOURCES = [
    "https://tuoitre.vn/canh-bao-lua-dao.html",
    "https://cand.com.vn/phap-luat/",
    "https://chongluadao.vn/",
]

SCAM_URL_OR_TITLE_KEYWORDS = (
    "lừa đảo",
    "lua-dao",
    "giả mạo",
    "gia-mao",
    "mạo danh",
    "mao-danh",
    "tin nhắn",
    "tin-nhan",
    "chiếm đoạt",
    "chiem-doat",
    "canh-bao",
    "cảnh báo",
    "otp",
    "vneid",
    "phishing",
)

# Cụm từ thường xuất hiện trong lời nhà báo / công an khuyến cáo (KHÔNG phải tin nhắn lừa đảo)
REPORTER_OR_WARNING_EXCLUDE = (
    "cơ quan công an",
    "khuyến cáo người dân",
    "người dân cần",
    "đề nghị người dân",
    "tuyệt đối không",
    "không cung cấp mã otp",
    "không chuyển tiền cho",
    "hội đồng xét xử",
    "tại cơ quan điều tra",
    "bị cáo khai",
    "bị hại trình báo",
    "theo cơ quan chức năng",
    "theo điều tra",
    "luật sư",
    "phóng viên",
    "thủ đoạn lừa đảo",
    "chiêu trò lừa đảo",
    "cảnh giác trước",
)

# Dấu hiệu kịch bản tin nhắn lừa đảo gửi trực tiếp tới nạn nhân
SCAM_DIRECT_ADDRESS_CUES = (
    "quý khách",
    "quy khach",
    "tài khoản của bạn",
    "tai khoan cua ban",
    "thuê bao của",
    "đơn hàng của bạn",
    "chúc mừng bạn",
    "bạn đã trúng",
    "mời bạn",
    "thông báo từ",
    "vui lòng truy cập",
    "vui lòng bấm",
    "vui lòng đăng nhập",
    "vui lòng xác minh",
    "vui lòng xác thực",
    "vui lòng chuyển",
    "xin chào",
)

SCAM_ACTION_CUES = (
    "otp",
    "đường link",
    "click",
    "bấm vào",
    "truy cập",
    "đăng nhập",
    "xác minh",
    "xác thực",
    "bị khóa",
    "tạm khóa",
    "hết hạn",
    "đóng phí",
    "phí hồ sơ",
    "chuyển khoản",
    "nhận quà",
    "trúng thưởng",
    "hoa hồng",
    "làm nhiệm vụ",
    "cộng tác viên",
    "phạt nguội",
    "vneid",
    "http://",
    "https://",
    ".top",
    ".vip",
    ".xyz",
    ".icu",
)

VN_PHONE_RE = re.compile(r"(?<!\d)(?:\+?84|0)(?:[\s.\-]*\d){9}(?!\d)")
BANK_ACC_RE = re.compile(r"(?i)(?:stk|số\s*tài\s*khoản|so\s*tk|tài\s*khoản)\s*[:\-]?\s*(\d{8,16})\b")
MONEY_RE = re.compile(r"\b\d{1,3}(?:[.,]\d{3})+\s*(?:đ|đồng|vnd|vnđ)\b|\b\d+(?:[.,]\d+)?\s*(?:triệu|tỷ|tr|k)\s*(?:đ|đồng|vnd)?\b", re.I)

BRACKET_MAP = {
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
    "[OTP]": "<OTP>",
}
BRACKET_RE = re.compile(
    r"\[(?:PHONE|SDT|NUMBER|MONEY|BANK_ACC|STK|TEN|NAME|TIME|DATE|OTP)\]",
    flags=re.IGNORECASE,
)


def fetch_url(url: str, timeout: int = 10) -> str | None:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36",
            "Accept-Language": "vi-VN,vi;q=0.9,en;q=0.5",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            if resp.status != 200:
                return None
            return resp.read().decode("utf-8", errors="ignore")
    except Exception:
        return None


def collect_article_urls(max_articles: int = 30) -> tuple[list[str], dict[str, int]]:
    urls: list[str] = []
    seen: set[str] = set()
    source_stats: dict[str, int] = {}

    # 1. Ưu tiên chuyên mục cảnh báo lừa đảo chuyên biệt trước
    for page_url in HTML_LISTING_SOURCES:
        page_html = fetch_url(page_url, timeout=10)
        count_added = 0
        if page_html:
            for href in re.findall(r'href=["\']([^"\']+)["\']', page_html):
                full_url = urllib.parse.urljoin(page_url, href)
                low = full_url.lower()
                if full_url in seen or full_url == page_url:
                    continue
                if not low.startswith(("http://", "https://")):
                    continue
                if any(ext in low for ext in (".css", ".js", ".png", ".jpg", ".svg", ".ico", ".xml", "#")):
                    continue
                if any(k in low for k in ("lua-dao", "gia-mao", "mao-danh", "tin-nhan", "canh-bao", "chiem-doat")):
                    if re.search(r"(\.html|\.htm|/i\d+/|/\d{6,})", low):
                        seen.add(full_url)
                        urls.append(full_url)
                        count_added += 1
        source_stats[page_url] = count_added

    # 2. Bổ sung bài liên quan từ RSS chính thống
    for rss_url in RSS_SOURCES:
        xml_text = fetch_url(rss_url, timeout=10)
        count_added = 0
        if xml_text:
            try:
                root = ET.fromstring(xml_text)
                for item in root.findall(".//item"):
                    title = html.unescape(item.findtext("title") or "")
                    desc = html.unescape(item.findtext("description") or "")
                    link = (item.findtext("link") or "").strip()
                    blob = (title + " " + desc + " " + link).lower()
                    if link and link not in seen and any(k in blob for k in SCAM_URL_OR_TITLE_KEYWORDS):
                        seen.add(link)
                        urls.append(link)
                        count_added += 1
            except ET.ParseError:
                pass
        source_stats[rss_url] = count_added

    return urls[:max_articles], source_stats


def html_to_paragraphs(raw_html: str) -> list[str]:
    cleaned = re.sub(r"(?is)<(script|style|noscript|header|footer|nav|aside)[^>]*>.*?</\1>", " ", raw_html)
    paragraphs: list[str] = []
    for m in re.findall(r"(?is)<p[^>]*>(.*?)</p>", cleaned):
        txt = re.sub(r"(?is)<[^>]+>", " ", m)
        txt = html.unescape(txt)
        txt = norm(txt)
        if len(txt) >= 40:
            paragraphs.append(txt)
    return paragraphs


def anonymize_quote(text: str) -> str:
    s = unicodedata.normalize("NFC", text)
    s = BRACKET_RE.sub(lambda m: BRACKET_MAP.get(m.group(0).upper(), m.group(0)), s)
    s = VN_PHONE_RE.sub("<PHONE>", s)
    s = BANK_ACC_RE.sub(lambda m: m.group(0).replace(m.group(1), "<BANK_ACC>"), s)
    s = MONEY_RE.sub("<MONEY>", s)
    return norm(s)


def is_valid_verbatim_scam_quote(quote: str) -> bool:
    q = norm(quote)
    if not (45 <= len(q) <= 500):
        return False
    # Loại mảnh câu bị cắt giữa chừng (bắt đầu bằng dấu phẩy hoặc chữ thường không phải mở đầu tin nhắn)
    if q[0] in ",.;:!?-–—" or (q[0].islower() and not q.startswith(("http", "www"))):
        return False
    low = q.lower()
    if any(bad in low for bad in REPORTER_OR_WARNING_EXCLUDE):
        return False
    if any(frag in low for frag in ("sau đó yêu cầu", "bị hại", "nạn nhân", "đối tượng", "cảnh sát cho biết")):
        return False
    has_action = any(cue in low for cue in SCAM_ACTION_CUES)
    has_address = any(cue in low for cue in SCAM_DIRECT_ADDRESS_CUES)
    return has_action and has_address


def extract_quotes_from_article(article_html: str) -> list[str]:
    found: list[str] = []
    # Chỉ khớp ngoặc kép mở-đóng đúng cặp (“...” hoặc "..." không cắt ngang)
    curly_re = re.compile(r"“([^“”]{45,500})”")
    straight_re = re.compile(r'(?:^|[\s:(])"([^"]{45,500})"(?=[\s.,;!?)]|$)')
    for para in html_to_paragraphs(article_html):
        candidates = curly_re.findall(para) + straight_re.findall(para)
        for q in candidates:
            if is_valid_verbatim_scam_quote(q):
                found.append(anonymize_quote(q))
    return found


def run_crawl(max_articles: int, out_path: Path) -> int:
    today_str = date.today().isoformat()
    print(f"Đang thu thập liên kết bài cảnh báo công khai (tối đa {max_articles} bài)...")
    article_urls, source_stats = collect_article_urls(max_articles=max_articles)

    print("Thống kê liên kết tìm được theo nguồn:")
    for src, cnt in source_stats.items():
        print(f"  - {src}: {cnt} bài liên quan")

    fetched_ok = 0
    seen_quotes: set[str] = set()
    rows: list[dict] = []

    for idx, url in enumerate(article_urls, start=1):
        body = fetch_url(url, timeout=10)
        if body:
            fetched_ok += 1
            for q in extract_quotes_from_article(body):
                key = norm_for_comp(q)
                if key and key not in seen_quotes:
                    seen_quotes.add(key)
                    rows.append(
                        {
                            "id": f"CRAWL_{len(rows) + 1:03d}",
                            "text": q,
                            "label": "scam",
                            "source_url": url,
                            "collected_date": today_str,
                            "notes": "Trich dan nguyen van trong ngoac kep tu bai canh bao cong khai",
                        }
                    )
        time.sleep(0.25)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = ["id", "text", "label", "source_url", "collected_date", "notes"]
    with open(out_path, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print(
        f"\nHoàn tất crawl: đã tải thành công {fetched_ok}/{len(article_urls)} bài, "
        f"lọc được {len(rows)} trích dẫn tin nhắn lừa đảo nguyên văn hợp lệ."
    )
    print(f"Đã lưu tệp: {out_path}")
    for r in rows[:5]:
        print(f"  [{r['id']}] {r['text'][:120]}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Crawl có chọn lọc trích dẫn nguyên văn tin nhắn lừa đảo từ nguồn cảnh báo công khai."
    )
    parser.add_argument("--max-articles", type=int, default=25, help="Số bài viết tối đa cần quét (mặc định: 25).")
    parser.add_argument("--out", default=str(DEFAULT_OUT), help="Đường dẫn file CSV đầu ra.")
    args = parser.parse_args()
    out_path = Path(args.out)
    if not out_path.is_absolute():
        out_path = BASE_DIR / out_path
    return run_crawl(max_articles=args.max_articles, out_path=out_path)


if __name__ == "__main__":
    raise SystemExit(main())
