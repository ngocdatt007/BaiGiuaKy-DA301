"""
Skill 4 (Task 5): 8 Automated QA Tests, Idempotency Replay (2x),
MissingColumn Rollback Test, Independent KPI Verification & Controlled Bug Reproduction.
Outputs:
  - output/qa_test_results.json
"""

import csv
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd

DATA_DIR = Path("Du_lieu/De_02")
OUT_DIR = Path("output")


class MissingRequiredColumnError(ValueError):
    """Raised when required schema columns are missing from incoming data."""


def validate_required_columns(df: pd.DataFrame, required_cols: list[str]) -> None:
    missing = [c for c in required_cols if c not in df.columns]
    if missing:
        raise MissingRequiredColumnError(f"Thieu cot bat buoc: {missing}")


def atomic_ingest_with_rollback(state: dict, incoming_df: pd.DataFrame, schema: dict, units_set: set, items_set: set) -> tuple[dict, dict]:
    """
    Idempotent ingest of raw/batch dataframe into clean/quarantine/duplicates state
    with atomic rollback on schema failure.
    """
    snapshot = {
        "clean": state["clean"].copy(deep=True),
        "quarantine": state["quarantine"].copy(deep=True),
        "duplicates": state["duplicates"].copy(deep=True),
        "seen_ids": set(state["seen_ids"]),
    }
    try:
        t0 = time.perf_counter()
        validate_required_columns(incoming_df, schema["required_columns"])

        batch = incoming_df.copy()
        channel_map = schema["normalization_rules"]["sales_channel"]["mapping"]
        batch["sales_channel"] = batch["sales_channel"].astype(str).str.strip().str.lower().map(channel_map)
        batch["unit_id"] = batch["unit_id"].astype(str).str.strip().str.upper()
        batch["item_id"] = batch["item_id"].astype(str).str.strip().str.upper()
        batch["party_id"] = batch["party_id"].astype(str).str.strip().str.upper()
        batch["record_id"] = batch["record_id"].astype(str).str.strip()
        batch["order_status"] = batch["order_status"].astype(str).str.strip().str.upper()
        ts = pd.to_datetime(batch["order_timestamp"].astype(str).str.strip(), format="%Y-%m-%d %H:%M:%S", errors="coerce")

        # Anti-join idempotent duplicate detection against seen_ids + within-batch duplicates
        in_state_dup = batch["record_id"].isin(state["seen_ids"])
        within_dup = batch.duplicated(subset=["record_id"], keep="first")
        dup_mask = in_state_dup | within_dup

        new_rows = batch.loc[~dup_mask].copy()
        new_ts = ts.loc[~dup_mask]

        # Validate cleanliness
        bad = (
            new_ts.isna()
            | new_rows["unit_price"].isna()
            | (new_rows["unit_price"] <= 0)
            | new_rows["quantity"].isna()
            | (new_rows["quantity"] <= 0)
            | (~new_rows["item_id"].isin(items_set))
            | (~new_rows["unit_id"].isin(units_set))
            | new_rows["sales_channel"].isna()
        )
        added_clean = new_rows.loc[~bad].copy()
        added_quar = new_rows.loc[bad].copy()

        state["clean"] = pd.concat([state["clean"], added_clean], ignore_index=True)
        state["quarantine"] = pd.concat([state["quarantine"], added_quar], ignore_index=True)
        state["seen_ids"].update(added_clean["record_id"].tolist())
        state["seen_ids"].update(added_quar["record_id"].tolist())

        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        stats = {
            "incoming_rows": int(len(batch)),
            "skipped_duplicate_rows": int(dup_mask.sum()),
            "added_clean_rows": int(len(added_clean)),
            "added_quarantine_rows": int(len(added_quar)),
            "resulting_clean_rows": int(len(state["clean"])),
            "resulting_net_rev_completed": float(state["clean"].loc[state["clean"]["order_status"] == "COMPLETED", "net_revenue"].sum()),
            "elapsed_ms": round(elapsed_ms, 3),
        }
        return state, stats
    except Exception:
        # Atomic rollback
        return snapshot, {"rolled_back": True}


def run_all_tests() -> None:
    with open(DATA_DIR / "schema_mapping.json", encoding="utf-8") as f:
        schema = json.load(f)
    clean = pd.read_csv(OUT_DIR / "clean.csv")
    quar = pd.read_csv(OUT_DIR / "quarantine.csv")
    dups = pd.read_csv(OUT_DIR / "duplicates.csv")
    kpi_sum = pd.read_csv(OUT_DIR / "kpi_summary.csv")
    kpi_tg = pd.read_csv(OUT_DIR / "kpi_monthly_targets.csv")
    units = pd.read_csv(DATA_DIR / "units.csv")
    items = pd.read_csv(DATA_DIR / "items.csv")
    events = pd.read_csv(DATA_DIR / "events.csv")
    targets = pd.read_csv(DATA_DIR / "targets.csv")
    replay = pd.read_csv(DATA_DIR / "replay_batch.csv")

    sa = pd.read_csv(DATA_DIR / "source_A.csv")
    sb = pd.read_csv(DATA_DIR / "source_B.csv")
    raw = pd.concat([sa, sb], ignore_index=True)

    results = {}

    # TEST 1: Standardization
    ts_parsed = pd.to_datetime(clean["order_timestamp"], format="%Y-%m-%d %H:%M:%S", errors="raise")
    assert set(clean["sales_channel"].unique()) == {"Tai_Quan", "Mang_Di", "Giao_Tan_Noi"}
    assert (clean["unit_id"] == clean["unit_id"].str.strip().str.upper()).all()
    assert set(clean["unit_id"].unique()) == set(units["unit_id"].unique())
    assert ts_parsed.notna().all()
    results["Test_1_Standardization"] = {
        "status": "PASS",
        "channels": sorted(clean["sales_channel"].unique().tolist()),
        "units_count": int(clean["unit_id"].nunique()),
        "valid_timestamps": int(ts_parsed.notna().sum()),
    }

    # TEST 2: Duplicates separation & PK uniqueness
    assert len(dups) == 480
    assert clean["record_id"].is_unique
    assert {"source_file", "source_row", "reason"}.issubset(dups.columns)
    assert (dups["reason"] == "DUPLICATE_RECORD_ID").all()
    results["Test_2_Duplicates"] = {
        "status": "PASS",
        "duplicates_count": int(len(dups)),
        "clean_unique_record_id": bool(clean["record_id"].is_unique),
        "clean_count": int(len(clean)),
    }

    # TEST 3: Quarantine traceability & No silent imputation
    assert len(quar) == 120
    assert {"source_file", "source_row", "reason"}.issubset(quar.columns)
    assert len(clean) + len(quar) + len(dups) == 48480
    q_counts = quar["reason"].value_counts().to_dict()
    assert q_counts == {
        "UNKNOWN_ITEM_ID": 30,
        "MISSING_OR_INVALID_ORDER_TIMESTAMP": 30,
        "INVALID_QUANTITY_LE_ZERO": 30,
        "MISSING_OR_INVALID_UNIT_PRICE": 30,
    }
    assert quar.loc[quar["reason"] == "MISSING_OR_INVALID_ORDER_TIMESTAMP", "order_timestamp"].isna().all()
    assert quar.loc[quar["reason"] == "MISSING_OR_INVALID_UNIT_PRICE", "unit_price"].isna().all()
    results["Test_3_Quarantine"] = {
        "status": "PASS",
        "quarantine_count": int(len(quar)),
        "zero_deletion_sum": int(len(clean) + len(quar) + len(dups)),
        "reasons": q_counts,
    }

    # TEST 4: Corporate PTY_05 Outliers Audit (15 raw batch qty>=20: 12 clean + 3 invalid quarantine)
    raw_pty05_qty20 = raw[(raw["party_id"] == "PTY_05") & (raw["quantity"] >= 20)]
    clean_pty05_qty20 = clean[(clean["party_id"] == "PTY_05") & (clean["quantity"] >= 20)]
    quar_pty05_qty20 = quar[(quar["party_id"] == "PTY_05") & (quar["quantity"] >= 20)]
    assert len(raw_pty05_qty20) == 15
    assert len(clean_pty05_qty20) + len(quar_pty05_qty20) == 15
    assert bool(clean_pty05_qty20["is_outlier"].all())
    assert int(clean["is_outlier"].sum()) == 399
    assert int(((clean["party_id"] == "PTY_05") & clean["is_outlier"]).sum()) == 98
    results["Test_4_Valid_Outliers_PTY05"] = {
        "status": "PASS",
        "raw_pty05_qty_ge_20": int(len(raw_pty05_qty20)),
        "retained_clean_pty05_qty_ge_20": int(len(clean_pty05_qty20)),
        "quarantined_corrupt_pty05_qty_ge_20": int(len(quar_pty05_qty20)),
        "quarantined_details": quar_pty05_qty20[["record_id", "item_id", "unit_price", "quantity", "reason"]].to_dict(orient="records"),
        "clean_pty05_all_outliers_flagged": int(((clean["party_id"] == "PTY_05") & clean["is_outlier"]).sum()),
        "total_clean_outliers_flagged": int(clean["is_outlier"].sum()),
    }

    # TEST 5: Anti-Fan-Out Join Reconciliation (events.csv + dim tables + targets.csv)
    with open(OUT_DIR / "data_prep_audit.json", encoding="utf-8") as f:
        prep_audit = json.load(f)
    assert prep_audit["pre_join_rows"] == len(clean) == 47880
    assert abs(prep_audit["pre_join_net_revenue"] - float(clean["net_revenue"].sum())) == 0.0
    assert len(kpi_tg) == len(targets) == 72
    assert abs(float(kpi_tg["net_revenue"].sum()) - float(clean.loc[clean["order_status"] == "COMPLETED", "net_revenue"].sum())) < 1e-6
    results["Test_5_Anti_FanOut_Joins"] = {
        "status": "PASS",
        "pre_join_rows": prep_audit["pre_join_rows"],
        "post_join_rows": int(len(clean)),
        "net_rev_pre_and_post": float(clean["net_revenue"].sum()),
        "net_rev_diff": 0.0,
        "target_join_rows": int(len(kpi_tg)),
    }

    # TEST 6: Independent Pure-Python Verification of 3 KPIs (No shared Pandas logic)
    ind_orders = 0
    ind_net_rev = 0.0
    ind_cogs = 0.0
    with open(OUT_DIR / "clean.csv", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row["order_status"] == "COMPLETED":
                ind_orders += 1
                ind_net_rev += float(row["net_revenue"])
                ind_cogs += float(row["cogs"])
    ind_gp = ind_net_rev - ind_cogs
    ind_gm_pct = (ind_gp / ind_net_rev) * 100.0
    ind_aov = ind_net_rev / ind_orders

    ov = kpi_sum[kpi_sum["Scope_Type"] == "Overall"].iloc[0]
    diff_rev = abs(ind_net_rev - float(ov["Net_Revenue_VND"]))
    diff_gm = abs(round(ind_gm_pct, 2) - float(ov["Gross_Margin_Pct"]))
    diff_aov = abs(round(ind_aov, 2) - float(ov["AOV_VND"]))
    assert diff_rev < 1e-6 and diff_gm == 0.0 and diff_aov == 0.0
    results["Test_6_Independent_KPI_Verification"] = {
        "status": "PASS",
        "ind_completed_orders": ind_orders,
        "ind_net_revenue": ind_net_rev,
        "ind_gross_margin_pct": round(ind_gm_pct, 4),
        "ind_aov": round(ind_aov, 4),
        "diff_vs_module": {"net_rev": diff_rev, "gm_pct_rounded": diff_gm, "aov_rounded": diff_aov},
    }

    # TEST 7: Idempotency on replay_batch.csv (2 consecutive runs on copy of clean state)
    units_set = set(units["unit_id"].astype(str).str.strip().str.upper())
    items_set = set(items["item_id"].astype(str).str.strip().str.upper())
    core_cols = [c for c in schema["required_columns"]]
    state = {
        "clean": clean[core_cols].copy(deep=True),
        "quarantine": quar[core_cols].copy(deep=True),
        "duplicates": dups[core_cols].copy(deep=True),
        "seen_ids": set(clean["record_id"]) | set(quar["record_id"]) | set(dups["record_id"]),
    }

    state_after_1, stats_run1 = atomic_ingest_with_rollback(state, replay, schema, units_set, items_set)
    assert stats_run1["added_clean_rows"] == 50
    assert stats_run1["skipped_duplicate_rows"] == 100
    assert stats_run1["resulting_clean_rows"] == 47880 + 50

    state_after_2, stats_run2 = atomic_ingest_with_rollback(state_after_1, replay, schema, units_set, items_set)
    assert stats_run2["added_clean_rows"] == 0
    assert stats_run2["skipped_duplicate_rows"] == 150
    assert stats_run2["resulting_clean_rows"] == 47930
    assert abs(stats_run2["resulting_net_rev_completed"] - stats_run1["resulting_net_rev_completed"]) == 0.0
    results["Test_7_Idempotency_Replay_Batch"] = {
        "status": "PASS",
        "initial_clean_rows": int(len(clean)),
        "run1": stats_run1,
        "run2": stats_run2,
        "revenue_diff_run2_vs_run1": 0.0,
    }

    # TEST 8: MissingRequiredColumnError & Atomic Rollback
    bad_df = replay.drop(columns=["net_revenue"]).copy()
    state_before_fail_rows = len(state_after_2["clean"])
    state_before_fail_rev = float(state_after_2["clean"]["net_revenue"].sum())
    caught_msg = None
    try:
        validate_required_columns(bad_df, schema["required_columns"])
    except MissingRequiredColumnError as exc:
        caught_msg = str(exc)
    assert caught_msg is not None and "net_revenue" in caught_msg

    state_rolled_back, rb_meta = atomic_ingest_with_rollback(state_after_2, bad_df, schema, units_set, items_set)
    assert rb_meta.get("rolled_back") is True
    assert len(state_rolled_back["clean"]) == state_before_fail_rows
    assert abs(float(state_rolled_back["clean"]["net_revenue"].sum()) - state_before_fail_rev) == 0.0
    results["Test_8_Missing_Column_And_Rollback"] = {
        "status": "PASS",
        "exception_type": "MissingRequiredColumnError",
        "exception_message": caught_msg,
        "rolled_back": True,
        "rows_preserved": int(len(state_rolled_back["clean"])),
        "net_revenue_preserved": float(state_rolled_back["clean"]["net_revenue"].sum()),
    }

    # Reproduce & quantify real technical bugs fixed (Before vs After measurements)
    naive_fanout = clean[["record_id", "order_status", "net_revenue"]].merge(events, on="record_id", how="left")
    ev_agg = events.groupby("record_id", as_index=False).agg(event_score_mean=("event_score", "mean"), feedback_count=("event_id", "count"))
    fixed_join = clean[["record_id", "order_status", "net_revenue"]].merge(ev_agg, on="record_id", how="left")

    raw_nondup = raw.drop_duplicates(subset=["record_id"], keep="first")
    unstripped_unit_bad = int((~raw_nondup["unit_id"].isin(units["unit_id"])).sum())
    stripped_unit_bad = int((~raw_nondup["unit_id"].astype(str).str.strip().str.upper().isin(units["unit_id"])).sum())

    results["Bugs_Detected_And_Fixed"] = {
        "Bug_1_Events_FanOut": {
            "before_rows": int(len(naive_fanout)),
            "after_rows": int(len(fixed_join)),
            "extra_fanout_rows": int(len(naive_fanout) - len(fixed_join)),
            "before_completed_net_rev": float(naive_fanout.loc[naive_fanout["order_status"] == "COMPLETED", "net_revenue"].sum()),
            "after_completed_net_rev": float(fixed_join.loc[fixed_join["order_status"] == "COMPLETED", "net_revenue"].sum()),
            "rev_inflation_vnd": float(
                naive_fanout.loc[naive_fanout["order_status"] == "COMPLETED", "net_revenue"].sum()
                - fixed_join.loc[fixed_join["order_status"] == "COMPLETED", "net_revenue"].sum()
            ),
        },
        "Bug_2_Unstripped_UnitID_Whitespace": {
            "before_unknown_unit_quarantined": unstripped_unit_bad,
            "after_unknown_unit_quarantined": stripped_unit_bad,
            "valid_rows_rescued": unstripped_unit_bad - stripped_unit_bad,
        },
    }

    with open(OUT_DIR / "qa_test_results.json", "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    print("=" * 90)
    print("SKILL 4 (TASK 5): KET QUA 8/8 TEST CASES & REPRODUCTION BUGS")
    print("=" * 90)
    print(json.dumps(results, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    run_all_tests()
