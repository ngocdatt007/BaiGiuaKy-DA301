# NHẬT KÝ XÁC NHẬN CHỐT KIỂM TRA HUMAN-IN-THE-LOOP (HITL GATES SIGN-OFF LOG)

- **Run ID:** `DA301_20261207_084751_a364cd`
- **Thời gian bắt đầu:** `2026-12-07T08:47:51.499+07:00`
- **Thời gian hoàn tất:** `2026-12-07T08:48:07.708+07:00` (Tổng thời gian: `16209.16 ms`)
- **Môi trường thực thi:** Python `3.12.8` · pandas `3.1.1` · numpy `2.5.5`
- **Tệp console log có timestamp:** [pipeline_console.log](./logs/pipeline_console.log)
- **Tệp transcript cấu trúc JSONL:** [execution_transcript.jsonl](./logs/execution_transcript.jsonl)
- **Tệp kiểm toán JSON HITL:** [hitl_gates_audit.json](./logs/hitl_gates_audit.json)

---

## 1. Bảng Tổng hợp Dấu vết Xác nhận 03 HITL Gates

| Gate | Tên Chốt Kiểm Tra | Vai trò Thẩm định | Thời điểm Xác nhận (`+07:00`) | Quyết định & Trạng thái | Chỉ số & Điều kiện Đã Đối soát |
|:---|:---|:---|:---|:---|:---|
| **HITL_GATE_1** | Data Integrity & Zero-Deletion Gate | Data Engineer (Zero-Deletion & Outlier Custodian) | `2026-12-07T08:47:54.427+07:00` | **APPROVED** (`APPROVED_VERIFIED_SANDBOX_CHECKSUM`) | `raw_rows=48480`, `clean_rows=47880`, `quarantine_rows=120`, `duplicates_rows=480`, `outliers_total_flagged=399`, `outliers_pty05_qty_ge_20=12`, `rescued_leading_space_units=161` |
| **HITL_GATE_2** | Pre-Join Anti-Fan-Out & Financial Reconciliation Gate | Analytics Architect (Join Integrity & Financial Control) | `2026-12-07T08:48:06.216+07:00` | **APPROVED** (`APPROVED_ZERO_FANOUT_RECONCILED`) | `pre_join_rows=47880`, `post_join_rows=47880`, `events_diff_net_rev=0.0`, `completed_net_revenue_vnd=3644528000.0`, `overall_target_achievement_pct=96.89`, `max_variance_reconciliation_err=0.0` |
| **HITL_GATE_3** | Executive Release Gate (Statistical & Financial Governance) | Business Analytics & Finance Lead | `2026-12-07T08:48:06.217+07:00` | **APPROVED** (`APPROVED_WITH_STATISTICAL_CAVEATS`) | `feedback_completed_orders=12600`, `feedback_coverage_pct_completed=28.0`, `spearman_rho=-0.7533`, `pearson_r=-0.8042`, `q3_to_q4_delta_net_rev_vnd=-171463800.0`, `overall_promo_dilution_ratio_pct=9.34` |

---

## 2. Chi tiết Cảnh báo & Kiểm định Từng Chốt (Audit Trail)

### HITL_GATE_1 — Data Integrity & Zero-Deletion Gate
- **Checked at:** `2026-12-07T08:47:54.427+07:00` | **Signed at:** `2026-12-07T08:47:54.427+07:00`
- **Assertions Passed (`5/5`):**
  - `zero_deletion_sum_eq_48480`: **PASS**
  - `clean_core_zero_nulls`: **PASS**
  - `canonical_3_sales_channels`: **PASS**
  - `pty05_valid_outliers_retained`: **PASS**
  - `unit_id_leading_whitespace_rescued`: **PASS**
- **Mandatory Caveats / Warnings Acknowledged:**
  - Quarantined 120 error rows with missing/invalid values preserved untouched (Zero-Deletion); preserved 98 PTY_05 corporate outliers.
- **Sign-off Decision:** `APPROVED_VERIFIED_SANDBOX_CHECKSUM` (Data Engineer (Zero-Deletion & Outlier Custodian))

### HITL_GATE_2 — Pre-Join Anti-Fan-Out & Financial Reconciliation Gate
- **Checked at:** `2026-12-07T08:48:06.216+07:00` | **Signed at:** `2026-12-07T08:48:06.216+07:00`
- **Assertions Passed (`5/5`):**
  - `events_join_zero_row_fanout`: **PASS**
  - `events_join_zero_net_revenue_diff`: **PASS**
  - `completed_net_revenue_exact`: **PASS**
  - `targets_72_cells_exact_match`: **PASS**
  - `variance_decomposition_zero_error`: **PASS**
- **Sign-off Decision:** `APPROVED_ZERO_FANOUT_RECONCILED` (Analytics Architect (Join Integrity & Financial Control))

### HITL_GATE_3 — Executive Release Gate (Statistical & Financial Governance)
- **Checked at:** `2026-12-07T08:48:06.216+07:00` | **Signed at:** `2026-12-07T08:48:06.217+07:00`
- **Assertions Passed (`4/4`):**
  - `correlation_vs_causation_guard_noted`: **PASS**
  - `voluntary_feedback_rate_disclosed`: **PASS**
  - `promo_dilution_escalation_verified`: **PASS**
  - `delta_q4_vs_q3_verified`: **PASS**
- **Mandatory Caveats / Warnings Acknowledged:**
  - Correlation != Causation: Spearman rho = -0.7533 & Pearson r = -0.8042 require controlling confounders (channel mix, peak day_part, corporate PTY_05 batch wait times).
  - Voluntary Response Bias: only 12,600/45,000 (28.0%) COMPLETED orders have voluntary feedback in events.csv.
  - Financial Action Sign-off: Q4 Giao_Tan_Noi promo cap restructuring approved for controlled A/B experiment rather than abrupt removal.
- **Sign-off Decision:** `APPROVED_WITH_STATISTICAL_CAVEATS` (Business Analytics & Finance Lead)
