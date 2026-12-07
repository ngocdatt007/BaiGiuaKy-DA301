# BÁO CÁO CHẤT LƯỢNG DỮ LIỆU TRƯỚC & SAU XỬ LÝ (`skill_1_data_prep` — TASK 2)
**Doanh nghiệp:** Chuỗi Cà phê Mộc Sáng (Đề 02 - DA301)  
**Skill thực thi:** `skill_1_data_prep` ([run_skill_1_data_prep.py](file:///c:/Users/dangn/OneDrive/AGENT-QT1/skills/skill_1_data_prep/run_skill_1_data_prep.py))  
**Ngày thực hiện:** 04/12/2026 | **Trạng thái Kiểm soát:** `HITL GATE 1 = PASSED` | `HITL GATE 2 = PASSED`

---

## 1. Kết luận Điều hành & Xác nhận Chốt Kiểm soát (HITL Gates)

Quá trình tiền xử lý dữ liệu trong **Deterministic Python Sandbox** trên toàn bộ **48,480 dòng** giao dịch thô (`source_A.csv`: `24,240` dòng + `source_B.csv`: `24,240` dòng) đã hoàn tất với **100% tính toàn vẹn và sai số đối soát bằng `0`**:

- **Xác nhận HITL Gate 1 (Zero-Deletion Accounting):**  
  `48,480 (gốc) == 47,880 (clean.csv) + 120 (quarantine.csv) + 480 (duplicates.csv)`  
  Không có bất kỳ bản ghi nào bị xóa ngầm hoặc tự ý điền bù giá/ngày/mã bị thiếu (`No Silent Imputation`).
- **Phát hiện Quan trọng khi Chuẩn hóa Khoảng trắng:** Trước khi kiểm tra danh mục cửa hàng `units.csv`, bước chuẩn hóa đã phát hiện và sửa **`161` bản ghi `unit_id` có khoảng trắng thừa ở đầu** (ví dụ `' MS_CT_01'` -> `'MS_CT_01'`) và **`161` bản ghi `sales_channel` viết thường kèm khoảng trắng** (`'  tai_quan '`, `'  mang_di '`, `'  giao_tan_noi '`). Nhờ chuẩn hóa đúng trình tự, toàn bộ `160` đơn hợp lệ (trừ 1 dòng trùng) không bị đẩy oan vào `quarantine.csv`, đưa số lỗi `UNKNOWN_UNIT_ID` về đúng **`0`**.
- **Xác nhận HITL Gate 2 (Anti-Fan-Out & Financial Reconciliation):** Bảng `events.csv` (`15,947` phản hồi, tối đa `3` phản hồi/đơn) đã được tiền tổng hợp về đúng **`12,600` khóa `record_id` duy nhất** trước khi Left Join; cùng với Left Join `units.csv`, `items.csv`, `parties.csv`, `context.csv`, tập sạch **`clean.csv` giữ nguyên tuyệt đối `47,880` dòng (`0` Fan-out)** và **`SUM(net_revenue)` trước/sau Join khớp nhau từng đồng (`3,878,175,300.00 VNĐ`, sai số = `0.00e+00`)**.

---

## 2. Bảng So sánh Chất lượng Dữ liệu Trước & Sau Xử lý (Before vs. After)

| Tiêu chí Chất lượng Dữ liệu | Trước Xử lý (Dữ liệu Thô) | Sau Xử lý (`output/clean.csv`) | Phương pháp Xử lý & Kết quả Kiểm định |
|:---|:---|:---|:---|
| **Tổng số dòng dữ liệu** | `48,480` (`source_A`: `24,240`; `source_B`: `24,240`) | `47,880` dòng sạch (+ `120` cách ly + `480` trùng) | Bảo toàn `47,880 + 120 + 480 = 48,480` (**100%**) |
| **Số cột / Lược đồ** | `16` cột bắt buộc (+ `2` cột truy vết gắn thêm) | `34` cột (16 lõi + `3` truy vết/cờ + `15` thuộc tính gộp) | Không mất cột gốc; đổi `items.unit_price` -> `master_unit_price` tránh đụng tên |
| **Khoảng thời gian `order_timestamp`** | `30` bản ghi thiếu (`NaN`) | `2025-07-01 07:01:00` → `2025-12-31 21:57:00` (`0` Null) | Đẩy `30` dòng thiếu vào `quarantine.csv`, chuẩn hóa ISO `YYYY-MM-DD HH:MM:SS` |
| **Khuyết thiếu ở 16 cột lõi (Null/NaN)** | `order_timestamp`: `30`, `unit_price`: `30`, `net_revenue`: `30` | **`0` Null trên toàn bộ 16 cột lõi** | Không điền bù giả; dòng khuyết thiếu được cách ly có truy vết |
| **Chuẩn hóa `sales_channel`** | `6` biến thể (`'  tai_quan '`, `'  mang_di '`, `'  giao_tan_noi '`, ...) — `161` dòng bẩn | `3` nhãn chuẩn duy nhất: `Tai_Quan`, `Mang_Di`, `Giao_Tan_Noi` | Strip whitespace + Lowercase + Mapping chuẩn theo `schema_mapping.json` |
| **Chuẩn hóa `unit_id`** | `24` biến thể (`161` dòng có dấu cách đầu `' MS_*'`) | `12` mã cửa hàng chuẩn khớp 100% `units.csv` | Strip whitespace + Uppercase trước khi kiểm tra khóa ngoại (`0` lỗi giả) |
| **Bản ghi trùng lặp `record_id`** | `480` dòng trùng (`48,000` mã đơn duy nhất) | `0` trùng lặp trên `record_id` | Giữ bản ghi đầu tiên (`keep='first'`), xuất `480` dòng dư sang `duplicates.csv` |
| **Ngoại lai hợp lệ (`is_outlier=True`)** | Chưa gắn cờ phân biệt (`399` đơn thỏa điều kiện sau lọc) | Bảo toàn nguyên vẹn **`399` dòng** với `is_outlier = True` | Gồm toàn bộ `12` đơn đặt nhóm `quantity >= 20` (`PTY_05`), `98` đơn `PTY_05` & `399` đơn `wait >= 35` |
| **Phản hồi tự nguyện (`events.csv`)** | `15,947` dòng rời rạc (tối đa `3` phản hồi/đơn -> rủi ro 3x Fan-out) | `event_score_mean` & `feedback_count` (`12,600` đơn có phản hồi = `26.32%`) | Tiền tổng hợp `groupby('record_id')` trước khi `Left Join`; đơn chưa phản hồi `feedback_count = 0` |
| **Trạng thái Đơn (`order_status`)** | `COMPLETED`: `45,565`; `CANCELLED`: `2,915` (trên tập thô) | **`COMPLETED`: `45,000`**; **`CANCELLED`: `2,880`** (trên `clean.csv`) | Giữ đủ cả hai trạng thái; các Skill EDA/KPI sau sẽ lọc `order_status == 'COMPLETED'` |

---

## 3. Phân rã Chi tiết Tập Cách ly (`quarantine.csv`) & Trùng lặp (`duplicates.csv`)

### 3.1. Tập Dữ liệu Cách ly (`output/quarantine.csv` — `120` bản ghi = `0.25%` dữ liệu thô)

Mỗi dòng đều lưu đầy đủ 16 cột gốc + `source_file` + `source_row` (1-indexed trong file CSV nguồn) + `reason`:

| Mã lý do (`reason`) | Số lượng | Phân bổ theo nguồn | Quy tắc vi phạm tương ứng |
|:---|---:|:---|:---|
| `MISSING_OR_INVALID_ORDER_TIMESTAMP` | **30** | `source_A.csv` & `source_B.csv` | `order_timestamp` bị Null (`NaT`), không thể định kỳ Q3/Q4 |
| `MISSING_OR_INVALID_UNIT_PRICE` | **30** | `source_A.csv` & `source_B.csv` | `unit_price` bị Null (đồng thời kéo `net_revenue` Null) |
| `INVALID_QUANTITY_LE_ZERO` | **30** | `source_A.csv` & `source_B.csv` | Số lượng bán âm (`quantity = -2`), vi phạm `quantity > 0` |
| `UNKNOWN_ITEM_ID` | **30** | `source_A.csv` & `source_B.csv` | Mã món `ITM_999` không tồn tại trong bảng `items.csv` |
| `UNKNOWN_UNIT_ID` / `INVALID_SALES_CHANNEL` | **0** | — | Sau chuẩn hóa khoảng trắng, 100% `unit_id` và `sales_channel` hợp lệ |
| **Tổng cộng (`quarantine.csv`)** | **120** | **`source_A.csv`: `60` \| `source_B.csv`: `60`** | Không có bản ghi trùng lặp nào chứa lỗi (0 giao thoa) |

### 3.2. Tập Bản ghi Trùng lặp (`output/duplicates.csv` — `480` bản ghi = `0.99%` dữ liệu thô)
- Tách bằng `duplicated(subset=["record_id"], keep="first")` kèm `reason = "DUPLICATE_RECORD_ID"`.
- Phân bổ nguồn: **`source_A.csv`: `240` dòng**, **`source_B.csv`: `240` dòng**.
- Toàn bộ 480 bản ghi trùng đều đã chuẩn hóa khoảng trắng `sales_channel` / `unit_id` và lưu vết `source_file`, `source_row` (1-indexed theo dữ liệu từng file).

---

## 4. Kiểm chứng Hợp nhất Bảng Không Fan-Out & Đối soát Tài chính (HITL Gate 2)

| Chỉ số Đối soát Tài chính & Số lượng | Trước khi Join (`clean_raw`) | Sau khi Join (`output/clean.csv`) | Chênh lệch (`Diff`) | Trạng thái Gate 2 |
|:---|---:|---:|---:|:---:|
| **Tổng số dòng (`clean`)** | `47,880` | `47,880` | **`0`** (`0` Fan-out) | PASS |
| **Tổng Doanh thu Gộp (`SUM(gross_revenue)`)** | `4,142,374,000.00 VNĐ` | `4,142,374,000.00 VNĐ` | **`0.00`** | PASS |
| **Tổng Chiết khấu (`SUM(discount_amount)`)** | `264,198,700.00 VNĐ` | `264,198,700.00 VNĐ` | **`0.00`** | PASS |
| **Tổng Doanh thu Thuần (`SUM(net_revenue)`)** | `3,878,175,300.00 VNĐ` | `3,878,175,300.00 VNĐ` | **`0.00`** (`0.00e+00`) | PASS |
| **Tổng Giá vốn (`SUM(cogs)`)** | `1,316,523,500.00 VNĐ` | `1,316,523,500.00 VNĐ` | **`0.00`** | PASS |
| **Số đơn `COMPLETED`** | `45,000` | `45,000` | **`0`** | PASS |
| **Doanh thu Thuần đơn `COMPLETED`** | `3,644,528,000.00 VNĐ` | `3,644,528,000.00 VNĐ` | **`0.00`** | PASS |

---

## 5. Danh mục Sản phẩm Đầu ra Bàn giao cho Skill 2 & Skill 3
1. `output/clean.csv` — `47,880 dòng × 34 cột`, sẵn sàng chuyển tiếp cho `skill_2_eda_hypothesis` (EDA `ddof=1`) và `skill_3_kpi_diagnostic` (lọc `COMPLETED` tính 6 KPI).
2. `output/quarantine.csv` — `120 dòng × 19 cột`, lưu toàn vẹn bản ghi lỗi có truy vết `source_file`, `source_row`, `reason`.
3. `output/duplicates.csv` — `480 dòng × 19 cột`, lưu toàn vẹn bản ghi trùng `record_id`.
4. `output/data_prep_audit.json` — Tệp kiểm toán máy đọc được xác thực trạng thái `HITL Gate 1` & `HITL Gate 2`.
5. `output/Task2_Data_Quality_Report.md` — Báo cáo Chất lượng Dữ liệu Trước/Sau hoàn chỉnh.
