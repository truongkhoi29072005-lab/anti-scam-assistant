from flask import (
    Flask,
    render_template,
    request,
    jsonify
)

import joblib
import re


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

        cleaned_message = clean_text(
            message
        )

        if model is None:

            return jsonify({

                "status":
                "ERROR",

                "safe":
                False,

                "risk_score":
                0,

                "category":
                "Model Error",

                "confidence":
                "LOW",

                "recommendation":
                "Không load được AI model.",

                "risk_level":
                "LOW",

                "risks":
                ["AI model not loaded"]
            })

        # ==========================
        # AI Prediction
        # ==========================

        prediction = model.predict(
            [cleaned_message]
        )[0]

        probabilities = (
            model.predict_proba(
                [cleaned_message]
            )[0]
        )

        confidence = float(
            max(probabilities)
        )

        confidence_percent = int(
            confidence * 100
        )

        # ==========================
        # SCAM RESULT
        # ==========================

        if prediction == "scam":

            if confidence >= 0.90:

                status = "DANGER"
                risk_level = "HIGH"

            elif confidence >= 0.70:

                status = "WARNING"
                risk_level = "MEDIUM"

            else:

                status = "WARNING"
                risk_level = "LOW"

            return jsonify({

                "status":
                status,

                "safe":
                False,

                "risk_score":
                confidence_percent,

                "category":
                "Facebook Scam Content",

                "confidence":
                f"{confidence_percent}%",

                "recommendation":
                "Nội dung có dấu hiệu lừa đảo. Không click link, không chuyển tiền hoặc cung cấp OTP.",

                "risk_level":
                risk_level,

                "risks": [

                    "AI phát hiện dấu hiệu scam",

                    "Nội dung đáng ngờ"
                ]
            })

        # ==========================
        # SAFE RESULT
        # ==========================

        return jsonify({

            "status":
            "SAFE",

            "safe":
            True,

            "risk_score":
            max(
                5,
                100 -
                confidence_percent
            ),

            "category":
            "Normal Facebook Content",

            "confidence":
            f"{confidence_percent}%",

            "recommendation":
            "Không phát hiện dấu hiệu nguy hiểm đáng kể.",

            "risk_level":
            "LOW",

            "risks": []
        })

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