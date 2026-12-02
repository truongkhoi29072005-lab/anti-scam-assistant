// ==========================
// LOADING
// ==========================
function showLoading() {
    const loading = document.getElementById("loadingOverlay");
    if (!loading) return;

    loading.classList.remove("hidden");

    const messages = [
        "Đang kiểm tra dấu hiệu lừa đảo...",
        "Đang đối chiếu bộ luật nhận diện...",
        "AI v1 đang đánh giá nội dung tin nhắn..."
    ];

    let index = 0;
    const textEl = document.getElementById("loadingText");
    if (textEl) {
        textEl.innerText = messages[0];
    }

    window.loadingInterval = setInterval(() => {
        index = (index + 1) % messages.length;
        if (textEl) {
            textEl.innerText = messages[index];
        }
    }, 1000);
}

function hideLoading() {
    const loading = document.getElementById("loadingOverlay");
    if (loading) {
        loading.classList.add("hidden");
    }
    if (window.loadingInterval) {
        clearInterval(window.loadingInterval);
        window.loadingInterval = null;
    }
}

// ==========================
// HISTORY
// ==========================
const historyList = [];

function escapeHtml(str) {
    return String(str ?? "")
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#39;");
}

function addHistory(summaryText) {
    const time = new Date().toLocaleTimeString("vi-VN");
    historyList.unshift(
        `<div class="history-item">[${escapeHtml(time)}] ${escapeHtml(summaryText)}</div>`
    );

    const history = document.getElementById("scanHistory");
    if (history) {
        history.innerHTML = historyList.join("");
    }
}

// ==========================
// RESULT UI
// ==========================
function updateResultUI(data) {
    const resultCard = document.getElementById("resultCard");
    const resultText = document.getElementById("resultText");
    const statusIcon = document.getElementById("statusIcon");
    const threatLevel = document.getElementById("threatLevel");
    const meterFill = document.getElementById("meterFill");
    const riskPercent = document.getElementById("riskPercent");
    const riskLevelValue = document.getElementById("riskLevelValue");
    const riskScoreValue = document.getElementById("riskScoreValue");
    const categoryValue = document.getElementById("categoryValue");
    const statusValue = document.getElementById("statusValue");
    const recommendationBox = document.getElementById("recommendationBox");
    const risksEl = document.getElementById("risks");

    resultCard.classList.remove("hidden");

    const riskScore = Math.max(0, Math.min(100, parseInt(data.risk_score, 10) || 0));
    const riskLevel = data.risk_level || "UNKNOWN";
    const category = data.category || "Không xác định";
    const status = data.status || (data.safe ? "SAFE" : "WARNING");
    const recommendation = data.recommendation || "Không có khuyến nghị.";
    const isScam = data.safe === false || status === "DANGER" || status === "WARNING";

    meterFill.style.width = `${riskScore}%`;
    riskPercent.textContent = `${riskScore}/100`;

    riskLevelValue.textContent = riskLevel;
    riskScoreValue.textContent = `${riskScore}/100`;
    categoryValue.textContent = category;
    statusValue.textContent = status;

    const levelViMap = {
        CRITICAL: "NGUY HIỂM NGHIÊM TRỌNG (CRITICAL)",
        HIGH: "RỦI RO CAO (HIGH)",
        MEDIUM: "RỦI RO TRUNG BÌNH (MEDIUM)",
        LOW: "RỦI RO THẤP (LOW)"
    };
    threatLevel.textContent = levelViMap[riskLevel] || riskLevel;

    if (isScam) {
        statusIcon.textContent = "⚠️";
        resultText.textContent =
            status === "DANGER"
                ? "CẢNH BÁO: PHÁT HIỆN DẤU HIỆU LỪA ĐẢO"
                : "CẢNH BÁO: NỘI DUNG ĐÁNG NGỜ";
        resultText.className = "warning";
    } else {
        statusIcon.textContent = "✅";
        resultText.textContent = "NỘI DUNG AN TOÀN";
        resultText.className = "safe";
    }

    recommendationBox.innerHTML = `<p><strong>${escapeHtml(recommendation)}</strong></p>`;

    const risksArr = Array.isArray(data.risks) ? data.risks : [];
    if (risksArr.length > 0) {
        risksEl.innerHTML = risksArr
            .map((item) => `<p>⚠ ${escapeHtml(item)}</p>`)
            .join("");
    } else if (isScam) {
        risksEl.innerHTML = `<p>⚠ Phát hiện dấu hiệu đáng ngờ thuộc nhóm: ${escapeHtml(category)}</p>`;
    } else {
        risksEl.innerHTML = `<p>Không phát hiện dấu hiệu rủi ro đáng kể.</p>`;
    }
}

// ==========================
// MESSAGE SCAN (/analyze-content)
// ==========================
async function scanMessage() {
    const messageInput = document.getElementById("messageInput");
    const message = messageInput ? messageInput.value.trim() : "";

    if (!message) {
        alert("Vui lòng nhập nội dung tin nhắn cần kiểm tra!");
        return;
    }

    try {
        showLoading();

        const response = await fetch("/analyze-content", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ message: message })
        });

        const data = await response.json();
        hideLoading();

        updateResultUI(data);
        addHistory(
            `Kiểm tra tin nhắn → ${data.category || "Unknown"} (${data.risk_level || "N/A"}, điểm ${data.risk_score ?? 0}/100)`
        );
    } catch (error) {
        hideLoading();
        console.error(error);
        alert("Lỗi kết nối máy chủ! Vui lòng thử lại.");
    }
}
