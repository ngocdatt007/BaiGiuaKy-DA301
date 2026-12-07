"""
Skill 1: Data Preparation, Zero-Deletion Cleaning & Fan-Out-Safe Enrichment
Executes Task 2 for Chuoi Ca Phe Moc Sang (De 02 - DA301) 100% deterministically.
Outputs:
  - output/clean.csv
  - output/quarantine.csv
  - output/duplicates.csv
  - output/data_prep_audit.json
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd

pd.set_option("display.max_columns", None)
pd.set_option("display.width", 1000)

DATA_DIR = Path("Du_lieu/De_02")
OUT_DIR = Path("output")
OUT_DIR.mkdir(parents=True, exist_ok=True)


def main() -> None:
    print("=" * 90)
    print("SKILL 1 (TASK 2): DATA PREP, ZERO-DELETION & ANTI-FAN-OUT JOIN")
    print("=" * 90)

    # 1. Load metadata & specs
    with open(DATA_DIR / "schema_mapping.json", encoding="utf-8") as f:
        schema = json.load(f)
    _dict_text = (DATA_DIR / "DATA_DICTIONARY.md").read_text(encoding="utf-8")
    assert "Zero-Deletion" in _dict_text

    required_cols = schema["required_columns"]
    expected_raw_rows = int(schema["expected_total_raw_rows"])
    channel_map = schema["normalization_rules"]["sales_channel"]["mapping"]

    # Load raw sources with 1-indexed source_row lineage
    src_frames = []
    for src_name in schema["raw_sources"]:
        df_part = pd.read_csv(DATA_DIR / src_name)
        df_part["source_file"] = src_name
        df_part["source_row"] = np.arange(1, len(df_part) + 1, dtype=np.int64)
        src_frames.append(df_part)

    raw = pd.concat(src_frames, ignore_index=True)

    # Load dimension & event tables
    units = pd.read_csv(DATA_DIR / "units.csv")
    items = pd.read_csv(DATA_DIR / "items.csv")
    parties = pd.read_csv(DATA_DIR / "parties.csv")
    context = pd.read_csv(DATA_DIR / "context.csv")
    events = pd.read_csv(DATA_DIR / "events.csv")

    # HITL GATE 1A: Input Schema & Raw Row Control Check
    missing_cols = [c for c in required_cols if c not in raw.columns]
    assert not missing_cols, f"HITL GATE 1 STOP - Missing required columns: {missing_cols}"
    assert len(raw) == expected_raw_rows, f"HITL GATE 1 STOP - Expected {expected_raw_rows}, got {len(raw)}"
    print(f"[Gate 1A Pre-check] Raw inputs loaded: {len(raw):,} rows x {len(required_cols)} required cols (EXACT {expected_raw_rows:,})")

    # Snapshot BEFORE-normalization quality metrics
    raw_nulls_by_col = {col: int(raw[col].isna().sum()) for col in required_cols if raw[col].isna().sum() > 0}
    raw_channel_unique = sorted(raw["sales_channel"].dropna().astype(str).unique().tolist())
    raw_unit_unique_count = int(raw["unit_id"].dropna().astype(str).nunique())
    raw_leading_space_units = int((raw["unit_id"].astype(str) != raw["unit_id"].astype(str).str.strip()).sum())
    raw_dirty_channels = int((raw["sales_channel"].astype(str) != raw["sales_channel"].astype(str).str.strip()).sum())

    # 2. Standardization BEFORE FK validation (Zero silent imputation of missing values)
    work = raw.copy()
    work["sales_channel_raw"] = work["sales_channel"]
    work["unit_id_raw"] = work["unit_id"]

    # Normalize sales_channel (strip + lowercase -> canonical mapping)
    ch_norm = work["sales_channel"].astype(str).str.strip().str.lower()
    work["sales_channel"] = ch_norm.map(channel_map)

    # Normalize unit_id (strip whitespace, uppercase)
    work["unit_id"] = work["unit_id"].where(work["unit_id"].isna(), work["unit_id"].astype(str).str.strip().str.upper())
    work["item_id"] = work["item_id"].where(work["item_id"].isna(), work["item_id"].astype(str).str.strip().str.upper())
    work["party_id"] = work["party_id"].where(work["party_id"].isna(), work["party_id"].astype(str).str.strip().str.upper())
    work["context_id"] = work["context_id"].where(work["context_id"].isna(), work["context_id"].astype(str).str.strip().str.upper())
    work["record_id"] = work["record_id"].astype(str).str.strip()
    work["order_status"] = work["order_status"].astype(str).str.strip().str.upper()

    # Parse order_timestamp strictly to YYYY-MM-DD HH:MM:SS (keep invalid/missing as NaT without fabricating)
    ts_parsed = pd.to_datetime(work["order_timestamp"].astype(str).str.strip(), format="%Y-%m-%d %H:%M:%S", errors="coerce")
    work.loc[work["order_timestamp"].isna(), :] = work.loc[work["order_timestamp"].isna(), :]

    # 3. Split duplicates (keep first occurrence of record_id)
    dup_mask = work.duplicated(subset=["record_id"], keep="first")
    duplicates_df = work.loc[dup_mask].drop(columns=["sales_channel_raw", "unit_id_raw"]).copy()
    duplicates_df["reason"] = "DUPLICATE_RECORD_ID"

    non_dup = work.loc[~dup_mask].copy()
    ts_non_dup = ts_parsed.loc[~dup_mask]

    # 4. Quarantine validation checks (Zero-Deletion; no imputation)
    valid_units = set(units["unit_id"].astype(str).str.strip().str.upper())
    valid_items = set(items["item_id"].astype(str).str.strip().str.upper())

    r_ts = ts_non_dup.isna()
    r_price = non_dup["unit_price"].isna() | (non_dup["unit_price"] <= 0)
    r_qty = non_dup["quantity"].isna() | (non_dup["quantity"] <= 0)
    r_item = ~non_dup["item_id"].isin(valid_items)
    r_unit = ~non_dup["unit_id"].isin(valid_units)
    r_chan = non_dup["sales_channel"].isna()

    reason_lists = []
    for idx in non_dup.index:
        reasons = []
        if r_ts.loc[idx]:
            reasons.append("MISSING_OR_INVALID_ORDER_TIMESTAMP")
        if r_price.loc[idx]:
            reasons.append("MISSING_OR_INVALID_UNIT_PRICE")
        if r_qty.loc[idx]:
            reasons.append("INVALID_QUANTITY_LE_ZERO")
        if r_item.loc[idx]:
            reasons.append("UNKNOWN_ITEM_ID")
        if r_unit.loc[idx]:
            reasons.append("UNKNOWN_UNIT_ID")
        if r_chan.loc[idx]:
            reasons.append("INVALID_SALES_CHANNEL")
        reason_lists.append(";".join(reasons))

    q_series = pd.Series(reason_lists, index=non_dup.index)
    quarantine_mask = q_series != ""

    quarantine_df = non_dup.loc[quarantine_mask].drop(columns=["sales_channel_raw", "unit_id_raw"]).copy()
    quarantine_df["reason"] = q_series.loc[quarantine_mask].values

    clean_raw = non_dup.loc[~quarantine_mask].drop(columns=["sales_channel_raw", "unit_id_raw"]).copy()
    clean_raw["order_timestamp"] = ts_non_dup.loc[~quarantine_mask].dt.strftime("%Y-%m-%d %H:%M:%S")

    # Retain corporate/valid outliers with flag is_outlier = True
    clean_raw["is_outlier"] = (clean_raw["quantity"] >= 20) | (clean_raw["wait_minutes"] >= 35)

    # Export quarantine & duplicates with tracking columns clearly ordered
    track_cols = ["source_file", "source_row", "reason"]
    q_cols = [c for c in quarantine_df.columns if c not in track_cols] + track_cols
    d_cols = [c for c in duplicates_df.columns if c not in track_cols] + track_cols
    quarantine_df[q_cols].to_csv(OUT_DIR / "quarantine.csv", index=False, encoding="utf-8-sig")
    duplicates_df[d_cols].to_csv(OUT_DIR / "duplicates.csv", index=False, encoding="utf-8-sig")

    # HITL GATE 1: Zero-Deletion Accounting Assertion
    total_reconciled = len(clean_raw) + len(quarantine_df) + len(duplicates_df)
    assert total_reconciled == expected_raw_rows, (
        f"HITL GATE 1 STOP - Accounting mismatch: {total_reconciled} != {expected_raw_rows}"
    )
    assert clean_raw["order_timestamp"].isna().sum() == 0
    assert clean_raw["unit_price"].isna().sum() == 0
    assert clean_raw["net_revenue"].isna().sum() == 0
    assert set(clean_raw["sales_channel"].unique()) == {"Tai_Quan", "Mang_Di", "Giao_Tan_Noi"}
    assert set(clean_raw["unit_id"].unique()).issubset(valid_units)

    print(f"[HITL GATE 1 PASSED] {expected_raw_rows:,} == {len(clean_raw):,} (clean_raw) + {len(quarantine_df):,} (quarantine) + {len(duplicates_df):,} (duplicates)")

    # Record pre-join control totals
    pre_rows = len(clean_raw)
    pre_net_rev = float(clean_raw["net_revenue"].sum())
    pre_gross_rev = float(clean_raw["gross_revenue"].sum())
    pre_disc = float(clean_raw["discount_amount"].sum())
    pre_cogs = float(clean_raw["cogs"].sum())
    pre_completed_rows = int((clean_raw["order_status"] == "COMPLETED").sum())
    pre_completed_net_rev = float(clean_raw.loc[clean_raw["order_status"] == "COMPLETED", "net_revenue"].sum())

    # 5. Anti-Fan-Out Pre-Aggregation of events.csv & Safe Left Joins
    events_agg = events.groupby("record_id", as_index=False).agg(
        event_score_mean=("event_score", "mean"),
        feedback_count=("event_id", "count"),
    )
    assert events_agg["record_id"].is_unique, "HITL GATE 2 STOP - events_agg record_id not unique!"

    items_renamed = items.rename(columns={"unit_price": "master_unit_price"})

    clean_enriched = (
        clean_raw
        .merge(units, on="unit_id", how="left", validate="many_to_one")
        .merge(items_renamed, on="item_id", how="left", validate="many_to_one")
        .merge(parties, on="party_id", how="left", validate="many_to_one")
        .merge(context, on="context_id", how="left", validate="many_to_one")
        .merge(events_agg, on="record_id", how="left", validate="one_to_one")
    )
    clean_enriched["feedback_count"] = clean_enriched["feedback_count"].fillna(0).astype(np.int64)

    # HITL GATE 2: Anti-Fan-Out & Financial Reconciliation Assertion
    post_rows = len(clean_enriched)
    post_net_rev = float(clean_enriched["net_revenue"].sum())
    post_gross_rev = float(clean_enriched["gross_revenue"].sum())
    post_disc = float(clean_enriched["discount_amount"].sum())
    post_cogs = float(clean_enriched["cogs"].sum())
    post_completed_rows = int((clean_enriched["order_status"] == "COMPLETED").sum())
    post_completed_net_rev = float(clean_enriched.loc[clean_enriched["order_status"] == "COMPLETED", "net_revenue"].sum())

    assert post_rows == pre_rows, f"HITL GATE 2 STOP - Fan-out detected: {post_rows} != {pre_rows}"
    assert abs(post_net_rev - pre_net_rev) == 0.0 or abs(post_net_rev - pre_net_rev) < 1e-6
    assert abs(post_gross_rev - pre_gross_rev) < 1e-6
    assert abs(post_cogs - pre_cogs) < 1e-6
    assert post_completed_rows == pre_completed_rows
    assert abs(post_completed_net_rev - pre_completed_net_rev) < 1e-6

    print(
        f"[HITL GATE 2 PASSED] Post-join rows={post_rows:,} (Diff={post_rows - pre_rows}), "
        f"Net Revenue Pre={pre_net_rev:,.2f} == Post={post_net_rev:,.2f} (Diff={abs(post_net_rev - pre_net_rev):.2e})"
    )

    # Save cleaned + enriched dataset to output/clean.csv
    clean_enriched.to_csv(OUT_DIR / "clean.csv", index=False, encoding="utf-8-sig")

    # Compute rich BEFORE / AFTER audit stats for Task2_Data_Quality_Report.md
    corp_outliers = int(((clean_enriched["party_id"] == "PTY_05") & clean_enriched["is_outlier"]).sum())
    qty_ge_20 = int((clean_enriched["quantity"] >= 20).sum())
    wait_ge_35 = int((clean_enriched["wait_minutes"] >= 35).sum())

    audit = {
        "raw_total_rows": int(len(raw)),
        "source_A_rows": int((raw["source_file"] == "source_A.csv").sum()),
        "source_B_rows": int((raw["source_file"] == "source_B.csv").sum()),
        "raw_nulls_by_col": raw_nulls_by_col,
        "raw_sales_channel_unique": raw_channel_unique,
        "raw_dirty_sales_channel_rows": raw_dirty_channels,
        "raw_unit_id_unique_count": raw_unit_unique_count,
        "raw_leading_space_unit_id_rows": raw_leading_space_units,
        "clean_rows": int(len(clean_enriched)),
        "quarantine_rows": int(len(quarantine_df)),
        "duplicates_rows": int(len(duplicates_df)),
        "zero_deletion_sum": int(total_reconciled),
        "quarantine_by_reason": quarantine_df["reason"].value_counts().to_dict(),
        "quarantine_by_source": quarantine_df["source_file"].value_counts().to_dict(),
        "duplicates_by_source": duplicates_df["source_file"].value_counts().to_dict(),
        "clean_nulls_core_16_cols": {col: int(clean_enriched[col].isna().sum()) for col in required_cols},
        "clean_sales_channel_unique": sorted(clean_enriched["sales_channel"].unique().tolist()),
        "clean_unit_id_unique_count": int(clean_enriched["unit_id"].nunique()),
        "clean_timestamp_min": str(clean_enriched["order_timestamp"].min()),
        "clean_timestamp_max": str(clean_enriched["order_timestamp"].max()),
        "outliers_total_flagged": int(clean_enriched["is_outlier"].sum()),
        "outliers_pty05_corporate": corp_outliers,
        "outliers_qty_ge_20": qty_ge_20,
        "outliers_wait_ge_35": wait_ge_35,
        "order_status_counts": clean_enriched["order_status"].value_counts().to_dict(),
        "events_raw_rows": int(len(events)),
        "events_unique_record_ids": int(len(events_agg)),
        "events_max_per_record": int(events.groupby("record_id").size().max()),
        "clean_rows_with_feedback": int((clean_enriched["feedback_count"] > 0).sum()),
        "clean_feedback_pct": round(float((clean_enriched["feedback_count"] > 0).mean() * 100), 2),
        "pre_join_rows": pre_rows,
        "post_join_rows": post_rows,
        "pre_join_net_revenue": pre_net_rev,
        "post_join_net_revenue": post_net_rev,
        "diff_net_revenue": abs(post_net_rev - pre_net_rev),
        "pre_join_gross_revenue": pre_gross_rev,
        "post_join_gross_revenue": post_gross_rev,
        "pre_join_discount": pre_disc,
        "post_join_discount": post_disc,
        "pre_join_cogs": pre_cogs,
        "post_join_cogs": post_cogs,
        "completed_rows": post_completed_rows,
        "completed_net_revenue": post_completed_net_rev,
        "completed_cogs": float(clean_enriched.loc[clean_enriched["order_status"] == "COMPLETED", "cogs"].sum()),
        "clean_enriched_cols": list(clean_enriched.columns),
    }

    with open(OUT_DIR / "data_prep_audit.json", "w", encoding="utf-8") as f:
        json.dump(audit, f, ensure_ascii=False, indent=2)

    print("\n--- TONG KET AUDIT ---")
    for k in [
        "raw_total_rows", "clean_rows", "quarantine_rows", "duplicates_rows", "zero_deletion_sum",
        "quarantine_by_reason", "quarantine_by_source", "duplicates_by_source",
        "outliers_total_flagged", "outliers_pty05_corporate", "outliers_qty_ge_20", "outliers_wait_ge_35",
        "order_status_counts", "clean_rows_with_feedback", "clean_feedback_pct",
        "pre_join_net_revenue", "post_join_net_revenue", "diff_net_revenue",
        "completed_rows", "completed_net_revenue"
    ]:
        print(f"  {k}: {audit[k]}")
    print(f"Output columns ({len(clean_enriched.columns)}): {list(clean_enriched.columns)}")


if __name__ == "__main__":
    main()
