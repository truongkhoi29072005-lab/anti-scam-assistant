# Báo cáo đánh giá tập dữ liệu thực tế độc lập (TEST_C)

- **Thời điểm đánh giá:** `2026-12-03 02:24:46`
- **Tệp dữ liệu đầu vào:** `D:\scam-project\dataset_v1\test_real.csv`
- **Bộ phân tích:** `scanner/message_scanner.py` (Luật kết hợp AI v1)
- **Ngưỡng AI (`AI_THRESHOLD`):** `0.35`
- **Tổng số mẫu:** **50** (`scam`: 35, `normal`: 15)
- **Độ trễ trung bình:** `0.87 ms/mẫu`

---

## 1. Chỉ số phân loại nhị phân (`scam` vs `normal`)

| Chỉ số | Giá trị |
| --- | ---: |
| **Accuracy** | 44.00% (22/50) |
| **Precision (lớp `scam`)** | 59.46% |
| **Recall (lớp `scam`)** | 62.86% |
| **F1-score (lớp `scam`)** | 61.11% |
| **Độ chính xác phân nhóm chính xác (6 nhóm)** | 24.00% (12/50) |

### Ma trận nhầm lẫn (Confusion Matrix)

| Thực tế \ Dự đoán | Dự đoán `scam` | Dự đoán `normal` |
| --- | ---: | ---: |
| **Thực tế `scam`** | **TP = 22** | **FN = 13** |
| **Thực tế `normal`** | **FP = 15** | **TN = 0** |

---

## 2. Độ chính xác theo từng nhóm (`category`)

| Nhóm (`category`) | Số mẫu | Đúng nhị phân | Tỷ lệ đúng nhị phân | Đúng đúng nhóm | Tỷ lệ đúng nhóm |
| --- | ---: | ---: | ---: | ---: | ---: |
| `Normal Message` | 15 | 0/15 | 0.00% | 0/15 | 0.00% |
| `Banking Scam` | 11 | 10/11 | 90.91% | 9/11 | 81.82% |
| `Job Scam` | 3 | 2/3 | 66.67% | 1/3 | 33.33% |
| `Fake Delivery Scam` | 0 | — | — | — | — |
| `Phishing Scam` | 14 | 9/14 | 64.29% | 2/14 | 14.29% |
| `Prize Scam` | 7 | 1/7 | 14.29% | 0/7 | 0.00% |

---

## 3. Phân tích lỗi dự đoán nhị phân (FP / FN)

Tổng số ca dự đoán sai nhị phân: **28**.

| ID | Loại lỗi | Nhãn thực tế | Nhãn dự đoán | Nhóm thực tế | Nhóm dự đoán | Risk Score | Nội dung rút gọn |
| --- | :---: | :---: | :---: | --- | --- | ---: | --- |
| `REAL_001` | **FN** | `scam` | `normal` | `Phishing Scam` | `Normal Message` | 10 | O?~Mb]hQPFcghx.dchvb.tech"wCo Cu,u;Ngu'y~T:hua~100,%-Don |
| `REAL_005` | **FP** | `normal` | `scam` | `Normal Message` | `Job Scam` | 85 | [TB] ĐÓN NĂM MỚI - KHUYẾN MẠI MỚI! Tặng 20% giá trị tất cả thẻ nạp vào tài khoản viễn thông trong... |
| `REAL_008` | **FP** | `normal` | `scam` | `Normal Message` | `AI Suspicious Message` | 55 | (QC) Giai tri tha ga - mien phi data 100% LUU LUONG TOC DO CAO tai http://myclip.vn/giaitri, soan... |
| `REAL_012` | **FN** | `scam` | `normal` | `Prize Scam` | `Normal Message` | 10 | Vietcom: <POINT> Priority cua Quy khach se het han som. Vui long doi diem ngay: vietcompriority.com |
| `REAL_014` | **FN** | `scam` | `normal` | `Phishing Scam` | `Normal Message` | 10 | NO<QKTYhqsH.saqew.link(is;Song~Bac-Uy_Tin~Rut_Tien:Cuc_Dai:Nhanh,Nhen, |
| `REAL_015` | **FP** | `normal` | `scam` | `Normal Message` | `Banking Scam` | 85 | Ma OTP xac thuc GD la <NUMBER>, hieu luc <TIME>. Chi tiet GD: Chuyen khoan nhanh qua so TK, so ti... |
| `REAL_016` | **FN** | `scam` | `normal` | `Prize Scam` | `Normal Message` | 10 | Em Yeu Quach Duc Giang Thoi Gian Dang Ky Nhan <MONEY> Cua Quy Khach Sap Het Han, Truy Cap Ngay Ht... |
| `REAL_018` | **FN** | `scam` | `normal` | `Prize Scam` | `Normal Message` | 10 | Trang Gem Moi Ra Mat. Tang Qua Tan Thu Len Den <MONEY> Khi Dang Ki. Nap Dau Tang 100%. Truy Cap N... |
| `REAL_019` | **FP** | `normal` | `scam` | `Normal Message` | `AI Suspicious Message` | 55 | [TB] Thoải mái liên lạc và kết nối khi di chuyển, mời Quý khách tham khảo các gói cước: 1. Soạn S... |
| `REAL_020` | **FN** | `scam` | `normal` | `Phishing Scam` | `Normal Message` | 10 | Ngay Hom Nay Ra Mat Nen Tang Quoc Te Moi! Tang Quy Tan Thu <MONEY>. Vui Choi Rinh Tien Ve!!! LH: ... |
| `REAL_022` | **FP** | `normal` | `scam` | `Normal Message` | `AI Suspicious Message` | 55 | [TB] Thuê bao của Quý khách đã bị chặn 1 chiều do chưa cập nhật thông tin. Để mở chặn, Quý khách ... |
| `REAL_023` | **FN** | `scam` | `normal` | `Phishing Scam` | `Normal Message` | 10 | TẮT VĨNH VIỄN. Xác thực WhatsApp <TIME>, không làm là MẤT whastxpp.vip |
| `REAL_025` | **FP** | `normal` | `scam` | `Normal Message` | `AI Suspicious Message` | 55 | Ban co <MONEY> qua Nap Dien Thoai & <MONEY> qua khac trong MoMo, het han 31/8. Mo Vi > UU DAI > Q... |
| `REAL_026` | **FN** | `scam` | `normal` | `Job Scam` | `Normal Message` | 10 | Xin chào, tôi là quản lý tuyển dụng của TikTok, chúng tôi sẽ mời bạn làm việc bán thời gian tại n... |
| `REAL_028` | **FP** | `normal` | `scam` | `Normal Message` | `Banking Scam` | 85 | Doi thanh cong <POINT> tieu dung Viettel++ thanh 20 MB Data de Quy khach trai nghiem dich vu. Han... |
| `REAL_029` | **FN** | `scam` | `normal` | `Banking Scam` | `Normal Message` | 10 | Thông báo từ VIETINBANK: Bạn dùng vui lòng đăng nhập vào vietinbamk.com ngay khi có thể để cập nh... |
| `REAL_030` | **FP** | `normal` | `scam` | `Normal Message` | `Banking Scam` | 85 | Doi thanh cong <POINT> tieu dung Viettel++ thanh 30 MB Data de Quy khach trai nghiem dich vu. Han... |
| `REAL_031` | **FN** | `scam` | `normal` | `Phishing Scam` | `Normal Message` | 10 | Xwin trang game doi thuong phien ban web ra mat choi ban ca, no hu, xoc dia, tai xiu... dang ki n... |
| `REAL_036` | **FN** | `scam` | `normal` | `Prize Scam` | `Normal Message` | 10 | Techcom: Kinh gui Quy khach, <POINT> Vietcom Priority sap het han. De tranh het han, vui long doi... |
| `REAL_039` | **FP** | `normal` | `scam` | `Normal Message` | `AI Suspicious Message` | 55 | [QC] TẶNG ngay Modem Wifi 2 băng tần cùng 1-2 tháng cước khi đăng ký mới DV Internet Cáp quang Vi... |
| `REAL_040` | **FP** | `normal` | `scam` | `Normal Message` | `Banking Scam` | 85 | Doi thanh cong <POINT> tieu dung Viettel++ thanh 20 MB Data de Quy khach trai nghiem dich vu. Han... |
| `REAL_041` | **FP** | `normal` | `scam` | `Normal Message` | `AI Suspicious Message` | 55 | Viettel TB: Gói ST30K sẽ hết thời gian sử dụng vào <TIME> ngày <DATE>. Để tiếp tục sử dụng DV, so... |
| `REAL_042` | **FN** | `scam` | `normal` | `Prize Scam` | `Normal Message` | 10 | VNPT: Quy khach co 6.<POINT> thuong sap het han hom nay. Hay doi diem tai vnptdiem.com truoc khi ... |
| `REAL_043` | **FP** | `normal` | `scam` | `Normal Message` | `AI Suspicious Message` | 55 | [TB] Gọi điện miễn phí qua Mocha Call Out với gói ST5K. Tham gia, soạn ST5K gửi 191: <MONEY>/ngày... |
| `REAL_045` | **FP** | `normal` | `scam` | `Normal Message` | `AI Suspicious Message` | 55 | Viettel TB: Gói ST30K đã gia hạn thành công, cước phí <MONEY>/7 ngày có 7GB (hết lưu lượng truy c... |
| `REAL_046` | **FN** | `scam` | `normal` | `Prize Scam` | `Normal Message` | 10 | Vietcom: Diem Priority cua quy khach sap het han. Vui long quy doi tai V-C-B-priority.com |
| `REAL_049` | **FP** | `normal` | `scam` | `Normal Message` | `AI Suspicious Message` | 55 | Viettel TB: Quy khach da su dung het luu luong cua goi ST5K va tiep tuc truy cap theo goi Mobile ... |
| `REAL_050` | **FP** | `normal` | `scam` | `Normal Message` | `AI Suspicious Message` | 55 | [TB] DATA MUÔN NƠI, GIÁ SIÊU HỜI! 1. Soạn ST5K gửi 191: <MONEY>/ngày có 500MB dùng đến <TIME> 2. ... |

## 4. Các ca bắt đúng `scam` nhưng khác tên nhóm (`category`)

Tổng số ca đúng nhị phân nhưng lệch nhóm: **10** (bao gồm các ca AI v1 hoặc điểm mẫu bắt được và gán `AI Suspicious Message` / `Suspicious Message`).

| ID | Nhóm thực tế | Nhóm dự đoán | Risk Score | Nội dung rút gọn |
| --- | --- | --- | ---: | --- |
| `REAL_006` | `Phishing Scam` | `AI Suspicious Message` | 55 | DT68 tang tan thu <MONEY> trai nghiem danh cho ng choi moi. Tan thu nap dau thuong them 100% cuc ... |
| `REAL_007` | `Phishing Scam` | `Banking Scam` | 85 | 8qbet tai khoan moi tao theo link duoi nhan code <MONEY>. Nap dau nhan <MONEY>. Rut k gioi han <M... |
| `REAL_011` | `Phishing Scam` | `Suspicious Message` | 85 | Cảnh sát Giao thông Việt Nam: Hiện tại, bạn đang có một khoản tiền phạt chưa thanh toán trong tài... |
| `REAL_024` | `Phishing Scam` | `Banking Scam` | 85 | Våo ngay pkwin link http://casino-5-euro-no-deposit-bonus-<NUMBER>.expertinvisalign.online dang k... |
| `REAL_027` | `Phishing Scam` | `Suspicious Message` | 85 | Cảnh sát Giao thông Việt Nam: Hồ sơ vi phạm giao thông được lưu trữ dưới tên của bạn. Để biết thê... |
| `REAL_032` | `Phishing Scam` | `Suspicious Message` | 65 | 6geR #Ban da-du D1EU KIEN HOAN-TH.UE TNCN, tai: www.dichvucong.vip |
| `REAL_034` | `Banking Scam` | `Suspicious Message` | 65 | Kính gửi người dùng AgriBanK, điểm tài khoản của bạn đã được đổi thành điều kiện quà tặng. Vu lòn... |
| `REAL_035` | `Job Scam` | `AI Suspicious Message` | 55 | Xin chào, tôi là trưởng phòng nhân sự của Cty HVS hiện tại Cty đang tuyển dụng nhân viên bán thời... |
| `REAL_037` | `Prize Scam` | `Banking Scam` | 85 | 3d6 Hot Nhieu Nguoi Chon!!! Tai Khoan Moi Nhan Loc <MONEY> Luc Dang Ky. Nap Dau Nhan Gap 2. Co Ho... |
| `REAL_047` | `Phishing Scam` | `Suspicious Message` | 70 | [TB] Kính gửi Quý khách, để cập nhật các chương trình chăm sóc Khách hàng và khuyến mại của Viett... |
