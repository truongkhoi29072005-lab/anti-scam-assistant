# Kiểm tra đối chiếu quy tắc kết hợp (OR) và Học máy đơn lẻ trên `TEST_A`

- **Nguồn dữ liệu**: `dataset_v1/splits.csv`, phần `TEST_A` (toàn bộ **860** tin: `764` bình thường / lớp `0`, `96` lừa đảo / lớp `1`).
- **Bộ quét sử dụng**: `scanner/message_scanner.py` (tích hợp `model/v1/model_v1.joblib`, ngưỡng `AI_THRESHOLD = 0.35` đọc từ `reports/threshold_cv_v1_final.json`).

## 1. Bảng đếm đối chiếu (Bước 2)

| Hạng mục | Tổng số tin | Lớp 1 (lừa đảo) | Lớp 0 (bình thường) |
|---|---:|---:|---:|
| Số tin luật khớp (`matched_category != None`) | **1** | 1 | 0 |
| Số tin khớp nhánh điểm `risk_score >= 60` không có `matched_category` | **0** | 0 | 0 |
| Số tin luật khớp nhưng học máy **không** gắn cờ (`ml_prob < 0.35`) | **0** | 0 | 0 |
| Số tin học máy gắn cờ (`ml_prob >= 0.35`) nhưng luật **không** khớp | **90** | 78 | 12 |
| Số tin có kết quả OR khác với học máy (TP/FP thay đổi) | **0** | 0 | 0 |

- **Ghi chú về 1 tin duy nhất khớp luật**: chỉ số `611` trong `TEST_A`, nhãn thật `1`, `matched_category = Prize Scam`, xác suất học máy `ml_prob = 0.9164` (>= `0.35`, đã được học máy gắn cờ sẵn):
  - Nội dung nguyên văn: `Mua sắm cho đến khi bạn thả, có phải là bạn, hoặc là 10k, 5k, Å £ 500 tiền mặt hoặc Å £ 100 Voucher du lịch, Gọi ngay, 09064011000.`

## 2. Danh sách mẫu (Bước 3)

### a) Các tin luật khớp nhưng học máy không gắn cờ (tối đa 20 tin)
- **Không có mẫu nào (0 tin).**

### b) 20 tin đầu tiên học máy gắn cờ nhưng luật không khớp (trong tổng số 90 tin)

| STT | Vị trí trong `TEST_A` | Nhãn thật | Xác suất ML | `matched_category` | Nội dung tin (nguyên văn) |
|---:|---:|---:|---:|---|---|
| 1 | 23 | 1 | 0.7128 | `None` | Có 11 phút di động của bạn? |
| 2 | 38 | 1 | 0.9996 | `None` | Vui lòng gọi cho đại diện dịch vụ khách hàng của chúng tôi trên FreePhone 0808 145 4742 trong khoảng thời gian từ 9 giờ sáng đến 11 giờ tối vì bạn đã giành được một khoản tiền mặt £ 1000 hoặc giải thưởng £ 5000! |
| 3 | 40 | 1 | 0.9015 | `None` | ** Tin nhắn miễn phí ** Cảm ơn vì đã sử dụng dịch vụ đăng ký đấu giá. |
| 4 | 53 | 1 | 0.9988 | `None` | Bạn có thể giành được Å £ 100 của các phiếu quà tặng âm nhạc mỗi tuần bắt đầu từ bây giờ TXT từ rút tới 87066 tscs www.ldew.com skillgame, 1Winaweek, Age16.150ppermesssub |
| 5 | 54 | 1 | 0.9795 | `None` | Khoản vay cho bất kỳ mục đích Å £ 500 - Å £ 75.000. |
| 6 | 72 | 1 | 0.6740 | `None` | \CẤP BÁCH! |
| 7 | 76 | 1 | 0.9268 | `None` | Bạn có một người ngưỡng mộ bí mật, người đang tìm kiếm 2 người liên lạc với bạn, họ đã tiết lộ ai nghĩ rằng bạn rất đặc biệt gọi vào ngày 09058094565 |
| 8 | 84 | 1 | 0.7947 | `None` | Double Mins và TXTS 4 6 tháng Bluetooth miễn phí trên Orange. |
| 9 | 86 | 0 | 0.5905 | `None` | Này những chiếc bánh gợi cảm! |
| 10 | 91 | 1 | 0.8157 | `None` | Gọi 09094100151 để sử dụng các phút của bạn! |
| 11 | 118 | 1 | 0.7064 | `None` | 1000 đang tán tỉnh ngay bây giờ! |
| 12 | 127 | 1 | 0.9085 | `None` | Hot Live Fantasies Gọi ngay 08707509020 Chỉ cần 20p mỗi phút NTT LTD, PO Box 1327 Croydon CR9 5WB 0870..K |
| 13 | 134 | 1 | 0.4460 | `None` | Gửi logo 2 người yêu của bạn - 2 tên được nối bởi một trái tim. |
| 14 | 139 | 1 | 0.7302 | `None` | Bây giờ bạn đã hủy đăng ký tất cả các dịch vụ. |
| 15 | 140 | 0 | 0.4376 | `None` | Lý thuyết mới: Đối số chiến thắng tình huống D, nhưng mất người. |
| 16 | 148 | 1 | 0.9904 | `None` | Nhập miễn phí trong 2 comp hàng tuần để có cơ hội giành được iPod. |
| 17 | 170 | 1 | 0.3758 | `None` | Lyricalladie (21/F) đang mời bạn làm bạn của cô ấy. |
| 18 | 182 | 1 | 0.8990 | `None` | Bạn có muốn một video mới Phone750 bất cứ lúc nào bất kỳ mạng nào |
| 19 | 189 | 1 | 0.9945 | `None` | Nói với U 2 Gọi 09066358152 để nhận giải thưởng £ 5000. |
| 20 | 190 | 1 | 0.9995 | `None` | Xin chúc mừng bạn đã được trao £ 500 của các phiếu quà tặng CD & Nhập miễn phí 2 £ 100 £ 100 hàng tuần của chúng tôi. |

## 3. Kết luận
Trên `TEST_A`, kết quả của quy tắc OR giống hệt học máy đơn lẻ (`0` tin đổi nhãn, `TP = 79`, `FP = 12`, `F1 = 0,8449`) vì bộ luật chỉ khớp duy nhất `1` tin trong toàn bộ `860` tin (`Prize Scam`, nhãn thật `1`) và tin đó đã được học máy gắn cờ sẵn với xác suất `0,9164 >= 0,35` nên không có thêm bất kỳ tin nào (`0` tin) được luật bổ sung.
