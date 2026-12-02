import os
import re
import fitz
from docx import Document


def extract_text(file_path):

    ext = os.path.splitext(file_path)[1].lower()
    text = ""

    try:

        if ext == ".txt":

            with open(
                file_path,
                "r",
                encoding="utf-8",
                errors="ignore"
            ) as f:

                text = f.read()

        elif ext == ".pdf":

            pdf = fitz.open(file_path)

            for page in pdf:
                text += page.get_text()

            pdf.close()

        elif ext == ".docx":

            doc = Document(file_path)

            for para in doc.paragraphs:
                text += para.text + "\n"

    except Exception:
        return ""

    return text.lower()


def scan_file(file_path):

    text = extract_text(file_path)

    if not text:

        return {
            "status": "invalid",
            "score": 0,
            "category": "Unreadable File",
            "confidence": "LOW",
            "risks": [
                "Không đọc được nội dung file"
            ],
            "recommendation": (
                "Kiểm tra lại định dạng file "
                "hoặc thử file khác"
            )
        }

    score = 0
    risks = []

    scam_keywords = {

        # OTP - tài khoản
        "otp": 35,
        "mã otp": 35,
        "xác minh": 20,
        "xác thực": 20,
        "đăng nhập": 25,
        "đăng nhập ngay": 30,
        "mật khẩu": 20,
        "tài khoản bị khóa": 40,
        "xác nhận tài khoản": 35,

        # ngân hàng
        "mb bank": 40,
        "vietcombank": 40,
        "bidv": 35,
        "agribank": 35,
        "tpbank": 35,
        "techcombank": 35,
        "sacombank": 35,
        "chuyển khoản": 25,
        "giao dịch bất thường": 40,
        "tài khoản ngân hàng": 35,
        "internet banking": 35,

        # trúng thưởng
        "trúng thưởng": 40,
        "nhận quà": 25,
        "quà tặng": 25,
        "iphone miễn phí": 40,
        "giải thưởng": 30,
        "may mắn": 20,
        "nhận thưởng": 30,
        "bốc thăm": 25,

        # lừa đảo công việc
        "việc nhẹ lương cao": 40,
        "kiếm tiền online": 30,
        "thu nhập cao": 25,
        "làm tại nhà": 20,
        "không cần kinh nghiệm": 20,
        "cộng tác viên online": 30,
        "tuyển dụng online": 20,

        # đầu tư / crypto
        "đầu tư": 30,
        "đầu tư lợi nhuận": 35,
        "lợi nhuận cao": 30,
        "cam kết lợi nhuận": 40,
        "crypto": 20,
        "coin": 20,
        "usdt": 30,
        "bitcoin": 20,
        "nạp tiền": 35,

        # giả mạo mạng xã hội
        "facebook support": 40,
        "facebook security": 40,
        "zalo": 15,
        "telegram": 20,
        "tiktok support": 35,

        # ép hành động
        "khẩn cấp": 20,
        "liên hệ ngay": 20,
        "click link": 35,
        "truy cập ngay": 30,
        "xử lý ngay": 25,
        "bấm vào đây": 25,

        # công an giả
        "bộ công an": 40,
        "công an": 35,
        "thuế": 30,
        "phạt nguội": 35,
        "vi phạm giao thông": 35,
        "vneid": 35,
        "cơ quan chức năng": 35,

        # khác
        "miễn phí": 15,
        "bank": 20
    }

    for keyword, risk in scam_keywords.items():

        if keyword in text:

            score += risk

            risks.append(
                f"Phát hiện từ khóa đáng ngờ: {keyword}"
            )

    # ======================
    # URL
    # ======================

    links = re.findall(
        r"http[s]?://\S+|www\.\S+",
        text
    )

    if links:

        score += 25

        risks.append(
            f"File chứa {len(links)} link URL"
        )

    if len(links) >= 3:

        score += 15

        risks.append(
            "File chứa nhiều URL đáng ngờ"
        )

    # ======================
    # DOMAIN
    # ======================

    suspicious_domains = [
        ".xyz",
        ".top",
        ".vip",
        ".cc",
        ".tk",
        ".live",
        ".click",
        ".shop",
        ".monster",
        ".loan"
    ]

    for domain in suspicious_domains:

        if domain in text:

            score += 25

            risks.append(
                f"Tên miền đáng ngờ: {domain}"
            )

    # ======================
    # EMAIL
    # ======================

    suspicious_mail = re.findall(
        r"\S+@\S+",
        text
    )

    fake_domains = [
        "gmail-security",
        "facebook-support",
        "bank-support",
        "security-team"
    ]

    for mail in suspicious_mail:

        for fake in fake_domains:

            if fake in mail:

                score += 25

                risks.append(
                    f"Email đáng ngờ: {mail}"
                )

    # ======================
    # PHONE
    # ======================

    phone_numbers = re.findall(
        r"0\d{9,10}",
        text
    )

    if len(phone_numbers) >= 2:

        score += 10

        risks.append(
            "Xuất hiện nhiều số điện thoại"
        )

    score = min(score, 100)

    # ======================
    # CATEGORY
    # ======================

    category = "General Scam"

    if any(word in text for word in [
        "việc nhẹ",
        "kiếm tiền online",
        "thu nhập cao",
        "telegram",
        "làm tại nhà"
    ]):

        category = "Job Scam"

    elif any(word in text for word in [
        "otp",
        "mb bank",
        "vietcombank",
        "ngân hàng",
        "xác minh"
    ]):

        category = "Banking Scam"

    elif any(word in text for word in [
        "đầu tư",
        "coin",
        "bitcoin",
        "usdt",
        "lợi nhuận"
    ]):

        category = "Investment Scam"

    elif any(word in text for word in [
        "facebook support",
        "facebook security",
        "zalo"
    ]):

        category = "Fake Support"

    # ======================
    # STATUS
    # ======================

    if score >= 70:

        status = "danger"
        confidence = "HIGH"

    elif score >= 25:

        status = "warning"
        confidence = "MEDIUM"

    else:

        status = "safe"
        confidence = "LOW"

    # ======================
    # RECOMMENDATION
    # ======================

    if status == "danger":

        recommendation = (
            "Không mở link, không "
            "cung cấp OTP và "
            "không chuyển khoản."
        )

    elif status == "warning":

        recommendation = (
            "Xác minh nguồn gửi "
            "trước khi thao tác."
        )

    else:

        recommendation = (
            "Không phát hiện "
            "dấu hiệu đáng ngờ."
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
        "recommendation": recommendation
    }