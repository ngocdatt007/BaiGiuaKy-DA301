# BÁO CÁO ĐIỀU HÀNH CUỐI CÙNG & DÀN Ý 10 SLIDE BẢO VỆ — CHUỖI CÀ PHÊ MỘC SÁNG (ĐỀ 02 - DA301)
**Đơn vị phân tích:** Data Analytics Agent System (Kiểm định 100% qua Deterministic Python Sandbox & 3 HITL Gates)  
**Dữ liệu nền tảng:** `output/clean.csv` (`47,880` dòng sạch từ `48,480` dòng thô; `45,000` đơn `COMPLETED`) | `8 / 8 QA Tests PASS`  
**Ngày phát hành:** 04/12/2026

---

## PHẦN A: 03 INSIGHT KINH DOANH TRỌNG TÂM (NGUYÊN TẮC MINTO PYRAMID)

**Kết luận tổng quát (Answer-First):** Dù giữ nguyên quy mô số đơn hàng hoàn tất giữa Quý III (`22,519` đơn) và Quý IV/2025 (`22,481` đơn), Chuỗi Cà phê Mộc Sáng vẫn đánh mất **`-171,463,800 VNĐ` (`-8.99%`) doanh thu thuần** (`1,908.00 triệu → 1,736.53 triệu VNĐ`) và **`-129,960,800 VNĐ` (`-10.24%`) lợi nhuận gộp** (`1,268.72 triệu → 1,138.76 triệu VNĐ`), khiến toàn bộ **12/12 cửa hàng không đạt 100% chỉ tiêu** (toàn kỳ đạt `96.89%` / `3,644.53 triệu` trên `3,761.41 triệu VNĐ` kế hoạch). Ba nguyên nhân cốt lõi đã được chứng minh định lượng:

### Insight 1: Sự dịch chuyển kênh sang `Giao_Tan_Noi` kéo tụt cơ cấu sản phẩm giá cao (`PVM Mix Effect = -77.11 triệu VNĐ`)
- **Bằng chứng số liệu:** Chuyển từ Q3 sang Q4, lưu lượng khách kênh **`Tai_Quan`** giảm sâu **`-199,326,350 VNĐ` (`-21.27%`**, từ `10,821` xuống `8,497` đơn), chiếm `116.25%` mức thâm hụt tổng. Cùng lúc, **`Giao_Tan_Noi`** tăng nóng **`+41.17%`** số đơn (`6,691 → 9,446` đơn, tăng thêm `+58,146,050 VNĐ`), nhưng lại không bán được các gói giá trị cao: **`Combo`** lao dốc **`-102,205,450 VNĐ` (`-26.89%`**, chiếm `59.61%` tổng sụt giảm doanh thu Q4), **`Tra Sua`** giảm `-52,548,000 VNĐ` (`-18.67%`), **`Ca Phe May`** giảm `-51,970,350 VNĐ` (`-13.23%`), **`Banh Ngot`** giảm `-45,766,250 VNĐ` (`-24.00%`).
- **Hệ quả cơ cấu:** Tỷ trọng đơn dồn mạnh sang dòng đồ uống giá thấp **`Ca Phe Truyen Thong`** (giá bình quân `38,669 VNĐ` vs `Combo` `78,949 VNĐ`), tăng từ **`20.72%` (Q3) lên `30.91%` (Q4)** (`+103,864,850 VNĐ`), làm **`AOV` toàn hệ thống rơi từ `84,728.27` xuống `77,244.43 VNĐ`** và tạo **`Mix Effect` âm `-77,112,781 VNĐ`**.

### Insight 2: Chính sách giảm giá Q4 trên `Giao_Tan_Noi` đang bào mòn tới `27.54%` lợi nhuận gộp tiềm năng (`Promo_Dilution_Ratio`)
- **Bằng chứng số liệu:** Để đẩy số đơn giao hàng trong Q4, tổng chi phí chiết khấu toàn mạng lưới tăng hơn gấp đôi từ `79,873,100 VNĐ` (Q3) lên **`168,026,900 VNĐ` (Q4)** — trong đó riêng `Giao_Tan_Noi` nhảy vọt từ `50,446,150 VNĐ` lên **`142,107,100 VNĐ`** (tỷ lệ giảm giá TB tăng từ `8.68%` lên **`19.27%`**).
- **Hệ quả tài chính:** Chỉ số KPI chuyên biệt **`Promo_Dilution_Ratio`** của `Giao_Tan_Noi` nhảy vọt từ **`12.62%` (Q3) lên `27.54%` (Q4)** (tức cứ `100` đồng lợi nhuận gộp tiềm năng trước giảm giá thì gần **`28` đồng bị chiết khấu ăn mòn** — cao gấp `9 lần` kênh `Tai_Quan` ở mức `3.04%` và `Mang_Di` `3.71%`). Kéo theo đó, biên lợi nhuận gộp của `Giao_Tan_Noi` rơi **`-2.22 pp` (`64.85% → 62.63%`)**, `AOV` rơi `-21.52%` (`80,526 → 63,196 VNĐ`), đóng góp **`PVM Price Effect = -102,086,277 VNĐ`** (`59.54%` mức giảm doanh thu Q4).

### Insight 3: Điểm nghẽn thời gian chờ kéo giảm mức độ hài lòng (`Spearman ρ = -0.7533`), nhưng cần kiểm soát Thiên lệch Mẫu Tự nguyện (`HITL Gate 3`)
- **Bằng chứng số liệu:** `Giao_Tan_Noi` có thời gian chờ bình quân **`21.93` phút** (`std = 6.53` phút; tăng từ `18.98` phút ở Q3 lên **`24.03` phút** ở Q4), cao gấp `2.4x` kênh `Tai_Quan` (`9.02` phút) và `3.1x` kênh `Mang_Di` (`7.01` phút), khiến điểm phản hồi `event_score_mean` bình quân tại kênh giao hàng chỉ đạt **`3.47 / 5.0`** (so với `4.30` ở `Tai_Quan` và `4.42` ở `Mang_Di`). Trên **`n_pairs = 12,600`** cặp `COMPLETED` đủ dữ liệu, hệ số **`Spearman ρ = -0.7533`** (`Pearson r = -0.8042`, `p < 0.0001`).
- **Giới hạn & Thẩm định HITL Gate 3:** Khi kiểm soát phân tầng theo từng kênh, tương quan nội kênh giảm xuống mức trung bình (`Tai_Quan` $\rho = -0.4416$; `Mang_Di` $\rho = -0.4126$; `Giao_Tan_Noi` $\rho = -0.7131$), và chỉ có **`28.00%` (`12,600/45,000`)** khách hàng tự nguyện phản hồi (`72.00%` im lặng, trong khi `27.86%` điểm nằm mức `>= 4.5` vs `2.00%` mức `<= 2.5`). Do đó, hệ thống **không** quy kết đơn tuyến rằng chỉ giảm vài phút chờ ở quầy sẽ giải quyết hết sụt giảm Q4 mà cần tách riêng thời gian pha chế và SLA giao vận.

---

## PHẦN B: 02 HÀNH ĐỘNG KHUYẾN NGHỊ CHIẾN LƯỢC (CHUẨN 4 CẤU PHẦN)

### Hành động Chiến lược 1: Tái cấu trúc Cơ chế Khuyến mãi Kênh `Giao_Tan_Noi` từ "Giảm giá Theo Đơn Nhỏ" sang "Ưu đãi Combo Ngưỡng AOV"
1. **Đối tượng áp dụng:** Kênh **`Giao_Tan_Noi`** toàn quốc (trọng tâm `Mien Nam` và `Mien Bac` nơi chiếm `73.42%` mức hụt Q4) và 2 nhóm sản phẩm biên cao **`Combo`** (`-102.21 tr`) & **`Ca Phe May` / `Tra Sua`** cùng `12` cửa hàng đang dưới `100%` chỉ tiêu (`ưu tiên MS_CT_01`, `MS_HN_01`, `MS_HN_02`).
2. **Cách thức thực hiện cụ thể:**
   - Cắt giảm mạnh voucher giảm thẳng `%` trên các đơn 1 ly giá rẻ (`Ca Phe Truyen Thong`), thiết lập **giá trị đơn hàng tối thiểu (`MOV`) >= `95,000 VNĐ`** hoặc **chiết khấu bậc thang chỉ áp dụng cho `Combo` / `2+ món`** (kết hợp `Banh Ngot` + `Ca Phe May`).
   - Áp trần ngân sách giảm giá theo ngưỡng doanh thu trước thuế tại các khung giờ cao điểm (`Flash Sale App` & `Freeship Trua`) và chuyển hóa ưu đãi trực tiếp thành **gói Combo bán kèm tại `Tai_Quan`** để kéo khách quay lại quầy (`-21.27%` ở Q4).
3. **KPI theo dõi định lượng:**
   - Hạ **`Promo_Dilution_Ratio`** của `Giao_Tan_Noi` từ **`27.54%` (Q4) về mức mục tiêu `<= 15.0%`** trong Q1 tới.
   - Phục hồi **`AOV` kênh `Giao_Tan_Noi` từ `63,196 VNĐ` lên `>= 78,000 VNĐ`** và nâng **`Gross_Margin_Pct` kênh từ `62.63%` lên `>= 65.0%`**.
   - Đưa **`Target_Achievement_Pct`** toàn hệ thống từ **`96.89%` lên `>= 100.0%`** (bù đắp tối thiểu `+70`–`100 triệu VNĐ/quý` doanh thu thuần từ phục hồi `Combo` & kiểm soát giá).
4. **Giới hạn / Rủi ro triển khai:**
   - *Rủi ro:* Rút voucher đột ngột trên `Giao_Tan_Noi` có thể làm hụt số lượng đơn nhạy cảm giá trong 2–4 tuần đầu.
   - *Kiểm soát:* Triển khai thử nghiệm **A/B Test 14 ngày** tại nhóm `Standard` trước khi nhân rộng toàn chuỗi, giữ lại phân khúc đơn doanh nghiệp `PTY_05` (`is_outlier=True`, giá trị lớn `39–45` ly) với bảng chiết khấu B2B riêng, có **Human-in-the-loop Gate 3 (CCO & Tài chính duyệt giá sàn)**.

### Hành động Chiến lược 2: Tái thiết kế Quy trình Pha chế — Giao nhận Tách luồng & Đặt Ngưỡng SLA Thời gian chờ
1. **Đối tượng áp dụng:** Đội ngũ vận hành tại quầy pha chế (`Tai_Quan`, `Mang_Di`) và quy trình bàn giao cho tài xế/giao nhận nội bộ trên **`Giao_Tan_Noi`** tại các cửa hàng có lưu lượng lớn (`Flagship`: `MS_HCM_01`, `MS_HN_01`, `MS_DN_01` và khung giờ trưa `CTX_02` / chiều `CTX_03`).
2. **Cách thức thực hiện cụ thể:**
   - **Tách quầy/luồng đóng gói riêng cho `Giao_Tan_Noi` & Đơn nhóm `PTY_05` (`quantity >= 20`):** Áp dụng hàng chờ kép (Express Line cho đơn 1–2 ly `Mang_Di`/`Tai_Quan` giữ SLA `< 8` phút; Batch Queue cho đơn `PTY_05` & đơn app) để đơn `PTY_05` không làm nghẽn toàn bộ quán giờ cao điểm.
   - **Tối ưu lịch điều phối shipper & dự báo `Prep-Ahead`:** Gửi tín hiệu cảnh báo cho tài xế chỉ nhận bàn giao khi pha chế đạt `70%` tiến độ nhằm rút ngắn thời gian chờ cộng dồn từ `24.03` phút ở Q4; đồng thời thiết lập khảo sát nhanh ngẫu nhiên 1-chạm trên biên lai/app để thu thập ý kiến từ **`72%` nhóm khách im lặng**.
3. **KPI theo dõi định lượng:**
   - Kéo **`wait_minutes` trung bình trên `Giao_Tan_Noi` từ `24.03` phút (Q4) xuống `<= 18.0` phút**, giữ **`Tai_Quan` `<= 8.5` phút** và **`Mang_Di` `<= 6.5` phút**.
   - Nâng **`event_score_mean` kênh `Giao_Tan_Noi` từ `3.47` lên `>= 4.00 / 5.0`** và tỷ lệ đơn hoàn tất không phản hồi chậm (`Giao cham`) giảm dưới `1%`.
   - Tăng tỷ lệ khách tham gia phản hồi đại diện (`feedback_rate_pct`) từ `28.00%` lên `>= 40%` (giảm bias mẫu tự nguyện).
4. **Giới hạn / Rủi ro triển khai:**
   - *Rủi ro:* Phân tách hai quầy làm tăng chi phí nhân công giờ cao điểm hoặc áp lực mặt bằng tại các cửa hàng nhỏ hạng **`Kiosk`** (`MS_HCM_04`, `MS_DN_02`).
   - *Kiểm soát:* Chỉ tách quầy vật lý tại cửa hàng hạng `Flagship` và `Standard` doanh thu cao; với `Kiosk`, áp dụng giới hạn bán kính giao hàng (`<= 3 km`) và tách đơn `PTY_05` sang cửa hàng `Standard`/`Flagship` gần nhất điều phối.

---

## PHẦN C: DÀN Ý CHI TIẾT 10 SLIDE THUYẾT TRÌNH BẢO VỆ TRƯỚC GIẢNG VIÊN

| Slide | Tiêu đề Slide (Action Title) | Nội dung Cốt lõi & Minh chứng Số liệu / Biểu đồ | Ghi chú Trình bày (Speaker Notes) |
|:---:|:---|:---|:---|
| **Slide 1** | **Chuỗi Cà phê Mộc Sáng: Giải mã nghịch lý giữ nguyên số đơn nhưng mất 171.5 triệu VNĐ trong Q4/2025** | Tên đề tài Đề 02 - DA301; vai trò Data Analytics Agent; bức tranh tổng quan `45,000` đơn `COMPLETED`, `Net_Revenue = 3,644.53 tr VNĐ`, `Target Achieved = 96.89%`, Q4 tụt `-8.99%` doanh thu & `-10.24%` lợi nhuận gộp. | Mở đầu theo Minto Pyramid: đặt ngay nghịch lý Q3 (`22,519` đơn) vs Q4 (`22,481` đơn) để thu hút giảng viên vào câu hỏi chẩn đoán "Tiền đi đâu?". |
| **Slide 2** | **Kiến trúc Agent End-to-End & 03 Chốt kiểm soát HITL chống sai lệch số liệu** | Nhúng sơ đồ **Mermaid `graph TD`** từ `Task1_Agent_Architecture_and_Skills.md`: luồng 4 Skills (`skill_1`→`skill_4`) trong Python Sandbox & ý nghĩa 3 chốt **HITL Gate 1, Gate 2, Gate 3**. | Nhấn mạnh hệ thống không chạy "mù" bởi LLM mà kiểm soát bằng Sandbox + 3 cổng người duyệt tại các điểm rủi ro cao nhất. |
| **Slide 3** | **Làm sạch Zero-Deletion (48,480 dòng): Minh bạch 100% và không xóa nhầm đơn doanh nghiệp** | Phương trình đối soát `48,480 = 47,880 (clean) + 120 (quarantine) + 480 (duplicates)`; 4 nhóm lỗi `30/30/30/30`; chuẩn hóa `161` dòng `unit_id` dấu cách đầu; bảo toàn `399` ngoại lai (`12` đơn `PTY_05 qty>=20` sạch + `3` lỗi cách ly). | Nêu rõ bài học thực tế từ lỗi `unit_id` `' MS_*'`: chuẩn hóa trước kiểm tra FK đã cứu oan `160` đơn hàng thật. |
| **Slide 4** | **Kiểm chứng Fan-Out & Bản lĩnh QA: Ngăn chặn +274.5 triệu doanh thu ảo + 8/8 Test PASS** | Trình bày kết quả đối chiếu lỗi `events.csv` (Before: `51,227` dòng, bơm ảo `+274,471,400 VNĐ` vs After: `47,880` dòng, `0` sai số) & bảng tóm tắt `8/8 PASS` gồm `Test 6` (kiểm tra độc lập) & `Test 7` (`replay_batch.csv` Lần 1 `+50` trong `12.1 ms`, Lần 2 `+0` trong `11.4 ms`). | Đây là điểm cộng kỹ thuật lớn nhất: chứng minh bằng số thực nghiệm vì sao Gate 2 & kiểm thử lũy đẳng sống còn với hệ thống phân tích. |
| **Slide 5** | **Phân phối `net_revenue` lệch phải cực mạnh (`Mean = 80,990 đ` > `Median = 63,000 đ`)** | Nhúng **`chart1_revenue_distribution.png`**: Boxplot + Histogram `COMPLETED` (`n=45,000`, `std ddof=1 = 56,866 đ`, `IQR = 45k–104.5k`, `Skew = 9.52`), dẫn chứng đơn `PTY_05` (`MS_REC_018501` `45` ly = `2.11 tr`). | Giải thích ngắn gọn: nếu lập ngân sách bán lẻ chỉ dựa vào `Mean` mà bỏ qua `Median`, cửa hàng sẽ đặt kỳ vọng sai lệch. |
| **Slide 6** | **Bước ngoặt Q3 → Q4: `Tai_Quan` rơi -21.27%, `Giao_Tan_Noi` tăng lượng nhưng hụt chất** | Nhúng **`chart2_monthly_trend.png`** & **`chart3_channel_comparison.png`**: đồ thị xu hướng 6 tháng + cột so sánh `AOV` (`86.7k/87.3k` vs `70.4k`), `Margin %` (`67.1%` vs `63.69%`), `Discount %` (`2.0%` vs `14.88%`). | Chỉ vào điểm gãy tháng `2025-10` trên biểu đồ đường: điểm chuyển giao chiến lược khuyến mãi làm đảo chiều doanh thu. |
| **Slide 7** | **Kiểm chứng 06 KPI & Phân rã Biến động Q3→Q4 (Sai số = 0.00 VNĐ)** | Bảng 6 KPI chuẩn (`kpi_summary.csv`) và 3 chiều phân rã (`-171,463,800 VNĐ`): Kênh (`Tai_Quan -199.3 tr`), Danh mục (`Combo -102.2 tr`, `Ca Phe Truyen Thong +103.9 tr`), Vùng (`Nam -66.5 tr`, `Bắc -59.4 tr`, `Trung -45.6 tr`), 12/12 cửa hàng `< 100%` target. | Khẳng định đối soát 100% trên cả 3 chiều không lệch `1` đồng khi nối `targets.csv` ở cấp `(month, unit_id)`. |
| **Slide 8** | **Khẳng định H1 & H2: `Promo_Dilution_Ratio` 27.54% & Bẫy cơ cấu món giá rẻ** | Bảng PVM Q3→Q4 xác nhận **Chấp nhận H1** (`Price Effect = -102.09 tr`, `Discount` `Giao_Tan_Noi` `50.45 → 142.11 tr`, `Promo_Dilution` vọt `12.62% → 27.54%`) & **Chấp nhận H2** (`Mix Effect = -77.11 tr`, tỷ trọng `Ca Phe Truyen Thong` tăng `20.72% → 30.91%`). | Nêu thông điệp điều hành sắc bén: *"Ở Q4, cứ 100 đồng lợi nhuận tiềm năng trên kênh Giao tận nơi thì khuyến mãi ăn mòn gần 28 đồng."* |
| **Slide 9** | **Thời gian chờ vs Điểm hài lòng (`ρ = -0.7533`) & Cảnh báo Thiên lệch Tự nguyện** | Nhúng **`chart4_wait_vs_score.png`**: `Giao_Tan_Noi` (`21.93` phút, `3.47` sao; Q4 `24.03` phút) vs `Tai_Quan`/`Mang_Di` (`4.30` / `4.42` sao); phân tầng nội kênh ($\rho = -0.41$ đến $-0.71$) & `72.00%` khách không phản hồi (`12,600/45,000`). | Làm nổi bật tư duy phản biện chuẩn **HITL Gate 3**: biết giới hạn dữ liệu khảo sát tự nguyện và phân biệt tương quan vs nhân quả. |
| **Slide 10** | **2 Quyết sách Chiến lược, KPI Theo dõi & Lộ trình Kiểm soát Rủi ro** | Trình bày 2 Hành động (1: Ngưỡng AOV `>= 95k` & ưu đãi Combo đưa `Promo_Dilution` về `<= 15%`, `AOV >= 78k`, Target `>= 100%`; 2: Tách luồng pha chế/giao nhận & Express Line đưa `wait Giao_Tan_Noi <= 18 phút`, điểm sao `>= 4.0`) kèm A/B Test 14 ngày & HITL Gate. | Kết bài tự tin, sẵn sàng trả lời hỏi đáp trực tiếp và chạy demo `pytest`/script QA ngay khi giảng viên yêu cầu. |
