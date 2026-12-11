import json
import os
import re
import sys
import unicodedata
import joblib

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from scripts.text_normalize import norm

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
# 1. WHITELIST TÊN MIỀN CHÍNH THỨC & BỘ PHÁT HIỆN TYPOSQUATTING (KHÔNG CẦN http://)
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
    "mobifone.vn",
    "vinaphone.com.vn",
    "vnpt.com.vn",
    "momo.vn",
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
    "agribank",
    "sacombank",
    "vpbank",
    "acb.",
    "acb-",
    "shb.",
    "shb-",
    "vneid",
    "cong-an",
    "congan",
    "dichvucong",
    "dichvucon",
    "ghn-",
    "ghtk-",
    "viettel-",
    "vnptdiem",
    "vnpt-",
    "whastxpp",
    "icloud",
    "xacminh",
    "xacthuc",
    "priority",
    "baohiem",
    "hoanthue",
)

DOMAIN_CANDIDATE_RE = re.compile(
    r"(?<![a-z0-9@])(?:https?://)?(?:www\.)?"
    r"([a-z0-9](?:[a-z0-9\-]{0,61}[a-z0-9])?(?:\.[a-z0-9](?:[a-z0-9\-]{0,61}[a-z0-9])?)+)"
    r"(?:/[^\s]*)?",
    flags=re.IGNORECASE,
)

# Bắt thêm trường hợp cố tình chèn dấu cách trước đuôi .vip/.top (vd: techcombank.vn-ctt .vip)
SPACED_TLD_RE = re.compile(
    r"(?<![a-z0-9@])(?:https?://)?(?:www\.)?"
    r"([a-z0-9][a-z0-9\-\.]{3,60})\s+\.?(top|vip|xyz|icu|cc|click|online|tk)\b",
    flags=re.IGNORECASE,
)

LURE_DOMAIN_CONTEXT = (
    "dang nhap",
    "truy cap",
    "bam vao",
    "click",
    "xac minh",
    "xac thuc",
    "doi diem",
    "quy doi",
    "huy giao dich",
    "doi mat khau",
    "nhan qua",
    "nhan tien",
    "nhan loc",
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
    "tat vinh vien",
    "tri-benh",
    "xem vi tri",
)


def strip_accents(text):
    normalized = unicodedata.normalize("NFD", str(text or ""))
    without_marks = "".join(ch for ch in normalized if unicodedata.category(ch) != "Mn")
    return without_marks.replace("đ", "d").replace("Đ", "D")


def clean_text(text):
    text = str(text or "").lower().strip()
    replacements = {
        "0": "o",
        "1": "i",
        "3": "e",
        "4": "a",
        "5": "s",
        "@": "a",
        "$": "s",
        "!": "i",
    }
    for old, new in replacements.items():
        text = text.replace(old, new)
    text = re.sub(r"[^a-zA-ZÀ-ỹ0-9\s.:/\-]", " ", text)
    text = " ".join(text.split())
    return text


def is_whitelisted_domain(domain):
    d = domain.lower().strip(".")
    if d.endswith(".gov.vn"):
        return True
    for root in OFFICIAL_ROOT_DOMAINS:
        if d == root or d.endswith("." + root):
            return True
    return False


def extract_suspicious_domains(raw_message, text_ascii=""):
    """Trích xuất tên miền nghi vấn/giả mạo thương hiệu kể cả khi không có http(s)://."""
    raw = str(raw_message or "")
    ascii_ctx = text_ascii or strip_accents(clean_text(raw))
    has_lure_ctx = any(k in ascii_ctx for k in LURE_DOMAIN_CONTEXT)

    candidates = []
    seen = set()

    for m in DOMAIN_CANDIDATE_RE.finditer(raw):
        d = m.group(1).lower().rstrip(".,;:!?)")
        if d not in seen:
            seen.add(d)
            candidates.append(d)

    for m in SPACED_TLD_RE.finditer(raw):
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

        is_brand_spoof = any(frag in domain for frag in BRAND_IMPERSONATION_FRAGMENTS)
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
# 2. SAFE-CONTEXT GUARD & BỘ LUẬT HÀNH VI (6 NHÓM, BAO GỒM AUTHORITY SCAM)
# ==========================================================================
def is_safe_official_context(raw_message, text_ascii, suspicious_domains):
    """Nhận diện tin thật đặc trưng (OTP ngân hàng có khuyến cáo bảo mật / bản tin nhà mạng hợp lệ)."""
    if suspicious_domains:
        return False

    # Không có bất kỳ dấu hiệu cưỡng ép, đe dọa hay yêu cầu chuyển tiền/nhập OTP
    hard_scam_signals = (
        "nhap otp",
        "cung cap otp",
        "gui ma otp cho chung toi",
        "bo cong an",
        "cong an nhan dan",
        "vien kiem sat",
        "toa an",
        "khoi to",
        "lenh bat",
        "rua tien",
        "vneid",
        "phat nguoi",
        "bi khoa",
        "tam khoa",
        "khoa tai khoan",
        "mo lai",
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
    )
    if any(sig in text_ascii for sig in hard_scam_signals):
        return False

    # Kiểm tra URL có mặt phải nằm trong Whitelist nếu có http/www
    low_raw = str(raw_message or "").lower()
    if any(u in low_raw for u in ("http://", "https://", "www.")):
        urls_in_text = [m.group(1).lower().rstrip(".,;:!?)") for m in DOMAIN_CANDIDATE_RE.finditer(raw_message)]
        if any(not is_whitelisted_domain(u) for u in urls_in_text if "." in u):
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
            "khong doc ma otp",
            "tuyet doi khong cung cap",
            "ke ca ngan hang",
            "ke ca nhan vien",
        )
    )
    if has_otp_mention and has_anti_share:
        return True

    # 2. Bản tin nhà mạng / chính thống có cú pháp từ chối quảng cáo hoặc miễn phí CSKH
    has_official_carrier = any(
        k in low_raw
        for k in ("[tb]", "[qc]", "(tb)", "(qc)", "viettel", "mobifone", "vinaphone", "vnpt", "momo", "vndirect")
    )
    has_optout_or_free = any(
        w in text_ascii
        for w in (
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
    if has_official_carrier and has_optout_or_free:
        return True

    return False


def match_behavioral_rules(text_ascii, suspicious_domains):
    """Phân tầng luật hành vi mạnh (không tự báo động khi chỉ gặp từ ngữ cảnh yếu đứng lẻ).

    Trả về `(matched_category, strong_behavioral_hit)`.
    """
    # --- NHÓM 6: AUTHORITY SCAM (Giả danh Cơ quan Nhà nước / Công an / VNeID) ---
    authority_strong = (
        "bo cong an",
        "cong an nhan dan",
        "vien kiem sat",
        "toa an nhan dan",
        "cuc canh sat",
        "canh sat giao thong",
        "lenh bat",
        "khoi to",
        "vu an rua tien",
        "trieu tap lam viec",
        "dinh danh vneid",
        "cap nhat vneid",
        "dong bo vneid",
        "cai dat vneid",
        "dinh danh muc 2",
        "phat nguoi",
        "ho so vi pham giao thong",
        "tien phat chua thanh toan",
    )
    authority_combo = (
        ("vneid" in text_ascii and any(a in text_ascii for a in ("cap nhat", "cai dat", "xac minh", "dong bo", "link", "truy cap", "khoi to", "tam khoa")))
        or (any(a in text_ascii for a in ("dien luc", "chi cuc thue", "cuc thue", "bao hiem xa hoi", "bhxh"))
            and any(b in text_ascii for b in ("cat dien", "cat dich vu", "cuong che", "khoa ma so", "truy cap", "bam vao", "dong phi", "hoan thue")))
        or ("cong an" in text_ascii and any(b in text_ascii for b in ("trieu tap", "lam viec", "dieu tra", "lien quan den vu an", "chuyen tien", "tai khoan an toan")))
    )
    if any(k in text_ascii for k in authority_strong) or authority_combo:
        return "Authority Scam", True

    # --- NHÓM 1: BANKING SCAM (Ngữ cảnh ngân hàng/tài khoản + hành vi cưỡng ép/đánh cắp) ---
    bank_context = any(
        k in text_ascii
        for k in (
            "ngan hang", "tai khoan", "mb bank", "mbbank", "vietcombank", "vcb",
            "vietinbank", "vietinbamk", "techcombank", "techcom", "bidv",
            "agribank", "acb", "shb", "vpbank", "sacombank", "internet banking",
            "digibank", "the tin dung", "otp",
        )
    )
    bank_strong_action = any(
        a in text_ascii
        for a in (
            "bi khoa", "tam khoa", "khoa tai khoan", "nhap otp", "cung cap otp",
            "xac minh tai khoan", "cap nhat sinh trac", "cap nhat xac thuc",
            "mo lai", "tieu dung o nuoc ngoai", "dang nhap tren thiet bi khac",
            "kich hoat tren thiet bi la", "thiet bi la", "huy giao dich",
            "doi mat khau", "dich vu tai chinh toan cau", "qua han tai khoan",
            "tranh mat tai san", "chuyen tien xac minh", "dong bang so du",
        )
    )
    if bank_context and (bank_strong_action or bool(suspicious_domains)):
        # Nếu là kịch bản đổi điểm/trúng thưởng giả mạo (Priority / quà tặng) thì để Prize Scam xử lý phía dưới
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
    delivery_lure = any(
        l in text_ascii
        for l in ("chua thanh toan", "phi ship", "phi luu kho", "bi giu tai", "chuyen khoan", "bam vao", "click", "xac minh", "xac nhan don", "that bai")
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
    prize_action = any(
        a in text_ascii
        for a in ("click", "bam vao", "truy cap", "dong phi", "phi ho so", "nhan qua", "nap dau", "doi diem", "quy doi", "sap het han", "het han hom nay")
    )
    if (prize_strong and (prize_action or bool(suspicious_domains) or "iphone" in text_ascii or "xe may" in text_ascii)) or (
        any(p in text_ascii for p in ("diem priority", "vietcom priority", "thuong sap het han", "diem thuong"))
        and (prize_action or bool(suspicious_domains))
    ):
        return "Prize Scam", True

    # --- NHÓM 4: PHISHING SCAM (Hành vi phishing rõ rệt / link giả mạo chung) ---
    phishing_strong = any(
        k in text_ascii
        for k in (
            "click link", "facebook bi khoa", "link xac minh", "reset password",
            "tat vinh vien", "quy bhtn", "quy-bhtn", "ho tro tu quy",
            "hoan thue", "phi giao thong", "xac thuc whatsapp", "xem vi tri tai",
        )
    )
    if phishing_strong or bool(suspicious_domains):
        return "Phishing Scam", True

    return None, False


# ==========================================================================
# 3. PHÂN TÍCH CHIÊU THỨC THAO TÚNG TÂM LÝ (`scam_tactics`) & KHUYẾN NGHỊ
# ==========================================================================
def detect_scam_tactics(text_ascii, suspicious_domains):
    """Phân tích 5 nhóm chiêu thức thao túng tâm lý (Tên chiêu thức + giải thích ngắn 1 câu)."""
    tactics = []

    if any(k in text_ascii for k in (
        "khan cap", "ngay lap tuc", "qua han", "sap het han", "het han hom nay",
        "trong 2 gio", "trong vong", "khoi to", "lenh bat", "bi khoa", "tam khoa",
        "tat vinh vien", "cat dien", "cat dich vu", "tranh mat tai san", "rua tien"
    )):
        tactics.append(
            "Tạo áp lực khẩn cấp / Đe dọa: Thúc ép xử lý ngay hoặc dọa khóa tài khoản, khởi tố để nạn nhân mất bình tĩnh."
        )

    if any(k in text_ascii for k in (
        "bo cong an", "cong an", "vien kiem sat", "toa an", "vneid", "canh sat", "phat nguoi",
        "vietcombank", "vcb", "mb bank", "mbbank", "vietinbank", "vietinbamk", "techcombank",
        "bidv", "agribank", "acb", "shb", "ngan hang", "shipper", "buu dien", "dien luc", "thue"
    )):
        tactics.append(
            "Mạo danh tổ chức uy tín / Quyền lực: Giả danh cơ quan công an, VNeID, ngân hàng hoặc đơn vị giao vận để tạo lòng tin."
        )

    if any(k in text_ascii for k in (
        "trung thuong", "trung giai", "giai dac biet", "nhan qua", "phieu qua tang",
        "luong cao", "hoa hong", "viec nhe", "khong can kinh nghiem", "thu nhap",
        "nhan loc", "tang qua tan thu", "hoan tien", "hoan thue", "150 trieu"
    )):
        tactics.append(
            "Đánh vào lòng tham / Lợi nhuận bất thường: Dụ dỗ bằng giải thưởng lớn, hoàn tiền hoặc công việc nhẹ thu nhập cao bất thường."
        )

    if suspicious_domains or any(k in text_ascii for k in (
        "http://", "https://", "www.", "click link", "click ngay", "bam vao", "truy cap", "link xac minh"
    )):
        tactics.append(
            "Dẫn dụ truy cập liên kết giả mạo: Gài tên miền nhái thương hiệu hoặc đường dẫn lạ để đánh cắp dữ liệu đăng nhập."
        )

    if any(k in text_ascii for k in (
        "nhap otp", "cung cap otp", "gui otp", "mat khau", "dong phi", "phi ho so",
        "phi ship", "phi luu kho", "chuyen khoan", "chuyen tien", "nap dau", "nap tien",
        "cap nhat sinh trac", "xac minh tai khoan"
    )):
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
        "AI Suspicious Message": "Mô hình AI v2 phát hiện nhiều mẫu ngôn ngữ tương đồng với tin nhắn lừa đảo. Hãy kiểm chứng nguồn gửi qua kênh chính thức trước khi tương tác.",
    }
    return rec_by_cat.get(category, "Không click link, không cung cấp OTP hoặc chuyển tiền.")


# ==========================================================================
# 4. HÀM PHÂN TÍCH CHÍNH — HYBRID v2.1 (BEHAVIORAL ANTI-SCAM ENGINE)
# ==========================================================================
def scan_message(message):

    try:

        message_lower = clean_text(message)
        message_ascii = strip_accents(message_lower)
        suspicious_domains = extract_suspicious_domains(message, message_ascii)

        # Bước 1: Kiểm tra tín hiệu hành vi lừa đảo mạnh (6 nhóm) & tên miền giả mạo
        matched_category, strong_behavioral_hit = match_behavioral_rules(message_ascii, suspicious_domains)

        # Bước 2: Safe-Context Guard — nếu KHÔNG có tên miền giả & KHÔNG có hành vi lừa đảo mạnh
        # nhưng có ngữ cảnh an toàn chính thống (OTP có khuyến cáo / bản tin nhà mạng hợp lệ) -> SAFE ngay
        if not strong_behavioral_hit and not suspicious_domains:
            if is_safe_official_context(message, message_ascii, suspicious_domains):
                return {
                    "status": "SAFE",
                    "safe": True,
                    "risk_score": 10,
                    "category": "Normal Message",
                    "matched_category": None,
                    "confidence": "HIGH",
                    "recommendation": "Tin nhắn hợp lệ có ngữ cảnh bảo mật/nhà mạng chính thống và không chứa liên kết giả mạo.",
                    "risk_level": "LOW",
                    "scam_tactics": [],
                    "suspicious_domains": [],
                }

        # Bước 3: Tính xác suất từ ML v2 (ngưỡng đọc từ model/v2/model_v2_info.json)
        ml_prob = 0.0
        ml_triggered = False
        if model is not None and hasattr(model, "predict_proba"):
            normalized_message = norm(message)
            classes = list(getattr(model, "classes_", [0, 1]))
            scam_idx = (
                classes.index(1)
                if 1 in classes
                else (classes.index("scam") if "scam" in classes else 1)
            )
            probabilities = model.predict_proba([normalized_message])[0]
            ml_prob = float(probabilities[scam_idx])
            ml_triggered = ml_prob >= AI_THRESHOLD

        scam_tactics = detect_scam_tactics(message_ascii, suspicious_domains)

        # Bước 4: Quy tắc kết hợp Hybrid v2.1:
        # Kích hoạt cảnh báo khi: có suspicious_domains HOẶC khớp luật hành vi mạnh HOẶC P(ML v2) >= AI_THRESHOLD
        if strong_behavioral_hit or suspicious_domains:
            final_cat = matched_category or "Phishing Scam"
            base_score = 85
            if suspicious_domains:
                base_score += 5
            if len(scam_tactics) >= 2:
                base_score += 5
            if ml_triggered:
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

        # SAFE (mặc định khi không khớp cả Luật hành vi, tên miền giả lẫn ML v2)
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
