# Bài Giữa Kỳ DA301 — Đề 02: Chuỗi Cà Phê Mộc Sáng

Thư mục này tổng hợp toàn bộ hồ sơ, mã nguồn Python, dữ liệu thô, kết quả xử lý, báo cáo phân tích và ứng dụng Web triển khai hoàn chỉnh cho **Bài giữa kỳ DA301 (Đề 02)**.

## Cấu trúc thư mục

- [`BAI_GIUA_KY_DA301_TOAN_BO.html`](./BAI_GIUA_KY_DA301_TOAN_BO.html): **Trang Web URL tổng hợp 100% nội dung bài làm** (mở trực tiếp bằng trình duyệt không cần server: gồm Task 1 → Task 5, Dàn ý 10 Slides, 04 Biểu đồ PNG nhúng sẵn, Bảng 6 KPI & PVM, Nhật ký chạy có Timestamp, Dấu vết HITL Gates, Đặc tả & Mã nguồn 4 Skills, và Link tới tất cả tệp).
- [`Mo_Toan_Bo_Bai_Giua_Ky.url`](./Mo_Toan_Bo_Bai_Giua_Ky.url) & [`Mo_Web_App_Localhost.url`](./Mo_Web_App_Localhost.url): File lối tắt Windows `.url` để mở nhanh Trang tổng hợp bài làm hoặc Web App (`http://127.0.0.1:8000`) trong trình duyệt.
- [`CHAY_BAI_GIUA_KY.bat`](./CHAY_BAI_GIUA_KY.bat): File chạy 1-click trên Windows (nhấp đúp để chạy toàn bộ 4 Skills + xuất log timestamped + QA 8/8 và tự động bật Web App tại `http://127.0.0.1:8000`).
- [`Task1_Agent_Architecture_and_Skills.md`](./Task1_Agent_Architecture_and_Skills.md): Thiết kế kiến trúc End-to-End, sơ đồ Mermaid `graph TD`, 03 chốt kiểm tra HITL Gates và đặc tả 4 Skills.
- [`run_pipeline.py`](./run_pipeline.py): Script điều phối toàn trình (`Skill 1` → `Gate 1` → `Skill 2` → `Skill 3` → `Gate 2 & 3` → `Skill 4`), hỗ trợ `--interactive` để xác nhận trực tiếp từng HITL Gate và xuất log console có ISO timestamp.
- [`Du_lieu/De_02/`](./Du_lieu/De_02/): Bộ dữ liệu thô gốc (11 tệp: `source_A.csv`, `source_B.csv`, 6 bảng danh mục/sự kiện/chỉ tiêu, `replay_batch.csv`, `schema_mapping.json`, `DATA_DICTIONARY.md`).
- [`skills/`](./skills/): 4 Skills chuẩn hóa (`SKILL.md`) kèm 4 script Python thực thi tất định:
  - `skill_1_data_prep/`
  - `skill_2_eda_hypothesis/`
  - `skill_3_kpi_diagnostic/`
  - `skill_4_qa_testing_deploy/`
- [`output/`](./output/): Toàn bộ đầu ra đã chạy từ Deterministic Python Sandbox:
  - Dữ liệu đã xử lý: `clean.csv`, `quarantine.csv`, `duplicates.csv`
  - Bảng KPI & phân rã biến động: `kpi_summary.csv`, `kpi_monthly_targets.csv`, `variance_decomposition.csv`
  - Kiểm toán JSON: `data_prep_audit.json`, `eda_metrics.json`, `kpi_diagnostic_audit.json`, `qa_test_results.json`
  - Nhật ký chạy có timestamp & Dấu vết xác nhận HITL Gates: `logs/pipeline_console.log`, `logs/execution_transcript.jsonl`, `logs/hitl_gates_audit.json`, `HITL_Gates_Confirmation_Log.md`
  - 04 biểu đồ phân tích: `charts/chart1_revenue_distribution.png` → `chart4_wait_vs_score.png`
  - Bộ báo cáo nộp bài: `Task2_Data_Quality_Report.md`, `Task3_EDA_and_Hypotheses.md`, `Task4_KPI_and_Diagnostic_Report.md`, `Task5_Testing_and_QA_Evidence.md`, `Final_Executive_Report_and_Slides.md`
- [`moc_sang_analytics_agent/`](./moc_sang_analytics_agent/): Ứng dụng Web toàn trình (`FastAPI` + `Chart.js` + `vercel.json`) chạy thời gian thực, hỗ trợ tải lên CSV hoặc dùng mẫu `De_02` tích hợp sẵn, lưu dấu vết HITL Sign-off (`POST /api/hitl-signoff`), tải `pipeline_console.log` / `hitl_gates_trace.json`, deploy trực tiếp lên Vercel hoặc chạy cục bộ bằng `uvicorn api.index:app --reload --port 8000`.
