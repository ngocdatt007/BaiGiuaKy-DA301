---
name: skill_3_kpi_diagnostic
description: Tính toán 5 KPI chuẩn + KPI chuyên biệt Promo_Dilution_Ratio của Chuỗi cà phê Mộc Sáng, đối chiếu chỉ tiêu targets.csv chống Fan-out và phân rã biến động Q3 vs Q4.
version: 1.0.0
owner: Business Diagnostic Analyst Agent
gates:
  - HITL_GATE_2_PREJOIN_RECONCILIATION
  - HITL_GATE_3_EXECUTIVE_RELEASE
---

# Skill 3: Tính KPI Chuẩn, Promo_Dilution_Ratio & Chẩn đoán Q3 vs Q4 (`skill_3_kpi_diagnostic`)

## 1. Phạm vi & Đầu vào Bắt buộc
- `outputs/clean_enriched.csv` (lọc `order_status == "COMPLETED"`)
- `Du_lieu/De_02/targets.csv` (72 dòng chỉ tiêu `month` × `unit_id`)

## 2. Công thức Định nghĩa KPI (100% Deterministic)
Chỉ tính trên tập `df_ok = clean_enriched[clean_enriched["order_status"] == "COMPLETED"]`:
1. **`Net_Revenue`** (VNĐ): `SUM(net_revenue)`
2. **`Gross_Profit`** (VNĐ): `SUM(net_revenue - cogs)`
3. **`Gross_Margin_Pct`** (%): `(Gross_Profit / Net_Revenue) * 100`. Nếu `Net_Revenue == 0`, trả về `0.0` (hoặc `None` tùy ngữ cảnh kiểm định có ghi chú).
4. **`AOV`** (VNĐ/đơn): `Net_Revenue / COUNT(record_id)`. Nếu `COUNT(record_id) == 0`, trả về `0.0`.
5. **`Target_Achievement_Pct`** (%):
   - Trích `month = order_timestamp.dt.strftime("%Y-%m")` và tổng hợp `df_ok` theo `(month, unit_id)`: `actual_m = df_ok.groupby(["month", "unit_id"], as_index=False)["net_revenue"].sum()`.
   - Left Join `actual_m` với `targets.csv` theo khóa kép `["month", "unit_id"]`.
   - **Kiểm định HITL Gate 2:** `len(merged_target) <= 72` (đúng số cặp có giao dịch), `SUM(merged_target["net_revenue"]) == SUM(df_ok["net_revenue"])` (sai số `< 1e-6`), và không nhân bản `target_revenue`.
   - Tính `Target_Achievement_Pct = (SUM(net_revenue) / SUM(target_revenue)) * 100`; nếu `target_revenue == 0` -> trả về `None`.
6. **KPI Chuyên biệt — `Promo_Dilution_Ratio` (%):**
   - **Công thức:** `SUM(discount_amount) / SUM(gross_revenue - cogs) * 100`.
   - **Cấp tổng hợp:** `sales_channel` (`Tai_Quan`, `Mang_Di`, `Giao_Tan_Noi`) và `Quarter` (`2025-Q3`, `2025-Q4`).
   - **Xử lý chia 0 bắt buộc:** Nếu `SUM(gross_revenue - cogs) <= 0` -> gán `Promo_Dilution_Ratio = None` và gắn cờ `ZERO_BASE_MARGIN`.

## 3. Phân rã Chẩn đoán Q3 vs Q4 (Diagnostic Engine)
- So sánh Q3 (`2025-07` đến `2025-09`) vs Q4 (`2025-10` đến `2025-12`) trên các chiều:
  1. **PVM & Biên lợi nhuận theo Kênh:** Định lượng sự dịch chuyển tỷ trọng kênh (`Giao_Tan_Noi` vs `Tai_Quan` vs `Mang_Di`) và tác động của `Promo_Dilution_Ratio` lên `Gross_Margin_Pct`.
  2. **Drill-down Vùng × Hạng cửa hàng (`region` × `store_tier`) × `month`:** Xác định Top cửa hàng hụt chỉ tiêu nặng nhất so với `targets.csv`.
  3. **Kiểm chứng chéo giả thuyết H1–H3 từ Skill 2** và rà soát checklist **HITL Gate 3** trước khi chốt báo cáo điều hành.

## 4. Đầu ra Bắt buộc
- `outputs/kpi_overall_summary.json` (6 KPI tổng thể + kiểm định mẫu số 0)
- `outputs/kpi_target_achievement.csv` (đối soát `(month, unit_id)` 72 ô)
- `outputs/kpi_promo_dilution_matrix.csv` (`sales_channel × Quarter` kèm cảnh báo `ZERO_BASE_MARGIN`)
- `outputs/q3_vs_q4_diagnostic_report.md` (báo cáo phân tích theo Minto Pyramid)
