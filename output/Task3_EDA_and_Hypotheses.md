# BÁO CÁO PHÂN TÍCH KHÁM PHÁ DỮ LIỆU (EDA) & ĐỀ XUẤT GIẢ THUYẾT (`skill_2_eda_hypothesis` — TASK 3)
**Doanh nghiệp:** Chuỗi Cà phê Mộc Sáng (Đề 02 - DA301)  
**Nguồn dữ liệu:** `output/clean.csv` (`47,880` giao dịch sạch; lọc tập phân tích `order_status == 'COMPLETED'` gồm **`45,000` giao dịch**)  
**Mã nguồn thực thi:** [run_skill_2_eda.py](file:///c:/Users/dangn/OneDrive/AGENT-QT1/skills/skill_2_eda_hypothesis/run_skill_2_eda.py) (`100%` trong Deterministic Python Sandbox, quy ước độ lệch chuẩn mẫu `ddof=1`)  
**Ngày thực hiện:** 04/12/2026

---

## 1. Thống kê Mô tả Biến Doanh thu Thuần (`net_revenue`) trên Tập `COMPLETED`

Toàn bộ thống kê dưới đây được tính riêng trên tập **`45,000` giao dịch hoàn tất (`order_status == 'COMPLETED'`)**, loại trừ `2,880` đơn `CANCELLED` để phản ánh đúng dòng tiền thực thu (đơn vị: **VNĐ/giao dịch**):

| Chỉ số Thống kê (`net_revenue`, tập `COMPLETED`) | Giá trị (VNĐ) | Ghi chú phương pháp |
|:---|---:|:---|
| **Số quan sát (`count`)** | **45,000** | Chiếm `93.98%` trên `47,880` dòng của `clean.csv` |
| **Trung bình (`mean`)** | **80,989.51** | Tổng `3,644,528,000 VNĐ / 45,000 đơn` |
| **Trung vị (`median` / P50)** | **63,000.00** | Giá trị điển hình tại phân vị thứ 50 |
| **Độ lệch chuẩn mẫu (`std`, `ddof=1`)** | **56,865.76** | Hệ số biến thiên `CV = 70.21%` |
| **Giá trị nhỏ nhất (`Min`)** | **24,500.00** | Đơn 1 món có áp dụng chiết khấu |
| **Tứ phân vị thứ nhất (`P25` / Q1)** | **45,000.00** | `25%` số đơn từ `45,000 VNĐ` trở xuống |
| **Tứ phân vị thứ ba (`P75` / Q3)** | **104,500.00** | Khoảng tứ phân vị `IQR = P75 - P25 = 59,500.00 VNĐ` |
| **Giá trị lớn nhất (`Max`)** | **2,643,300.00** | Đỉnh đơn hàng nhóm doanh nghiệp (`PTY_05`) |
| **Phân vị cao (`P95` / `P99`) & Độ lệch (`Skew`)** | `178,000.00` / `253,650.00` | Độ lệch `Skewness = 9.52` (lệch phải cực mạnh) |

### Diễn giải Chuyên sâu Từ Số liệu Mô tả
1. **Vì sao `Mean (80,989.51 VNĐ) > Median (63,000.00 VNĐ)` (+28.55%):** Phân phối `net_revenue` của Chuỗi cà phê Mộc Sáng bị **lệch phải rất mạnh (`Skewness = 9.52`)**. Phần lớn giao dịch cá nhân hàng ngày tập trung quanh `45,000 – 104,500 VNĐ` (`50%` giao dịch nằm gọn trong vùng `IQR = 59,500 VNĐ`), với mức trung vị cho cả nhóm thường lẫn doanh nghiệp đều là `63,000.00 VNĐ`. Tuy nhiên, các đơn đặt nhóm doanh nghiệp **`PTY_05` (`8,989` đơn `COMPLETED`)** có những đơn hàng số lượng lớn kéo giá trị tối đa lên tới **`2,643,300.00 VNĐ`** (gấp `7.43` lần mức tối đa `356,000.00 VNĐ` của `36,011` đơn phi doanh nghiệp), kéo trung bình số học vượt xa trung vị.
2. **Ý nghĩa của Độ lệch chuẩn mẫu `std (ddof=1) = 56,865.76 VNĐ`:** Độ phân tán rất lớn (`CV = 70.21%`) cho thấy rổ giá trị đơn hàng không đồng nhất (từ `24,500 VNĐ` đến hơn `2.64 triệu VNĐ`), với độ lệch chuẩn riêng trong nhóm `PTY_05` lên tới `80,352.26 VNĐ` so với `49,278.42 VNĐ` ở nhóm khách hàng còn lại. Về quản trị, Ban điều hành **không nên** chỉ dùng AOV (`Mean`) để dự báo đơn bán lẻ tại quầy, mà cần kết hợp `Median = 63,000 VNĐ` & `IQR` cho khách lẻ và theo dõi riêng phân khúc `PTY_05`.

---

## 2. Trực quan hóa 4 Chiều Dữ liệu (`output/charts/`)

### 2.1. Phân phối Doanh thu thuần đơn `COMPLETED` (`chart1_revenue_distribution.png`)
![Phân phối Net Revenue](charts/chart1_revenue_distribution.png)

- Panel A (Boxplot toàn dải `24,500 → 2,643,300 VNĐ`) cho thấy rõ cụm ngoại lai kéo dài ở đuôi phải do các đơn nhóm `PTY_05` (chỉ có `78` đơn `> 350,000 VNĐ`, chiếm `0.17%` số đơn nhưng quyết định độ lệch phải `9.52`). Panel B hiển thị vùng cốt lõi `<= 350,000 VNĐ` kèm 4 mốc `P25 = 45,000 đ`, `Median = 63,000 đ`, `Mean = 80,990 đ`, `P75 = 104,500 đ`.

### 2.2. Xu hướng Doanh thu Thuần & Lợi nhuận Gộp theo Tháng và Kênh (`chart2_monthly_trend.png`)
![Xu hướng Tháng theo Kênh](charts/chart2_monthly_trend.png)

- **Bước ngoặt cấu trúc tại thời điểm chuyển giao Q3 (`2025-07`–`09`) → Q4 (`2025-10`–`12`):** Tổng số đơn `COMPLETED` toàn hệ thống gần như đi ngang (`22,519` đơn ở Q3 vs `22,481` đơn ở Q4), nhưng tổng doanh thu thuần giảm **`-171,463,800 VNĐ` (`-8.99%`)** và tổng lợi nhuận gộp giảm **`-129,960,800 VNĐ` (`-10.24%`)**.
- Nguyên nhân thị trường thể hiện ngay trên hai đường đồ thị: từ `2025-10`, kênh **`Tai_Quan`** sụt giảm mạnh từ `306.7 → 252.4 → 238.2` triệu VNĐ (`Q3: 10,821` đơn xuống `Q4: 8,497` đơn, **`-21.48%`**), kéo lợi nhuận gộp rơi từ `205.6 → 160.1` triệu VNĐ; ngược lại, **`Giao_Tan_Noi`** tăng vọt số đơn từ `6,691` lên `9,446` (`+41.17%`), doanh thu từ `174.2 → 206.6` triệu VNĐ nhưng biên lợi nhuận bị nén rõ rệt.

### 2.3. So sánh Kênh Phân phối (`chart3_channel_comparison.png`)
![So sánh 3 Kênh](charts/chart3_channel_comparison.png)

| Kênh bán (`sales_channel`) | Số đơn `COMPLETED` | Doanh thu thuần (VNĐ) | Lợi nhuận gộp (VNĐ) | AOV (VNĐ/đơn) | Biên LN gộp (%) | Giảm giá TB (%) | Thời gian chờ TB (`std`) |
|:---|---:|---:|---:|---:|---:|---:|---:|
| **`Tai_Quan`** | 19,318 | 1,675,139,350 | 1,125,406,850 | **86,713.91** | **67.18%** | **2.00%** | 9.02 phút (`3.02`) |
| **`Mang_Di`** | 9,545 | 833,638,900 | 558,772,900 | **87,337.76** | **67.03%** | **2.27%** | 7.01 phút (`2.55`) |
| **`Giao_Tan_Noi`** | 16,137 | 1,135,749,750 | 723,309,250 | **70,381.72** | **63.69%** | **14.88%** | **21.93 phút** (`6.53`) |

### 2.4. Quan hệ giữa Thời gian chờ & Điểm phản hồi (`chart4_wait_vs_score.png`)
![Tương quan wait_minutes vs event_score_mean](charts/chart4_wait_vs_score.png)

---

## 3. Phân tích Tương quan giữa `wait_minutes` và `event_score_mean`

- **Kích thước mẫu cặp hợp lệ (`COMPLETED` và đủ cả hai biến không Null):** **`n_pairs = 12,600` giao dịch** (`28.00%` trên tổng `45,000` đơn `COMPLETED`, do toàn bộ `12,600` giao dịch có phản hồi tự nguyện trong `events.csv` đều thuộc trạng thái `COMPLETED`). Trong tập con này: `wait_minutes` có `mean = 13.30` phút, `median = 10.50` phút, `std (ddof=1) = 8.01` phút, `Skew = 0.94`; `event_score_mean` có `mean = 4.03`, `median = 4.10`, `std (ddof=1) = 0.64`.
- **Kết quả kiểm định tương quan hai chiều:**
  * **Spearman rank correlation ($\rho$, chỉ số chính):** **`-0.7533`** (`p-value = 0.00e+00 < 0.0001`).
  * **Pearson linear correlation ($r$, tham chiếu):** **`-0.8042`** (`p-value = 0.00e+00 < 0.0001`).
- **Lý do chọn Spearman làm chỉ số chính:**
  1. Biến `wait_minutes` có phân phối lệch phải (`Skewness = 0.94`, kéo dài tới `46.4` phút ở các đơn giao hàng xa hoặc đơn nhóm lớn) — không tuân theo phân phối chuẩn hai biến mà Pearson đòi hỏi.
  2. Biến `event_score_mean` bị chặn hai đầu trong khoảng `[1.0, 5.0]` (đa số phản hồi đơn lẻ có tính rời rạc `0.1–0.5`, tụ nhiều gần trần `4.5–5.0`), khiến Spearman (đo tương quan đơn điệu theo thứ hạng) ổn định và ít bị bóp méo hơn Pearson.
- **Diễn giải Chiều hướng, Mức độ & Giới hạn Phân tích (`HITL Gate 3` Caveat):**
  * Giá trị $\rho = -0.7533$ cho thấy **mối liên hệ nghịch biến rất mạnh**: thời gian chờ càng dài, điểm đánh giá càng giảm rõ rệt (đặc biệt dốc xuống vùng `2.0–2.8` điểm khi `wait_minutes >= 30–35` phút).
  * **Cảnh báo không suy diễn Nhân quả trực tiếp & Confounding theo Kênh:** Khi phân tầng theo từng kênh bán, hệ số Spearman nội kênh giảm đáng kể: `Tai_Quan` (`n = 5,430`: `wait TB = 9.02` phút, `score TB = 4.30`, **$\rho = -0.4416$**), `Mang_Di` (`n = 2,649`: `wait TB = 7.04` phút, `score TB = 4.42`, **$\rho = -0.4126$**), còn `Giao_Tan_Noi` (`n = 4,521`: `wait TB = 22.12` phút, `score TB = 3.47`, **$\rho = -0.7131$**). Điều này chứng minh phần lớn độ lớn `-0.7533` ở cấp gộp bị **khuếch đại bởi yếu tố hỗn hợp kênh giao hàng (`Giao_Tan_Noi` vốn mất thời gian vận chuyển ~22 phút)**, đồng thời chịu **thiên lệch mẫu tự nguyện** (`28.00%` đơn tự đánh giá) và các yếu tố giờ cao điểm (`day_part`) / đơn nhóm lớn (`PTY_05`).

---

## 4. Kiểm tra Ngoại lai Hợp lệ (`is_outlier == True`) & Đề xuất 02 Giả thuyết Kinh doanh

### 4.1. Thẩm định Đơn hàng Ngoại lai Hợp lệ (bảo toàn `381` đơn `COMPLETED` / `399` đơn trong `clean.csv`)

Hai nhóm ngoại lai điển hình trích xuất trực tiếp từ `output/clean.csv`:

| Mã đơn (`record_id`) | Thời gian | Cửa hàng | Phân khúc (`party_id`) | Kênh | Món (`item_name`) | `quantity` | `wait_minutes` | `net_revenue` (VNĐ) | `event_score_mean` | Lý do giữ lại (Hợp lệ) |
|:---|:---|:---|:---|:---|:---|---:|---:|---:|---:|:---|
| **`MS_REC_018501`** | `2025-09-26 11:03:00` | `MS_DN_01` | `PTY_05` (*Doanh Nghiep Dat Nhom*) | `Giao_Tan_Noi` | `Tra Dao Cam Sa` | **45** | **37.4** | **2,106,000** | 2.3 | Đơn đặt tiệc/văn phòng 45 ly (`52,000 đ/ly`, chiết khấu 10%), hoàn toàn khớp toán học và cần năng lực pha chế/giao nhận `37.4` phút. |
| **`MS_REC_031201`** | `2025-11-30 16:38:00` | `MS_HCM_04` | `PTY_05` (*Doanh Nghiep Dat Nhom*) | `Tai_Quan` | `Matcha Latte Kem Cheese` | **39** | **43.5** | **2,281,500** | NaN | Đơn nhóm doanh nghiệp 39 ly tại quán (`65,000 đ/ly`), giải thích đuôi phải `net_revenue` và `std` cao của danh mục. |
| **`MS_REC_032563`** *(tham chiếu thêm)* | `2025-11-02 10:19:00` | `MS_HCM_01` | `PTY_05` (*Doanh Nghiep Dat Nhom*) | `Giao_Tan_Noi` | `Latte Hanh Nhan` | 1 | **45.4** | 44,250 | NaN | Phản ánh tắc nghẽn giao hàng giờ cao điểm thực tế (`wait >= 35`); nếu xóa sẽ làm lệch báo cáo SLA vận hành giao nhận. |

- **Kết luận Zero-Deletion:** Toàn bộ `381` đơn `COMPLETED` gắn cờ `is_outlier == True` (trong tổng `399` đơn của `clean.csv`) đều là giao dịch thật hợp lệ về kế toán và vận hành; việc xóa bỏ sẽ bóp méo doanh thu thực (`B2B PTY_05`) và che khuất điểm nghẽn phục vụ.

### 4.2. Phát biểu 02 Giả thuyết Kinh doanh Định lượng (Chuyển tiếp sang `skill_3_kpi_diagnostic`)

| Giả thuyết | Cơ sở Minh chứng Quan sát từ EDA (`Q3` vs `Q4`) | Cách thức Kiểm chứng tại `skill_3_kpi_diagnostic` |
|:---|:---|:---|
| **H1 (Xói mòn Lợi nhuận do Giảm giá `Giao_Tan_Noi` Q4):** *Chiến dịch thúc đẩy đơn hàng qua kênh `Giao_Tan_Noi` trong Q4 bằng chiết khấu sâu là nguyên nhân chính bào mòn biên lợi nhuận gộp và kéo AOV toàn hệ thống đi xuống.* | Sang Q4, `Giao_Tan_Noi` tăng số đơn `+41.17%` (`6,691 → 9,446`), nhưng **tỷ lệ giảm giá TB tăng hơn gấp đôi từ `8.68%` (Q3) lên `19.27%` (Q4)** (`discount_amount`: `50.45` tr lên `142.11` tr VNĐ), đẩy chỉ số tạm tính `Promo_Dilution` từ `12.62%` lên **`27.54%`**, kéo **`AOV` rơi `-21.52%` (`80,526 → 63,196 VNĐ`)** và **biên gộp tụt `-2.22 pp` (`64.85% → 62.63%`)**, trong khi `Tai_Quan` (`67.14% → 67.24%`) và `Mang_Di` (`67.14% → 66.91%`) giữ biên gộp ổn định. | Tính chính thức 5 KPI chung + `Promo_Dilution_Ratio` theo `(sales_channel, Quarter)` có kiểm soát `ZERO_BASE_MARGIN`, đối soát với `targets.csv` theo `(month, unit_id)` và bóc tách đóng góp lợi nhuận Q3 vs Q4. |
| **H2 (Tắc nghẽn Thời gian chờ & Dịch chuyển Cơ cấu Món giá thấp Q4):** *Thời gian chờ giao hàng kéo dài ở Q4 đi kèm xu hướng giảm tỷ trọng khách `Tai_Quan` và sự dịch chuyển mạnh cơ cấu đơn hàng sang nhóm đồ uống giá thấp `Ca Phe Truyen Thong` làm sụt giảm `-8.99%` doanh thu thuần và `-10.24%` lợi nhuận gộp Q4.* | Từ Q3 sang Q4, `wait_minutes` TB kênh `Giao_Tan_Noi` tăng từ **`18.98` lên `24.03` phút** (`+5.05` phút), đơn `Tai_Quan` giảm **`-21.48%`** (`10,821 → 8,497` đơn). Đồng thời, cơ cấu món dịch chuyển mạnh sang **`Ca Phe Truyen Thong`** (giá TB `38,669 VNĐ` — thấp nhất nhóm đồ uống), tăng từ **`20.72%` số đơn (Q3) lên `30.91%` (Q4)** (`+10.19 pp`), còn các nhóm giá cao **`Combo`** (`78,949 VNĐ`: `13.45% → 10.04%`), **`Banh Ngot`** (`13.02% → 10.45%`), **`Ca Phe May`** (`19.81% → 18.07%`) và **`Tra Sua`** (`12.97% → 11.08%`) đều co hẹp, làm tổng doanh thu Q4 rơi `-171.46` tr dù tổng đơn chỉ giảm `38` đơn. | Thực hiện phân rã biến động PVM (Price - Volume - Mix) giữa Q3 và Q4 theo `Category` và `sales_channel`, kết hợp khoan sâu `unit_id × promo_campaign` để tách tác động dịch chuyển Mix vs Giá. |
