---
name: skill_4_qa_testing_deploy
description: Thực thi bộ 8 kịch bản kiểm thử tự động (pytest), kiểm chứng tính lũy đẳng trên replay_batch.csv và đóng gói dịch vụ FastAPI + Next.js Dashboard phục vụ Demo.
version: 1.0.0
owner: QA & Full-Stack Deployment Agent
gates:
  - HITL_GATE_1_DATA_INTEGRITY
  - HITL_GATE_2_PREJOIN_RECONCILIATION
  - HITL_GATE_3_EXECUTIVE_RELEASE
---

# Skill 4: Kiểm thử QA 8 Kịch bản, Lũy đẳng & Đóng gói Web App (`skill_4_qa_testing_deploy`)

## 1. Phạm vi & Đầu vào Bắt buộc
- Toàn bộ mã nguồn xử lý từ `skill_1` -> `skill_3` và các artifact đầu ra trong `outputs/`
- `Du_lieu/De_02/replay_batch.csv` (`150` dòng: `100` trùng khóa `record_id` + `50` bản ghi mới)
- Cấu hình kiến trúc API & UI (`FastAPI` backend + `Next.js` frontend)

## 2. Bộ 08 Kịch bản Kiểm thử Tự động Bắt buộc (`tests/test_suite_8_cases.py`)
1. **`TC01_Schema_And_Required_Columns`:** Xác nhận `source_A + source_B` đủ 16 cột bắt buộc từ `schema_mapping.json`; giả lập thiếu cột phải kích hoạt lỗi Gate 1.
2. **`TC02_Zero_Deletion_Control_Total`:** Khẳng định `len(clean) + len(quarantine) + len(duplicates) == 48,480` và kiểm tra mọi dòng trong `quarantine.csv` / `duplicates.csv` đều có đủ `source_file`, `source_row`, `reason`.
3. **`TC03_Normalization_And_Outlier_Policy`:** Kiểm tra `sales_channel` trong `clean.csv` chỉ chứa 3 giá trị chuẩn (`Tai_Quan`, `Mang_Di`, `Giao_Tan_Noi`); các đơn hợp lệ có `quantity >= 20` hoặc `wait_minutes >= 35` (kể cả `PTY_05`) đều được giữ với `is_outlier == True`.
4. **`TC04_Anti_FanOut_Join_Events_And_Targets`:** Xác nhận nối `events.csv` (15,947 -> 12,600 khóa) giữ nguyên `len(clean_enriched) == len(clean)`; nối `targets.csv` trên `(month, unit_id)` không làm nhân bản `target_revenue` và sai lệch `SUM(net_revenue) < 1e-6`.
5. **`TC05_Kpi_And_Promo_Dilution_Zero_Division`:** Kiểm thử hàm tính `Gross_Margin_Pct`, `AOV`, `Target_Achievement_Pct` và `Promo_Dilution_Ratio` với đầu vào biên `Net_Revenue = 0`, `target_revenue = 0`, và `gross_revenue - cogs <= 0` -> phải trả về `None` + cờ `"ZERO_BASE_MARGIN"`, không crash `ZeroDivisionError`.
6. **`TC06_Completed_Filter_And_DDOF1`:** Đảm bảo các hàm KPI và EDA loại bỏ hoàn toàn bản ghi `CANCELLED`, sử dụng `ddof=1` cho độ lệch chuẩn mẫu và loại NaN theo cặp khi tính tương quan.
7. **`TC07_Idempotency_Replay_Batch`:**
   - Nạp `replay_batch.csv` (`150` dòng) vào hàm ingest lũy đẳng (`upsert / anti-join` theo `record_id` trên bộ khóa tổng hợp `clean + quarantine + duplicates`):
   - **Lần chạy 1 (`Run 1`):** Bỏ qua đúng `100` bản ghi trùng khóa (`duplicates` tăng hoặc ghi log replay), chỉ xử lý/nạp mới tối đa `50` bản ghi chưa tồn tại.
   - **Lần chạy 2 (`Run 2` với chính `replay_batch.csv`):** Số bản ghi mới nạp thêm = **`0`**, toàn bộ 6 KPI và doanh thu tổng trước vs sau Run 2 khớp nhau tuyệt đối (`diff == 0.0`).
8. **`TC08_Api_Contract_And_Web_Smoke`:** Khởi chạy `FastAPI TestClient` kiểm tra HTTP `200 OK`, schema JSON chuẩn của `/api/kpis/summary`, `/api/kpis/promo-dilution`, `/api/drilldown/targets`, `/api/qa/status` và đối chiếu khớp số liệu với CSV gốc.

## 3. Đóng gói Dịch vụ Web App (FastAPI + Next.js)
- **Backend (`FastAPI` + Pydantic):**
  - `GET /api/health` & `GET /api/gates/status` (hiển thị trạng thái 3 HITL Gates & đối soát `48,480`)
  - `GET /api/kpis/summary?quarter=&channel=` (trả về 5 KPI chung + `Promo_Dilution_Ratio`)
  - `GET /api/drilldown/region-channel` & `GET /api/targets/monthly` (trả về bảng đạt chỉ tiêu 72 ô)
  - `GET /api/eda/correlation` & `POST /api/pipeline/replay` (cho phép test trực tiếp `replay_batch.csv` trên UI)
- **Frontend (`Next.js` App Router):**
  - Trang 1: Tổng quan Điều hành (6 KPI Cards, Biểu đồ So sánh Q3 vs Q4, Cảnh báo `Promo_Dilution_Ratio` kênh `Giao_Tan_Noi`).
  - Trang 2: Khoan sâu Cửa hàng & Kênh (Bảng đối chiếu `targets.csv`, Bộ lọc Vùng/Hạng cửa hàng).
  - Trang 3: Trung tâm Quản trị Dữ liệu & QA (Trạng thái 3 HITL Gates, Tải `quarantine.csv`/`duplicates.csv`, Báo cáo 8/8 Test & Nút chạy thử Replay Idempotency).

## 4. Điều kiện Xuất xưởng & Đầu ra
- BẮT BUỘC `8/8` test PASS và **HITL Gate 3 = APPROVED**.
- Đầu ra: `backend/main.py`, `frontend/` (`Next.js`), `tests/test_suite_8_cases.py`, `outputs/qa_test_report.json`, `outputs/idempotency_audit.json`.
