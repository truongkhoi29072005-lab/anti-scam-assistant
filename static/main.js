// ==========================
// THEME SWITCHER (ocean / cyber / circuit)
// ==========================
const THEME_STORAGE_KEY = "antiScamTheme";
const VALID_THEMES = ["ocean", "cyber", "circuit"];

function syncThemeButtons(theme) {
    document.querySelectorAll(".theme-btn[data-theme-opt]").forEach((btn) => {
        const isActive = btn.getAttribute("data-theme-opt") === theme;
        btn.classList.toggle("active", isActive);
        btn.setAttribute("aria-pressed", isActive ? "true" : "false");
    });
}

function setTheme(theme) {
    const next = VALID_THEMES.includes(theme) ? theme : "ocean";
    document.documentElement.setAttribute("data-theme", next);
    try {
        localStorage.setItem(THEME_STORAGE_KEY, next);
    } catch (e) {}
    syncThemeButtons(next);
}

function initTheme() {
    let saved = "ocean";
    try {
        const stored = localStorage.getItem(THEME_STORAGE_KEY);
        if (VALID_THEMES.includes(stored)) {
            saved = stored;
        }
    } catch (e) {}
    document.documentElement.setAttribute("data-theme", saved);
    syncThemeButtons(saved);
}

// ==========================
// STATIC DATA: 6 SAMPLE MESSAGES & SCAM ALERT ARTICLES
// ==========================
const SAMPLE_MESSAGES = {
    safe: "Mai đi học lúc 7 giờ nhé, nhớ mang theo tài liệu nhóm.",
    authority: "Thông báo từ Bộ Công an: thuê bao của bạn liên quan đến vụ án rửa tiền, yêu cầu cập nhật định danh VNeID ngay tại vneid-xacminh.xyz nếu không sẽ bị khởi tố.",
    bank: "MB Bank tài khoản của bạn bị khóa nhập OTP để mở lại ngay trong 2 giờ.",
    job: "Tuyển cộng tác viên làm việc online tại nhà, không cần kinh nghiệm, thu nhập 500k-1 triệu/ngày, nhắn Zalo nhận nhiệm vụ chốt đơn.",
    delivery: "Đơn hàng của bạn chưa thanh toán phí ship và đang bị giữ tại bưu điện, vui lòng chuyển khoản ngay để shipper giao hàng.",
    phishing: "Cảnh báo tài khoản Facebook bị khóa do vi phạm, bấm vào http://xacminh-taikhoan.xyz đăng nhập và nhập mã OTP ngay.",
    prize: "Chúc mừng bạn đã trúng thưởng giải đặc biệt iPhone và phiếu quà tặng 150 triệu tri ân khách hàng, bấm link đóng phí hồ sơ để nhận quà!"
};

const SCAM_ARTICLES = [
    {
        id: "bank-biometric",
        catKey: "bank",
        catLabel: "Ngân hàng",
        readTime: "3 phút đọc",
        coverBg: "linear-gradient(135deg, #1E3A8A 0%, #2563EB 100%)",
        coverSvg: `<svg viewBox="0 0 64 64" fill="none"><rect x="8" y="24" width="48" height="28" rx="4" fill="#FFFFFF" fill-opacity="0.18" stroke="#FFFFFF" stroke-width="2.5"/><path d="M6 24L32 10L58 24H6Z" fill="#93C5FD" stroke="#FFFFFF" stroke-width="2.5" stroke-linejoin="round"/><line x1="18" y1="32" x2="18" y2="44" stroke="#FFFFFF" stroke-width="3" stroke-linecap="round"/><line x1="32" y1="32" x2="32" y2="44" stroke="#FFFFFF" stroke-width="3" stroke-linecap="round"/><line x1="46" y1="32" x2="46" y2="44" stroke="#FFFFFF" stroke-width="3" stroke-linecap="round"/></svg>`,
        title: "Cảnh giác tin nhắn giả mạo ngân hàng báo khóa tài khoản, yêu cầu bấm link xác thực sinh trắc học",
        summary: "Kẻ gian gửi SMS giả danh ngân hàng thông báo tài khoản sắp bị khóa hoặc lỗi sinh trắc học, dụ người dùng truy cập website giả để đánh cắp mật khẩu và mã OTP.",
        signs: [
            "Tạo cảm giác khẩn cấp: dọa khóa tài khoản, đóng băng số dư nếu không xác minh trong vài giờ.",
            "Chứa đường dẫn lạ có tên miền gần giống ngân hàng nhưng đuôi bất thường (.xyz, .top, .vip, .icu...).",
            "Yêu cầu nhập tên đăng nhập, mật khẩu Internet Banking và mã OTP trực tiếp trên trang web."
        ],
        sampleMessage: "MB Bank tài khoản của bạn bị khóa do chưa cập nhật sinh trắc học, truy cập http://mb-xacminh.xyz nhập OTP để mở lại ngay.",
        steps: [
            "Tuyệt đối không bấm vào đường link trong tin nhắn lạ và không cung cấp mã OTP cho bất kỳ ai.",
            "Kiểm tra trạng thái tài khoản trực tiếp trên ứng dụng ngân hàng chính thức đã cài đặt.",
            "Gọi tổng đài in trên mặt sau thẻ ngân hàng nếu cần xác minh thông tin."
        ]
    },
    {
        id: "job-commission",
        catKey: "job",
        catLabel: "Việc làm",
        readTime: "4 phút đọc",
        coverBg: "linear-gradient(135deg, #0369A1 0%, #0EA5E9 100%)",
        coverSvg: `<svg viewBox="0 0 64 64" fill="none"><rect x="10" y="20" width="44" height="32" rx="5" fill="#FFFFFF" fill-opacity="0.18" stroke="#FFFFFF" stroke-width="2.5"/><path d="M24 20V15C24 12.8 25.8 11 28 11H36C38.2 11 40 12.8 40 15V20" stroke="#FFFFFF" stroke-width="2.5"/><circle cx="32" cy="36" r="7" fill="#BAE6FD" stroke="#FFFFFF" stroke-width="2.5"/><path d="M32 32V40M29 36H35" stroke="#0369A1" stroke-width="2.2" stroke-linecap="round"/></svg>`,
        title: "Chiêu trò 'việc nhẹ lương cao', cộng tác viên làm nhiệm vụ chuyển khoản tăng hoa hồng",
        summary: "Mời gọi làm cộng tác viên online tại nhà, không cần kinh nghiệm, trả hoa hồng nhỏ cho vài đơn đầu rồi yêu cầu nạp số tiền lớn để hoàn thành nhiệm vụ.",
        signs: [
            "Hứa hẹn thu nhập cao bất thường mỗi ngày chỉ với thao tác thả tim, đánh giá sản phẩm hoặc chốt đơn.",
            "Dẫn dụ người tham gia vào nhóm Telegram/Zalo có nhiều tài khoản đóng giả người nhận thưởng.",
            "Yêu cầu chuyển tiền ứng trước để mở khóa đơn hàng giá trị cao hơn, sau đó lấy lý do 'sai cú pháp' để buộc nạp thêm."
        ],
        sampleMessage: "Tuyển dụng việc làm online tại nhà không cần kinh nghiệm, lương cao 500k-1 triệu mỗi ngày, nhắn Zalo ngay để nhận nhiệm vụ chốt đơn.",
        steps: [
            "Cảnh giác với mọi công việc trực tuyến yêu cầu nạp tiền, đặt cọc hoặc chuyển khoản trước.",
            "Không cài đặt ứng dụng ngoài kho ứng dụng chính thức (Google Play / App Store).",
            "Dừng ngay việc chuyển thêm tiền nếu nghi ngờ bị dẫn dụ và báo cáo số điện thoại/tin nhắn."
        ]
    },
    {
        id: "delivery-fake",
        catKey: "delivery",
        catLabel: "Giao hàng",
        readTime: "3 phút đọc",
        coverBg: "linear-gradient(135deg, #1D4ED8 0%, #3B82F6 100%)",
        coverSvg: `<svg viewBox="0 0 64 64" fill="none"><path d="M12 22L32 11L52 22V44L32 55L12 44V22Z" fill="#FFFFFF" fill-opacity="0.18" stroke="#FFFFFF" stroke-width="2.5" stroke-linejoin="round"/><path d="M12 22L32 33L52 22" stroke="#FFFFFF" stroke-width="2.5"/><line x1="32" y1="33" x2="32" y2="55" stroke="#FFFFFF" stroke-width="2.5"/><path d="M22 16.5L42 27.5" stroke="#93C5FD" stroke-width="2.5"/></svg>`,
        title: "Mạo danh shipper giao hàng yêu cầu chuyển khoản trước hoặc bấm link xác nhận đơn",
        summary: "Đối tượng giả làm nhân viên giao hàng gọi hoặc nhắn tin báo đơn hàng thiếu phí ship/bị giữ tại bưu cục, thúc giục chuyển khoản vào tài khoản cá nhân.",
        signs: [
            "Thông báo có đơn hàng nhưng không nêu rõ tên sản phẩm hoặc gửi kèm đường link xác nhận phí vận chuyển.",
            "Hối thúc chuyển khoản ngay vì 'shipper sắp rời đi' hoặc 'đơn hàng sẽ bị hoàn về kho'.",
            "Gửi số tài khoản cá nhân lạ hoặc yêu cầu đăng nhập tài khoản để hủy gói cước hội viên giao hàng."
        ],
        sampleMessage: "Đơn hàng của bạn chưa thanh toán phí ship và đang bị giữ tại bưu điện, vui lòng bấm vào link xác minh để nhận hàng ngay.",
        steps: [
            "Mở trực tiếp ứng dụng mua sắm (Shopee, Lazada, TikTok Shop...) để kiểm tra mã vận đơn thực tế.",
            "Không chuyển khoản thanh toán trước khi xác nhận rõ đơn hàng và người nhận.",
            "Không bấm vào đường link lạ giả danh đơn vị vận chuyển để nhập thông tin thẻ/OTP."
        ]
    },
    {
        id: "phishing-gov-otp",
        catKey: "phishing",
        catLabel: "Phishing",
        readTime: "4 phút đọc",
        coverBg: "linear-gradient(135deg, #0F172A 0%, #1E40AF 100%)",
        coverSvg: `<svg viewBox="0 0 64 64" fill="none"><rect x="10" y="14" width="44" height="36" rx="6" fill="#FFFFFF" fill-opacity="0.16" stroke="#FFFFFF" stroke-width="2.5"/><line x1="10" y1="24" x2="54" y2="24" stroke="#FFFFFF" stroke-width="2"/><circle cx="17" cy="19" r="1.8" fill="#93C5FD"/><circle cx="23" cy="19" r="1.8" fill="#93C5FD"/><path d="M26 39L32 31L38 39" stroke="#38BDF8" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/><circle cx="32" cy="41" r="2" fill="#FFFFFF"/></svg>`,
        title: "Đánh cắp tài khoản qua đường link giả mạo cổng dịch vụ công và mã OTP",
        summary: "Tin nhắn giả danh cơ quan nhà nước, thuế, điện lực hoặc mạng xã hội yêu cầu bấm link xác minh thông tin cá nhân, cài file APK độc hại hoặc nhập mã OTP.",
        signs: [
            "Đe dọa vi phạm pháp luật, khóa SIM hai chiều, khóa tài khoản Facebook hoặc cắt điện nước khẩn cấp.",
            "Đường link không kết thúc bằng tên miền chính thức (.gov.vn) mà dùng tên miền giả mạo gần giống.",
            "Hướng dẫn tải tệp cài đặt (.apk) bên ngoài kho ứng dụng để 'cập nhật định danh'."
        ],
        sampleMessage: "Cảnh báo tài khoản Facebook bị khóa do vi phạm, vui lòng click link xác minh đăng nhập và nhập OTP ngay lập tức.",
        steps: [
            "Kiểm tra kỹ tên miền trang web; cơ quan nhà nước tại Việt Nam sử dụng tên miền .gov.vn.",
            "Tuyệt đối không tải và cài đặt file .apk từ đường dẫn gửi qua tin nhắn.",
            "Bật xác thực hai lớp (2FA) cho tài khoản mạng xã hội và email quan trọng."
        ]
    },
    {
        id: "prize-fee",
        catKey: "prize",
        catLabel: "Trúng thưởng",
        readTime: "3 phút đọc",
        coverBg: "linear-gradient(135deg, #1E40AF 0%, #0284C7 100%)",
        coverSvg: `<svg viewBox="0 0 64 64" fill="none"><rect x="12" y="26" width="40" height="26" rx="4" fill="#FFFFFF" fill-opacity="0.18" stroke="#FFFFFF" stroke-width="2.5"/><rect x="10" y="18" width="44" height="8" rx="2" fill="#93C5FD" stroke="#FFFFFF" stroke-width="2.5"/><line x1="32" y1="18" x2="32" y2="52" stroke="#FFFFFF" stroke-width="2.5"/><path d="M32 18C27 18 22 14 24 11C26 8.5 31 12 32 18Z" stroke="#FFFFFF" stroke-width="2.2"/><path d="M32 18C37 18 42 14 40 11C38 8.5 33 12 32 18Z" stroke="#FFFFFF" stroke-width="2.2"/></svg>`,
        title: "Bẫy tin nhắn thông báo trúng thưởng xe máy, điện thoại yêu cầu đóng 'phí hồ sơ'",
        summary: "Thông báo khách hàng may mắn trúng thưởng giải đặc biệt (iPhone, xe máy, tiền mặt lớn) nhân dịp tri ân, nhưng yêu cầu nộp phí làm hồ sơ hoặc thuế trước khi nhận quà.",
        signs: [
            "Thông báo trúng giải thưởng giá trị lớn dù bạn chưa từng đăng ký tham gia chương trình quay số nào.",
            "Yêu cầu chuyển tiền gọi là 'phí vận chuyển quà', 'thuế thu nhập', hoặc 'phí xác nhận hồ sơ' vào tài khoản cá nhân.",
            "Gửi kèm ảnh chụp giả mạo giấy chứng nhận trúng thưởng có đóng dấu đỏ để tạo lòng tin."
        ],
        sampleMessage: "Chúc mừng bạn đã trúng thưởng giải đặc biệt iPhone và phiếu quà tặng 150 triệu tri ân khách hàng, bấm vào link để nhận quà ngay!",
        steps: [
            "Các chương trình khuyến mãi hợp pháp không yêu cầu người trúng giải chuyển khoản 'phí hồ sơ' trước qua tài khoản cá nhân.",
            "Kiểm tra thông tin chương trình trực tiếp trên trang chủ hoặc fanpage có tích xanh của nhãn hàng.",
            "Bỏ qua tin nhắn, chặn số gửi và báo cáo lên hệ thống để cảnh báo cộng đồng."
        ]
    }
];

let activeArticleFilter = "all";

// ==========================
// LOADING OVERLAY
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
        }, 900);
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
// TABS & QUICK NAVIGATION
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

    [messageTab, reportTab, lookupTab].forEach((btn) => {
        if (!btn) return;
        btn.classList.remove("active");
        btn.setAttribute("aria-selected", "false");
    });

    if (tab === "report") {
        reportSection?.classList.remove("hidden");
        reportTab?.classList.add("active");
        reportTab?.setAttribute("aria-selected", "true");
        const select = document.getElementById("reportCategorySelect");
        if (select && select.options.length <= 1) {
            loadCategories();
        }
    } else if (tab === "lookup") {
        lookupSection?.classList.remove("hidden");
        lookupTab?.classList.add("active");
        lookupTab?.setAttribute("aria-selected", "true");
    } else {
        messageScanner?.classList.remove("hidden");
        messageTab?.classList.add("active");
        messageTab?.setAttribute("aria-selected", "true");
    }
}

function openToolTab(tab) {
    switchTab(tab);
    const target = document.getElementById("toolCard") || document.getElementById("hero");
    if (target) {
        target.scrollIntoView({ behavior: "smooth", block: "center" });
    }
}

// ==========================
// SAMPLE CHIPS & CHAR COUNTERS
// ==========================
function updateCharCounts() {
    const msgInput = document.getElementById("messageInput");
    const msgCount = document.getElementById("messageCharCount");
    if (msgInput && msgCount) {
        msgCount.textContent = `${msgInput.value.length} ký tự`;
    }

    const repInput = document.getElementById("reportMessageInput");
    const repCount = document.getElementById("reportCharCount");
    if (repInput && repCount) {
        repCount.textContent = `${repInput.value.length} / 2000 ký tự`;
    }
}

function fillSampleMessage(kind) {
    const text = SAMPLE_MESSAGES[kind];
    const input = document.getElementById("messageInput");
    if (!text || !input) return;
    switchTab("message");
    input.value = text;
    updateCharCounts();
    input.focus();
}

// ==========================
// HISTORY & XSS ESCAPING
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
        `<div class="history-item"><strong>[${escapeHtml(time)}]</strong> ${escapeHtml(summaryText)}</div>`
    );

    const history = document.getElementById("scanHistory");
    if (history) {
        history.innerHTML = historyList.join("");
    }
}

// ==========================
// RESULT UI (FEATURE 1: /analyze-content)
// ==========================
function updateResultUI(data) {
    const resultCard = document.getElementById("resultCard");
    const statusBadge = document.getElementById("statusBadge");
    const resultText = document.getElementById("resultText");
    const threatLevel = document.getElementById("threatLevel");
    const meterFill = document.getElementById("meterFill");
    const riskPercent = document.getElementById("riskPercent");
    const riskLevelValue = document.getElementById("riskLevelValue");
    const riskScoreValue = document.getElementById("riskScoreValue");
    const categoryValue = document.getElementById("categoryValue");
    const statusValue = document.getElementById("statusValue");
    const recommendationBox = document.getElementById("recommendationBox");
    const risksEl = document.getElementById("risks");

    resultCard.classList.remove("hidden", "state-safe", "state-warning", "state-danger");

    const riskScore = Math.max(0, Math.min(100, parseInt(data.risk_score, 10) || 0));
    const riskLevel = data.risk_level || "UNKNOWN";
    const category = data.category || "Không xác định";
    const status = data.status || (data.safe ? "SAFE" : "WARNING");
    const recommendation = data.recommendation || "Không có khuyến nghị.";
    const isDanger = status === "DANGER" || riskLevel === "CRITICAL" || riskLevel === "HIGH";
    const isWarning = !isDanger && (data.safe === false || status === "WARNING");

    meterFill.style.width = `${riskScore}%`;
    riskPercent.textContent = `${riskScore}/100`;

    riskLevelValue.textContent = riskLevel;
    riskScoreValue.textContent = `${riskScore}/100`;
    categoryValue.textContent = category;
    statusValue.textContent = status;

    const levelViMap = {
        CRITICAL: "Rủi ro nghiêm trọng (CRITICAL)",
        HIGH: "Rủi ro cao (HIGH)",
        MEDIUM: "Rủi ro trung bình (MEDIUM)",
        LOW: "Rủi ro thấp (LOW)"
    };
    threatLevel.textContent = levelViMap[riskLevel] || riskLevel;

    if (isDanger) {
        resultCard.classList.add("state-danger");
        statusBadge.className = "status-badge badge-danger";
        statusBadge.textContent = "NGUY HIỂM";
        resultText.textContent = "Phát hiện dấu hiệu lừa đảo";
        meterFill.style.backgroundColor = "#EF4444";
    } else if (isWarning) {
        resultCard.classList.add("state-warning");
        statusBadge.className = "status-badge badge-warning";
        statusBadge.textContent = "CẢNH BÁO";
        resultText.textContent = "Nội dung có dấu hiệu đáng ngờ";
        meterFill.style.backgroundColor = "#F59E0B";
    } else {
        resultCard.classList.add("state-safe");
        statusBadge.className = "status-badge badge-safe";
        statusBadge.textContent = "AN TOÀN";
        resultText.textContent = "Chưa phát hiện dấu hiệu lừa đảo";
        meterFill.style.backgroundColor = "#10B981";
    }

    recommendationBox.innerHTML = `<p><strong>${escapeHtml(recommendation)}</strong></p>`;

    // Hybrid v2.1: Suspicious / Typosquatting domains
    const domainsBox = document.getElementById("domainsBox");
    const domainsList = document.getElementById("suspiciousDomainsList");
    const domainsArr = Array.isArray(data.suspicious_domains) ? data.suspicious_domains : [];
    if (domainsBox && domainsList) {
        if (domainsArr.length > 0) {
            domainsList.innerHTML = domainsArr
                .map(
                    (dom) =>
                        `<span class="domain-pill"><strong>${escapeHtml(dom)}</strong><span>Không truy cập</span></span>`
                )
                .join("");
            domainsBox.classList.remove("hidden");
        } else {
            domainsList.innerHTML = "";
            domainsBox.classList.add("hidden");
        }
    }

    // Hybrid v2.1: Psychological manipulation tactics
    const tacticsBox = document.getElementById("tacticsBox");
    const tacticsList = document.getElementById("scamTacticsList");
    const tacticsArr = Array.isArray(data.scam_tactics) ? data.scam_tactics : [];
    if (tacticsBox && tacticsList) {
        if (tacticsArr.length > 0) {
            tacticsList.innerHTML = tacticsArr
                .map((item) => {
                    const str = String(item || "");
                    const sepIdx = str.indexOf(":");
                    if (sepIdx > 0) {
                        const title = str.slice(0, sepIdx).trim();
                        const desc = str.slice(sepIdx + 1).trim();
                        return `<div class="tactic-card"><span class="tactic-badge">${escapeHtml(title)}</span><p class="tactic-desc">${escapeHtml(desc)}</p></div>`;
                    }
                    return `<div class="tactic-card"><span class="tactic-badge">${escapeHtml(str)}</span></div>`;
                })
                .join("");
            tacticsBox.classList.remove("hidden");
        } else {
            tacticsList.innerHTML = "";
            tacticsBox.classList.add("hidden");
        }
    }

    const risksArr = Array.isArray(data.risks) ? data.risks : [];
    if (risksArr.length > 0) {
        risksEl.innerHTML = risksArr
            .map((item) => `<p>• ${escapeHtml(item)}</p>`)
            .join("");
    } else if (isDanger || isWarning) {
        risksEl.innerHTML = `<p>• Phát hiện dấu hiệu đáng ngờ thuộc nhóm: ${escapeHtml(category)}</p>`;
    } else {
        risksEl.innerHTML = `<p>Không phát hiện dấu hiệu rủi ro đáng kể.</p>`;
    }
}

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
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ message: message })
        });

        const data = await response.json();
        hideLoading();

        if (!response.ok) {
            alert(data.error || "Không thể phân tích tin nhắn lúc này.");
            return;
        }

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
// REPORT SCAM (FEATURE 2: /categories & /report)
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
        select.innerHTML = '<option value="">-- Chọn nhóm lừa đảo --</option>';
        categories.forEach((cat) => {
            const opt = document.createElement("option");
            opt.value = cat.id;
            opt.textContent = `${cat.name_vi} (${cat.code})`;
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
    box.classList.remove("hidden", "state-safe", "state-danger");
    box.classList.add(isSuccess ? "state-safe" : "state-danger");
    box.innerHTML = htmlContent;
}

async function submitReport() {
    const msgEl = document.getElementById("reportMessageInput");
    const catEl = document.getElementById("reportCategorySelect");
    const commentEl = document.getElementById("reportCommentInput");

    const message = msgEl ? msgEl.value.trim() : "";
    const categoryIdRaw = catEl ? catEl.value : "";
    const comment = commentEl ? commentEl.value.trim() : "";

    if (!message) {
        showReportFeedback(false, `<p><strong>⚠ Vui lòng nhập nội dung tin nhắn cần báo cáo.</strong></p>`);
        return;
    }

    if (!categoryIdRaw) {
        showReportFeedback(false, `<p><strong>⚠ Vui lòng chọn nhóm lừa đảo.</strong></p>`);
        return;
    }

    try {
        showLoading("Đang ẩn danh số điện thoại và gửi báo cáo...");

        const response = await fetch("/report", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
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
                `<p><strong>⚠ ${escapeHtml(data.error || "Không thể gửi báo cáo.")}</strong></p>`
            );
            return;
        }

        showReportFeedback(
            true,
            `
            <div class="result-title-wrap" style="margin-bottom:10px;">
                <span class="status-badge badge-safe">ĐÃ GỬI</span>
                <span class="result-heading">${escapeHtml(data.message || "Đã gửi báo cáo thành công.")}</span>
            </div>
            <div class="rec-box">
                <p><strong>Mã báo cáo (report_id):</strong> #${escapeHtml(data.report_id)} &nbsp;|&nbsp; <strong>Trạng thái:</strong> ${escapeHtml(data.status)}</p>
                <p style="margin-top:8px;"><strong>Nội dung đã che SĐT (masked_text):</strong></p>
                <div class="masked-preview">${escapeHtml(data.masked_text)}</div>
            </div>
            `
        );

        if (msgEl) msgEl.value = "";
        if (catEl) catEl.value = "";
        if (commentEl) commentEl.value = "";
        updateCharCounts();

        addHistory(`Gửi báo cáo #${data.report_id} (${data.status})`);
    } catch (error) {
        hideLoading();
        console.error(error);
        showReportFeedback(false, `<p><strong>⚠ Lỗi kết nối máy chủ khi gửi báo cáo.</strong></p>`);
    }
}

// ==========================
// PHONE LOOKUP (FEATURE 3: /lookup-phone)
// ==========================
async function lookupPhone() {
    const input = document.getElementById("lookupPhoneInput");
    const box = document.getElementById("lookupResult");
    const phone = input ? input.value.trim() : "";

    if (!phone) {
        if (box) {
            box.classList.remove("hidden", "state-safe", "state-danger");
            box.classList.add("state-danger");
            box.innerHTML = `<p><strong>⚠ Vui lòng nhập số điện thoại cần tra cứu.</strong></p>`;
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
        box.classList.remove("hidden", "state-safe", "state-danger");

        if (!response.ok) {
            box.classList.add("state-danger");
            box.innerHTML = `<p><strong>⚠ ${escapeHtml(data.error || "Không thể tra cứu số điện thoại.")}</strong></p>`;
            return;
        }

        const count = parseInt(data.approved_count, 10) || 0;
        const cats = Array.isArray(data.categories) ? data.categories : [];
        const catsHtml = cats.length > 0
            ? cats.map((c) => `<p>• ${escapeHtml(c.name_vi)} (${escapeHtml(c.code)}): <strong>${escapeHtml(c.count)}</strong> báo cáo</p>`).join("")
            : "<p>Không có nhóm lừa đảo nào được ghi nhận.</p>";

        if (count > 0) {
            box.classList.add("state-danger");
            box.innerHTML = `
                <div class="result-title-wrap" style="margin-bottom:12px;">
                    <span class="status-badge badge-danger">CẢNH BÁO</span>
                    <span class="result-heading">Phát hiện ${escapeHtml(count)} báo cáo lừa đảo đã duyệt</span>
                </div>
                <div class="rec-box">
                    <h4>Cảnh báo</h4>
                    <p><strong>${escapeHtml(data.warning || "")}</strong></p>
                </div>
                <div class="rec-box">
                    <h4>Nhóm lừa đảo đã duyệt</h4>
                    ${catsHtml}
                </div>
            `;
        } else {
            box.classList.add("state-safe");
            box.innerHTML = `
                <div class="result-title-wrap" style="margin-bottom:10px;">
                    <span class="status-badge badge-safe">0 BÁO CÁO</span>
                    <span class="result-heading">Chưa có báo cáo lừa đảo được duyệt</span>
                </div>
                <div class="rec-box">
                    <p>${escapeHtml(data.warning || "")}</p>
                </div>
            `;
        }

        addHistory(`Tra cứu SĐT → ${count} báo cáo đã duyệt`);
    } catch (error) {
        hideLoading();
        console.error(error);
        if (box) {
            box.classList.remove("hidden", "state-safe");
            box.classList.add("state-danger");
            box.innerHTML = `<p><strong>⚠ Lỗi kết nối máy chủ khi tra cứu số điện thoại.</strong></p>`;
        }
    }
}

// ==========================
// SCAM ALERT ARTICLES & MODAL
// ==========================
function renderArticles() {
    const grid = document.getElementById("articlesGrid");
    if (!grid) return;

    const list = activeArticleFilter === "all"
        ? SCAM_ARTICLES
        : SCAM_ARTICLES.filter((a) => a.catKey === activeArticleFilter);

    grid.innerHTML = list.map((a) => `
        <article class="article-card" onclick="openArticleModal('${escapeHtml(a.id)}')" tabindex="0" role="button" onkeydown="if(event.key==='Enter'||event.key===' '){event.preventDefault();openArticleModal('${escapeHtml(a.id)}');}">
            <div class="article-cover" style="background:${a.coverBg};">
                ${a.coverSvg}
            </div>
            <div class="article-body">
                <div class="article-meta">
                    <span class="article-cat-badge">${escapeHtml(a.catLabel)}</span>
                    <span class="article-tag">Cẩm nang cảnh báo · ${escapeHtml(a.readTime)}</span>
                </div>
                <h3 class="article-title">${escapeHtml(a.title)}</h3>
                <p class="article-summary">${escapeHtml(a.summary)}</p>
                <span class="article-link">Đọc chi tiết →</span>
            </div>
        </article>
    `).join("");
}

function filterArticles(catKey) {
    activeArticleFilter = catKey;
    document.querySelectorAll(".filter-pill").forEach((btn) => {
        btn.classList.toggle("active", btn.getAttribute("data-cat") === catKey);
    });
    renderArticles();
}

function openArticleModal(articleId) {
    const article = SCAM_ARTICLES.find((a) => a.id === articleId);
    const modal = document.getElementById("articleModal");
    const metaEl = document.getElementById("modalMeta");
    const titleEl = document.getElementById("modalTitle");
    const contentEl = document.getElementById("modalContent");

    if (!article || !modal || !titleEl || !contentEl) return;

    if (metaEl) {
        metaEl.innerHTML = `
            <span class="article-cat-badge">${escapeHtml(article.catLabel)}</span>
            <span class="article-tag">Cẩm nang cảnh báo · ${escapeHtml(article.readTime)}</span>
        `;
    }
    titleEl.textContent = article.title;

    const signsHtml = article.signs.map((s) => `<li>${escapeHtml(s)}</li>`).join("");
    const stepsHtml = article.steps.map((s) => `<li>${escapeHtml(s)}</li>`).join("");

    contentEl.innerHTML = `
        <div class="modal-section">
            <h4>Dấu hiệu nhận biết thủ đoạn</h4>
            <ul class="modal-list">${signsHtml}</ul>
        </div>
        <div class="modal-section">
            <h4>Ví dụ tin nhắn lừa đảo thường gặp</h4>
            <div class="sample-quote-box">
                <p class="sample-quote-text">"${escapeHtml(article.sampleMessage)}"</p>
                <button type="button" class="btn btn-primary" onclick="trySampleFromArticle('${escapeHtml(article.id)}')">
                    Thử phân tích tin mẫu này bằng AI
                </button>
            </div>
        </div>
        <div class="modal-section" style="margin-bottom:0;">
            <h4>3 bước phòng tránh</h4>
            <ol class="modal-list">${stepsHtml}</ol>
        </div>
    `;

    modal.classList.remove("hidden");
    document.body.style.overflow = "hidden";
}

function closeArticleModal() {
    const modal = document.getElementById("articleModal");
    if (!modal) return;
    modal.classList.add("hidden");
    document.body.style.overflow = "";
}

function handleModalBackdropClick(event) {
    if (event.target && event.target.id === "articleModal") {
        closeArticleModal();
    }
}

function trySampleFromArticle(articleId) {
    const article = SCAM_ARTICLES.find((a) => a.id === articleId);
    if (!article) return;

    closeArticleModal();
    switchTab("message");

    const input = document.getElementById("messageInput");
    if (input) {
        input.value = article.sampleMessage;
        updateCharCounts();
    }

    const hero = document.getElementById("toolCard") || document.getElementById("hero");
    if (hero) {
        hero.scrollIntoView({ behavior: "smooth", block: "center" });
    }

    setTimeout(() => {
        scanMessage();
    }, 250);
}

// ==========================
// FAQ ACCORDION, SCROLL REVEAL & BACK-TO-TOP
// ==========================
function toggleFaq(btn) {
    const item = btn?.closest(".faq-item");
    if (!item) return;
    const isOpen = item.classList.toggle("open");
    btn.setAttribute("aria-expanded", isOpen ? "true" : "false");
}

function initScrollReveal() {
    const els = document.querySelectorAll(".reveal");
    if (!els.length) return;

    const prefersReduced =
        window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (prefersReduced || typeof IntersectionObserver === "undefined") {
        els.forEach((el) => el.classList.add("is-visible"));
        return;
    }

    const observer = new IntersectionObserver(
        (entries) => {
            entries.forEach((entry) => {
                if (entry.isIntersecting) {
                    entry.target.classList.add("is-visible");
                    observer.unobserve(entry.target);
                }
            });
        },
        { threshold: 0.12, rootMargin: "0px 0px -30px 0px" }
    );

    els.forEach((el) => observer.observe(el));
}

function initBackToTop() {
    const btn = document.getElementById("backToTopBtn");
    if (!btn) return;
    const onScroll = () => {
        btn.classList.toggle("show", window.scrollY > 420);
    };
    window.addEventListener("scroll", onScroll, { passive: true });
    onScroll();
}

// ==========================
// INIT
// ==========================
function initPage() {
    initTheme();
    loadCategories();
    renderArticles();
    updateCharCounts();
    initScrollReveal();
    initBackToTop();

    document.getElementById("messageInput")?.addEventListener("input", updateCharCounts);
    document.getElementById("reportMessageInput")?.addEventListener("input", updateCharCounts);

    document.addEventListener("keydown", (event) => {
        if (event.key === "Escape") {
            closeArticleModal();
        }
    });
}

if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initPage);
} else {
    initPage();
}
