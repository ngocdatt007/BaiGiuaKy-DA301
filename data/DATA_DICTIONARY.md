# DATA DICTIONARY & QUY TẮC NGHIỆP VỤ — CHUỖI CÀ PHÊ MỘC SÁNG (ĐỀ 02)

## 1. Tổng quan Dữ liệu Đầu vào (`Du_lieu/De_02`)
- **`source_A.csv`** (24.240 dòng) & **`source_B.csv`** (24.240 dòng): Tổng cộng **48.480 dòng** giao dịch thô Quý III & Quý IV năm 2025.
- **`units.csv`** (12 dòng): Danh mục cửa hàng (`unit_id`, `unit_name`, `region`, `city`, `store_tier`).
- **`items.csv`** (15 dòng): Danh mục món (`item_id`, `item_name`, `category`, `unit_price`, `unit_cost`).
- **`parties.csv`** (5 dòng): Phân khúc khách hàng (`party_id`, `segment_name`, `loyalty_tier`).
- **`context.csv`** (4 dòng): Bối cảnh bán hàng (`context_id`, `day_part`, `weather`, `promo_campaign`).
- **`events.csv`**: Nhật ký phản hồi khách hàng tự nguyện (`event_id`, `record_id`, `event_type`, `event_score`, `comment_tag`). Một `record_id` có thể có nhiều phản hồi.
- **`targets.csv`**: Chỉ tiêu doanh thu thuần theo tháng và cửa hàng (`month`, `unit_id`, `target_revenue`).
- **`replay_batch.csv`** (150 dòng): Lô dữ liệu kiểm thử tính lũy đẳng (idempotency) gồm 100 bản ghi trùng khóa và 50 bản ghi mới.

## 2. Quy tắc Làm sạch & Kiểm soát Dữ liệu (Task 2)
- **Nguyên tắc Zero-Deletion:** Tuyệt đối không xóa âm thầm dữ liệu.
  - `duplicates.csv`: Các dòng trùng lặp `record_id` (giữ bản ghi xuất hiện đầu tiên vào `clean.csv`, đưa các bản dư vào `duplicates.csv` kèm `source_file`, `source_row`, `reason`).
  - `quarantine.csv`: Các dòng thiếu `order_timestamp`, thiếu `unit_price`, `quantity <= 0`, hoặc `item_id` / `unit_id` không tồn tại trong bảng danh mục (kèm `source_file`, `source_row`, `reason`). Không tự ý điền bù giá trị thiếu.
  - **Ngoại lai hợp lệ (`is_outlier = True`):** Các đơn đặt nhóm doanh nghiệp (`PTY_05`) có số lượng lớn (`>= 20` ly) hoặc thời gian chờ cao (`>= 35` phút) vẫn hợp lệ phải được giữ lại trong `clean.csv`.
- **Đối soát bắt buộc:** `48.480 = len(clean.csv) + len(quarantine.csv) + len(duplicates.csv)`.
- **Quy tắc nối bảng:** Bảng `events.csv` bắt buộc phải tổng hợp về 1 dòng / `record_id` (`event_score_mean`, `feedback_count`) trước khi Left Join vào `clean.csv`.

## 3. Định nghĩa 5 KPI Chung (Task 4)
Tính trên các giao dịch có `order_status == 'COMPLETED'` trong `clean.csv`:
1. **Doanh thu thuần (`Net_Revenue`)**: `SUM(net_revenue)` (Đơn vị: VNĐ).
2. **Lợi nhuận gộp (`Gross_Profit`)**: `SUM(net_revenue - cogs)` (Đơn vị: VNĐ).
3. **Biên lợi nhuận gộp (`Gross_Margin_Pct`)**: `(Gross_Profit / Net_Revenue) * 100` (Đơn vị: `%`, trả về `0.0` hoặc `None` nếu `Net_Revenue == 0`).
4. **Giá trị giao dịch hoàn tất bình quân (`AOV`)**: `Net_Revenue / COUNT(record_id)` (Đơn vị: VNĐ/đơn, trả về `0.0` nếu số đơn = 0).
5. **Tỷ lệ hoàn thành chỉ tiêu (`Target_Achievement_Pct`)**: `(SUM(net_revenue) / SUM(target_revenue)) * 100` sau khi tổng hợp theo `(month, unit_id)` (Đơn vị: `%`, trả về `None` nếu `target_revenue == 0`).

## 4. Quy ước Thống kê (Task 3)
- Độ lệch chuẩn sử dụng **độ lệch chuẩn mẫu (`ddof=1`)**.
- Kiểm định tương quan giữa `wait_minutes` và `event_score_mean` chỉ tính trên các cặp giao dịch `COMPLETED` có đủ cả hai giá trị (không Null).

## 5. KPI Riêng Chuyên biệt của Mộc Sáng (Task 4 - Mục 5)
6. **Tỷ suất Chiết khấu Bào mòn Lợi nhuận (`Promo_Dilution_Ratio`)**:
   - **Công thức:** `SUM(discount_amount) / SUM(gross_revenue - cogs) * 100` (Đơn vị: `%`).
   - **Cấp dữ liệu:** Kênh bán hàng (`sales_channel`) và Kỳ báo cáo (`Quarter`).
   - **Xử lý mẫu số bằng 0:** Nếu lợi nhuận gộp trước chiết khấu `SUM(gross_revenue - cogs) <= 0`, trả về `None` và gắn cảnh báo `ZERO_BASE_MARGIN`.
   - **Ý nghĩa nghiệp vụ:** Đo lường xem ngân sách khuyến mãi đang chiếm bao nhiêu phần trăm lợi nhuận gộp tiềm năng trước giảm giá của từng kênh (đặc biệt để đánh giá kênh `Giao_Tan_Noi`).
