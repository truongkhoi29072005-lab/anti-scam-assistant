import os
import re
import joblib


model_path = "model/model.pkl"

model = None

try:
    if os.path.exists(model_path):
        model = joblib.load(model_path)
        print("✅ Message AI loaded")

except Exception as e:
    print("Load error:", e)


def clean_text(text):

    text = text.lower().strip()

    replacements = {
        "0": "o",
        "1": "i",
        "3": "e",
        "4": "a",
        "5": "s",
        "@": "a",
        "$": "s",
        "!": "i"
    }

    for old, new in replacements.items():
        text = text.replace(old, new)

    text = re.sub(
        r"[^a-zA-ZÀ-ỹ0-9\s.:/]",
        " ",
        text
    )

    text = " ".join(text.split())

    return text


def scan_message(message):

    try:

        message_lower = clean_text(message)

        risk_score = 10

        # ==================================
        # RULE BASED
        # ==================================
        scam_keywords = {

            "Banking Scam": [
                "otp",
                "ngan hang",
                "tai khoan",
                "mb bank",
                "vietcombank",
                "xac minh tai khoan",
                "khoa tai khoan",
                "chuyen khoan",
                "internet banking",
                "so du",
                "mat khau"
            ],

            "Job Scam": [
                "viec lam",
                "luong cao",
                "tuyen dung",
                "kiem tien",
                "online",
                "part time",
                "thu nhap",
                "khong can kinh nghiem",
                "lam tai nha"
            ],

            "Fake Delivery Scam": [
                "don hang",
                "ship",
                "giao hang",
                "phi ship",
                "van chuyen",
                "buu dien",
                "cod"
            ],

            "Phishing Scam": [
                "click link",
                "dang nhap",
                "verify",
                "reset password",
                "xac minh",
                "facebook bi khoa",
                "link xac minh",
                "bam vao",
                "nhap otp",
                "dang ky thong tin",
                "cap nhat thong tin"
            ],

            "Prize Scam": [
                "chuc mung",
                "trung thuong",
                "trung giai",
                "tri an khach hang",
                "facebook thong bao",
                "nhan qua",
                "phieu qua tang",
                "voucher",
                "xe may",
                "iphone",
                "150 trieu",
                "giai dac biet",
                "may man"
            ]
        }

        matched_category = None

        for scam_type, keywords in scam_keywords.items():

            if any(
                word in message_lower
                for word in keywords
            ):
                matched_category = scam_type
                break

        # ==================================
        # PATTERN SCORE
        # ==================================
        suspicious_patterns = {

            "http": 20,
            "https": 20,
            "www": 20,
            ".icu": 35,
            ".xyz": 35,
            ".vip": 35,
            ".top": 35,

            "otp": 35,
            "xac minh": 20,
            "click": 20,
            "bam vao": 20,

            "trung thuong": 25,
            "chuc mung": 20,
            "nhan tien": 20,
            "ho tro": 15,
            "bhtn": 20,
            "tro cap": 20,

            "khan cap": 15,
            "ngay lap tuc": 15,
            "tai khoan": 15
        }

        for pattern, score in suspicious_patterns.items():

            if pattern in message_lower:
                risk_score += score

        risk_score = min(
            risk_score,
            95
        )

        # ==================================
        # RULE MATCH
        # ==================================
        if matched_category:

            return {
                "status": "DANGER",
                "safe": False,
                "risk_score": max(
                    risk_score,
                    85
                ),
                "category":
                matched_category,
                "confidence":
                "HIGH",
                "recommendation":
                "Không click link, không cung cấp OTP hoặc chuyển tiền.",
                "risk_level":
                "CRITICAL"
            }

        # ==================================
        # SCORE DETECTION
        # ==================================
        if risk_score >= 60:

            return {
                "status": "DANGER",
                "safe": False,
                "risk_score":
                risk_score,
                "category":
                "Suspicious Message",
                "confidence":
                "MEDIUM",
                "recommendation":
                "Tin nhắn có dấu hiệu phishing hoặc lừa đảo.",
                "risk_level":
                "HIGH"
            }

        # ==================================
        # AI MODEL (STRICT MODE)
        # ==================================
        if (
            model is not None
            and hasattr(
                model,
                "predict_proba"
            )
        ):

            prediction = model.predict(
                [message_lower]
            )[0]

            probabilities = (
                model.predict_proba(
                    [message_lower]
                )[0]
            )

            probability = max(
                probabilities
            )

            # tránh AI báo bậy
            if (
                prediction == "scam"
                and probability > 0.90
                and len(
                    message_lower.split()
                ) > 5
            ):

                return {
                    "status":
                    "WARNING",
                    "safe":
                    False,
                    "risk_score":
                    55,
                    "category":
                    "AI Suspicious Message",
                    "confidence":
                    "MEDIUM",
                    "recommendation":
                    "Tin nhắn có dấu hiệu đáng ngờ. Kiểm tra kỹ trước khi tương tác.",
                    "risk_level":
                    "MEDIUM"
                }

        # ==================================
        # SAFE
        # ==================================
        return {
            "status": "SAFE",
            "safe": True,
            "risk_score": 10,
            "category":
            "Normal Message",
            "confidence":
            "LOW",
            "recommendation":
            "Không phát hiện nguy cơ đáng kể.",
            "risk_level":
            "LOW"
        }

    except Exception as e:

        print(
            "Scanner error:",
            e
        )

        return {
            "status":
            "ERROR",
            "safe":
            False,
            "risk_score":
            0,
            "category":
            "System Error",
            "confidence":
            "LOW",
            "recommendation":
            "Thử lại sau",
            "risk_level":
            "LOW"
        }