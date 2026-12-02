from flask import (
    Flask,
    render_template,
    request,
    jsonify
)

import hashlib
import joblib
import logging
import re
import time

from db.db import (
    category_exists,
    create_report,
    get_categories,
    log_check,
    mask_vietnamese_phones,
)
from scanner.message_scanner import scan_message
from scripts.text_normalize import norm


# ======================================
# INIT APP
# ======================================

app = Flask(__name__)


# ======================================
# LOAD MODEL
# ======================================

try:

    model = joblib.load(
        "model/model.pkl"
    )

    print(
        "✅ AI model loaded"
    )

except Exception as e:

    print(
        "❌ Model load failed:",
        e
    )

    model = None


# ======================================
# CLEAN TEXT
# ======================================

def clean_text(text):

    text = str(text).lower()

    text = re.sub(
        r"http\S+|www\S+",
        " URL ",
        text
    )

    text = re.sub(
        r"\d+",
        " NUMBER ",
        text
    )

    text = re.sub(
        r"[^\w\s]",
        " ",
        text
    )

    text = re.sub(
        r"\s+",
        " ",
        text
    )

    return text.strip()


# ======================================
# HOME PAGE
# ======================================

@app.route("/")
def home():

    return render_template(
        "index.html"
    )


# ======================================
# WEB UI ANALYSIS
# ======================================

@app.route(
    "/analyze-content",
    methods=["POST"]
)
def analyze_content():

    try:

        data = request.get_json()

        message = data.get(
            "message",
            ""
        )

        if not message.strip():

            return jsonify({

                "status":
                "SAFE",

                "safe":
                True,

                "risk_score":
                0,

                "category":
                "Empty Content",

                "confidence":
                "LOW",

                "recommendation":
                "Không có nội dung để phân tích.",

                "risk_level":
                "LOW",

                "risks": []
            })

        t0 = time.perf_counter()
        result = scan_message(message)
        latency_ms = (time.perf_counter() - t0) * 1000.0
        if "risks" not in result:
            result["risks"] = (
                []
                if result.get("safe")
                else [f"Phát hiện dấu hiệu đáng ngờ ({result.get('category', 'Unknown')})"]
            )

        try:
            text_hash = hashlib.sha256(norm(message).encode("utf-8")).hexdigest()
            log_check(
                text_hash=text_hash,
                risk_level=result.get("risk_level"),
                category_code=result.get("matched_category") or result.get("category"),
                risk_score=result.get("risk_score"),
                latency_ms=latency_ms,
            )
        except Exception as db_err:
            app.logger.warning("DB logging failed in /analyze-content: %s", db_err)

        return jsonify(result)

    except Exception as e:

        print(
            "AI error:",
            e
        )

        return jsonify({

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
            str(e),

            "risk_level":
            "LOW",

            "risks":
            [str(e)]
        })


# ======================================
# REPORT SCAM APIs (FEATURE 2)
# ======================================

@app.route("/categories", methods=["GET"])
def list_categories():
    try:
        categories = get_categories()
        return jsonify({"categories": categories}), 200
    except Exception as e:
        app.logger.error("Failed to fetch scam categories: %s", e)
        return jsonify({"error": "Không thể tải danh sách nhóm lừa đảo từ cơ sở dữ liệu."}), 500


@app.route("/report", methods=["POST"])
def submit_report():
    try:
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return jsonify({"error": "Dữ liệu gửi lên phải ở định dạng JSON hợp lệ."}), 400

        raw_message = data.get("message")
        if not isinstance(raw_message, str) or not raw_message.strip():
            return jsonify({"error": "Vui lòng nhập nội dung tin nhắn cần báo cáo."}), 400

        stripped_message = raw_message.strip()
        if len(stripped_message) < 5:
            return jsonify({"error": "Nội dung tin nhắn phải có ít nhất 5 ký tự."}), 400
        if len(stripped_message) > 2000:
            return jsonify({"error": "Nội dung tin nhắn không được vượt quá 2000 ký tự."}), 400

        raw_category_id = data.get("category_id")
        if raw_category_id is None or isinstance(raw_category_id, bool):
            return jsonify({"error": "Vui lòng chọn nhóm lừa đảo hợp lệ."}), 400
        try:
            category_id = int(raw_category_id)
        except (ValueError, TypeError):
            return jsonify({"error": "Mã nhóm lừa đảo (category_id) phải là số nguyên."}), 400

        raw_comment = data.get("comment")
        if raw_comment is None:
            comment = None
        elif isinstance(raw_comment, str):
            comment = raw_comment.strip()
            if len(comment) > 500:
                return jsonify({"error": "Ghi chú không được vượt quá 500 ký tự."}), 400
            if not comment:
                comment = None
        else:
            return jsonify({"error": "Ghi chú (comment) phải là chuỗi văn bản."}), 400

        if not category_exists(category_id):
            return jsonify({"error": "Nhóm lừa đảo đã chọn không tồn tại."}), 400

        normalized_text = norm(stripped_message)
        text_hash = hashlib.sha256(normalized_text.encode("utf-8")).hexdigest()
        masked_text = mask_vietnamese_phones(normalized_text)

        created = create_report(
            text_hash=text_hash,
            masked_text=masked_text,
            category_id=category_id,
            comment=comment,
        )

        return jsonify({
            "report_id": created["report_id"],
            "masked_text": created["masked_text"],
            "status": created["status"],
            "message": "Đã gửi báo cáo thành công. Báo cáo đang ở trạng thái chờ duyệt (pending).",
        }), 201

    except Exception as e:
        app.logger.error("Report submission error: %s", e)
        return jsonify({"error": "Lỗi máy chủ khi lưu báo cáo. Vui lòng thử lại sau."}), 500


# ======================================
# CHROME EXTENSION API
# ======================================

@app.route(
    "/predict",
    methods=["POST"]
)
def predict():

    try:

        data = request.get_json()

        text = data.get(
            "text",
            ""
        )

        if not text.strip():

            return jsonify({

                "prediction":
                "safe",

                "confidence":
                0,

                "risk_score":
                0,

                "safe":
                True
            })

        cleaned_text = clean_text(
            text
        )

        prediction = model.predict(
            [cleaned_text]
        )[0]

        probabilities = (
            model.predict_proba(
                [cleaned_text]
            )[0]
        )

        confidence = int(
            max(probabilities)
            * 100
        )

        return jsonify({

            "prediction":
            prediction,

            "confidence":
            confidence,

            "risk_score":
            confidence,

            "safe":
            prediction == "safe"
        })

    except Exception as e:

        print(
            "Predict API Error:",
            e
        )

        return jsonify({

            "prediction":
            "error",

            "confidence":
            0,

            "risk_score":
            0
        })


# ======================================
# PLACEHOLDER APIs
# ======================================

@app.route(
    "/scan-url",
    methods=["POST"]
)
def scan_url():

    return jsonify({

        "status":
        "SAFE",

        "safe":
        True,

        "risk_score":
        10,

        "category":
        "URL Scanner (Coming Soon)",

        "confidence":
        "LOW",

        "recommendation":
        "Feature đang phát triển.",

        "risk_level":
        "LOW",

        "risks": []
    })


@app.route(
    "/scan-file",
    methods=["POST"]
)
def scan_file():

    return jsonify({

        "status":
        "SAFE",

        "safe":
        True,

        "risk_score":
        10,

        "category":
        "File Scanner (Coming Soon)",

        "confidence":
        "LOW",

        "recommendation":
        "Feature đang phát triển.",

        "risk_level":
        "LOW",

        "risks": []
    })


# ======================================
# RUN APP
# ======================================

if __name__ == "__main__":

    app.run(

        debug=True,

        host="0.0.0.0",

        port=5000
    )