---
name: skill_1_data_prep
description: Chuẩn bị, chuẩn hóa lược đồ, làm sạch theo nguyên tắc Zero-Deletion, gắn cờ ngoại lai hợp lệ và hợp nhất an toàn giao dịch với 4 bảng danh mục cùng bảng phản hồi events.csv cho Chuỗi cà phê Mộc Sáng.
version: 1.0.0
owner: Data Engineering Agent
gates:
  - HITL_GATE_1_DATA_INTEGRITY
  - HITL_GATE_2_PREJOIN_RECONCILIATION
---

# Skill 1: Chuẩn bị, Làm sạch Zero-Deletion & Hợp nhất Dữ liệu (`skill_1_data_prep`)

## 1. Phạm vi & Đầu vào Bắt buộc
- `Du_lieu/De_02/schema_mapping.json` (16 cột bắt buộc, quy tắc chuẩn hóa & nối bảng)
- `Du_lieu/De_02/DATA_DICTIONARY.md` (quy tắc Zero-Deletion & định nghĩa ngoại lai)
- Giao dịch thô: `source_A.csv` (24,240 dòng), `source_B.csv` (24,240 dòng)
- Danh mục & sự kiện: `units.csv`, `items.csv`, `parties.csv`, `context.csv`, `events.csv`

## 2. Quy trình Thực thi Tuần tự (Deterministic Python Sandbox)
1. **Gán dấu vết nguồn (`Lineage Tagging`):** Đọc `source_A.csv` và `source_B.csv`, gắn ngay hai cột `source_file` và `source_row` (chỉ số dòng gốc 1-based) trước khi gộp.
2. **Kiểm tra Lược đồ & Cột bắt buộc:** Xác nhận đủ 16 cột trong `schema_mapping.json["required_columns"]`. Nếu thiếu cột hoặc tổng dòng gộp != `48,480` -> kích hoạt **HITL Gate 1 (STOP)**.
3. **Chuẩn hóa Chuỗi & Thời gian:**
   - Chuẩn hóa `sales_channel`: `.astype(str).str.strip().str.lower()` rồi ánh xạ `{"tai_quan": "Tai_Quan", "mang_di": "Mang_Di", "giao_tan_noi": "Giao_Tan_Noi"}`. Kiểm tra sau mapping chỉ còn đúng 3 nhãn chuẩn.
   - Parse `order_timestamp` theo định dạng `YYYY-MM-DD HH:MM:SS` (`errors="coerce"`).
4. **Tách Bản ghi Trùng lặp (`duplicates.csv`):**
   - Dùng `duplicated(subset=["record_id"], keep="first")` giữ dòng xuất hiện đầu tiên.
   - Đẩy toàn bộ các dòng dư vào `duplicates.csv` kèm `source_file`, `source_row`, `reason = "DUPLICATE_RECORD_ID"`.
5. **Cách ly Bản ghi Lỗi Không hợp lệ (`quarantine.csv`):**
   - Áp dụng trên tập chưa trùng lặp; KHÔNG tự ý điền bù (impute) giá trị thiếu.
   - Tách vào `quarantine.csv` kèm lý do chi tiết nếu vi phạm ít nhất 1 quy tắc:
     * `order_timestamp` là `NaT`/Null -> `"MISSING_OR_INVALID_TIMESTAMP"`
     * `unit_price` là Null hoặc `<= 0` -> `"MISSING_OR_INVALID_UNIT_PRICE"`
     * `quantity` là Null hoặc `<= 0` -> `"INVALID_QUANTITY"`
     * `item_id` không thuộc `items.csv` -> `"UNKNOWN_ITEM_ID"`
     * `unit_id` không thuộc `units.csv` -> `"UNKNOWN_UNIT_ID"`
6. **Gắn cờ Ngoại lai Hợp lệ (`is_outlier`):**
   - Trên tập `clean.csv`, giữ lại toàn bộ đơn hàng nhóm/doanh nghiệp (`PTY_05` hoặc đơn thực) thỏa `quantity >= 20` hoặc `wait_minutes >= 35` và đặt `is_outlier = True` (còn lại `False`).
7. **Kiểm định HITL Gate 1:**
   - Bắt buộc thỏa: `len(clean) + len(quarantine) + len(duplicates) == 48480`. Nếu sai lệch -> **HARD STOP**.
8. **Tiền tổng hợp `events.csv` & Hợp nhất (`Left Join`):**
   - BẮT BUỘC thực hiện: `events_agg = events.groupby("record_id", as_index=False).agg(event_score_mean=("event_score", "mean"), feedback_count=("event_id", "count"), event_count=("event_id", "count"))`.
   - Left Join `clean.csv` lần lượt với `units.csv` (`unit_id`), `items.csv` (`item_id`), `parties.csv` (`party_id`), `context.csv` (`context_id`) và `events_agg` (`record_id`).
9. **Kiểm định HITL Gate 2:**
   - Xác nhận `len(clean_enriched) == len(clean)` (0 dòng Fan-out) và `abs(clean_enriched["net_revenue"].sum() - clean["net_revenue"].sum()) < 1e-6`. Nếu vi phạm -> **HARD STOP**.

## 3. Đầu ra Bắt buộc
- `outputs/clean.csv` (dữ liệu giao dịch sạch đã chuẩn hóa & gắn cờ `is_outlier`)
- `outputs/clean_enriched.csv` (bảng hợp nhất 1:1 sẵn sàng cho EDA & KPI)
- `outputs/quarantine.csv` (`source_file`, `source_row`, `reason`)
- `outputs/duplicates.csv` (`source_file`, `source_row`, `reason`)
- `outputs/data_prep_audit.json` (bảng đối soát số lượng phục vụ HITL Gate 1 & 2)
