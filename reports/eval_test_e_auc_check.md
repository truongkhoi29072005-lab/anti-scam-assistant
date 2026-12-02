# Kiểm tra cách tính ROC-AUC của bộ luật trên `TEST_E dedup`

## 1. Phân tích hàm luật trong `scanner/message_scanner.py`
Hàm [`scan_message`](file:///D:/scam-project/scanner/message_scanner.py#L48-L311) (khi `os.path.exists` giả lập `False` lúc import và `model = None`) trả về một `dict` gồm **cả nhãn quyết định nhị phân** (`"safe"`: `True`/`False`, `"status"`: `"SAFE"`/`"DANGER"`) **lẫn điểm số rời rạc** (`"risk_score"`).

Cách tính `"risk_score"` trong [`scanner/message_scanner.py`](file:///D:/scam-project/scanner/message_scanner.py#L19-L287) như sau:
1. **Tiền xử lý (`clean_text`)**: chuyển chữ thường, `.strip()`, thay leetspeak (`0->o`, `1->i`, `3->e`, `4->a`, `5->s`, `@->a`, `$->s`, `!->i`), thay ký tự ngoài `a-zA-ZÀ-ỹ0-9\s.:/` bằng dấu cách, gộp khoảng trắng. Lưu ý: dấu tiếng Việt vẫn được giữ lại, trong khi các từ khóa/mẫu bên dưới viết không dấu (trừ ASCII).
2. **Điểm khởi tạo**: `risk_score = 10`.
3. **Khớp danh mục từ khóa (`scam_keywords`, 5 nhóm, tổng 51 cụm từ)**: kiểm tra lần lượt `Banking Scam` (11), `Job Scam` (9), `Fake Delivery Scam` (7), `Phishing Scam` (11), `Prize Scam` (13). Nhóm đầu tiên có ít nhất 1 cụm khớp chuỗi con được gán vào `matched_category`.
4. **Cộng trọng số mẫu đáng ngờ (`suspicious_patterns`, 20 mẫu)**: với mỗi mẫu khớp chuỗi con trong `message_lower`, cộng đúng 1 lần trọng số của mẫu đó vào `risk_score`, sau đó chặn trên `min(risk_score, 95)`:
   - Trọng số `+35`: `.icu`, `.xyz`, `.vip`, `.top`, `otp`
   - Trọng số `+25`: `trung thuong`
   - Trọng số `+20`: `http`, `https`, `www`, `xac minh`, `click`, `bam vao`, `chuc mung`, `nhan tien`, `bhtn`, `tro cap`
   - Trọng số `+15`: `ho tro`, `khan cap`, `ngay lap tuc`, `tai khoan`
5. **Nhánh trả về khi `model = None`**:
   - **Nhánh 1 (`if matched_category:`)**: trả về `safe = False`, `status = "DANGER"`, **`risk_score = max(risk_score, 85)`**.
   - **Nhánh 2 (`elif risk_score >= 60:`)**: trả về `safe = False`, `status = "DANGER"`, **`risk_score = risk_score`** (trong khoảng `[60, 95]`).
   - **Nhánh 3 (`SAFE`)**: nếu không khớp `matched_category` và `risk_score < 60`, hàm **bỏ qua điểm cộng dồn** và gán cứng `safe = True`, `status = "SAFE"`, **`risk_score = 10`**.

---

## 2. Kết quả tính lại ROC-AUC trên `TEST_E dedup` (49 dòng)

Trên 49 dòng của [`reports/test_e_dedup.csv`](file:///D:/scam-project/reports/test_e_dedup.csv) (27 dòng nhãn `0`, 22 dòng nhãn `1`), ma trận nhầm lẫn theo quyết định nhị phân (`0` nếu `safe=True`, `1` nếu `safe=False`) là:
- `TP = 16`, `FP = 6`, `FN = 6`, `TN = 21`
- `TPR = 16 / 22 = 0.727273`, `TNR = 21 / 27 = 0.777778`

Phân bố giá trị `"risk_score"` trả về từ `scan_message`:

| Nhãn thật | `risk_score = 10` (`SAFE`) | `risk_score = 65` (`DANGER`, nhánh 2) | `risk_score = 85` (`DANGER`, nhánh 1/2) | Tổng |
|---|---:|---:|---:|---:|
| **Lớp `0` (`binh thuong`)** | 21 | 0 | 6 (`Banking Scam` - khớp `otp`) | **27** |
| **Lớp `1` (`lua dao`)** | 6 | 8 (`Suspicious Message`) | 8 | **22** |

So sánh kết quả `roc_auc_score`:
- **Dùng điểm `"risk_score"`** (cách đã dùng trong [`reports/eval_test_e.md`](file:///D:/scam-project/reports/eval_test_e.md) và nhất quán với [`reports/eval_rules_v1.md`](file:///D:/scam-project/reports/eval_rules_v1.md)):
  - `roc_auc_score(y, risk_score)` = **`0.712121`** (làm tròn: **`0.7121`**).
- **Dùng nhãn nhị phân `0/1`** (`0 if res["safe"] else 1`):
  - `roc_auc_score(y, binary_pred)` = `(TPR + TNR) / 2` = **`0.752525`** (làm tròn: **`0.7525`**).

---

## 3. Giải thích chênh lệch giữa `0.7121` và `0.7525`
Con số **`0.7121`** khác **`0.7525`** vì:
- Hàm `scan_message` không trả về một điểm nhị phân duy nhất cho toàn bộ các ca `DANGER`.
- Trong 22 ca dương tính thật (`label = 1`), có **8 tin lừa đảo** không khớp từ khóa không dấu trong `scam_keywords` nhưng khớp các mẫu URL trong `suspicious_patterns` nên đi vào **Nhánh 2** với **`risk_score = 65`**.
- Trong khi đó, **6 tin bình thường (`label = 0`) bị báo nhầm (FP)** đều khớp từ `"otp"` trong `scam_keywords["Banking Scam"]`, nên đi vào **Nhánh 1** và bị nâng sàn lên **`risk_score = 85`**.
- Khi xếp hạng theo `risk_score`, cả `8 × 6 = 48` cặp giữa nhóm dương điểm `65` và nhóm âm điểm `85` đều bị xếp sai thứ tự (`65 < 85`, mất 0.5 mỗi cặp so với hòa nếu cùng là `1`), làm ROC-AUC giảm đúng `24 / (22 × 27) = 24 / 594 = 0.040404`:
  `0.752525 - 0.040404 = 0.712121`.
