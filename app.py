from flask import (
    Flask,
    render_template,
    request,
    jsonify
)

import joblib
import re

from scanner.message_scanner import scan_message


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

        result = scan_message(message)
        if "risks" not in result:
            result["risks"] = (
                []
                if result.get("safe")
                else [f"Phát hiện dấu hiệu đáng ngờ ({result.get('category', 'Unknown')})"]
            )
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