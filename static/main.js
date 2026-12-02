// ==========================
// LOADING
// ==========================
function showLoading(customMessage) {
    const loading = document.getElementById("loadingOverlay");
    if (!loading) return;

    loading.classList.remove("hidden");

    const messages = customMessage
        ? [customMessage]
        : [
            "Đang kiểm tra dấu hiệu lừa đảo...",
            "Đang đối chiếu bộ luật nhận diện...",
            "AI v1 đang đánh giá nội dung tin nhắn..."
        ];

    let index = 0;
    const textEl = document.getElementById("loadingText");
    if (textEl) {
        textEl.innerText = messages[0];
    }

    if (window.loadingInterval) {
        clearInterval(window.loadingInterval);
    }

    if (messages.length > 1) {
        window.loadingInterval = setInterval(() => {
            index = (index + 1) % messages.length;
            if (textEl) {
                textEl.innerText = messages[index];
            }
        }, 1000);
    }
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
// TABS
// ==========================
function switchTab(tab) {
    const messageScanner = document.getElementById("messageScanner");
    const reportSection = document.getElementById("reportSection");
    const lookupSection = document.getElementById("lookupSection");
    const messageTab = document.getElementById("messageTab");
    const reportTab = document.getElementById("reportTab");
    const lookupTab = document.getElementById("lookupTab");

    messageScanner?.classList.add("hidden");
    reportSection?.classList.add("hidden");
    lookupSection?.classList.add("hidden");
    messageTab?.classList.remove("active");
    reportTab?.classList.remove("active");
    lookupTab?.classList.remove("active");

    if (tab === "report") {
        reportSection?.classList.remove("hidden");
        reportTab?.classList.add("active");
        const select = document.getElementById("reportCategorySelect");
        if (select && select.options.length <= 1) {
            loadCategories();
        }
    } else if (tab === "lookup") {
        lookupSection?.classList.remove("hidden");
        lookupTab?.classList.add("active");
    } else {
        messageScanner?.classList.remove("hidden");
        messageTab?.classList.add("active");
    }
}

// ==========================
// HISTORY & ESCAPING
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
// RESULT UI (MESSAGE CHECK)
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

// ==========================
// REPORT SCAM (/categories & /report)
// ==========================
async function loadCategories() {
    const select = document.getElementById("reportCategorySelect");
    if (!select) return;

    try {
        const response = await fetch("/categories", { cache: "no-store" });
        const data = await response.json();
        const categories = Array.isArray(data)
            ? data
            : (Array.isArray(data?.categories) ? data.categories : null);

        if (!response.ok || !categories) {
            console.error("Invalid /categories response:", response.status, data);
            return;
        }

        const prevValue = select.value;
        select.innerHTML = '<option value="" style="background:#0f172a;color:#f8fafc;">-- Chọn nhóm lừa đảo --</option>';
        categories.forEach((cat) => {
            const opt = document.createElement("option");
            opt.value = cat.id;
            opt.textContent = `${cat.name_vi} (${cat.code})`;
            opt.style.backgroundColor = "#0f172a";
            opt.style.color = "#f8fafc";
            select.appendChild(opt);
        });
        if (prevValue) {
            select.value = prevValue;
        }
    } catch (error) {
        console.error("Failed to load categories:", error);
    }
}

function showReportFeedback(isSuccess, htmlContent) {
    const box = document.getElementById("reportFeedback");
    if (!box) return;
    box.classList.remove("hidden");
    box.innerHTML = htmlContent;
    box.style.borderColor = isSuccess ? "#22c55e" : "#ef4444";
}

async function submitReport() {
    const msgEl = document.getElementById("reportMessageInput");
    const catEl = document.getElementById("reportCategorySelect");
    const commentEl = document.getElementById("reportCommentInput");

    const message = msgEl ? msgEl.value.trim() : "";
    const categoryIdRaw = catEl ? catEl.value : "";
    const comment = commentEl ? commentEl.value.trim() : "";

    if (!message) {
        showReportFeedback(false, `<p class="warning">⚠ Vui lòng nhập nội dung tin nhắn cần báo cáo.</p>`);
        return;
    }

    if (!categoryIdRaw) {
        showReportFeedback(false, `<p class="warning">⚠ Vui lòng chọn nhóm lừa đảo.</p>`);
        return;
    }

    try {
        showLoading("Đang ẩn danh số điện thoại và gửi báo cáo...");

        const response = await fetch("/report", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                message: message,
                category_id: parseInt(categoryIdRaw, 10),
                comment: comment
            })
        });

        const data = await response.json();
        hideLoading();

        if (!response.ok) {
            showReportFeedback(
                false,
                `<p class="warning">⚠ ${escapeHtml(data.error || "Không thể gửi báo cáo.")}</p>`
            );
            return;
        }

        showReportFeedback(
            true,
            `
            <div class="safe">✅ ${escapeHtml(data.message || "Đã gửi báo cáo thành công.")}</div>
            <div class="risk-box" style="margin-top:12px;">
                <p><strong>Mã báo cáo (report_id):</strong> #${escapeHtml(data.report_id)}</p>
                <p><strong>Trạng thái:</strong> ${escapeHtml(data.status)}</p>
                <p><strong>Nội dung đã che SĐT (masked_text):</strong></p>
                <p style="margin-top:6px;padding:10px;border-radius:8px;background:rgba(15,23,42,0.6);">${escapeHtml(data.masked_text)}</p>
            </div>
            `
        );

        // Clear form on success
        if (msgEl) msgEl.value = "";
        if (catEl) catEl.value = "";
        if (commentEl) commentEl.value = "";

        addHistory(`Gửi báo cáo #${data.report_id} (${data.status})`);
    } catch (error) {
        hideLoading();
        console.error(error);
        showReportFeedback(false, `<p class="warning">⚠ Lỗi kết nối máy chủ khi gửi báo cáo.</p>`);
    }
}

// ==========================
// PHONE LOOKUP (/lookup-phone)
// ==========================
async function lookupPhone() {
    const input = document.getElementById("lookupPhoneInput");
    const box = document.getElementById("lookupResult");
    const phone = input ? input.value.trim() : "";

    if (!phone) {
        if (box) {
            box.classList.remove("hidden");
            box.style.borderColor = "#ef4444";
            box.innerHTML = `<p class="warning">⚠ Vui lòng nhập số điện thoại cần tra cứu.</p>`;
        }
        return;
    }

    try {
        showLoading("Đang tra cứu số điện thoại đã duyệt (HMAC-SHA256)...");

        const response = await fetch("/lookup-phone", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ phone: phone })
        });

        const data = await response.json();
        hideLoading();

        if (!box) return;
        box.classList.remove("hidden");

        if (!response.ok) {
            box.style.borderColor = "#ef4444";
            box.innerHTML = `<p class="warning">⚠ ${escapeHtml(data.error || "Không thể tra cứu số điện thoại.")}</p>`;
            return;
        }

        const count = parseInt(data.approved_count, 10) || 0;
        const cats = Array.isArray(data.categories) ? data.categories : [];
        const catsHtml = cats.length > 0
            ? cats.map((c) => `<p>• ${escapeHtml(c.name_vi)} (${escapeHtml(c.code)}): <strong>${escapeHtml(c.count)}</strong> báo cáo</p>`).join("")
            : "<p>Không có nhóm lừa đảo nào được ghi nhận.</p>";

        if (count > 0) {
            box.style.borderColor = "#ef4444";
            box.innerHTML = `
                <div class="warning">⚠️ CẢNH BÁO: PHÁT HIỆN ${escapeHtml(count)} BÁO CÁO LỪA ĐẢO ĐÃ DUYỆT</div>
                <div class="risk-box" style="margin-top:12px;">
                    <h3>Cảnh báo</h3>
                    <p><strong>${escapeHtml(data.warning || "")}</strong></p>
                </div>
                <div class="risk-box" style="margin-top:12px;">
                    <h3>Nhóm lừa đảo đã duyệt</h3>
                    ${catsHtml}
                </div>
            `;
        } else {
            box.style.borderColor = "#22c55e";
            box.innerHTML = `
                <div class="safe">✅ CHƯA CÓ BÁO CÁO LỪA ĐẢO ĐƯỢC DUYỆT (0 báo cáo)</div>
                <div class="risk-box" style="margin-top:12px;">
                    <p>${escapeHtml(data.warning || "")}</p>
                </div>
            `;
        }

        addHistory(`Tra cứu SĐT → ${count} báo cáo đã duyệt`);
    } catch (error) {
        hideLoading();
        console.error(error);
        if (box) {
            box.classList.remove("hidden");
            box.style.borderColor = "#ef4444";
            box.innerHTML = `<p class="warning">⚠ Lỗi kết nối máy chủ khi tra cứu số điện thoại.</p>`;
        }
    }
}

if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", loadCategories);
} else {
    loadCategories();
}
