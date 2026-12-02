import validators
import tldextract
import requests

from urllib.parse import urlparse


def scan_url(url):

    score = 0
    risks = []

    category = "General Website"

    confidence = "LOW"

    recommendation = (
        "Không phát hiện "
        "dấu hiệu đáng ngờ."
    )

    # ==========================
    # URL VALIDATION
    # ==========================

    if not validators.url(url):

        return {
            "status": "invalid",
            "score": 0,
            "category": "Invalid URL",
            "confidence": "LOW",
            "risks": [
                "URL không hợp lệ"
            ],
            "recommendation":
            "Kiểm tra lại URL"
        }

    parsed = urlparse(url)

    ext = tldextract.extract(url)

    domain = (
        ext.domain.lower()
    )

    full_url = (
        url.lower()
    )

    # ==========================
    # HTTP CHECK
    # ==========================

    if parsed.scheme == "http":

        score += 20

        risks.append(
            "Website dùng HTTP không an toàn"
        )

    # ==========================
    # SUSPICIOUS TLD
    # ==========================

    suspicious_tlds = [

        "xyz",
        "tk",
        "ru",
        "top",
        "gq",
        "ml",
        "vip",
        "cc",
        "click",
        "monster",
        "loan"
    ]

    if ext.suffix in suspicious_tlds:

        score += 25

        risks.append(
            f"Tên miền đáng ngờ: .{ext.suffix}"
        )

    # ==========================
    # PHISHING KEYWORDS
    # ==========================

    phishing_keywords = [

        "login",
        "verify",
        "secure",
        "update",
        "bank",
        "account",
        "paypal",
        "password",
        "otp",
        "signin",
        "wallet",
        "payment",
        "confirm"
    ]

    for word in phishing_keywords:

        if word in full_url:

            score += 12

            risks.append(
                f"Từ khóa phishing: {word}"
            )

    # ==========================
    # BANK IMPERSONATION
    # ==========================

    fake_bank_keywords = [

        "mbbank",
        "vietcombank",
        "bidv",
        "agribank",
        "tpbank",
        "techcombank",
        "sacombank"
    ]

    for bank in fake_bank_keywords:

        if bank in full_url:

            score += 30

            category = (
                "Banking Scam"
            )

            risks.append(
                f"Dấu hiệu giả mạo ngân hàng: {bank}"
            )

    # ==========================
    # GAMBLING DETECTION
    # ==========================

    gambling_keywords = [

        "casino",
        "bet",
        "betting",
        "slot",
        "roulette",
        "poker",
        "blackjack",
        "jackpot",
        "fb88",
        "kubet",
        "m88",
        "w88",
        "789club",
        "bk8",
        "bong88",
        "dafabet",
        "12bet",
        "fun88"
    ]

    for word in gambling_keywords:

        if word in full_url:

            score += 40

            category = (
                "Gambling Website"
            )

            risks.append(
                f"Website cờ bạc/tài xỉu: {word}"
            )

    # ==========================
    # ADULT WEBSITE
    # ==========================

    adult_keywords = [

        "porn",
        "xxx",
        "sex",
        "adult",
        "18+",
        "xvideos",
        "xnxx",
        "pornhub",
        "redtube",
        "camgirl",
        "onlyfans",
        "escort",
        "hentai"
    ]

    for word in adult_keywords:

        if word in full_url:

            score += 35

            category = (
                "Adult Website"
            )

            risks.append(
                f"Nội dung người lớn: {word}"
            )

    # ==========================
    # URL SHORTENER
    # ==========================

    shorteners = [

        "bit.ly",
        "tinyurl.com",
        "goo.gl",
        "t.co",
        "cutt.ly"
    ]

    if any(
        x in full_url
        for x in shorteners
    ):

        score += 25

        risks.append(
            "Website dùng link rút gọn"
        )

    # ==========================
    # TYPOSQUATTING
    # ==========================

    fake_brands = [

        "faceboook",
        "goggle",
        "paypaI",
        "micr0soft",
        "amaz0n"
    ]

    for brand in fake_brands:

        if brand.lower() in full_url:

            score += 35

            risks.append(
                f"Typosquatting: {brand}"
            )

    # ==========================
    # SQL INJECTION
    # ==========================

    sql_patterns = [

        "'",
        "--",
        "union",
        "select",
        "drop",
        "or 1=1"
    ]

    for pattern in sql_patterns:

        if pattern in full_url:

            score += 30

            risks.append(
                "Dấu hiệu SQL Injection"
            )

            break

    # ==========================
    # WEBSITE CONNECTION
    # ==========================

    try:

        response = requests.get(
            url,
            timeout=4
        )

        if (
            response.status_code
            >= 400
        ):

            score += 10

            risks.append(
                "Website phản hồi bất thường"
            )

    except:

        score += 10

        risks.append(
            "Không thể kết nối website"
        )

    # ==========================
    # LIMIT SCORE
    # ==========================

    score = min(
        score,
        100
    )

    # ==========================
    # STATUS
    # ==========================

    if score >= 70:

        status = "danger"

        confidence = "HIGH"

    elif score >= 30:

        status = "warning"

        confidence = "MEDIUM"

    else:

        status = "safe"

    # ==========================
    # RECOMMENDATION
    # ==========================

    if status == "danger":

        recommendation = (
            "Không truy cập "
            "hoặc nhập thông tin cá nhân."
        )

    elif status == "warning":

        recommendation = (
            "Kiểm tra độ uy tín "
            "trước khi truy cập."
        )

    if not risks:

        risks.append(
            "Không phát hiện dấu hiệu nguy hiểm"
        )

    return {
        "status": status,
        "score": score,
        "category": category,
        "confidence": confidence,
        "risks": risks,
        "recommendation":
        recommendation
    }