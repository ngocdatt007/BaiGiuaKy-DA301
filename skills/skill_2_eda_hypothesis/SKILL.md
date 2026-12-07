---
name: skill_2_eda_hypothesis
description: Thực hiện phân tích khám phá dữ liệu (EDA) trên đơn COMPLETED với ddof=1, tạo 4 biểu đồ chẩn đoán, kiểm định tương quan thời gian chờ - điểm phản hồi và đề xuất giả thuyết kinh doanh.
version: 1.0.0
owner: Exploratory Data Analyst Agent
gates:
  - HITL_GATE_3_EXECUTIVE_RELEASE
---

# Skill 2: Phân tích Khám phá & Hình thành Giả thuyết (`skill_2_eda_hypothesis`)

## 1. Phạm vi & Đầu vào Bắt buộc
- `outputs/clean_enriched.csv` (đã vượt qua HITL Gate 1 & Gate 2)
- Quy ước thống kê tại `Du_lieu/De_02/DATA_DICTIONARY.md` (Mục 4)

## 2. Quy tắc Thống kê & Xử lý
1. **Phân tách Trạng thái Đơn hàng:**
   - Thống kê tỷ trọng `COMPLETED` vs `CANCELLED` trên `clean_enriched.csv` theo vùng/kênh để nhận diện điểm nóng hủy đơn.
   - Lọc tập phân tích chính `df_ok = df[df["order_status"] == "COMPLETED"].copy()` trước khi tính toàn bộ chỉ số mô tả và vẽ biểu đồ doanh thu/thời gian chờ.
2. **Thống kê Mô tả (`ddof=1`):**
   - Tính Mean, Median, Std (`ddof=1`), Min, P25, P75, Max, Skewness, IQR cho `net_revenue`, `quantity`, `discount_pct`, `wait_minutes`, `cogs` phân theo `sales_channel`, `region`, `quarter` (`Q3` vs `Q4`), và nhóm `is_outlier`.
3. **Kiểm định Tương quan Có điều kiện:**
   - Lọc cặp đầy đủ: `corr_df = df_ok[["wait_minutes", "event_score_mean"]].dropna()`.
   - Tính hệ số Pearson (`r`, `scipy.stats.pearsonr`) và Spearman (`rho`, `scipy.stats.spearmanr`), ghi nhận kích thước mẫu `n` (dự kiến ~`11,900`–`12,600` do `events.csv` chỉ có phản hồi tự nguyện) và `p-value`.
   - Chạy bổ sung kiểm định phân tầng (kiểm soát `sales_channel` và `is_outlier`) để tránh ngộ nhận Simpson's Paradox hoặc nhầm lẫn đơn doanh nghiệp `PTY_05` chờ lâu (`>= 35` phút).
4. **Xuất Bộ 04 Biểu đồ Chẩn đoán (`300 DPI PNG`, nhãn tiếng Việt rõ ràng):**
   - `eda_1_channel_revenue_wait_dist.png`: Boxplot / Violin doanh thu thuần & phân phối `wait_minutes` theo 3 kênh (`Tai_Quan`, `Mang_Di`, `Giao_Tan_Noi`).
   - `eda_2_q3_vs_q4_region_category.png`: Biểu đồ cột nhóm so sánh doanh thu & biên lợi nhuận Q3 vs Q4 theo `region` và `category`.
   - `eda_3_wait_vs_event_score_corr.png`: Scatter + đường xu hướng giữa `wait_minutes` và `event_score_mean` trên cặp `COMPLETED` đủ dữ liệu (phân màu theo kênh / cờ `is_outlier`).
   - `eda_4_context_promo_heatmap.png`: Heatmap hiệu suất doanh thu & chiết khấu theo `day_part` × `sales_channel` × `store_tier`.
5. **Hình thành Hệ thống Giả thuyết Kiểm chứng (chuyển sang Skill 3):**
   - **H1 (Xói mòn do Kênh Giao tận nơi):** Doanh thu & biên lãi Q4 suy giảm chủ yếu do tăng chi phí chiết khấu cạnh tranh ở `Giao_Tan_Noi`.
   - **H2 (Tác động Phục vụ Chậm):** Thời gian chờ kéo dài làm giảm điểm `event_score_mean` nhưng bị nhiễu bởi đơn hàng nhóm `PTY_05` và thiên lệch mẫu tự nguyện `events.csv`.
   - **H3 (Áp lực theo Thời tiết / Khung giờ):** `promo_campaign` (`Freeship Trua`, `Flash Sale App`, `Combo Toi`) ảnh hưởng bất đối xứng tới `discount_amount` và `CANCELLED` rate.

## 3. Chốt Phê duyệt HITL Gate 3 (Bắt buộc trước phát hành)
- Mọi diễn giải từ hệ số tương quan bắt buộc đính kèm khuyến cáo: *"Tương quan không chứng minh nhân quả; `events.csv` là mẫu phản hồi tự nguyện nên không suy diễn cho toàn bộ `47,720` giao dịch sạch."*

## 4. Đầu ra Bắt buộc
- `outputs/eda_summary_stats.csv` & `outputs/correlation_analysis.json`
- 4 tệp ảnh: `outputs/eda_1..4_*.png`
- `outputs/hypothesis_matrix.md`
