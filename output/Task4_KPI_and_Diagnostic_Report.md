# BÁO CÁO KPI & CHẨN ĐOÁN HIỆU SUẤT KINH DOANH Q3 vs Q4 (`skill_3_kpi_diagnostic` — TASK 4)
**Doanh nghiệp:** Chuỗi Cà phê Mộc Sáng (Đề 02 - DA301)  
**Nguồn dữ liệu:** `output/clean.csv` (`45,000` giao dịch `COMPLETED`) & `Du_lieu/De_02/targets.csv` (`72` chỉ tiêu `(month, unit_id)`)  
**Mã nguồn thực thi:** [run_skill_3_kpi.py](file:///c:/Users/dangn/OneDrive/AGENT-QT1/skills/skill_3_kpi_diagnostic/run_skill_3_kpi.py) (`HITL GATE 2 = PASSED` | Sẵn sàng thẩm định `HITL GATE 3`)  
**Ngày thực hiện:** 04/12/2026

---

## Phần 1: Đặc tả Kỹ thuật & Kết quả 06 Chỉ số KPI (Mục 3 & Mục 5 `DATA_DICTIONARY.md`)

### 1.1. Bảng Đặc tả 06 KPI Bắt buộc (Kèm Bảo vệ Chia cho 0)

| STT | Tên KPI | Công thức Toán học (Trên tập `order_status == 'COMPLETED'`) | Đơn vị | Cấp tổng hợp hợp lệ | Tử số / Mẫu số | Xử lý an toàn khi Mẫu số = 0 | Ý nghĩa Quản trị tại Mộc Sáng |
|:---:|:---|:---|:---:|:---|:---|:---|:---|
| **1** | **`Net_Revenue`** | `SUM(net_revenue)` | VNĐ | Toàn kỳ, Quý, Tháng, Kênh, Vùng, Cửa hàng | Tổng trực tiếp (không chia) | Trả về `0.0` | Đo quy mô dòng tiền thực thu sau khi trừ toàn bộ chiết khấu/voucher và hủy đơn. |
| **2** | **`Gross_Profit`** | `SUM(net_revenue - cogs)` | VNĐ | Toàn kỳ, Quý, Tháng, Kênh, Vùng, Cửa hàng | Tổng trực tiếp (không chia) | Trả về `0.0` | Đo lượng tiền tạo ra sau giá vốn nguyên vật liệu/đóng gói để trang trải vận hành. |
| **3** | **`Gross_Margin_Pct`** | `(Gross_Profit / Net_Revenue) * 100` | % | Toàn kỳ, Quý, Tháng, Kênh, Vùng, Cửa hàng | Tử: `Gross_Profit` / Mẫu: `Net_Revenue` | Trả về `0.0` (ghi chú không phát sinh doanh thu) | Đánh giá sức khỏe sinh lời thực tế trên mỗi đồng thu về; phát hiện kênh bị giảm giá ăn mòn. |
| **4** | **`AOV`** | `Net_Revenue / COUNT(record_id)` | VNĐ/đơn | Toàn kỳ, Quý, Tháng, Kênh, Vùng, Cửa hàng | Tử: `Net_Revenue` / Mẫu: số đơn `COMPLETED` | Trả về `0.0` nếu `COUNT == 0` | Phản ánh giá trị giỏ hàng trung bình thực thu mỗi đơn hoàn tất; cảnh báo xu hướng mua đơn nhỏ hoặc giảm giá sâu. |
| **5** | **`Target_Achievement_Pct`** | `(SUM(net_revenue) / SUM(target_revenue)) * 100` *(sau khi tổng hợp theo `(month, unit_id)` và Left Join `targets.csv`)* | % | Toàn kỳ, Quý, Tháng, Vùng, Cửa hàng *(không áp ở cấp Kênh vì `targets.csv` không chia theo kênh)* | Tử: `Actual Net_Revenue` / Mẫu: `target_revenue` (`72` ô) | Trả về `None` nếu `target_revenue == 0` hoặc cấp lát cắt không có target | Đo mức độ hoàn thành ngân sách được giao theo cửa hàng/tháng mà không gây Fan-out nhân bản target. |
| **6** | **`Promo_Dilution_Ratio`** *(KPI riêng Mục 5)* | `SUM(discount_amount) / SUM(gross_revenue - cogs) * 100` | % | **Kênh (`sales_channel`)**, **Kỳ (`Quarter`)**, Toàn kỳ, Vùng, Tháng | Tử: `SUM(discount_amount)` / Mẫu: `SUM(gross_revenue - cogs)` | Nếu `SUM(gross_revenue - cogs) <= 0` -> trả về `None` và gắn cờ **`ZERO_BASE_MARGIN`** | Đo lường ngân sách khuyến mãi đang **bào mòn bao nhiêu % lợi nhuận gộp tiềm năng trước giảm giá**, trọng tâm kiểm soát kênh `Giao_Tan_Noi`. |

---

### 1.2. Kết quả Tính toán 06 KPI (`output/kpi_summary.csv` & `output/kpi_monthly_targets.csv`)

- **Xác nhận HITL Gate 2 với `targets.csv`:** Tập `COMPLETED` tổng hợp theo `(month, unit_id)` cho đúng **`72` ô** khớp 1:1 với `targets.csv` (`SUM(net_revenue) = 3,644,528,000.00 VNĐ`, `SUM(target_revenue) = 3,761,409,000.00 VNĐ`, sai số nối bảng = **`0.00`**).

| Phân khúc (`Scope`) | Số đơn `COMPLETED` | `Net_Revenue` (VNĐ) | `Gross_Profit` (VNĐ) | `Gross_Margin_Pct` | `AOV` (VNĐ/đơn) | `Target_Revenue` (VNĐ) | `Target_Achievement_Pct` | `Promo_Dilution_Ratio` | Cờ kiểm soát |
|:---|---:|---:|---:|---:|---:|---:|---:|---:|:---:|
| **TOÀN KỲ (`ALL_2025_H2`)** | **45,000** | **3,644,528,000** | **2,407,489,000** | **66.06%** | **80,989.51** | **3,761,409,000** | **96.89%** | **9.34%** | `OK` |
| **Quý III (`Q3_2025`)** | 22,519 | 1,907,995,900 | 1,268,724,900 | **66.50%** | 84,728.27 | 1,979,609,000 | 96.38% | **5.92%** | `OK` |
| **Quý IV (`Q4_2025`)** | 22,481 | 1,736,532,100 | 1,138,764,100 | **65.58%** | 77,244.43 | 1,781,800,000 | 97.46% | **12.86%** | `OK` |
| **Kênh `Tai_Quan`** | 19,318 | 1,675,139,350 | 1,125,406,850 | **67.18%** | 86,713.91 | *N/A (không chia kênh)* | *N/A* | **3.01%** | `OK` |
| **Kênh `Mang_Di`** | 9,545 | 833,638,900 | 558,772,900 | **67.03%** | 87,337.76 | *N/A (không chia kênh)* | *N/A* | **3.53%** | `OK` |
| **Kênh `Giao_Tan_Noi`** | 16,137 | 1,135,749,750 | 723,309,250 | **63.69%** | **70,381.72** | *N/A (không chia kênh)* | *N/A* | **21.02%** | `OK` |
| `Q3_2025 × Tai_Quan` | 10,821 | 937,232,850 | 629,275,350 | 67.14% | 86,612.41 | *N/A* | *N/A* | 2.99% | `OK` |
| `Q4_2025 × Tai_Quan` | 8,497 | 737,906,500 | 496,131,500 | 67.24% | 86,843.18 | *N/A* | *N/A* | 3.04% | `OK` |
| `Q3_2025 × Mang_Di` | 5,007 | 431,961,200 | 290,011,200 | 67.14% | 86,271.46 | *N/A* | *N/A* | 3.35% | `OK` |
| `Q4_2025 × Mang_Di` | 4,538 | 401,677,700 | 268,761,700 | 66.91% | 88,514.26 | *N/A* | *N/A* | 3.71% | `OK` |
| `Q3_2025 × Giao_Tan_Noi` | 6,691 | 538,801,850 | 349,438,350 | **64.85%** | **80,526.36** | *N/A* | *N/A* | **12.62%** | `OK` |
| **`Q4_2025 × Giao_Tan_Noi`** | **9,446** | **596,947,900** | **373,870,900** | **62.63%** | **63,195.84** | *N/A* | *N/A* | **27.54%** | `OK` |

- **Điểm nóng Thực hiện Chỉ tiêu (`targets.csv`):** Toàn kỳ chỉ đạt **`96.89%`** (`hụt -116,881,000 VNĐ`). Dù `Q4` có `Target_Achievement_Pct` (`97.46%`) nhỉnh hơn `Q3` (`96.38%`), điều này chỉ phản ánh việc `targets.csv` đã hạ kế hoạch Q4 xuống (`1,979.61 tr -> 1,781.80 tr`), còn doanh thu thực tế Q4 thực chất giảm sâu (`-8.99%`). Toàn bộ **12/12 cửa hàng** đều chưa chạm 100% chỉ tiêu, trong đó hụt sâu nhất là `MS_CT_01` (*Mộc Sáng Ninh Kiều*: `95.36%`, `-14.88 tr`), `MS_HN_01` (*Hoàn Kiếm*: `95.43%`, `-14.17 tr`) và `MS_HN_02` (*Cầu Giấy*: `95.50%`, `-14.37 tr`).

---

## Phần 2: So sánh Q3 vs Q4/2025, Phân rã Biến động & Kiểm chứng Giả thuyết H1–H2

Tổng biến động từ **Quý III (`1,907,995,900 VNĐ`)** sang **Quý IV (`1,736,532,100 VNĐ`)** là **`-171,463,800.00 VNĐ` (`-8.99%`)**, làm lợi nhuận gộp rơi **`-129,960,800.00 VNĐ` (`-10.24%`)** và biên gộp giảm `-0.92 pp` (`66.50% → 65.58%`).

### 2.1. Bảng Phân rã Biến động theo 03 Chiều Độc lập (`output/variance_decomposition.csv`, Sai số = `0.00 VNĐ`)

| Chiều phân rã | Phân khúc (`Segment`) | Đơn Q3 | Đơn Q4 | `Q3_Net_Revenue` (VNĐ) | `Q4_Net_Revenue` (VNĐ) | Chênh lệch DT (`Δ VNĐ`) | `% Δ DT` | Tỷ trọng đóng góp `Δ DT` | Chênh lệch LN Gộp (`Δ VNĐ`) | `Δ Biên GP` (pp) |
|:---|:---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Chiều 1: Kênh** | `Tai_Quan` | 10,821 | 8,497 | 937,232,850 | 737,906,500 | **-199,326,350** | -21.27% | **116.25%** | -133,143,850 | +0.09 pp |
| **Chiều 1: Kênh** | `Mang_Di` | 5,007 | 4,538 | 431,961,200 | 401,677,700 | **-30,283,500** | -7.01% | 17.66% | -21,249,500 | -0.23 pp |
| **Chiều 1: Kênh** | `Giao_Tan_Noi` | 6,691 | 9,446 | 538,801,850 | 596,947,900 | **+58,146,050** | +10.79% | -33.91% | +24,432,550 | **-2.22 pp** |
| **Tổng Chiều 1** | **TOTAL (`Sai số = 0.00`)** | **22,519** | **22,481** | **1,907,995,900** | **1,736,532,100** | **-171,463,800** | **-8.99%** | **100.00%** | **-129,960,800** | **-0.92 pp** |
| **Chiều 2a: Ngành** | `Combo` | 3,029 | 2,256 | 380,060,100 | 277,854,650 | **-102,205,450** | **-26.89%** | **59.61%** | -66,517,450 | -0.74 pp |
| **Chiều 2a: Ngành** | `Tra Sua` | 2,921 | 2,491 | 281,400,250 | 228,852,250 | **-52,548,000** | -18.67% | 30.65% | -37,467,000 | -1.10 pp |
| **Chiều 2a: Ngành** | `Ca Phe May` | 4,462 | 4,063 | 392,825,600 | 340,855,250 | **-51,970,350** | -13.23% | 30.31% | -39,012,350 | -1.08 pp |
| **Chiều 2a: Ngành** | `Banh Ngot` | 2,933 | 2,350 | 190,706,500 | 144,940,250 | **-45,766,250** | -24.00% | 26.69% | -28,232,250 | -1.07 pp |
| **Chiều 2a: Ngành** | `Ca Phe Dac San` | 1,555 | 1,350 | 133,320,000 | 115,252,500 | -18,067,500 | -13.55% | 10.54% | -13,885,500 | -1.42 pp |
| **Chiều 2a: Ngành** | `Tra Trai Cay` | 2,952 | 3,021 | 245,674,800 | 240,903,700 | -4,771,100 | -1.94% | 2.78% | -7,549,100 | -1.76 pp |
| **Chiều 2a: Ngành** | `Ca Phe Truyen Thong` | 4,667 | 6,950 | 284,008,650 | 387,873,500 | **+103,864,850** | **+36.57%** | -60.58% | +62,702,850 | **-2.92 pp** |
| **Tổng Chiều 2a** | **TOTAL (`Sai số = 0.00`)** | **22,519** | **22,481** | **1,907,995,900** | **1,736,532,100** | **-171,463,800** | **-8.99%** | **100.00%** | **-129,960,800** | **-0.92 pp** |
| **Chiều 2b: Vùng** | `Mien Nam` | 9,378 | 9,409 | 801,134,300 | 734,627,550 | **-66,506,750** | -8.30% | **38.79%** | -50,782,250 | -0.90 pp |
| **Chiều 2b: Vùng** | `Mien Bac` | 7,500 | 7,521 | 633,160,150 | 573,774,800 | **-59,385,350** | -9.38% | 34.63% | -44,737,850 | -0.92 pp |
| **Chiều 2b: Vùng** | `Mien Trung` | 5,641 | 5,551 | 473,701,450 | 428,129,750 | **-45,571,700** | -9.62% | 26.58% | -34,440,700 | -0.96 pp |
| **Tổng Chiều 2b** | **TOTAL (`Sai số = 0.00`)** | **22,519** | **22,481** | **1,907,995,900** | **1,736,532,100** | **-171,463,800** | **-8.99%** | **100.00%** | **-129,960,800** | **-0.92 pp** |

### 2.2. Kiểm chứng Định lượng Giả thuyết H1 & H2

1. **Giả thuyết H1 (*Giảm giá trên kênh `Giao_Tan_Noi` bào mòn biên lợi nhuận gộp và AOV Q4*) -> CHẤP NHẬN:**
   - Tổng ngân sách chiết khấu toàn chuỗi tăng từ `79,873,100 VNĐ` (Q3) lên **`168,026,900 VNĐ` (Q4)**, riêng `Giao_Tan_Noi` nhảy từ `50,446,150 VNĐ` lên **`142,107,100 VNĐ`**.
   - Kết quả khiến **`Promo_Dilution_Ratio` của `Giao_Tan_Noi` vọt từ `12.62%` lên `27.54%`** (trên toàn mạng lưới tăng từ `5.92%` lên `12.86%`), kéo **`Gross_Margin_Pct` kênh rơi `-2.22 pp`** (`64.85% → 62.63%`) và **`AOV` sụt `-21.52%`** (`80,526.36 → 63,195.84 VNĐ`), trong khi `Tai_Quan` (`67.14% → 67.24%`) và `Mang_Di` (`67.14% → 66.91%`) hoàn toàn không bị bào mòn biên. Trên mô hình PVM Q3→Q4 toàn chuỗi, **Hiệu ứng Giá (`PE`) âm `-102,086,277 VNĐ`** (chiếm `59.54%` mức giảm doanh thu).
2. **Giả thuyết H2 (*Thời gian chờ kéo dài đi kèm sụt `Tai_Quan` và dịch chuyển cơ cấu món giá thấp trong Q4*) -> CHẤP NHẬN:**
   - Số đơn `COMPLETED` toàn chuỗi gần như không đổi (`22,519 → 22,481` đơn; tổng ly thực bán thậm chí tăng nhẹ `37,246 → 37,397` ly, giúp PVM `Volume Effect` dương `+7,735,257 VNĐ`). Tuy nhiên, lưu lượng `Tai_Quan` rơi **`-199,326,350 VNĐ` (`-21.27%`)**, thời gian chờ trung bình toàn hệ thống tăng từ `11.52` lên `14.93` phút (kênh `Giao_Tan_Noi` từ `18.98 → 24.03` phút), đồng thời danh mục chứng kiến làn sóng thay thế sang món giá thấp **`Ca Phe Truyen Thong`** (`+103,864,850 VNĐ`, biên gộp rơi `-2.92 pp`), đẩy nhóm giá cao `Combo` giảm `-102,205,450 VNĐ` (`59.61%` khoản sụt doanh thu tổng thể).
   - Kết quả là **Hiệu ứng Cơ cấu (`ME`) trên PVM Q3→Q4 âm sâu `-77,112,781 VNĐ`** (`-53.97 tr` từ dồn tỷ trọng vào `Ca Phe Truyen Thong` + `-30.84 tr` từ co hẹp `Combo`), kết hợp với `PE` `-102.09 tr` tạo ra mức sụt thuần `-171.46 triệu VNĐ`.

---

## Phần 3: Mối liên hệ Thời gian chờ — Điểm Phản hồi & Giới hạn Mẫu Tự nguyện (HITL Gate 3)

### 3.1. Đối sánh Thời gian chờ & Điểm Đánh giá theo Kênh

| Kênh bán (`sales_channel`) | Tổng đơn `COMPLETED` | Số đơn có phản hồi | Tỷ lệ phản hồi (%) | `wait_minutes` TB (`std ddof=1`) | `wait_minutes` Trung vị | `event_score_mean` TB (`std ddof=1`) | Điểm Trung vị |
|:---|---:|---:|---:|---:|---:|---:|---:|
| **`Giao_Tan_Noi`** | 16,137 | 4,521 | 28.02% | **21.93 phút** (`6.53`) | 22.0 phút | **3.47** (`0.58`) | 3.5 |
| **`Tai_Quan`** | 19,318 | 5,430 | 28.11% | **9.02 phút** (`3.02`) | 9.0 phút | **4.30** (`0.42`) | 4.3 |
| **`Mang_Di`** | 9,545 | 2,649 | 27.75% | **7.01 phút** (`2.55`) | 7.0 phút | **4.42** (`0.39`) | 4.4 |
| **TOÀN HỆ THỐNG** | **45,000** | **12,600** | **28.00%** | **13.30 phút** *(cặp feedback)* | **10.5 phút** | **4.03** (`0.64`) | **4.1** |

*(Diễn biến theo Quý: từ Q3 sang Q4, `wait_minutes` TB tăng từ `11.52` lên `14.93` phút kéo điểm `event_score_mean` giảm từ `4.14` xuống `3.91` điểm.)*

### 3.2. Phân tích Thiên lệch Mẫu Tự nguyện (`Voluntary Response Bias`) — Cảnh báo HITL Gate 3
1. **Tỷ lệ không phản hồi tới `72.00%`:** Trên `45,000` giao dịch `COMPLETED`, chỉ có **`12,600` đơn (`28.00%`)** để lại đánh giá tự nguyện (`events.csv`); **`32,400` khách hàng (`72.00%`) hoàn toàn im lặng**.
2. **Xu hướng nghiêng về trải nghiệm cực đoan:** Trong `12,600` đơn phản hồi, **`27.86%`** tập trung ở nhóm cực hài lòng (`>= 4.5` điểm) và **`2.00%`** ở nhóm bức xúc (`<= 2.5` điểm), còn tỷ trọng tag trong `events.csv` (`15,947` lượt) áp đảo bởi `'Hai long'` (`13,515`) + `'Gia tot'` (`2,089`) so với `'Giao cham'` (`343`). Khi áp dụng vào quyết định vận hành, mẫu tự nguyện dễ **đánh giá quá cao mức độ hài lòng** ở nhóm khách tại quán đi nhanh và **phóng đại cảm xúc tiêu cực** của nhóm giao chậm ở `Giao_Tan_Noi`, đồng thời không đại diện được thái độ của `72%` khách hàng không chấm điểm.
3. **Khuyến nghị kiểm soát nhân quả:** Trước khi cắt ngân sách `Giao_Tan_Noi` hay thưởng/phạt pha chế theo điểm sao, Ban điều hành cần qua **HITL Gate 3** để kết hợp khảo sát ngẫu nhiên có phân tầng (tránh bias tự nguyện) và đánh giá độc lập thời gian pha chế tại quầy vs thời gian tài xế giao hàng.

---

## Phần 4: Danh mục Tệp Đầu ra Task 4 trong `output/`
1. [output/kpi_summary.csv](file:///c:/Users/dangn/OneDrive/AGENT-QT1/output/kpi_summary.csv) (`21` dòng lát cắt KPI across `Overall`, `Quarter`, `Channel`, `Quarter_x_Channel`, `Region`, `Month`)
2. [output/variance_decomposition.csv](file:///c:/Users/dangn/OneDrive/AGENT-QT1/output/variance_decomposition.csv) (`16` dòng phân rã biến động Q3→Q4 trên 3 chiều `Channel`, `Category`, `Region` với `Reconciliation_Error_VND = 0.0`)
3. [output/kpi_monthly_targets.csv](file:///c:/Users/dangn/OneDrive/AGENT-QT1/output/kpi_monthly_targets.csv) (`72` dòng đối soát `(month, unit_id)` 1:1 với `targets.csv`)
4. [output/kpi_diagnostic_audit.json](file:///c:/Users/dangn/OneDrive/AGENT-QT1/output/kpi_diagnostic_audit.json) (Tổng hợp audit phục vụ `skill_4_qa_testing_deploy`)
5. [output/Task4_KPI_and_Diagnostic_Report.md](file:///c:/Users/dangn/OneDrive/AGENT-QT1/output/Task4_KPI_and_Diagnostic_Report.md) (Báo cáo Chẩn đoán KPI & Kiểm chứng H1–H2 hoàn chỉnh)
