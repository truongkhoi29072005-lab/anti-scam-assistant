import json
import os
import re
import sys
import joblib

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from scripts.text_normalize import (
    ZERO_WIDTH_RE,
    norm,
    normalize_anti_evasion,
    strip_vietnamese_accents,
)

model_path = os.path.join(BASE_DIR, "model", "v2", "model_v2.joblib")
threshold_path = os.path.join(BASE_DIR, "model", "v2", "model_v2_info.json")

AI_THRESHOLD = 0.45
try:
    if os.path.exists(threshold_path):
        with open(threshold_path, "r", encoding="utf-8") as _tf:
            AI_THRESHOLD = float(json.load(_tf).get("chosen_threshold", 0.45))
except Exception as e:
    print("Threshold load warning (using fallback 0.45):", e)

model = None

try:
    if os.path.exists(model_path):
        model = joblib.load(model_path)
        print(f"✅ Message AI v2 loaded (threshold={AI_THRESHOLD:.2f})")

except Exception as e:
    print("Load error:", e)


# ==========================================================================
# 1. WHITELIST TÊN MIỀN CHÍNH THỨC & BỘ PHÁT HIỆN TÊN MIỀN BIẾN THỂ / TYPOSQUATTING
# ==========================================================================
OFFICIAL_ROOT_DOMAINS = (
    # Ngân hàng lớn tại Việt Nam
    "vietcombank.com.vn",
    "techcombank.com.vn",
    "techcombank.com",
    "bidv.com.vn",
    "vietinbank.vn",
    "mbbank.com.vn",
    "acb.com.vn",
    "vpbank.com.vn",
    "agribank.com.vn",
    "tpb.vn",
    "sacombank.com.vn",
    "shb.com.vn",
    "hdbank.com.vn",
    "vib.com.vn",
    "ocb.com.vn",
    # Nhà mạng & ví điện tử chính thống
    "viettel.vn",
    "myvt.page.link",
    "vtmoney.onelink.me",
    "mobifone.vn",
    "vinaphone.com.vn",
    "vnpt.com.vn",
    "momo.vn",
    "zalo.me",
    "myclip.vn",
    "fzone.vn",
    # Đơn vị giao vận chính thống
    "ghn.vn",
    "ghtk.vn",
    "viettelpost.com.vn",
)

HIGH_RISK_TLDS = (
    "top",
    "xyz",
    "vip",
    "cc",
    "click",
    "online",
    "icu",
    "tk",
    "cfd",
    "cyou",
    "buzz",
    "shop",
    "club",
    "work",
    "site",
    "me",
    "link",
    "tech",
    "to",
)

VALID_DOMAIN_TLDS = set(HIGH_RISK_TLDS) | {
    "com",
    "vn",
    "net",
    "org",
    "gov",
    "edu",
    "co",
    "info",
    "io",
    "app",
    "pro",
    "biz",
    "asia",
}

BRAND_IMPERSONATION_FRAGMENTS = (
    "vietcom",
    "vcb",
    "v-c-b",
    "bidv",
    "techcom",
    "tech-com",
    "vietin",
    "mbbank",
    "mb-xacminh",
    "mb-bank",
    "agribank",
    "sacombank",
    "vpbank",
    "tpbank",
    "acb.",
    "acb-",
    "shb.",
    "shb-",
    "vneid",
    "cong-an",
    "congan",
    "bo-congan",
    "dichvucong",
    "dichvucon",
    "dinhdanh",
    "phatnguoi",
    "ghn-",
    "ghtk-",
    "viettel-",
    "viettelpost-",
    "vnpost-",
    "vnptdiem",
    "vnpt-",
    "whastxpp",
    "icloud",
    "xacminh",
    "xacthuc",
    "capnhat",
    "priority",
    "baohiem",
    "hoanthue",
)

_TLD_ALTERNATION = "|".join(sorted(VALID_DOMAIN_TLDS, key=len, reverse=True))

DOMAIN_CANDIDATE_RE = re.compile(
    r"(?<![a-z0-9@])(?:https?://)?(?:www\.)?"
    r"([a-z0-9](?:[a-z0-9\-]{0,61}[a-z0-9])?(?:\.[a-z0-9](?:[a-z0-9\-]{0,61}[a-z0-9])?)+)"
    r"(?:/[^\s]*)?",
    flags=re.IGNORECASE,
)

# Bắt trường hợp cố tình chèn dấu cách trước đuôi .vip/.top (vd: techcombank.vn-ctt .vip)
SPACED_TLD_RE = re.compile(
    r"(?<![a-z0-9@])(?:https?://)?(?:www\.)?"
    r"([a-z0-9][a-z0-9\-\.]{3,60})\s+\.?(top|vip|xyz|icu|cc|click|online|tk|cfd|cyou|site|shop|link)\b",
    flags=re.IGNORECASE,
)

# Bắt dấu chấm bị chèn khoảng trắng phía trước đuôi tên miền (vd: vneid-xacminh . xyz hoặc vietcombank . top)
# Yêu cầu có khoảng trắng trước dấu chấm để không ghép nhầm dấu chấm cuối câu như "Policy. Click"
SPACED_DOT_TLD_RE = re.compile(
    rf"([a-z0-9\-]{{2,}})\s+\.\s*({_TLD_ALTERNATION})\b",
    flags=re.IGNORECASE,
)

LURE_DOMAIN_CONTEXT = (
    "dang nhap",
    "truy cap",
    "bam vao",
    "click",
    "xac minh",
    "xac thuc",
    "cap nhat",
    "sinh trac",
    "doi diem",
    "quy doi",
    "huy giao dich",
    "doi mat khau",
    "nhan qua",
    "nhan tien",
    "nhan loc",
    "nhan code",
    "dang ky nhan",
    "nap dau",
    "nap tien",
    "tan thu",
    "vneid",
    "phi giao thong",
    "hoan thue",
    "song bac",
    "rut tien",
    "qua han",
    "bi khoa",
    "khoa tai khoan",
    "tat vinh vien",
    "tri-benh",
    "xem vi tri",
    "trung thuong",
)

_NEGATION_PREFIXES = (
    "khong ",
    "ko ",
    "k ",
    "dung ",
    "tranh ",
    "tuyet doi khong ",
    "khong bao gio ",
    "khong duoc ",
)

_DOMAIN_LEET_MAP = str.maketrans({"0": "o", "1": "i", "3": "e", "4": "a", "5": "s"})


def strip_accents(text):
    return strip_vietnamese_accents(text)


def clean_text(text):
    return normalize_anti_evasion(text)["clean"]


def _has_positive_phrase(text_ascii, phrase):
    """Kiểm tra cụm từ có xuất hiện ở dạng khẳng định (không bị phủ định ngay phía trước)."""
    start = 0
    plen = len(phrase)
    while True:
        idx = text_ascii.find(phrase, start)
        if idx == -1:
            return False
        prefix = text_ascii[max(0, idx - 22) : idx]
        if not any(prefix.endswith(neg) for neg in _NEGATION_PREFIXES):
            return True
        start = idx + plen


def _has_any_positive(text_ascii, phrases):
    return any(_has_positive_phrase(text_ascii, p) for p in phrases)


def is_whitelisted_domain(domain):
    d = domain.lower().strip(".")
    if d.endswith(".gov.vn"):
        return True
    for root in OFFICIAL_ROOT_DOMAINS:
        if d == root or d.endswith("." + root):
            return True
    return False


def _prepare_domain_scan_text(raw_message):
    """Khử các biến thể ẩn/chẻ tên miền (zero-width, [.], (.), hxxp://, khoảng trắng quanh dấu chấm)."""
    s = ZERO_WIDTH_RE.sub("", str(raw_message or ""))
    s = re.sub(r"\bhxxps?://", lambda m: m.group(0).replace("xx", "tt"), s, flags=re.IGNORECASE)
    s = re.sub(r"\[\.\]|\(\.\)|\{\.\}", ".", s)
    s = SPACED_DOT_TLD_RE.sub(r"\1.\2", s)
    return s


def extract_suspicious_domains(raw_message, text_ascii=""):
    """Trích xuất tên miền nghi vấn/giả mạo thương hiệu kể cả khi không có http(s):// hoặc bị biến thể."""
    scan_text = _prepare_domain_scan_text(raw_message)
    ascii_ctx = text_ascii or normalize_anti_evasion(raw_message)["ascii"]
    has_lure_ctx = any(k in ascii_ctx for k in LURE_DOMAIN_CONTEXT)

    candidates = []
    seen = set()

    for m in DOMAIN_CANDIDATE_RE.finditer(scan_text):
        d = m.group(1).lower().rstrip(".,;:!?)")
        if d not in seen:
            seen.add(d)
            candidates.append(d)

    for m in SPACED_TLD_RE.finditer(scan_text):
        prefix = m.group(1).lower().rstrip(".")
        tld = m.group(2).lower()
        if "." in prefix or "-" in prefix:
            d = f"{prefix}.{tld}"
            if d not in seen:
                seen.add(d)
                candidates.append(d)

    suspicious = []
    for domain in candidates:
        parts = domain.split(".")
        if len(parts) < 2:
            continue
        tld = parts[-1]
        # Tránh bắt nhầm số thập phân (1.5, 100.000) hoặc dấu chấm nối câu thông thường
        if tld not in VALID_DOMAIN_TLDS:
            continue
        if all(p.isdigit() for p in parts):
            continue
        if is_whitelisted_domain(domain):
            continue

        domain_leet = domain.translate(_DOMAIN_LEET_MAP)
        is_brand_spoof = any(
            (frag in domain or frag in domain_leet)
            for frag in BRAND_IMPERSONATION_FRAGMENTS
        )
        is_high_risk_tld = tld in HIGH_RISK_TLDS

        # Gắn cờ nếu nhái thương hiệu/typosquatting HOẶC đuôi rủi ro cao (đặc biệt kèm ngữ cảnh dẫn dụ)
        if is_brand_spoof:
            suspicious.append(domain)
        elif is_high_risk_tld and (
            tld in ("top", "xyz", "vip", "cc", "icu", "tk", "click", "cfd", "cyou")
            or has_lure_ctx
        ):
            suspicious.append(domain)

    return suspicious


# ==========================================================================
# 2. SAFE-CONTEXT GUARD & BỘ LUẬT CỤM HÀNH VI (6 NHÓM, CHỐNG LÁCH LUẬT)
# ==========================================================================
def _has_non_whitelisted_url(raw_message):
    scan_text = _prepare_domain_scan_text(raw_message)
    low_scan = scan_text.lower()
    if any(u in low_scan for u in ("http://", "https://", "www.")):
        urls_in_text = [
            m.group(1).lower().rstrip(".,;:!?)")
            for m in DOMAIN_CANDIDATE_RE.finditer(scan_text)
        ]
        if any(not is_whitelisted_domain(u) for u in urls_in_text if "." in u):
            return True
    return False


def is_safe_official_context(raw_message, text_ascii, suspicious_domains):
    """Nhận diện tin thật/khuyến cáo an toàn chính thống (OTP có khuyến cáo bảo mật,
    bản tin nhà mạng hợp lệ, hoặc tin cảnh báo phòng chống lừa đảo không kèm link/yêu cầu xấu).
    """
    if suspicious_domains or _has_non_whitelisted_url(raw_message):
        return False

    # Kiểm tra các dấu hiệu lừa đảo khẳng định (đã loại trừ câu phủ định như "không cung cấp OTP")
    hard_positive_scam_signals = (
        "nhap otp",
        "cung cap otp",
        "gui ma otp",
        "gui otp",
        "lenh bat",
        "khoi to",
        "vu an rua tien",
        "trieu tap lam viec",
        "dong phi",
        "phi ho so",
        "phi ship",
        "trung thuong",
        "trung giai",
        "giai dac biet",
        "hoa hong",
        "lam nhiem vu",
        "chuyen khoan ngay",
        "nap dau",
        "nap lan dau",
        "xac minh tai khoan",
        "cap nhat sinh trac",
        "cap nhat vneid",
        "cai dat vneid",
        "dong bo vneid",
        "tai khoan bi khoa",
        "tai khoan cua ban bi khoa",
        "mo lai tai khoan",
    )
    if _has_any_positive(text_ascii, hard_positive_scam_signals):
        return False

    # 1. Tin OTP giao dịch ngân hàng có câu khuyến cáo không chia sẻ OTP
    has_otp_mention = ("otp" in text_ascii) or ("ma xac thuc" in text_ascii)
    has_anti_share = any(
        w in text_ascii
        for w in (
            "khong gui otp",
            "khong cung cap otp",
            "khong cung cap ma otp",
            "khong chia se otp",
            "khong chia se ma otp",
            "khong chia se ma",
            "khong doc ma otp",
            "khong tiet lo otp",
            "khong tiet lo ma",
            "tuyet doi khong cung cap",
            "tuyet doi khong chia se",
            "ke ca ngan hang",
            "ke ca nhan vien",
        )
    )
    if has_otp_mention and has_anti_share:
        return True

    # 2. Bản tin khuyến cáo an toàn chính thống (công an/ngân hàng/nhà mạng nhắc cảnh giác)
    low_raw = str(raw_message or "").lower()
    has_advisory_sender = any(
        k in text_ascii or k in low_raw
        for k in (
            "[tb]", "[qc]", "(tb)", "(qc)", "viettel", "mobifone", "vinaphone",
            "vnpt", "momo", "vndirect", "ngan hang", "cong an", "canh sat",
            "bo thong tin", "cuc an toan",
        )
    )
    has_safety_advisory_cue = any(
        w in text_ascii
        for w in (
            "khuyen cao",
            "canh giac",
            "phong chong lua dao",
            "tuyet doi khong bam link",
            "khong bam vao link la",
            "khong chuyen tien cho nguoi la",
            "tu choi, soan tc",
            "tu choi soan tc",
            "tcqc soan tc",
            "soan tc gui",
            "soan huydk",
            "mien phi",
            "mienphi",
            "viettel++",
            "goi cuoc",
            "han su dung",
            "tien km",
        )
    )
    if has_advisory_sender and has_safety_advisory_cue:
        return True

    return False


def analyze_behavioral_clusters(text_ascii, suspicious_domains):
    """Phân tách 4 cụm hành vi cốt lõi của tin nhắn lừa đảo tiếng Việt."""
    clusters = set()

    # Cụm 1: Mạo danh tổ chức uy tín / cơ quan quyền lực / thương hiệu
    impersonation_cues = (
        "bo cong an", "cong an", "vien kiem sat", "toa an", "canh sat", "vneid",
        "dien luc", "chi cuc thue", "cuc thue", "bao hiem xa hoi", "bhxh",
        "ngan hang", "tai khoan", "mb bank", "mbbank", "vietcombank", "vcb",
        "vietinbank", "vietinbamk", "techcombank", "techcom", "bidv",
        "agribank", "acb", "shb", "vpbank", "sacombank", "tpbank",
        "shipper", "buu dien", "buu cuc", "don hang", "giao hang",
    )
    if any(k in text_ascii for k in impersonation_cues):
        clusters.add("impersonation")

    # Cụm 2: Tạo áp lực khẩn cấp / đe dọa pháp lý hoặc khóa tài sản
    urgency_threat_cues = (
        "khoi to", "lenh bat", "rua tien", "trieu tap", "bi khoa", "tam khoa",
        "khoa tai khoan", "khan cap", "ngay lap tuc", "qua han", "sap het han",
        "het han hom nay", "trong 2 gio", "trong vong", "cat dien", "cat dich vu",
        "cuong che", "tat vinh vien", "tranh mat tai san", "dong bang so du",
        "thiet bi la", "dang nhap tren thiet bi khac", "kich hoat tren thiet bi la",
        "bi giu tai", "phat nguoi", "vi pham giao thong",
    )
    if _has_any_positive(text_ascii, urgency_threat_cues):
        clusters.add("urgency_threat")

    # Cụm 3: Đánh vào lòng tham / lợi nhuận hoặc phần thưởng bất thường
    lure_greed_cues = (
        "trung thuong", "trung giai", "giai dac biet", "phieu qua tang",
        "viec nhe luong cao", "luong cao", "hoa hong", "lam nhiem vu",
        "nhan nhiem vu", "chot don", "khong can kinh nghiem", "nhan loc",
        "tang qua tan thu", "hoan thue", "hoan tien", "diem priority",
        "vietcom priority", "quy doi", "nhan ngay phan thuong",
    )
    if any(k in text_ascii for k in lure_greed_cues):
        clusters.add("lure_greed")

    # Cụm 4: Yêu cầu hành động nguy hiểm (link giả, OTP, mật khẩu, chuyển tiền/đóng phí, APK)
    action_demand_cues = (
        "nhap otp", "cung cap otp", "gui otp", "gui ma otp", "doi mat khau",
        "dong phi", "phi ho so", "phi ship", "phi luu kho", "chuyen khoan",
        "chuyen tien", "nap dau", "nap lan dau", "nap tien", "cap nhat sinh trac",
        "cap nhat xac thuc", "cap nhat vneid", "dong bo vneid", "cai dat vneid",
        "tai apk", "file apk", "click link", "click ngay", "bam vao", "truy cap",
        "link xac minh", "xac minh tai khoan", "mo lai", "huy giao dich",
        "nhan qua", "rut tien", "dang nhap", "xac nhan don",
    )
    if suspicious_domains or _has_any_positive(text_ascii, action_demand_cues):
        clusters.add("action_demand")

    return clusters


def match_behavioral_rules(text_ascii, suspicious_domains, clusters=None):
    """Phân tầng luật theo cụm hành vi (6 nhóm, không tự báo động trên từ ngữ cảnh yếu đứng lẻ).

    Trả về `(matched_category, strong_behavioral_hit)`.
    """
    clusters = clusters if clusters is not None else analyze_behavioral_clusters(text_ascii, suspicious_domains)

    # --- NHÓM 6: AUTHORITY SCAM (Mạo danh cơ quan nhà nước/Công an/VNeID + hành vi đe dọa/dẫn dụ) ---
    authority_entity = any(
        k in text_ascii
        for k in (
            "bo cong an", "cong an", "vien kiem sat", "toa an", "cuc canh sat",
            "canh sat giao thong", "vneid", "dien luc", "chi cuc thue",
            "cuc thue", "bao hiem xa hoi", "bhxh",
        )
    )
    authority_coercion_or_action = _has_any_positive(
        text_ascii,
        (
            "lenh bat", "khoi to", "vu an rua tien", "rua tien", "trieu tap",
            "dieu tra", "lien quan den vu an", "tai khoan an toan",
            "dinh danh vneid", "cap nhat vneid", "dong bo vneid", "cai dat vneid",
            "dinh danh muc 2", "phat nguoi", "ho so vi pham giao thong",
            "tien phat chua thanh toan", "cat dien", "cat dich vu", "cuong che",
            "khoa ma so", "hoan thue", "dong phi", "chuyen tien", "tai apk",
            "file apk", "xac minh", "cap nhat", "cai dat", "dong bo", "tam khoa",
        ),
    )
    # Chỉ kích hoạt Authority Scam khi có cơ quan + hành vi đe dọa/yêu cầu (hoặc link giả mạo),
    # tránh bắt nhầm thông báo tuyên truyền chính thống của CSGT/nhà mạng.
    if authority_entity and (authority_coercion_or_action or bool(suspicious_domains)):
        return "Authority Scam", True

    # --- NHÓM 1: BANKING SCAM (Ngữ cảnh ngân hàng/tài khoản + hành vi cưỡng ép/đánh cắp) ---
    bank_context = any(
        k in text_ascii
        for k in (
            "ngan hang", "tai khoan", "mb bank", "mbbank", "vietcombank", "vcb",
            "vietinbank", "vietinbamk", "techcombank", "techcom", "bidv",
            "agribank", "acb", "shb", "vpbank", "sacombank", "tpbank",
            "internet banking", "digibank", "the tin dung", "otp",
        )
    )
    bank_strong_action = _has_any_positive(
        text_ascii,
        (
            "bi khoa", "tam khoa", "khoa tai khoan", "nhap otp", "cung cap otp",
            "gui otp", "gui ma otp", "xac minh tai khoan", "cap nhat sinh trac",
            "cap nhat xac thuc", "mo lai", "tieu dung o nuoc ngoai",
            "dang nhap tren thiet bi khac", "kich hoat tren thiet bi la",
            "thiet bi la", "huy giao dich", "doi mat khau",
            "dich vu tai chinh toan cau", "qua han tai khoan",
            "tranh mat tai san", "chuyen tien xac minh", "dong bang so du",
        ),
    )
    if bank_context and (bank_strong_action or bool(suspicious_domains)):
        if not any(p in text_ascii for p in ("trung thuong", "trung giai", "giai dac biet", "phi ho so", "doi diem", "quy doi")):
            return "Banking Scam", True

    # --- NHÓM 2: JOB SCAM (Việc làm / CTV + hành vi dụ dỗ hoa hồng/làm nhiệm vụ) ---
    job_context = any(
        k in text_ascii
        for k in ("viec lam", "tuyen dung", "tuyen nhan vien", "cong tac vien", "ctv", "ban thoi gian", "part time", "cong viec online", "viec nhe")
    )
    job_lure = any(
        l in text_ascii
        for l in (
            "luong cao", "khong can kinh nghiem", "lam viec tai nha", "lam tai nha",
            "hoa hong", "lam nhiem vu", "nhan nhiem vu", "chot don", "xu ly don hang",
            "kiem tien online", "tien luong duoc tra hang ngay", "thu nhap",
        )
    )
    if (job_context and job_lure) or ("viec nhe luong cao" in text_ascii):
        return "Job Scam", True

    # --- NHÓM 3: FAKE DELIVERY SCAM (Đơn hàng/shipper + hành vi đòi phí/link giả) ---
    delivery_context = any(
        k in text_ascii for k in ("don hang", "shipper", "giao hang", "buu dien", "buu cuc", "van chuyen", "phi ship")
    )
    delivery_lure = _has_any_positive(
        text_ascii,
        ("chua thanh toan", "phi ship", "phi luu kho", "bi giu tai", "chuyen khoan", "bam vao", "click", "xac minh", "xac nhan don", "that bai"),
    )
    if delivery_context and (delivery_lure or bool(suspicious_domains)):
        return "Fake Delivery Scam", True

    # --- NHÓM 5: PRIZE SCAM (Trúng thưởng / đổi điểm giả + yêu cầu đóng phí / bấm link) ---
    prize_strong = any(
        k in text_ascii
        for k in (
            "trung thuong", "trung giai", "giai dac biet", "150 trieu",
            "nhan ngay phan thuong", "tang qua tan thu", "nhan loc",
            "phieu qua tang",
        )
    )
    prize_action = _has_any_positive(
        text_ascii,
        ("click", "bam vao", "truy cap", "dong phi", "phi ho so", "nhan qua", "nap dau", "doi diem", "quy doi", "sap het han", "het han hom nay"),
    )
    if (prize_strong and (prize_action or bool(suspicious_domains) or "iphone" in text_ascii or "xe may" in text_ascii)) or (
        any(p in text_ascii for p in ("diem priority", "vietcom priority", "thuong sap het han", "diem thuong"))
        and (prize_action or bool(suspicious_domains))
    ):
        return "Prize Scam", True

    # --- NHÓM 4: PHISHING SCAM (Hành vi phishing rõ rệt / link giả mạo / hội tụ đủ 3 cụm hành vi) ---
    phishing_strong = _has_any_positive(
        text_ascii,
        (
            "click link", "facebook bi khoa", "link xac minh", "reset password",
            "tat vinh vien", "quy bhtn", "quy-bhtn", "ho tro tu quy",
            "hoan thue", "phi giao thong", "xac thuc whatsapp", "xem vi tri tai",
        ),
    )
    if phishing_strong or bool(suspicious_domains):
        return "Phishing Scam", True

    # Cụm hành vi tổng hợp: mạo danh + tạo áp lực/đe dọa + yêu cầu hành động nguy hiểm
    if {"impersonation", "urgency_threat", "action_demand"}.issubset(clusters):
        if bank_context:
            return "Banking Scam", True
        if authority_entity:
            return "Authority Scam", True
        return "Phishing Scam", True

    return None, False


# ==========================================================================
# 3. PHÂN TÍCH CHIÊU THỨC THAO TÚNG TÂM LÝ (`scam_tactics`) & KHUYẾN NGHỊ
# ==========================================================================
def detect_scam_tactics(text_ascii, suspicious_domains):
    """Phân tích 5 nhóm chiêu thức thao túng tâm lý (Tên chiêu thức + giải thích ngắn 1 câu)."""
    tactics = []

    if _has_any_positive(
        text_ascii,
        (
            "khan cap", "ngay lap tuc", "qua han", "sap het han", "het han hom nay",
            "trong 2 gio", "trong vong", "khoi to", "lenh bat", "bi khoa", "tam khoa",
            "tat vinh vien", "cat dien", "cat dich vu", "tranh mat tai san", "rua tien",
        ),
    ):
        tactics.append(
            "Tạo áp lực khẩn cấp / Đe dọa: Thúc ép xử lý ngay hoặc dọa khóa tài khoản, khởi tố để nạn nhân mất bình tĩnh."
        )

    if any(k in text_ascii for k in (
        "bo cong an", "cong an", "vien kiem sat", "toa an", "vneid", "canh sat", "phat nguoi",
        "vietcombank", "vcb", "mb bank", "mbbank", "vietinbank", "vietinbamk", "techcombank",
        "bidv", "agribank", "acb", "shb", "vpbank", "tpbank", "ngan hang", "shipper", "buu dien", "dien luc", "thue",
    )):
        tactics.append(
            "Mạo danh tổ chức uy tín / Quyền lực: Giả danh cơ quan công an, VNeID, ngân hàng hoặc đơn vị giao vận để tạo lòng tin."
        )

    if any(k in text_ascii for k in (
        "trung thuong", "trung giai", "giai dac biet", "nhan qua", "phieu qua tang",
        "luong cao", "hoa hong", "viec nhe", "khong can kinh nghiem", "thu nhap",
        "nhan loc", "tang qua tan thu", "hoan tien", "hoan thue", "150 trieu",
    )):
        tactics.append(
            "Đánh vào lòng tham / Lợi nhuận bất thường: Dụ dỗ bằng giải thưởng lớn, hoàn tiền hoặc công việc nhẹ thu nhập cao bất thường."
        )

    if suspicious_domains or _has_any_positive(
        text_ascii,
        ("http://", "https://", "www.", "click link", "click ngay", "bam vao", "truy cap", "link xac minh"),
    ):
        tactics.append(
            "Dẫn dụ truy cập liên kết giả mạo: Gài tên miền nhái thương hiệu hoặc đường dẫn lạ để đánh cắp dữ liệu đăng nhập."
        )

    if _has_any_positive(
        text_ascii,
        (
            "nhap otp", "cung cap otp", "gui otp", "gui ma otp", "mat khau", "dong phi", "phi ho so",
            "phi ship", "phi luu kho", "chuyen khoan", "chuyen tien", "nap dau", "nap tien",
            "cap nhat sinh trac", "xac minh tai khoan",
        ),
    ):
        tactics.append(
            "Chiếm đoạt mã xác thực / Tài sản: Yêu cầu nhập mã OTP, mật khẩu hoặc chuyển tiền đóng phí trước khi nhận quyền lợi."
        )

    return tactics


def build_recommendation(category, suspicious_domains):
    if category == "Authority Scam":
        return (
            "Cơ quan Công an, Viện Kiểm sát và cơ quan nhà nước KHÔNG làm việc, gửi lệnh bắt hay yêu cầu cài đặt/cập nhật VNeID qua tin nhắn, link lạ hoặc cuộc gọi. "
            "Tuyệt đối không bấm link, không cài file .apk và hãy liên hệ trực tiếp Công an địa phương nếu cần xác minh."
        )
    if suspicious_domains:
        dom_str = ", ".join(suspicious_domains[:2])
        return (
            f"Phát hiện tên miền giả mạo/đáng ngờ ({dom_str}). Tuyệt đối không truy cập, không đăng nhập và không nhập mã OTP; "
            "hãy mở trực tiếp ứng dụng hoặc gõ thủ công trang web chính thức để kiểm tra."
        )
    rec_by_cat = {
        "Banking Scam": "Không bấm link và không nhập mật khẩu hay mã OTP. Hãy mở trực tiếp ứng dụng ngân hàng chính thức hoặc gọi số tổng đài in sau mặt thẻ để xác minh.",
        "Job Scam": "Cảnh giác bẫy việc nhẹ lương cao: tuyệt đối không chuyển tiền đặt cọc, không nạp tiền làm nhiệm vụ tăng hoa hồng và không cài ứng dụng ngoài kho chính thức.",
        "Fake Delivery Scam": "Không chuyển khoản trước cho shipper lạ. Hãy mở trực tiếp ứng dụng mua sắm (Shopee, Lazada, TikTok Shop...) để kiểm tra trạng thái mã vận đơn thật.",
        "Prize Scam": "Các chương trình khuyến mãi chính thống không yêu cầu chuyển khoản đóng phí hồ sơ hay thuế qua tài khoản cá nhân. Hãy bỏ qua và chặn số gửi.",
        "Phishing Scam": "Tuyệt đối không bấm vào đường dẫn lạ, không đăng nhập tài khoản mạng xã hội/ngân hàng qua link trong tin nhắn và bật xác thực hai lớp (2FA).",
        "AI Suspicious Message": "Hệ thống phân tích AI phát hiện nhiều dấu hiệu ngôn ngữ tương đồng với tin nhắn lừa đảo. Hãy kiểm chứng nguồn gửi qua kênh chính thức trước khi tương tác.",
    }
    return rec_by_cat.get(category, "Không click link, không cung cấp OTP hoặc chuyển tiền.")


def _predict_ml_probability(raw_message, norm_info):
    """Tính xác suất từ mô hình AI; nếu phát hiện lách luật/tách ký tự thì chấm song song cả bản đã khử nhiễu."""
    if model is None or not hasattr(model, "predict_proba"):
        return 0.0

    classes = list(getattr(model, "classes_", [0, 1]))
    scam_idx = (
        classes.index(1)
        if 1 in classes
        else (classes.index("scam") if "scam" in classes else 1)
    )

    candidates = [norm(raw_message)]
    if norm_info.get("evasion_detected"):
        deobf = norm_info.get("deobfuscated") or ""
        if deobf and deobf not in candidates:
            candidates.append(deobf)
        cleaned = norm_info.get("clean") or ""
        if cleaned and cleaned not in candidates:
            candidates.append(cleaned)

    probs = model.predict_proba(candidates)
    return float(max(row[scam_idx] for row in probs))


# ==========================================================================
# 4. HÀM PHÂN TÍCH CHÍNH — ANTI-EVASION BEHAVIORAL ENGINE (v2.2)
# ==========================================================================
def scan_message(message):

    try:
        norm_info = normalize_anti_evasion(message)
        message_ascii = norm_info["ascii"]
        evasion_detected = norm_info["evasion_detected"]

        # Trích xuất tên miền nghi vấn trực tiếp trên bản gốc (giữ nguyên URL/domain biến thể)
        suspicious_domains = extract_suspicious_domains(message, message_ascii)

        # Bước 1: Safe-Context Guard — bảo vệ tin OTP có khuyến cáo bảo mật & tin khuyến cáo an toàn chính thống
        # (chỉ kích hoạt khi KHÔNG có tên miền giả/lạ và KHÔNG có yêu cầu lừa đảo khẳng định)
        if is_safe_official_context(message, message_ascii, suspicious_domains):
            return {
                "status": "SAFE",
                "safe": True,
                "risk_score": 10,
                "category": "Normal Message",
                "matched_category": None,
                "confidence": "HIGH",
                "recommendation": "Tin nhắn hợp lệ có ngữ cảnh bảo mật/khuyến cáo chính thống và không chứa liên kết giả mạo.",
                "risk_level": "LOW",
                "scam_tactics": [],
                "suspicious_domains": [],
            }

        # Bước 2: Phân tích cụm hành vi & bộ luật hành vi mạnh (song song trên bản không dấu đã khử lách luật)
        clusters = analyze_behavioral_clusters(message_ascii, suspicious_domains)
        matched_category, strong_behavioral_hit = match_behavioral_rules(
            message_ascii, suspicious_domains, clusters=clusters
        )

        # Bước 3: Tính xác suất từ ML v2 (ngưỡng đọc từ model/v2/model_v2_info.json)
        ml_prob = _predict_ml_probability(message, norm_info)
        ml_triggered = ml_prob >= AI_THRESHOLD

        scam_tactics = detect_scam_tactics(message_ascii, suspicious_domains)

        # Bước 4: Quy tắc kết hợp chống lách luật:
        # Ưu tiên chấm điểm theo cụm hành vi + tên miền giả mạo + ML
        if strong_behavioral_hit or suspicious_domains:
            final_cat = matched_category or "Phishing Scam"
            base_score = 80
            if len(clusters) >= 2:
                base_score += 5
            if len(clusters) >= 3:
                base_score += 5
            if suspicious_domains:
                base_score += 5
            if ml_triggered or evasion_detected:
                base_score += 5
            risk_score = min(base_score, 95)

            return {
                "status": "DANGER",
                "safe": False,
                "risk_score": risk_score,
                "category": final_cat,
                "matched_category": final_cat,
                "confidence": "HIGH",
                "recommendation": build_recommendation(final_cat, suspicious_domains),
                "risk_level": "CRITICAL",
                "scam_tactics": scam_tactics,
                "suspicious_domains": suspicious_domains,
            }

        if ml_triggered:
            risk_score = max(55, min(80, int(round(ml_prob * 100))))
            return {
                "status": "WARNING",
                "safe": False,
                "risk_score": risk_score,
                "category": "AI Suspicious Message",
                "matched_category": None,
                "confidence": "MEDIUM",
                "recommendation": build_recommendation("AI Suspicious Message", suspicious_domains),
                "risk_level": "MEDIUM",
                "scam_tactics": scam_tactics,
                "suspicious_domains": suspicious_domains,
            }

        # SAFE (mặc định khi không khớp cả cụm hành vi, tên miền giả lẫn ML)
        return {
            "status": "SAFE",
            "safe": True,
            "risk_score": 10,
            "category": "Normal Message",
            "matched_category": None,
            "confidence": "LOW",
            "recommendation": "Không phát hiện nguy cơ đáng kể.",
            "risk_level": "LOW",
            "scam_tactics": [],
            "suspicious_domains": [],
        }

    except Exception as e:

        print("Scanner error:", e)

        return {
            "status": "ERROR",
            "safe": False,
            "risk_score": 0,
            "category": "System Error",
            "matched_category": None,
            "confidence": "LOW",
            "recommendation": "Thử lại sau",
            "risk_level": "LOW",
            "scam_tactics": [],
            "suspicious_domains": [],
        }
