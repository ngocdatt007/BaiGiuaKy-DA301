# TÀI LIỆU KIẾN TRÚC HỆ THỐNG DATA ANALYTICS AGENT & THIẾT KẾ SKILLS
**Doanh nghiệp:** Chuỗi Cà phê Mộc Sáng — **Học phần:** DA301 (Đề 02)  
**Vai trò soạn thảo:** Kiến trúc sư Hệ thống Data Analytics Agent  
**Căn cứ đặc tả:** `Du_lieu/De_02/DATA_DICTIONARY.md`, `Du_lieu/De_02/schema_mapping.json` và đối soát trực tiếp toàn bộ 9 tệp CSV đầu vào (`Du_lieu/De_02/`).  
**Ngày ban hành:** 04/12/2026  

---

## 0. Tóm tắt Cảnh quan Dữ liệu Đầu vào Đề 02 (Đã Kiểm chứng Thực tế)

Trước khi thiết kế luồng xử lý và các chốt kiểm soát, kiến trúc hệ thống neo chặt vào quy mô và các dị thường thực tế đã xác minh trên thư mục `Du_lieu/De_02/`:

- **Nguồn giao dịch thô (`48,480` dòng × `16` cột bắt buộc):** Hợp nhất `source_A.csv` (`24,240` dòng) và `source_B.csv` (`24,240` dòng) trong giai đoạn `2025-07-01` đến `2025-12-31` (Q3 và Q4/2025), với `45,565` đơn `COMPLETED` và `2,915` đơn `CANCELLED` trên dữ liệu thô; `480` bản ghi trùng `record_id` (`48,000` khóa duy nhất); `280` bản ghi lỗi nghiêm trọng cần cách ly (`30` thiếu `order_timestamp`, `30` thiếu/`<=0` `unit_price`, `30` có `quantity <= 0`, `30` sai mã `item_id`, `160` sai mã `unit_id`); **`47,720`** bản ghi hợp lệ (`47,720 + 280 + 480 = 48,480`), trong đó bảo toàn **`398`** ngoại lai hợp lệ (`quantity >= 20` hoặc `wait_minutes >= 35`, gắn với nhóm `PTY_05` có `9,573` đơn) và chuẩn hóa khoảng trắng/chữ thường ở `sales_channel` (`"  tai_quan "`, `"  mang_di "`, `"  giao_tan_noi "`).
- **06 bảng danh mục, sự kiện, chỉ tiêu & kiểm thử lũy đẳng:**
  - `units.csv` (`12` cửa hàng × `5` cột: `unit_id`, `unit_name`, `region`, `city`, `store_tier`).
  - `items.csv` (`15` món × `5` cột: `item_id`, `item_name`, `category`, `unit_price`, `unit_cost`).
  - `parties.csv` (`5` phân khúc khách hàng × `3` cột: `party_id`, `segment_name`, `loyalty_tier`).
  - `context.csv` (`4` bối cảnh bán hàng × `4` cột: `context_id`, `day_part`, `weather`, `promo_campaign`).
  - `events.csv` (`15,947` dòng phản hồi tự nguyện × `5` cột ứng với chỉ `12,600` `record_id` duy nhất, tối đa `3` phản hồi/đơn -> **rủi ro Fan-out nếu nối trực tiếp**).
  - `targets.csv` (`72` chỉ tiêu × `3` cột ở cấp độ `(month, unit_id)` từ `2025-07` đến `2025-12` × `12` cửa hàng -> **rủi ro nhân bản Target nếu không tổng hợp giao dịch trước khi nối**).
  - `replay_batch.csv` (`150` dòng: `100` trùng `record_id` với tập gốc + `50` bản ghi mới) phục vụ kiểm thử lũy đẳng (`Idempotency`).

---

## 1. Kiến trúc Hệ thống End-to-End & Cơ chế Kiểm soát Human-in-the-Loop (HITL)

### 1.1. Sơ đồ Kiến trúc End-to-End (Mermaid `graph TD`)

```mermaid
graph TD
    subgraph IN["1. Tiếp nhận Dữ liệu Thô (Du_lieu/De_02)"]
        RAW_TX["source_A.csv + source_B.csv (48,480 dòng x 16 cột)"]
        RAW_DIM["4 Bảng Danh mục (units:12, items:15, parties:5, context:4)"]
        RAW_EV["events.csv (15,947 phản hồi / 12,600 record_id)"]
        RAW_TG["targets.csv (72 chỉ tiêu theo month và unit_id)"]
        RAW_RP["replay_batch.csv (150 dòng: 100 trùng + 50 mới)"]
        SPEC["DATA_DICTIONARY.md + schema_mapping.json"]
    end

    subgraph SBX["2. Deterministic Python Sandbox (Pandas / NumPy / SciPy / Matplotlib)"]
        S1["skill_1_data_prep: Chuẩn hóa, Zero-Deletion & Hợp nhất bảng"]
        G1{"HITL GATE 1: Data Integrity Gate"}
        STOP1["DỪNG PIPELINE: Sai tổng 48,480 hoặc thiếu 16 cột bắt buộc"]
        PREAGG["Tiền tổng hợp: events theo record_id & KPI COMPLETED theo month-unit_id"]
        G2{"HITL GATE 2: Pre-Join & Reconciliation Gate"}
        STOP2["DỪNG PIPELINE: Phát hiện Fan-out hoặc lệch SUM(net_revenue)"]
        S2["skill_2_eda_hypothesis: EDA COMPLETED (ddof=1), 4 biểu đồ & Giả thuyết"]
        S3["skill_3_kpi_diagnostic: 5 KPI chung, Promo_Dilution_Ratio & Q3 vs Q4"]
        G3{"HITL GATE 3: Executive Release Gate"}
        STOP3["YÊU CẦU HIỆU ĐÍNH: Tách tương quan vs nhân quả & Thiên lệch mẫu"]
        S4["skill_4_qa_testing_deploy: 8 Tests tự động, Replay Idempotency & Packaging"]
    end

    subgraph OUT["3. Đầu ra Báo cáo & Nền tảng Web Trực tuyến"]
        OUT_DATA["clean.csv, quarantine.csv, duplicates.csv & Analytics Mart"]
        OUT_RPT["Báo cáo Markdown + 4 Biểu đồ PNG 300 DPI + QA Report"]
        OUT_API["FastAPI Backend Service (REST JSON Endpoints)"]
        OUT_WEB["Next.js Web App (Dashboard tương tác & HITL Status)"]
    end

    RAW_TX --> S1
    RAW_DIM --> S1
    SPEC --> S1
    S1 --> G1
    G1 -- "FAIL" --> STOP1
    G1 -- "PASS (47,720 + 280 + 480 = 48,480)" --> PREAGG
    RAW_EV --> PREAGG
    RAW_TG --> PREAGG
    PREAGG --> G2
    G2 -- "FAIL (Fan-out / Lệch tổng)" --> STOP2
    G2 -- "PASS (1:1 Join sạch & Bảo toàn Doanh thu)" --> S2
    G2 -- "PASS" --> S3
    S2 --> G3
    S3 --> G3
    G3 -- "CHƯA ĐẠT THẨM ĐỊNH" --> STOP3
    G3 -- "APPROVED BY HUMAN" --> S4
    RAW_RP --> S4
    S1 --> OUT_DATA
    S4 --> OUT_RPT
    S4 --> OUT_API
    OUT_API --> OUT_WEB
```

### 1.2. Đặc tả Luồng Dữ liệu (Inputs, Outputs & Công cụ Kỹ thuật)

| Thành phần Kiến trúc | Inputs Đầu vào | Công cụ & Thư viện thực thi | Outputs Đầu ra | Chốt chặn kiểm soát |
|:---|:---|:---|:---|:---|
| **Tầng 1: Ingestion & Prep (`skill_1_data_prep`)** | `source_A.csv`, `source_B.csv`, `schema_mapping.json`, `DATA_DICTIONARY.md`, 4 bảng danh mục, `events.csv` | Python 3.12 (`pandas`, `numpy`, `json`, `pathlib`) trong Deterministic Sandbox | `clean.csv` (`47,720` dòng), `quarantine.csv` (`280` dòng), `duplicates.csv` (`480` dòng), `events_agg.parquet`, `clean_enriched.csv` | **HITL Gate 1** (ngay sau tách tập) & **HITL Gate 2** (khi nối `events.csv`) |
| **Tầng 2: EDA & Hypothesis (`skill_2_eda_hypothesis`)** | `clean_enriched.csv` (lọc `order_status == 'COMPLETED'`) | `pandas`, `numpy` (`ddof=1`), `scipy.stats` (`pearsonr`, `spearmanr`), `matplotlib`, `seaborn` | `eda_summary_stats.json`, `correlation_tests.csv`, 4 biểu đồ PNG (`eda_fig1..4.png`), `hypothesis_log.md` | Tuân thủ `ddof=1` & kiểm chứng trước **HITL Gate 3** |
| **Tầng 3: KPI & Diagnostic (`skill_3_kpi_diagnostic`)** | `clean_enriched.csv` (`COMPLETED`), `targets.csv` (`72` dòng) | `pandas`, `numpy` (xử lý chia 0 & `ZERO_BASE_MARGIN`), mô-đun phân rã biến động Q3 vs Q4 | `kpi_master_summary.json`, `kpi_monthly_targets.csv`, `promo_dilution_q3_q4.csv`, `moc_sang_diagnostic_report.md` | **HITL Gate 2** (khi nối `targets.csv`) & **HITL Gate 3** (trước công bố) |
| **Tầng 4: QA, Idempotency & Deploy (`skill_4_qa_testing_deploy`)** | Toàn bộ artifact tầng 1–3, `replay_batch.csv` (`150` dòng), bộ 8 test cases | `pytest`, `pydantic`, `FastAPI`, `uvicorn`, `Next.js` (App Router, Recharts/Tailwind) | `qa_test_report.json` (`8/8` pass), `idempotency_audit.json`, FastAPI REST Service (`port 8000`), Next.js Web Dashboard (`port 3000`) | Chặn deploy nếu `< 8/8` test PASS hoặc sai lũy đẳng `replay_batch.csv` |

### 1.3. Cơ chế 03 Chốt Kiểm tra Human-in-the-loop (HITL Gates)

Mọi chuyển trạng thái từ tầng dữ liệu sang tầng báo cáo/ứng dụng đều bắt buộc đi qua hàm kiểm định xác định (`Deterministic Assertion`) và yêu cầu **xác nhận tường minh của con người** khi phát hiện bất thường:

#### **Gate 1 — Data Integrity Gate (Chốt Toàn vẹn & Lược đồ Dữ liệu Thô)**
- **Vị trí kích hoạt:** Ngay sau bước nạp `source_A.csv + source_B.csv` (`48,480` dòng), tách trùng lặp và cách ly lỗi của `skill_1_data_prep`, **trước** khi thực hiện bất kỳ phép nối bảng hoặc tính KPI nào.
- **Điều kiện DỪNG khẩn cấp (`HARD_STOP`):**
  1. Sai lệch phương trình bảo toàn Zero-Deletion: `len(clean) + len(quarantine) + len(duplicates) != 48,480` (dựa trên `expected_total_raw_rows = 48480` trong `schema_mapping.json`).
  2. Thiếu bất kỳ cột nào trong danh sách **16 cột bắt buộc** (`required_columns`: `record_id`, `order_timestamp`, `unit_id`, `item_id`, `party_id`, `context_id`, `sales_channel`, `quantity`, `unit_price`, `discount_pct`, `gross_revenue`, `discount_amount`, `net_revenue`, `cogs`, `wait_minutes`, `order_status`) hoặc sau khi làm sạch vẫn còn giá trị Null ở `order_timestamp` / `unit_price` / `sales_channel` chưa chuẩn hóa.
  3. Tồn tại đơn hợp lệ `PTY_05` (`quantity >= 20` hoặc `wait_minutes >= 35`) bị đẩy nhầm sang `quarantine.csv`.
- **Giao thức Phê duyệt Con người:** Data Engineer kiểm tra tệp `quarantine.csv` (`source_file`, `source_row`, `reason`) và đối soát tỷ lệ ngoại lai `is_outlier=True` (`398` dòng trên Đề 02) trước khi ký cho phép đi tiếp (`HITL_GATE1_APPROVED`).

#### **Gate 2 — Pre-Join & Reconciliation Gate (Chốt Chống Fan-Out & Bảo toàn Doanh thu)**
- **Vị trí kích hoạt:** Hai điểm trọng yếu — (2a) Trước/sau khi Left Join `events.csv` (`15,947` dòng) vào `clean.csv` (`47,720` dòng) ở `skill_1_data_prep`; và (2b) Trước/sau khi Left Join `targets.csv` (`72` dòng) vào bảng tổng hợp `(month, unit_id)` ở `skill_3_kpi_diagnostic`.
- **Điều kiện DỪNG khẩn cấp (`HARD_STOP`):**
  1. **Phát hiện Fan-out phép nối `events.csv`:** `len(clean_after_join) != len(clean_before_join)` (ví dụ nếu quên `groupby('record_id')`, `12,600` đơn có nhiều phản hồi tới `3` lần sẽ làm bảng tăng thêm `+3,347` dòng nhân bản!).
  2. **Phát hiện Fan-out phép nối `targets.csv`:** Số dòng bảng đối chiếu chỉ tiêu khác số cặp `(month, unit_id)` duy nhất (`<= 72` dòng) hoặc `SUM(target_revenue_joined) != SUM(targets.target_revenue)` do join thiếu khóa `month`.
  3. **Sai lệch Doanh thu thuần sau phép nối:** `abs(SUM(net_revenue_post_join) - SUM(net_revenue_pre_join)) > 1e-6` VNĐ hoặc `abs(SUM(cogs_post_join) - SUM(cogs_pre_join)) > 1e-6` VNĐ.
- **Giao thức Phê duyệt Con người:** Analytics Architect rà soát bảng đối soát Pre/Post-Join Row Count & Revenue Checksum; chỉ khi `diff == 0.00` và `fanout_rows == 0` mới cấp quyền mở khóa tính EDA & KPI (`HITL_GATE2_APPROVED`).

#### **Gate 3 — Executive Release Gate (Chốt Thẩm định Diễn giải Thống kê & Phát hành Điều hành)**
- **Vị trí kích hoạt:** Sau khi `skill_2_eda_hypothesis` và `skill_3_kpi_diagnostic` hoàn tất báo cáo & chỉ số KPI, **trước** khi `skill_4_qa_testing_deploy` đóng gói kết luận chính thức lên Web App và gửi Ban Giám đốc.
- **Tiêu chí Thẩm định Bắt buộc bởi Con người:**
  1. **Phân định rạch ròi Tương quan (`Correlation`) vs. Nhân quả (`Causation`):** Hệ số tương quan giữa `wait_minutes` và `event_score_mean` (chỉ tính trên các cặp `COMPLETED` không Null) chỉ chứng minh xu hướng đồng biến/nghịch biến, **không** được kết luận đơn tuyến *"thời gian chờ làm giảm doanh thu"* nếu chưa kiểm soát yếu tố nhiễu (`promo_campaign`, `sales_channel`, `day_part`, đơn hàng nhóm `PTY_05` có `wait_minutes >= 35` tự nhiên).
  2. **Giới hạn Mẫu Tự nguyện (`Voluntary Response Bias`):** Trong tập gốc, `events.csv` chỉ bao phủ `12,600` / `48,000` mã đơn (`~26.25%` khách hàng tự nguyện đánh giá), do đó điểm trung bình `event_score_mean` và `comment_tag` có thể thiên lệch về nhóm trải nghiệm cực đoan; báo cáo bắt buộc gắn cảnh báo phạm vi đại diện.
  3. **Thẩm định Khuyến nghị Tài chính:** Mọi đề xuất cắt giảm/tái cấu trúc khuyến mãi kênh `Giao_Tan_Noi` dựa trên `Promo_Dilution_Ratio` hoặc xử lý ngoại lệ `ZERO_BASE_MARGIN` phải có xác nhận từ Trưởng bộ phận Phân tích Kinh doanh & Tài chính (`HITL_GATE3_APPROVED`).

---

## 2. Thiết kế Chi tiết 04 Agent Skills & Cấu hình `SKILL.md`

### 2.1. `skill_1_data_prep` — Tiền xử lý, Làm sạch Zero-Deletion & Hợp nhất Dữ liệu

- **Mục tiêu:** Đảm bảo nguồn dữ liệu giao dịch thô (`48,480` dòng) được chuẩn hóa đúng lược đồ `schema_mapping.json`, phân loại minh bạch toàn bộ dòng trùng lặp/lỗi theo nguyên tắc Zero-Deletion, giữ nguyên ngoại lai doanh nghiệp hợp lệ (`PTY_05`) và hợp nhất an toàn với 4 bảng danh mục + `events.csv` đã tiền tổng hợp.
- **Ràng buộc kỹ thuật:** Tuyệt đối không xóa ngầm bản ghi (`Zero-Deletion`), không điền bù giá trị khuyết thiếu cho `unit_price` hoặc `order_timestamp` (`No Silent Imputation`), chỉ nối `events.csv` qua bảng trung gian 1 dòng / `record_id`.

**Tệp cấu hình `skills/skill_1_data_prep/SKILL.md`:**

````markdown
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
````

---

### 2.2. `skill_2_eda_hypothesis` — Phân tích Khám phá, Trực quan hóa & Kiểm định Giả thuyết

- **Mục tiêu:** Khai phá đặc trưng phân phối, xu hướng thời gian, hành vi theo kênh/cửa hàng trên các giao dịch `COMPLETED`; tính thống kê mô tả dùng độ lệch chuẩn mẫu `ddof=1`; vẽ bộ 4 biểu đồ phân tích chuẩn và kiểm định tương quan `wait_minutes` vs `event_score_mean` làm đầu vào cho giả thuyết kinh doanh.
- **Ràng buộc kỹ thuật:** Tuyệt đối lọc `order_status == 'COMPLETED'` cho các chỉ số doanh thu/vận hành; báo cáo riêng tỷ lệ hủy (`CANCELLED`); tính tương quan chỉ trên các cặp không khuyết thiếu; mọi khẳng định tương quan đều gắn cảnh báo về biến nhiễu và mẫu tự nguyện ở Gate 3.

**Tệp cấu hình `skills/skill_2_eda_hypothesis/SKILL.md`:**

````markdown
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
   - Tính hệ số Pearson ($r$, `scipy.stats.pearsonr`) và Spearman ($\rho$, `scipy.stats.spearmanr`), ghi nhận kích thước mẫu $n$ (dự kiến ~`11,900`–`12,600` do `events.csv` chỉ có phản hồi tự nguyện) và $p\text{-value}$.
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
````

---

### 2.3. `skill_3_kpi_diagnostic` — Tính Toán Bộ 6 KPI, Đối Chiếu Chỉ Tiêu & Phân Rã Biến Động Q3–Q4

- **Mục tiêu:** Tính chính xác 5 KPI kinh doanh chung và KPI chuyên biệt `Promo_Dilution_Ratio` của Mộc Sáng trên tập đơn `COMPLETED`; đối chiếu hoàn thành chỉ tiêu theo tháng/cửa hàng từ `targets.csv` không để xảy ra Fan-out; phân rã biến động doanh thu và lợi nhuận giữa Q3 (`2025-07..09`) và Q4 (`2025-10..12`).
- **Ràng buộc kỹ thuật:** Thực thi nghiêm ngặt mọi công thức và quy tắc chia cho `0` tại `DATA_DICTIONARY.md` (Mục 3 & Mục 5); bắt buộc tổng hợp theo `(month, unit_id)` trước khi nối `targets.csv` để qua được Gate 2.

**Tệp cấu hình `skills/skill_3_kpi_diagnostic/SKILL.md`:**

````markdown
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
````

---

### 2.4. `skill_4_qa_testing_deploy` — Kiểm thử Tự động 8 Kịch bản, Lũy đẳng Replay & Đóng gói Web App

- **Mục tiêu:** Bảo đảm hệ thống Analytics Agent vận hành ổn định, tái lập, chịu được lỗi chia cho 0 và bảo toàn tính lũy đẳng (`Idempotency`) khi chạy lại lô `replay_batch.csv` (`100` bản ghi trùng + `50` bản ghi mới); sau đó đóng gói API backend (`FastAPI`) và giao diện trực tuyến (`Next.js`) sẵn sàng Demo.
- **Ràng buộc kỹ thuật:** Toàn bộ 8 test case phải đạt **100% PASS** (`0` failed, `0` skipped) mới được xuất gói triển khai; mọi endpoint API phải khớp số học 1:1 với các file CSV/JSON xuất ra từ Python Sandbox.

**Tệp cấu hình `skills/skill_4_qa_testing_deploy/SKILL.md`:**

````markdown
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
````

---

## 3. Bảng Phân công Công việc & Danh mục Sản phẩm Bàn giao (Chuẩn bị Demo)

### 3.1. Bảng Phân công Công việc & Lộ trình Triển khai (Break Task)

| Giai đoạn | Hạng mục công việc | Vai trò phụ trách | Công cụ chính | Phụ thuộc / Chốt kiểm soát | Trạng thái & Tiêu chí nghiệm thu |
|:---|:---|:---|:---|:---|:---|
| **Task 1 (Hiện tại)** | Thiết kế kiến trúc End-to-End, Mermaid `graph TD`, 3 HITL Gates và 4 `SKILL.md` | **Data Analytics Agent Architect** | Markdown, Mermaid, phân tích `DATA_DICTIONARY.md` & `schema_mapping.json` | Đối soát thực tế `Du_lieu/De_02/*.csv` | Xuất `Task1_Agent_Architecture_and_Skills.md` rõ ràng, không sai thông số nguồn |
| **Task 2** | Thực thi `skill_1_data_prep`: chuẩn hóa 48,480 dòng, xuất `clean.csv`, `quarantine.csv`, `duplicates.csv`, hợp nhất `events_agg` & 4 bảng dim | **Data Preparation Engineer** | Python Pandas, NumPy | Qua **HITL Gate 1** & **HITL Gate 2** | `47,720 + 280 + 480 = 48,480`; 0 Fan-out khi join `events.csv`; bảo toàn `398` outlier hợp lệ |
| **Task 3** | Thực thi `skill_2_eda_hypothesis`: lọc `COMPLETED`, thống kê mô tả (`ddof=1`), kiểm định tương quan & vẽ 4 biểu đồ | **EDA & Diagnostic Analyst** | Pandas, SciPy (`pearsonr`/`spearmanr`), Matplotlib | Qua **HITL Gate 2**; chuẩn bị cho **Gate 3** | Đủ 4 biểu đồ 300 DPI rõ nét; tách rõ tương quan vs nhân quả & thiên lệch mẫu tự nguyện `events.csv` |
| **Task 4** | Thực thi `skill_3_kpi_diagnostic`: tính 5 KPI chung + `Promo_Dilution_Ratio`, join `targets.csv` (72 ô) & chẩn đoán Q3 vs Q4 | **KPI & Business Diagnostic Lead** | Python Pandas, Logic xử lý chia 0 (`ZERO_BASE_MARGIN`) | Qua **HITL Gate 2** & **HITL Gate 3** | Khớp `SUM(net_revenue)` sau join `targets.csv`; báo cáo điều hành Minto Pyramid cho Chuỗi Mộc Sáng |
| **Task 5** | Thực thi `skill_4_qa_testing_deploy`: viết & chạy 8 test tự động, kiểm thử lũy đẳng `replay_batch.csv` và triển khai FastAPI + Next.js | **QA Engineer & Full-Stack Dev** | `pytest`, `FastAPI`, `Next.js` | Toàn bộ Task 2–4 hoàn tất & **Gate 3 Approved** | `8/8` Test PASS; Replay `replay_batch.csv` lần 2 nạp `0` dòng dư; Web App Demo chạy ổn định |

### 3.2. Danh mục Sản phẩm Bàn giao (Deliverables Checklist cho Buổi Demo)

| STT | Nhóm Sản phẩm Bàn giao | Tên tệp / Đường dẫn dự kiến | Nội dung kiểm chứng khi Demo trực tiếp |
|:---:|:---|:---|:---|
| **1** | **Kiến trúc & Agent Skills** | `Task1_Agent_Architecture_and_Skills.md` | Trình bày sơ đồ `graph TD`, 3 HITL Gates và 4 bản đặc tả `SKILL.md` chuẩn hóa. |
| **2** | **Bộ Dữ liệu Sạch & Cách ly (Zero-Deletion)** | `clean.csv` (`47,720` dòng), `quarantine.csv` (`280` dòng), `duplicates.csv` (`480` dòng), `clean_enriched.csv` | Chứng minh trực tiếp tổng `47,720 + 280 + 480 = 48,480`; mở `quarantine.csv` xem cột truy vết `source_file`, `source_row`, `reason`. |
| **3** | **Báo cáo EDA & Bộ 4 Biểu đồ** | `eda_summary_stats.csv`, `correlation_analysis.json`, `eda_1..4_*.png`, `hypothesis_matrix.md` | Giải trình `ddof=1`, tương quan `wait_minutes` vs `event_score_mean` và giới hạn mẫu tự nguyện `12,600/48,000` đơn. |
| **4** | **Báo cáo KPI & Chẩn đoán Q3 vs Q4** | `kpi_overall_summary.json`, `kpi_target_achievement.csv`, `kpi_promo_dilution_matrix.csv`, `moc_sang_diagnostic_report.md` | Trình bày 5 KPI chung + `Promo_Dilution_Ratio` theo kênh & quý, chỉ rõ nút thắt kênh `Giao_Tan_Noi` ở Q4. |
| **5** | **Bộ Kiểm thử QA & Lũy đẳng Replay** | `tests/test_suite_8_cases.py`, `qa_test_report.json`, `idempotency_audit.json` | Chạy `pytest` live đạt `8/8 PASS`; chạy lại `replay_batch.csv` chứng minh lần 1 thêm `50` bản ghi mới, lần 2 thêm `0` bản ghi. |
| **6** | **Hệ thống Web App Trực tuyến** | `backend/` (`FastAPI` API Server) & `frontend/` (`Next.js` Dashboard) | Mở trình duyệt Demo giao diện tương tác, lọc theo Quý/Kênh/Vùng, theo dõi bảng HITL Gates & đối chiếu 1:1 với KPI CSV. |
