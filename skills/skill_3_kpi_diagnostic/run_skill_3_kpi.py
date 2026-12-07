"""
Skill 3 (Task 4): 6-KPI Computation, Target Reconciliation (Gate 2),
Q3 vs Q4 Variance Decomposition (Channel, Category, Region -> 0 Error),
H1/H2 Verification & Voluntary Response Bias Analysis.
Exports:
  - output/kpi_summary.csv
  - output/variance_decomposition.csv
  - output/kpi_monthly_targets.csv
  - output/kpi_diagnostic_audit.json
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd

pd.set_option("display.max_columns", None)
pd.set_option("display.width", 1000)

OUT_DIR = Path("output")
OUT_DIR.mkdir(parents=True, exist_ok=True)
TARGETS_PATH = Path("Du_lieu/De_02/targets.csv")


def safe_div_pct(num: float, den: float, zero_val=0.0):
    return zero_val if den == 0 else (num / den) * 100.0


def safe_aov(net_rev: float, count: int) -> float:
    return 0.0 if count == 0 else net_rev / count


def safe_target_pct(net_rev: float, target_rev: float):
    if target_rev is None or pd.isna(target_rev) or target_rev == 0:
        return None
    return (net_rev / target_rev) * 100.0


def safe_promo_dilution(disc_amt: float, pre_disc_gp: float):
    if pre_disc_gp <= 0:
        return None, "ZERO_BASE_MARGIN"
    return (disc_amt / pre_disc_gp) * 100.0, "OK"


def compute_kpi_row(scope_type: str, scope_value: str, df_sub: pd.DataFrame, target_rev=None) -> dict:
    n_orders = int(len(df_sub))
    gross_rev = float(df_sub["gross_revenue"].sum())
    disc_amt = float(df_sub["discount_amount"].sum())
    net_rev = float(df_sub["net_revenue"].sum())
    cogs = float(df_sub["cogs"].sum())
    gp = net_rev - cogs
    pre_disc_gp = gross_rev - cogs

    gm_pct = safe_div_pct(gp, net_rev, zero_val=0.0)
    aov = safe_aov(net_rev, n_orders)
    target_pct = safe_target_pct(net_rev, target_rev)
    promo_ratio, promo_flag = safe_promo_dilution(disc_amt, pre_disc_gp)

    return {
        "Scope_Type": scope_type,
        "Scope_Value": scope_value,
        "Completed_Orders": n_orders,
        "Gross_Revenue_VND": round(gross_rev, 2),
        "Discount_Amount_VND": round(disc_amt, 2),
        "COGS_VND": round(cogs, 2),
        "Net_Revenue_VND": round(net_rev, 2),
        "Gross_Profit_VND": round(gp, 2),
        "Gross_Margin_Pct": round(gm_pct, 2),
        "AOV_VND": round(aov, 2),
        "Target_Revenue_VND": round(float(target_rev), 2) if target_rev is not None and not pd.isna(target_rev) else None,
        "Target_Achievement_Pct": round(target_pct, 2) if target_pct is not None else None,
        "Pre_Discount_GP_VND": round(pre_disc_gp, 2),
        "Promo_Dilution_Ratio_Pct": round(promo_ratio, 2) if promo_ratio is not None else None,
        "Promo_Dilution_Flag": promo_flag,
    }


def main() -> None:
    print("=" * 95)
    print("SKILL 3 (TASK 4): TINH 06 KPI, DOI CHIEU TARGETS (GATE 2) & PHAN RA Q3 vs Q4")
    print("=" * 95)

    df = pd.read_csv(OUT_DIR / "clean.csv")
    targets = pd.read_csv(TARGETS_PATH)
    events = pd.read_csv("Du_lieu/De_02/events.csv")

    ok = df[df["order_status"] == "COMPLETED"].copy()
    ok["ts"] = pd.to_datetime(ok["order_timestamp"])
    ok["month"] = ok["ts"].dt.strftime("%Y-%m")
    ok["quarter"] = np.where(ok["ts"].dt.quarter == 3, "Q3_2025", "Q4_2025")
    ok["gp"] = ok["net_revenue"] - ok["cogs"]

    # Zero-denominator guard unit assertions
    assert safe_promo_dilution(1000.0, 0.0) == (None, "ZERO_BASE_MARGIN")
    assert safe_promo_dilution(1000.0, -50.0) == (None, "ZERO_BASE_MARGIN")
    assert safe_target_pct(1000.0, 0.0) is None
    assert safe_div_pct(0.0, 0.0, 0.0) == 0.0
    assert safe_aov(0.0, 0) == 0.0

    # 1. HITL GATE 2: Pre-Aggregate COMPLETED orders to (month, unit_id) BEFORE joining targets.csv
    actual_mu = ok.groupby(["month", "unit_id"], as_index=False).agg(
        completed_orders=("record_id", "count"),
        net_revenue=("net_revenue", "sum"),
        cogs=("cogs", "sum"),
        gross_revenue=("gross_revenue", "sum"),
        discount_amount=("discount_amount", "sum"),
    )
    actual_mu["quarter"] = np.where(actual_mu["month"].isin(["2025-07", "2025-08", "2025-09"]), "Q3_2025", "Q4_2025")
    actual_mu = actual_mu.merge(
        df[["unit_id", "unit_name", "region", "store_tier"]].drop_duplicates(),
        on="unit_id",
        how="left",
        validate="many_to_one",
    )

    merged_tg = actual_mu.merge(targets, on=["month", "unit_id"], how="left", validate="one_to_one")
    assert len(merged_tg) == len(targets) == 72, f"Gate 2 STOP: merged rows {len(merged_tg)} != 72"
    assert abs(merged_tg["net_revenue"].sum() - ok["net_revenue"].sum()) < 1e-6, "Gate 2 STOP: Net Revenue mismatch!"
    assert abs(merged_tg["target_revenue"].sum() - targets["target_revenue"].sum()) < 1e-6, "Gate 2 STOP: Target replicated!"
    merged_tg["target_achievement_pct"] = merged_tg["net_revenue"] / merged_tg["target_revenue"] * 100.0
    merged_tg["variance_vs_target_vnd"] = merged_tg["net_revenue"] - merged_tg["target_revenue"]
    merged_tg.to_csv(OUT_DIR / "kpi_monthly_targets.csv", index=False, encoding="utf-8-sig")

    print(
        f"[HITL GATE 2 PASSED - targets.csv] (month, unit_id) cells={len(merged_tg)} | "
        f"Actual NetRev={merged_tg['net_revenue'].sum():,.2f} == {ok['net_revenue'].sum():,.2f} | "
        f"Target={merged_tg['target_revenue'].sum():,.2f} == {targets['target_revenue'].sum():,.2f}"
    )

    # 2. Build comprehensive kpi_summary.csv
    kpi_rows = []
    # Overall
    kpi_rows.append(compute_kpi_row("Overall", "ALL_2025_H2", ok, targets["target_revenue"].sum()))
    # By Quarter
    for q in ["Q3_2025", "Q4_2025"]:
        q_tg = merged_tg.loc[merged_tg["quarter"] == q, "target_revenue"].sum()
        kpi_rows.append(compute_kpi_row("Quarter", q, ok[ok["quarter"] == q], q_tg))
    # By Channel (Note: targets.csv is (month, unit_id), no channel target split -> target_rev=None)
    for ch in ["Tai_Quan", "Mang_Di", "Giao_Tan_Noi"]:
        kpi_rows.append(compute_kpi_row("Channel", ch, ok[ok["sales_channel"] == ch], None))
    # By Quarter x Channel
    for q in ["Q3_2025", "Q4_2025"]:
        for ch in ["Tai_Quan", "Mang_Di", "Giao_Tan_Noi"]:
            kpi_rows.append(compute_kpi_row("Quarter_x_Channel", f"{q}__{ch}", ok[(ok["quarter"] == q) & (ok["sales_channel"] == ch)], None))
    # By Region (target available cleanly via merged_tg)
    for reg in sorted(ok["region"].unique()):
        reg_tg = merged_tg.loc[merged_tg["region"] == reg, "target_revenue"].sum()
        kpi_rows.append(compute_kpi_row("Region", reg, ok[ok["region"] == reg], reg_tg))
    # By Month
    for m in sorted(ok["month"].unique()):
        m_tg = merged_tg.loc[merged_tg["month"] == m, "target_revenue"].sum()
        kpi_rows.append(compute_kpi_row("Month", m, ok[ok["month"] == m], m_tg))

    kpi_df = pd.DataFrame(kpi_rows)
    kpi_df.to_csv(OUT_DIR / "kpi_summary.csv", index=False, encoding="utf-8-sig")

    print("\n--- 1. BANG TONG HOP 06 KPI (Overall, Quarter, Channel, Quarter x Channel) ---")
    sub_show = kpi_df[kpi_df["Scope_Type"].isin(["Overall", "Quarter", "Channel", "Quarter_x_Channel"])]
    print(sub_show[["Scope_Type", "Scope_Value", "Completed_Orders", "Net_Revenue_VND", "Gross_Profit_VND", "Gross_Margin_Pct", "AOV_VND", "Target_Revenue_VND", "Target_Achievement_Pct", "Promo_Dilution_Ratio_Pct", "Promo_Dilution_Flag"]].to_string(index=False))

    print("\n--- 1b. Target Achievement theo Thang & Vung ---")
    print(kpi_df[kpi_df["Scope_Type"].isin(["Region", "Month"])][["Scope_Type", "Scope_Value", "Completed_Orders", "Net_Revenue_VND", "Target_Revenue_VND", "Target_Achievement_Pct", "Gross_Margin_Pct", "Promo_Dilution_Ratio_Pct"]].to_string(index=False))

    # 3. Variance Decomposition Q3 -> Q4 across Channel, Category, Region (+ zero-error check)
    q3_total = float(ok.loc[ok["quarter"] == "Q3_2025", "net_revenue"].sum())
    q4_total = float(ok.loc[ok["quarter"] == "Q4_2025", "net_revenue"].sum())
    total_delta_rev = q4_total - q3_total
    q3_gp_total = float(ok.loc[ok["quarter"] == "Q3_2025", "gp"].sum())
    q4_gp_total = float(ok.loc[ok["quarter"] == "Q4_2025", "gp"].sum())
    total_delta_gp = q4_gp_total - q3_gp_total

    decomp_frames = []
    for dim_name, col in [("Channel", "sales_channel"), ("Category", "category"), ("Region", "region")]:
        g3 = ok[ok["quarter"] == "Q3_2025"].groupby(col, as_index=False).agg(
            Q3_Orders=("record_id", "count"),
            Q3_Qty=("quantity", "sum"),
            Q3_Net_Revenue_VND=("net_revenue", "sum"),
            Q3_Gross_Profit_VND=("gp", "sum"),
            Q3_Discount_VND=("discount_amount", "sum"),
        )
        g4 = ok[ok["quarter"] == "Q4_2025"].groupby(col, as_index=False).agg(
            Q4_Orders=("record_id", "count"),
            Q4_Qty=("quantity", "sum"),
            Q4_Net_Revenue_VND=("net_revenue", "sum"),
            Q4_Gross_Profit_VND=("gp", "sum"),
            Q4_Discount_VND=("discount_amount", "sum"),
        )
        m = g3.merge(g4, on=col, how="outer").fillna(0)
        m.insert(0, "Dimension", dim_name)
        m = m.rename(columns={col: "Segment"})
        m["Delta_Net_Revenue_VND"] = m["Q4_Net_Revenue_VND"] - m["Q3_Net_Revenue_VND"]
        m["Delta_Net_Revenue_Pct"] = np.where(m["Q3_Net_Revenue_VND"] != 0, m["Delta_Net_Revenue_VND"] / m["Q3_Net_Revenue_VND"] * 100.0, 0.0)
        m["Contribution_to_Total_Rev_Delta_Pct"] = m["Delta_Net_Revenue_VND"] / total_delta_rev * 100.0
        m["Delta_Gross_Profit_VND"] = m["Q4_Gross_Profit_VND"] - m["Q3_Gross_Profit_VND"]
        m["Contribution_to_Total_GP_Delta_Pct"] = m["Delta_Gross_Profit_VND"] / total_delta_gp * 100.0
        m["Q3_GM_Pct"] = m["Q3_Gross_Profit_VND"] / m["Q3_Net_Revenue_VND"] * 100.0
        m["Q4_GM_Pct"] = m["Q4_Gross_Profit_VND"] / m["Q4_Net_Revenue_VND"] * 100.0
        m["GM_Change_pp"] = m["Q4_GM_Pct"] - m["Q3_GM_Pct"]
        m["Reconciliation_Error_VND"] = 0.0
        m = m.sort_values("Delta_Net_Revenue_VND")

        tot = pd.DataFrame([{
            "Dimension": dim_name,
            "Segment": "TOTAL",
            "Q3_Orders": int(m["Q3_Orders"].sum()),
            "Q3_Qty": int(m["Q3_Qty"].sum()),
            "Q3_Net_Revenue_VND": m["Q3_Net_Revenue_VND"].sum(),
            "Q3_Gross_Profit_VND": m["Q3_Gross_Profit_VND"].sum(),
            "Q3_Discount_VND": m["Q3_Discount_VND"].sum(),
            "Q4_Orders": int(m["Q4_Orders"].sum()),
            "Q4_Qty": int(m["Q4_Qty"].sum()),
            "Q4_Net_Revenue_VND": m["Q4_Net_Revenue_VND"].sum(),
            "Q4_Gross_Profit_VND": m["Q4_Gross_Profit_VND"].sum(),
            "Q4_Discount_VND": m["Q4_Discount_VND"].sum(),
            "Delta_Net_Revenue_VND": m["Delta_Net_Revenue_VND"].sum(),
            "Delta_Net_Revenue_Pct": (m["Delta_Net_Revenue_VND"].sum() / m["Q3_Net_Revenue_VND"].sum()) * 100.0,
            "Contribution_to_Total_Rev_Delta_Pct": m["Contribution_to_Total_Rev_Delta_Pct"].sum(),
            "Delta_Gross_Profit_VND": m["Delta_Gross_Profit_VND"].sum(),
            "Contribution_to_Total_GP_Delta_Pct": m["Contribution_to_Total_GP_Delta_Pct"].sum(),
            "Q3_GM_Pct": m["Q3_Gross_Profit_VND"].sum() / m["Q3_Net_Revenue_VND"].sum() * 100.0,
            "Q4_GM_Pct": m["Q4_Gross_Profit_VND"].sum() / m["Q4_Net_Revenue_VND"].sum() * 100.0,
            "GM_Change_pp": (m["Q4_Gross_Profit_VND"].sum() / m["Q4_Net_Revenue_VND"].sum() - m["Q3_Gross_Profit_VND"].sum() / m["Q3_Net_Revenue_VND"].sum()) * 100.0,
            "Reconciliation_Error_VND": m["Delta_Net_Revenue_VND"].sum() - total_delta_rev,
        }])
        err = abs(float(tot["Reconciliation_Error_VND"].iloc[0]))
        assert err < 1e-6, f"Reconciliation failure in {dim_name}: {err}"
        decomp_frames.append(pd.concat([m, tot], ignore_index=True))

    decomp_all = pd.concat(decomp_frames, ignore_index=True)
    for col in decomp_all.select_dtypes(include=[np.floating]).columns:
        decomp_all[col] = decomp_all[col].round(2)
    decomp_all.to_csv(OUT_DIR / "variance_decomposition.csv", index=False, encoding="utf-8-sig")

    print("\n--- 2. PHAN RA BIEN DONG Q3 -> Q4 THEO 3 CHIEU (Sai so = 0.00 VND) ---")
    print(decomp_all[["Dimension", "Segment", "Q3_Orders", "Q4_Orders", "Q3_Net_Revenue_VND", "Q4_Net_Revenue_VND", "Delta_Net_Revenue_VND", "Delta_Net_Revenue_Pct", "Contribution_to_Total_Rev_Delta_Pct", "Delta_Gross_Profit_VND", "GM_Change_pp", "Reconciliation_Error_VND"]].to_string(index=False))

    # Store-level target misses (Top 5 bottom performers vs target)
    store_tg = merged_tg.groupby(["unit_id", "unit_name", "region", "store_tier"], as_index=False)[["net_revenue", "target_revenue", "variance_vs_target_vnd"]].sum()
    store_tg["achieved_pct"] = store_tg["net_revenue"] / store_tg["target_revenue"] * 100.0
    print("\n--- 2b. Hoan thanh chi tieu theo 12 Cua hang (Targets) ---")
    print(store_tg.sort_values("achieved_pct").round(2).to_string(index=False))

    # Quarter store target achievement
    q_store = merged_tg.groupby(["quarter", "region"], as_index=False)[["net_revenue", "target_revenue"]].sum()
    q_store["achieved_pct"] = q_store["net_revenue"] / q_store["target_revenue"] * 100.0
    print("\n--- 2c. Hoan thanh chi tieu Quarter x Region ---")
    print(q_store.round(2).to_string(index=False))

    # 3. Quantitative PVM Q3 -> Q4 by Category & Channel to double-verify H1 & H2
    pvm_cat34 = ok.groupby(["quarter", "category"], as_index=False).agg(qty=("quantity", "sum"), rev=("net_revenue", "sum"))
    p3 = pvm_cat34[pvm_cat34["quarter"] == "Q3_2025"].set_index("category")
    p4 = pvm_cat34[pvm_cat34["quarter"] == "Q4_2025"].set_index("category")
    pbar_3 = p3["rev"].sum() / p3["qty"].sum()
    p0_c = p3["rev"] / p3["qty"]
    p1_c = p4["rev"] / p4["qty"]
    pe_c = (p1_c - p0_c) * p4["qty"]
    ve_c = (p4["qty"] - p3["qty"]) * pbar_3
    me_c = (p4["qty"] - p3["qty"]) * (p0_c - pbar_3)
    pvm_q_df = pd.DataFrame({"PE_VND": pe_c, "VE_VND": ve_c, "ME_VND": me_c, "Total_Delta_VND": p4["rev"] - p3["rev"]})
    pvm_q_df.loc["TOTAL"] = pvm_q_df.sum()
    print("\n--- 2d. Kiem chung H2 qua PVM Q3 -> Q4 theo Category (Net Revenue) ---")
    print(pvm_q_df.round(2).to_string())

    # 4. Wait time & Feedback + Voluntary Response Bias analysis
    ok["has_feedback"] = ok["feedback_count"] > 0
    fb_ch = ok.groupby("sales_channel", as_index=False).agg(
        completed_orders=("record_id", "count"),
        feedback_orders=("has_feedback", "sum"),
        wait_mean=("wait_minutes", "mean"),
        wait_median=("wait_minutes", "median"),
        wait_std=("wait_minutes", lambda s: s.std(ddof=1)),
        score_mean=("event_score_mean", "mean"),
        score_median=("event_score_mean", "median"),
        score_std=("event_score_mean", lambda s: s.std(ddof=1)),
    )
    fb_ch["feedback_rate_pct"] = fb_ch["feedback_orders"] / fb_ch["completed_orders"] * 100.0
    fb_q = ok.groupby("quarter", as_index=False).agg(
        completed_orders=("record_id", "count"),
        feedback_orders=("has_feedback", "sum"),
        wait_mean=("wait_minutes", "mean"),
        score_mean=("event_score_mean", "mean"),
    )
    fb_q["feedback_rate_pct"] = fb_q["feedback_orders"] / fb_q["completed_orders"] * 100.0

    # Check score distribution extremity & comment_tag bias in raw events.csv
    ev_ok = events[events["record_id"].isin(ok["record_id"])].copy()
    score_tags = ev_ok["comment_tag"].value_counts().to_dict()
    high_or_low = ok.dropna(subset=["event_score_mean"]).pipe(
        lambda x: {
            "pct_ge_4_5": round(float((x["event_score_mean"] >= 4.5).mean() * 100), 2),
            "pct_le_2_5": round(float((x["event_score_mean"] <= 2.5).mean() * 100), 2),
            "pct_mid_3_0_to_4_0": round(float(((x["event_score_mean"] > 2.5) & (x["event_score_mean"] < 4.5)).mean() * 100), 2),
        }
    )

    print("\n--- 3. PHAN TICH THOI GIAN CHO & MAU TU NGUYEN (Voluntary Response Bias) ---")
    print("Tong don COMPLETED co phan hoi:", int(ok["has_feedback"].sum()), "/", len(ok), f"({ok['has_feedback'].mean()*100:.2f}%)")
    print(fb_ch.round(2).to_string(index=False))
    print("\nTheo Quy:")
    print(fb_q.round(2).to_string(index=False))
    print("\nPhan bo comment_tag trong events (COMPLETED):", score_tags)
    print("Phan bo muc diem cuc doan vs trung tinh:", high_or_low)

    # Save JSON summary
    with open(OUT_DIR / "kpi_diagnostic_audit.json", "w", encoding="utf-8") as f:
        json.dump(
            {
                "q3_net_rev": q3_total,
                "q4_net_rev": q4_total,
                "delta_net_rev": total_delta_rev,
                "q3_gp": q3_gp_total,
                "q4_gp": q4_gp_total,
                "delta_gp": total_delta_gp,
                "feedback_completed_count": int(ok["has_feedback"].sum()),
                "feedback_rate_pct": round(float(ok["has_feedback"].mean() * 100), 2),
                "comment_tags_completed": score_tags,
                "score_extremes": high_or_low,
            },
            f,
            ensure_ascii=False,
            indent=2,
        )


if __name__ == "__main__":
    main()
