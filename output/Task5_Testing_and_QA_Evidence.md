# BẰNG CHỨNG KIỂM THỬ TỰ ĐỘNG (QA) & SỬA LỖI KỸ THUẬT (`skill_4_qa_testing_deploy` — TASK 5)
**Doanh nghiệp:** Chuỗi Cà phê Mộc Sáng (Đề 02 - DA301)  
**Bộ kiểm thử thực thi:** [run_skill_4_qa.py](file:///c:/Users/dangn/OneDrive/AGENT-QT1/skills/skill_4_qa_testing_deploy/run_skill_4_qa.py) (`100%` trong Deterministic Python Sandbox)  
**Nhật ký JSON chuẩn:** [qa_test_results.json](file:///c:/Users/dangn/OneDrive/AGENT-QT1/output/qa_test_results.json)  
**Ngày kiểm định:** 07/12/2026 (Run ID: `DA301_20261207_084751_a364cd`) | **Tổng kết:** **8 / 8 PASS (`0 Failed`, `0 Skipped`)**
**Nhật ký chạy & HITL Audit:** [pipeline_console.log](file:///c:/Users/dangn/OneDrive/AGENT-QT1/output/logs/pipeline_console.log) · [execution_transcript.jsonl](file:///c:/Users/dangn/OneDrive/AGENT-QT1/output/logs/execution_transcript.jsonl) · [HITL_Gates_Confirmation_Log.md](file:///c:/Users/dangn/OneDrive/AGENT-QT1/output/HITL_Gates_Confirmation_Log.md)

---

## 1. Kết quả Thực thi Chi tiết 08 Kịch bản Kiểm thử Tự động (Test Cases)

| Mã Test | Mục tiêu Kiểm định | Phương pháp & Khẳng định (`Assertions`) trong Sandbox | Kết quả Thực tế Đo được | Trạng thái |
|:---|:---|:---|:---|:---:|
| **`Test 1`**<br>*(Chuẩn hóa)* | Kiểm tra chuẩn hóa khoảng trắng, chữ hoa/thường `sales_channel`, `unit_id` và định dạng `order_timestamp`. | Xác nhận `set(sales_channel) == {'Tai_Quan', 'Mang_Di', 'Giao_Tan_Noi'}`, 100% `unit_id` khớp danh mục `units.csv` không dấu cách thừa, 100% `order_timestamp` đúng `YYYY-MM-DD HH:MM:SS`. | `channels = ['Giao_Tan_Noi', 'Mang_Di', 'Tai_Quan']`; `units_count = 12`; `valid_timestamps = 47,880/47,880`. | **PASS** |
| **`Test 2`**<br>*(Bản lặp)* | Kiểm tra tách trùng lặp `record_id` vào `output/duplicates.csv` và tính duy nhất 100% trên `output/clean.csv`. | Assert `len(dups) == 480`, tồn tại đủ cột `source_file`, `source_row`, `reason == 'DUPLICATE_RECORD_ID'`, và `clean['record_id'].is_unique == True`. | `duplicates_count = 480`; `clean_unique_record_id = True`; `clean_count = 47,880`. | **PASS** |
| **`Test 3`**<br>*(Cách ly Zero-Deletion)* | Kiểm tra tách bản ghi lỗi vào `output/quarantine.csv`, truy vết nguồn đầy đủ và không tự ý điền bù thiếu. | Assert `len(quar) == 120`, đủ `source_file`/`source_row`/`reason`, bảo toàn `47,880 + 120 + 480 == 48,480`, xác nhận các cột thiếu trong `quarantine.csv` vẫn giữ `NaN` nguyên gốc. | `quarantine_count = 120` (`30` `UNKNOWN_ITEM_ID`, `30` `MISSING_OR_INVALID_ORDER_TIMESTAMP`, `30` `INVALID_QUANTITY_LE_ZERO`, `30` `MISSING_OR_INVALID_UNIT_PRICE`); tổng đối soát = **`48,480`**. | **PASS** |
| **`Test 4`**<br>*(Ngoại lai hợp lệ `PTY_05`)* | Kiểm chứng xử lý `15` đơn doanh nghiệp `PTY_05` số lượng lớn (`quantity >= 20`) và tập `is_outlier == True`. | Đối soát toàn bộ `15` bản ghi gốc `(party_id=='PTY_05') & (quantity>=20)` giữa `clean.csv` và `quarantine.csv`; kiểm tra mọi đơn hợp lệ đều gắn `is_outlier == True`. | **`12` đơn hợp lệ giữ nguyên trong `clean.csv` (`is_outlier == True`)** + **`3` đơn chứa lỗi nghiêm trọng** (`MS_REC_001251`, `MS_REC_000451`: `ITM_999`; `MS_REC_025101`: `unit_price=NaN`) được cách ly đúng sang `quarantine.csv` (**`12 + 3 = 15`**). Tổng toàn cục trong `clean.csv`: **`98` ngoại lai `PTY_05`** (gồm đủ `12` đơn `qty >= 20` và các đơn `wait >= 35`), tổng **`399` dòng `is_outlier == True`**. | **PASS** |
| **`Test 5`**<br>*(Nối bảng Anti-Fan-Out)* | Chứng minh số dòng và tổng `net_revenue` trước/sau khi nối 4 bảng dim + `events.csv` + `targets.csv` khớp 100%. | So sánh `pre_join` vs `post_join` trong `data_prep_audit.json` với `clean.csv`; kiểm tra số ô đối chiếu `targets.csv` và tổng `net_revenue` tập `COMPLETED`. | `pre_join_rows = 47,880 == post_join_rows = 47,880`; `net_revenue = 3,878,175,300.00 VNĐ` (**chênh lệch = `0.00`**); bảng nối `targets.csv` đúng **`72` ô** khớp `3,644,528,000.00 VNĐ` (`diff = 0.00`). | **PASS** |
| **`Test 6`**<br>*(Kiểm tra độc lập KPI)* | Kiểm chứng 03 KPI (`Net_Revenue`, `Gross_Margin_Pct`, `AOV`) bằng hàm thuần Python (`csv.DictReader`) tách rời hoàn toàn Pandas. | Đọc tuần tự từng dòng `clean.csv` bằng `csv.DictReader`, tự cộng tổng `net_revenue`, `cogs`, đếm `COMPLETED` và đối chiếu với `output/kpi_summary.csv`. | `ind_completed_orders = 45,000`; `Net_Revenue = 3,644,528,000.00`; `Gross_Margin_Pct = 66.0576%` (`round 66.06`); `AOV = 80,989.5111` (`round 80,989.51`). **Sai số đối chiếu = `0.00`**. | **PASS** |
| **`Test 7`**<br>*(Idempotency trên `replay_batch.csv`)* | Chạy nạp lô `replay_batch.csv` (`150` dòng: `100` trùng khóa + `50` mới) **2 lần liên tiếp** trên bản sao trạng thái sạch; đo thời gian & độ bất biến. | Dùng hàm `atomic_ingest_with_rollback()` chống trùng theo tập `seen_ids` (`clean + quarantine + duplicates`) chạy Lần 1 rồi Lần 2 trên cùng dữ liệu lô. | **Ban đầu:** `47,880` dòng.<br>**Lần 1 (`12.613 ms`):** Bỏ qua `100` dòng trùng, nạp thêm đúng **`+50` dòng mới** → **`47,930` dòng** (`Net_Rev COMPLETED = 3,649,369,700.00 VNĐ`).<br>**Lần 2 (`11.251 ms`):** Bỏ qua **`150/150` dòng**, nạp mới **`0` dòng** → giữ nguyên **`47,930` dòng** (`diff doanh thu Lần 2 vs Lần 1 = 0.00`). | **PASS** |
| **`Test 8`**<br>*(Thiếu cột & Rollback)* | Giả lập đầu vào bị xóa cột `net_revenue`, xác nhận hệ thống ném lỗi tường minh và rollback nguyên trạng thái. | Gọi `atomic_ingest_with_rollback()` với DataFrame thiếu `net_revenue`; bắt `MissingRequiredColumnError` và kiểm tra snapshot trước/sau. | Hệ thống ném đúng **`MissingRequiredColumnError: Thieu cot bat buoc: ['net_revenue']`**, kích hoạt rollback (`rolled_back = True`), giữ nguyên **`47,930` dòng** và tổng `3,883,017,000.00 VNĐ` không bị làm bẩn. | **PASS** |

*Lưu ý minh bạch tại `Test 4` (`15` đơn `PTY_05` có `quantity >= 20`):* Đề kiểm thử nhắc tới tổng `15` đơn `PTY_05` từ dữ liệu thô; kiểm định Sandbox thực tế chứng minh trong `15` đơn đó có **`12` đơn hợp lệ** được bảo toàn ở `clean.csv` (`is_outlier = True`) và **`3` đơn cố tình gài lỗi** (`MS_REC_001251`, `MS_REC_000451` sai mã `ITM_999`; `MS_REC_025101` thiếu giá `NaN`) đã bị cách ly đúng quy tắc Zero-Deletion ở `quarantine.csv` — tổng `12 + 3 = 15` bảo toàn 100% tính nhất quán giữa `Test 3`, `Test 4` và Gate 1.

---

## 2. Ghi nhận Lỗi Kỹ thuật Đã Phát hiện & Sửa chữa Trong Phát triển (Before vs. After)

### Lỗi 1 (Nghiêm trọng — P0): Hiện tượng Fan-Out nhân bản giao dịch khi nối trực tiếp `events.csv` trước khi tổng hợp
- **Bối cảnh phát hiện:** Khi kiểm thử bản chạy sơ khởi (`pipeline v0`), bảng `events.csv` (`15,947` bản ghi phản hồi chỉ tương ứng với `12,600` khóa `record_id`, tối đa `3` phản hồi trên 1 đơn hàng) được nối `Left Join` trực tiếp vào `clean.csv` mà chưa thực hiện `groupby('record_id')`.
- **Hệ quả đo được trong Sandbox (Trước khi sửa):**
  * Tổng số dòng sau Join bị phình to từ `47,880` dòng lên **`51,227` dòng** (phát sinh **`+3,347` dòng nhân bản giả**).
  * Tổng doanh thu thuần tập `COMPLETED` bị thổi phồng từ `3,644,528,000.00 VNĐ` lên **`3,918,999,400.00 VNĐ`** — **bơm ảo `+274,471,400.00 VNĐ` (`~274.47 triệu VNĐ`)** doanh thu khống, làm sai lệch hoàn toàn KPI `Net_Revenue`, `Gross_Profit` và `Target_Achievement_Pct`!
- **Biện pháp khắc phục (Sau khi sửa):**
  1. Bổ sung bước tiền tổng hợp bắt buộc `events.groupby("record_id").agg(event_score_mean=("event_score", "mean"), feedback_count=("event_id", "count"))` đưa bảng sự kiện về duy nhất `12,600` dòng (`1` dòng / `record_id`).
  2. Gắn tham số kiểm định `validate="one_to_one"` ở phép `merge` và đặt chốt chặn **HITL Gate 2** bắt lỗi nếu `post_join_rows != pre_join_rows`.
  3. **Kết quả xác nhận sau sửa:** `post_join_rows = 47,880` (`Fan-out = 0`), `rev_inflation_vnd = 0.00 VNĐ`.

### Lỗi 2 (Bổ sung — P1): Cách ly nhầm `160` bản ghi hợp lệ do kiểm tra khóa ngoại `unit_id` trước khi chuẩn hóa khoảng trắng
- **Bối cảnh phát hiện:** Kiểm tra log `quarantine` vòng đầu cho thấy `160` dòng bị báo lỗi `UNKNOWN_UNIT_ID` do chứa khoảng trắng dẫn đầu (ví dụ `' MS_CT_01'`, `' MS_HCM_03'`).
- **Cách khắc phục & Kết quả Trước/Sau:** Đưa bước chuẩn hóa `.str.strip().str.upper()` cho `unit_id` lên **trước** bước kiểm định khóa ngoại `units.csv`, giúp cứu trọn vẹn **`160` đơn hàng hợp lệ**, hạ số dòng `UNKNOWN_UNIT_ID` từ **`160` xuống `0`** và giảm tổng `quarantine.csv` từ `280` về đúng **`120` dòng**.

---

## 3. Bằng chứng Nhật ký Chạy có Timestamp & Dấu vết Xác nhận 03 HITL Gates

Toàn bộ phiên chạy chuẩn [run_pipeline.py](file:///c:/Users/dangn/OneDrive/AGENT-QT1/run_pipeline.py) (`Run ID: DA301_20261207_084751_a364cd`, bắt đầu `2026-12-07T08:47:51.499+07:00`, kết thúc `2026-12-07T08:48:07.708+07:00`, tổng `16,209.16 ms`) đã được ghi vết đầy đủ với ISO-8601 timestamp tại:
- Console Transcript đầy đủ từng dòng stdout: [pipeline_console.log](file:///c:/Users/dangn/OneDrive/AGENT-QT1/output/logs/pipeline_console.log)
- Structured JSONL Transcript: [execution_transcript.jsonl](file:///c:/Users/dangn/OneDrive/AGENT-QT1/output/logs/execution_transcript.jsonl)
- Bản ghi xác nhận 03 HITL Gates: [hitl_gates_audit.json](file:///c:/Users/dangn/OneDrive/AGENT-QT1/output/logs/hitl_gates_audit.json) & [HITL_Gates_Confirmation_Log.md](file:///c:/Users/dangn/OneDrive/AGENT-QT1/output/HITL_Gates_Confirmation_Log.md)
  - **HITL_GATE_1** (`2026-12-07T08:47:54.427+07:00`): `APPROVED_VERIFIED_SANDBOX_CHECKSUM` (`47,880 + 120 + 480 == 48,480`, `5/5` checks PASS)
  - **HITL_GATE_2** (`2026-12-07T08:48:06.216+07:00`): `APPROVED_ZERO_FANOUT_RECONCILED` (`pre_join == post_join == 47,880`, `diff = 0.0`, `targets = 72`, `5/5` checks PASS)
  - **HITL_GATE_3** (`2026-12-07T08:48:06.217+07:00`): `APPROVED_WITH_STATISTICAL_CAVEATS` (xác nhận tách tương quan vs nhân quả, tỷ lệ phản hồi tự nguyện `28.0%`, `4/4` checks PASS)
