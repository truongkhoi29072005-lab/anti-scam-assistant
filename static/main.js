// ==========================
// LOADING
// ==========================
function showLoading() {

    const loading =
        document.getElementById(
            "loadingOverlay"
        );

    if (!loading) return;

    loading.classList.remove(
        "hidden"
    );

    const messages = [
        "Đang phân tích nội dung Facebook...",
        "Kiểm tra dấu hiệu lừa đảo...",
        "AI đang đánh giá bài viết...",
        "Phân tích comment đáng ngờ...",
        "Kiểm tra liên kết độc hại..."
    ];

    let index = 0;

    window.loadingInterval =
        setInterval(() => {

            const text =
                document.getElementById(
                    "loadingText"
                );

            if (text) {
                text.innerText =
                    messages[index];
            }

            index =
                (index + 1)
                % messages.length;

        }, 1200);
}

function hideLoading() {

    const loading =
        document.getElementById(
            "loadingOverlay"
        );

    if (loading) {
        loading.classList.add(
            "hidden"
        );
    }

    clearInterval(
        window.loadingInterval
    );
}


// ==========================
// HISTORY
// ==========================
const historyList = [];

function addHistory(content) {

    const time =
        new Date()
        .toLocaleTimeString();

    historyList.unshift(`
        <div class="history-item">
            [${time}] ${content}
        </div>
    `);

    const history =
        document.getElementById(
            "scanHistory"
        );

    if (history) {
        history.innerHTML =
            historyList.join("");
    }
}


// ==========================
// TAB SWITCH
// ==========================
function switchTab(type) {

    const sections = [
        "urlScanner",
        "messageScanner",
        "fileScanner"
    ];

    const tabs = [
        "urlTab",
        "messageTab",
        "fileTab"
    ];

    sections.forEach(id => {
        document
            .getElementById(id)
            ?.classList.add(
                "hidden"
            );
    });

    tabs.forEach(id => {
        document
            .getElementById(id)
            ?.classList.remove(
                "active"
            );
    });

    if (type === "url") {

        document
            .getElementById(
                "urlScanner"
            )
            ?.classList.remove(
                "hidden"
            );

        document
            .getElementById(
                "urlTab"
            )
            ?.classList.add(
                "active"
            );
    }

    else if (
        type === "message"
    ) {

        document
            .getElementById(
                "messageScanner"
            )
            ?.classList.remove(
                "hidden"
            );

        document
            .getElementById(
                "messageTab"
            )
            ?.classList.add(
                "active"
            );
    }

    else {

        document
            .getElementById(
                "fileScanner"
            )
            ?.classList.remove(
                "hidden"
            );

        document
            .getElementById(
                "fileTab"
            )
            ?.classList.add(
                "active"
            );
    }
}


// ==========================
// RESULT UI
// ==========================
function updateResultUI(
    data,
    type = "url"
) {

    const resultCard =
        document.getElementById(
            "resultCard"
        );

    const resultText =
        document.getElementById(
            "resultText"
        );

    const statusIcon =
        document.getElementById(
            "statusIcon"
        );

    const score =
        document.getElementById(
            "score"
        );

    const risks =
        document.getElementById(
            "risks"
        );

    const threatLevel =
        document.getElementById(
            "threatLevel"
        );

    const meterFill =
        document.getElementById(
            "meterFill"
        );

    const riskPercent =
        document.getElementById(
            "riskPercent"
        );

    resultCard.classList.remove(
        "hidden"
    );

    // =====================
    // AI RESULT
    // =====================

    const isScam =
    data.prediction === "scam" ||
    data.prediction === 1 ||
    data.category?.toLowerCase().includes("scam") ||
    data.risk_score >= 50;

    const riskScore =
        parseInt(
            data.risk_score
        ) || 0;

    meterFill.style.width =
        `${riskScore}%`;

    riskPercent.innerHTML =
        `${riskScore}%`;

    // =====================
    // THREAT LEVEL
    // =====================

    let level =
        "LOW SUSPICION";

    if (riskScore >= 60) {
    level = "HIGH RISK";
}
else if (riskScore >= 30) {
    level = "MEDIUM RISK";
}
else {
    level = "LOW RISK";
}

    threatLevel.innerHTML =
        level;

    // =====================
    // STATUS FIX
    // =====================

    if (isScam) {

        statusIcon.innerHTML =
            "⚠️";

        resultText.innerHTML =
            "SUSPICIOUS CONTENT";

        resultText.className =
            "warning";
    }

    else {

        statusIcon.innerHTML =
            "✅";

        resultText.innerHTML =
            "SAFE CONTENT";

        resultText.className =
            "safe";
    }

    // =====================
    // SCORE
    // =====================

    score.innerHTML =
        `
        Risk Score:
        <strong>
            ${riskScore}%
        </strong>

        <br>

        Category:
        <strong>
            ${data.category || "Unknown"}
        </strong>

        <br>

        AI Confidence:
        <strong>
            ${data.confidence || 0}%
        </strong>

        <br>

        Recommendation:
        <strong>
            ${data.recommendation ||
            "Không có"}
        </strong>
        `;

    document
        .getElementById(
            "httpsStatus"
        )
        .innerHTML =
        type === "message"
            ? "Facebook Content Analysis"
            : type === "file"
            ? "Attachment Analysis"
            : "Link Analysis";

    document
        .getElementById(
            "domainType"
        )
        .innerHTML =
        data.category ||
        "General Scan";

    document
        .getElementById(
            "reputation"
        )
        .innerHTML =
        `${data.confidence || 0}%`;

    document
        .getElementById(
            "riskBadge"
        )
        .innerHTML =
        level;

    // =====================
    // RISKS
    // =====================

    risks.innerHTML =
        isScam
            ? `
            <p>
            ⚠ AI phát hiện dấu hiệu scam
            </p>

            <p>
            ⚠ Nội dung có pattern đáng ngờ
            </p>
            `
            : `
            <p>
            Không phát hiện nguy cơ đáng kể
            </p>
            `;
}

// ==========================
// MESSAGE SCAN (AI MODEL)
// ==========================
async function scanMessage() {

    const message =
        document
        .getElementById(
            "messageInput"
        )
        ?.value.trim();

    if (!message) {

        alert(
            "Vui lòng nhập nội dung Facebook!"
        );

        return;
    }

    try {

        showLoading();

        const response =
            await fetch(
                "/analyze-content",
                {
                    method: "POST",

                    headers: {
                        "Content-Type":
                            "application/json"
                    },

                    body:
                        JSON.stringify({
                         message: message
                        })
                }
            );

        const data =
            await response.json();

        hideLoading();

        updateResultUI(
            data,
            "message"
        );

        addHistory(`
            📘 Facebook Scan →
            ${data.category}
            (${data.confidence}%)
        `);
    }

    catch (error) {

        hideLoading();

        console.error(error);

        alert(
            "Lỗi server!"
        );
    }
}