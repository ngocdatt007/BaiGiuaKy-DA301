"""
Skill 2 (Task 3): EDA, Statistical Profiling (ddof=1), 4 Diagnostic Charts,
Correlation Analysis (Spearman & Pearson), Outlier Audit & Business Hypotheses.
"""

import json
import os
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", str(Path("scratch/mpl_cache").resolve()))
Path(os.environ["MPLCONFIGDIR"]).mkdir(parents=True, exist_ok=True)

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

pd.set_option("display.max_columns", None)
pd.set_option("display.width", 1000)

OUT_DIR = Path("output")
CHART_DIR = OUT_DIR / "charts"
CHART_DIR.mkdir(parents=True, exist_ok=True)


def compute_descriptive_stats(ok: pd.DataFrame) -> dict:
    nr = ok["net_revenue"]
    desc = {
        "count": int(nr.count()),
        "mean": float(nr.mean()),
        "median": float(nr.median()),
        "std_ddof1": float(nr.std(ddof=1)),
        "min": float(nr.min()),
        "max": float(nr.max()),
        "p25": float(nr.quantile(0.25)),
        "p75": float(nr.quantile(0.75)),
        "iqr": float(nr.quantile(0.75) - nr.quantile(0.25)),
        "p95": float(nr.quantile(0.95)),
        "p99": float(nr.quantile(0.99)),
        "skewness": float(nr.skew()),
        "cv_pct": float(nr.std(ddof=1) / nr.mean() * 100.0),
    }
    return desc


def make_chart1(ok: pd.DataFrame, desc: dict) -> None:
    """Histogram + Boxplot of net_revenue marking Mean, Median, P25, P75."""
    nr = ok["net_revenue"].values
    fig, (ax_box, ax_hist) = plt.subplots(
        2, 1, figsize=(12.5, 7.6), gridspec_kw={"height_ratios": [1.0, 2.3]}
    )
    fig.patch.set_facecolor("white")

    # Top: Full-range horizontal Boxplot showing right-tail PTY_05 corporate outliers
    ax_box.boxplot(
        nr / 1000.0,
        orientation="horizontal",
        widths=0.55,
        patch_artist=True,
        boxprops=dict(facecolor="#D6EAF8", edgecolor="#1B4F72", linewidth=1.2),
        medianprops=dict(color="#117864", linewidth=2.2),
        whiskerprops=dict(color="#1B4F72", linewidth=1.1),
        capprops=dict(color="#1B4F72", linewidth=1.1),
        flierprops=dict(marker="o", markerfacecolor="#C0392B", markeredgecolor="none", markersize=3.5, alpha=0.45),
    )
    ax_box.axvline(desc["mean"] / 1000.0, color="#C0392B", linestyle="--", linewidth=1.8, label=f"Mean = {desc['mean']:,.0f} đ")
    ax_box.axvline(desc["median"] / 1000.0, color="#117864", linestyle="-", linewidth=1.8, label=f"Median = {desc['median']:,.0f} đ")
    ax_box.annotate(
        f"Đuôi phải (nhóm PTY_05)\nMax = {desc['max']:,.0f} VNĐ",
        xy=(desc["max"] / 1000.0, 1.0),
        xytext=(desc["max"] / 1000.0 - 700, 1.28),
        arrowprops=dict(arrowstyle="->", color="#922B21", lw=1.3),
        fontsize=9.2,
        fontweight="bold",
        color="#922B21",
        bbox=dict(boxstyle="round,pad=0.3", fc="#FDEDEC", ec="#C0392B", lw=0.8),
    )
    ax_box.set_yticks([])
    ax_box.set_xlim(0, 2800)
    ax_box.xaxis.set_major_formatter(matplotlib.ticker.StrMethodFormatter("{x:,.0f}"))
    ax_box.set_title("A. Toàn dải phân phối net_revenue (nghìn VNĐ) — Thể hiện lệch phải mạnh (Skew = 9.52)", fontsize=11.0, fontweight="bold", pad=8, color="#1B2631")
    ax_box.legend(loc="upper center", fontsize=9.0, ncol=2, frameon=True)
    ax_box.grid(axis="x", linestyle=":", alpha=0.6)
    ax_box.spines["top"].set_visible(False)
    ax_box.spines["right"].set_visible(False)
    ax_box.spines["left"].set_visible(False)

    # Bottom: Focused Histogram (<= 350k VND covering >99% core orders)
    core_k = nr[nr <= 350000] / 1000.0
    bins = np.linspace(20, 350, 34)
    ax_hist.hist(core_k, bins=bins, color="#2E86C1", alpha=0.78, edgecolor="#1B4F72", linewidth=0.7, zorder=3)

    markers = [
        (desc["p25"] / 1000.0, "#7D3C98", ":", f"P25 = {desc['p25']:,.0f} đ", 0.90),
        (desc["median"] / 1000.0, "#117864", "-", f"Median = {desc['median']:,.0f} đ", 0.80),
        (desc["mean"] / 1000.0, "#C0392B", "--", f"Mean = {desc['mean']:,.0f} đ", 0.70),
        (desc["p75"] / 1000.0, "#D35400", "-.", f"P75 = {desc['p75']:,.0f} đ", 0.60),
    ]
    y_top = ax_hist.get_ylim()[1]
    for xval, col, ls, lbl, yfrac in markers:
        ax_hist.axvline(xval, color=col, linestyle=ls, linewidth=2.1, zorder=4)
        ax_hist.text(
            xval + 4.5,
            y_top * yfrac,
            lbl,
            color=col,
            fontsize=9.3,
            fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.22", fc="white", ec=col, alpha=0.92),
            zorder=5,
        )

    tail_cnt = int((nr > 350000).sum())
    ax_hist.text(
        262,
        y_top * 0.35,
        f"Ngoài vùng zoom (>350k VNĐ):\n{tail_cnt} đơn ({tail_cnt/len(nr)*100:.2f}%)\nTối đa tới {desc['max']:,.0f} đ\nStd (ddof=1) = {desc['std_ddof1']:,.0f} đ",
        fontsize=8.9,
        bbox=dict(boxstyle="round,pad=0.35", fc="#F8F9F9", ec="#7F8C8D"),
    )
    ax_hist.set_xlim(15, 355)
    ax_hist.set_xlabel("Doanh thu thuần mỗi đơn hàng COMPLETED (nghìn VNĐ)", fontsize=10.2, fontweight="bold")
    ax_hist.set_ylabel("Số lượng đơn hàng", fontsize=10.2, fontweight="bold")
    ax_hist.set_title("B. Phân phối mật độ vùng cốt lõi (<= 350 nghìn VNĐ) với 4 mốc thống kê", fontsize=11.0, fontweight="bold", pad=8, color="#1B2631")
    ax_hist.yaxis.set_major_formatter(matplotlib.ticker.StrMethodFormatter("{x:,.0f}"))
    ax_hist.grid(axis="y", linestyle=":", alpha=0.6, zorder=0)
    ax_hist.spines["top"].set_visible(False)
    ax_hist.spines["right"].set_visible(False)

    fig.suptitle(f"MỘC SÁNG — PHÂN PHỐI NET_REVENUE ĐƠN COMPLETED (n = {desc['count']:,})", fontsize=13.2, fontweight="bold", color="#154360", y=0.98)
    plt.tight_layout(rect=[0.01, 0.01, 0.99, 0.94])
    fig.savefig(CHART_DIR / "chart1_revenue_distribution.png", dpi=300)
    plt.close(fig)


def make_chart2(monthly_ch: pd.DataFrame) -> None:
    """Monthly trend line charts for Net_Revenue and Gross_Profit by sales_channel."""
    months = sorted(monthly_ch["month"].unique())
    ch_styles = {
        "Tai_Quan": ("Tại quán (Tai_Quan)", "#1F618D", "o"),
        "Mang_Di": ("Mang đi (Mang_Di)", "#117864", "s"),
        "Giao_Tan_Noi": ("Giao tận nơi (Giao_Tan_Noi)", "#C0392B", "^"),
    }

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.8, 6.2))
    fig.patch.set_facecolor("white")

    for ch, (lbl, col, mk) in ch_styles.items():
        sub = monthly_ch[monthly_ch["sales_channel"] == ch].sort_values("month")
        ax1.plot(sub["month"], sub["net_rev_mil"], marker=mk, linewidth=2.3, markersize=7, color=col, label=lbl, zorder=4)
        ax2.plot(sub["month"], sub["gp_mil"], marker=mk, linewidth=2.3, markersize=7, color=col, label=lbl, zorder=4)
        for _, r in sub.iterrows():
            off1 = 10 if ch != "Giao_Tan_Noi" or r["month"] < "2025-10" else -15
            ax1.text(r["month"], r["net_rev_mil"] + (7 if r["month"] != "2025-11" or ch != "Giao_Tan_Noi" else 7), f"{r['net_rev_mil']:.1f}", ha="center", va="bottom", fontsize=8.0, color=col, fontweight="bold")
            ax2.text(r["month"], r["gp_mil"] + 5, f"{r['gp_mil']:.1f}", ha="center", va="bottom", fontsize=8.0, color=col, fontweight="bold")

    for ax, title, ylabel, ylim in [
        (ax1, "A. Xu hướng Doanh thu thuần theo tháng (triệu VNĐ)", "Doanh thu thuần (triệu VNĐ)", (105, 365)),
        (ax2, "B. Xu hướng Lợi nhuận gộp theo tháng (triệu VNĐ)", "Lợi nhuận gộp (triệu VNĐ)", (65, 255)),
    ]:
        ax.axvline(2.5, color="#555555", linestyle="--", linewidth=1.2, zorder=2)
        ax.text(1.0, ylim[1] - 14, "Quý III / 2025", ha="center", fontsize=9.5, fontweight="bold", color="#2C3E50", bbox=dict(fc="#EBF5FB", ec="#85C1E9", pad=3))
        ax.text(4.0, ylim[1] - 14, "Quý IV / 2025", ha="center", fontsize=9.5, fontweight="bold", color="#922B21", bbox=dict(fc="#FDEDEC", ec="#F1948A", pad=3))
        ax.set_ylim(ylim)
        ax.set_title(title, fontsize=11.0, fontweight="bold", pad=12, color="#1B2631")
        ax.set_xlabel("Tháng báo cáo", fontsize=10.0, fontweight="bold")
        ax.set_ylabel(ylabel, fontsize=10.0, fontweight="bold")
        ax.grid(axis="y", linestyle=":", alpha=0.6, zorder=0)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

    handles, labels_leg = ax1.get_legend_handles_labels()
    fig.legend(handles, labels_leg, loc="upper center", bbox_to_anchor=(0.5, 0.935), ncol=3, fontsize=9.2, frameon=True)
    fig.suptitle("MỘC SÁNG (COMPLETED) — DIỄN BIẾN DOANH THU THUẦN & LỢI NHUẬN GỘP Q3 → Q4/2025 THEO KÊNH", fontsize=13.0, fontweight="bold", color="#154360", y=0.98)
    plt.tight_layout(rect=[0.01, 0.01, 0.99, 0.88])
    fig.savefig(CHART_DIR / "chart2_monthly_trend.png", dpi=300)
    plt.close(fig)


def make_chart3(ch_df: pd.DataFrame) -> None:
    """Grouped bar chart comparing AOV (left axis), Gross Margin % and Avg Discount % (right axis)."""
    order = ["Tai_Quan", "Mang_Di", "Giao_Tan_Noi"]
    labels = ["Tại quán\n(Tai_Quan)", "Mang đi\n(Mang_Di)", "Giao tận nơi\n(Giao_Tan_Noi)"]
    sub = ch_df.set_index("sales_channel").loc[order].reset_index()

    x = np.arange(len(order))
    w = 0.25

    fig, ax_left = plt.subplots(figsize=(11.8, 6.4))
    fig.patch.set_facecolor("white")
    ax_right = ax_left.twinx()

    b_aov = ax_left.bar(x - w, sub["aov"] / 1000.0, width=w, color="#1F618D", edgecolor="#1B2631", linewidth=0.8, label="AOV (nghìn VNĐ - Trục trái)", zorder=3)
    b_gm = ax_right.bar(x, sub["gm_pct"], width=w, color="#117864", edgecolor="#1B2631", linewidth=0.8, label="Biên Lợi nhuận gộp % (Trục phải)", zorder=3)
    b_disc = ax_right.bar(x + w, sub["disc_pct_mean"], width=w, color="#E67E22", edgecolor="#1B2631", linewidth=0.8, label="Tỷ lệ giảm giá TB % (Trục phải)", zorder=3)

    for bar in b_aov:
        val = bar.get_height()
        ax_left.text(bar.get_x() + bar.get_width() / 2, val + 1.5, f"{val:,.1f}k", ha="center", va="bottom", fontsize=9.2, fontweight="bold", color="#154360")
    for bar in b_gm:
        val = bar.get_height()
        ax_right.text(bar.get_x() + bar.get_width() / 2, val + 1.4, f"{val:.2f}%", ha="center", va="bottom", fontsize=9.2, fontweight="bold", color="#0E6251")
    for bar in b_disc:
        val = bar.get_height()
        ax_right.text(bar.get_x() + bar.get_width() / 2, val + 1.4, f"{val:.2f}%", ha="center", va="bottom", fontsize=9.2, fontweight="bold", color="#A04000")

    ax_left.set_ylim(0, 112)
    ax_right.set_ylim(0, 86)
    ax_left.set_xticks(x)
    ax_left.set_xticklabels(labels, fontsize=10.2, fontweight="bold")
    ax_left.set_ylabel("AOV trung bình (nghìn VNĐ / đơn)", fontsize=10.2, fontweight="bold", color="#154360")
    ax_right.set_ylabel("Tỷ lệ phần trăm (%)", fontsize=10.2, fontweight="bold", color="#0E6251")
    ax_left.grid(axis="y", linestyle=":", alpha=0.5, zorder=0)
    ax_left.spines["top"].set_visible(False)
    ax_right.spines["top"].set_visible(False)

    h1, l1 = ax_left.get_legend_handles_labels()
    h2, l2 = ax_right.get_legend_handles_labels()
    ax_left.legend(h1 + h2, l1 + l2, loc="upper center", bbox_to_anchor=(0.5, 1.09), ncol=3, fontsize=8.8, frameon=True)

    gtn = sub.loc[sub["sales_channel"] == "Giao_Tan_Noi"].iloc[0]
    fig.suptitle("MỘC SÁNG (COMPLETED) — SO SÁNH AOV, BIÊN LỢI NHUẬN GỘP & GIẢM GIÁ THEO KÊNH", fontsize=12.8, fontweight="bold", color="#154360", y=0.98)
    fig.text(
        0.5,
        0.015,
        f"Giao_Tan_Noi chịu giảm giá TB cao nhất ({gtn['disc_pct_mean']:.2f}%), kéo AOV xuống {gtn['aov']/1000:.1f}k và biên gộp tụt về {gtn['gm_pct']:.2f}% so với ~67.1% ở hai kênh tại chỗ.",
        ha="center",
        fontsize=9.0,
        style="italic",
        color="#444444",
    )
    plt.tight_layout(rect=[0.01, 0.04, 0.99, 0.90])
    fig.savefig(CHART_DIR / "chart3_channel_comparison.png", dpi=300)
    plt.close(fig)


def make_chart4(ok: pd.DataFrame, corr_stats: dict) -> None:
    """Scatter + LOWESS/Binned mean & OLS trend for wait_minutes vs event_score_mean."""
    cdf = ok.dropna(subset=["wait_minutes", "event_score_mean"]).copy()
    fig, ax = plt.subplots(figsize=(12.2, 6.6))
    fig.patch.set_facecolor("white")

    ch_map = {
        "Tai_Quan": ("Tai_Quan", "#2E86C1"),
        "Mang_Di": ("Mang_Di", "#17A589"),
        "Giao_Tan_Noi": ("Giao_Tan_Noi", "#E67E22"),
    }
    for ch, (lbl, col) in ch_map.items():
        sub = cdf[cdf["sales_channel"] == ch]
        ax.scatter(sub["wait_minutes"], sub["event_score_mean"], s=11, alpha=0.22, color=col, edgecolors="none", label=f"{lbl} (n={len(sub):,})", zorder=2)

    # Highlight valid outliers wait >= 35
    out_pts = cdf[cdf["is_outlier"]]
    ax.scatter(out_pts["wait_minutes"], out_pts["event_score_mean"], s=28, alpha=0.85, facecolor="none", edgecolor="#922B21", linewidth=1.1, label=f"Outliers hợp lệ is_outlier=True (n={len(out_pts):,})", zorder=4)

    # Binned smoothed curve (LOWESS-like empirical profile)
    bins = np.linspace(cdf["wait_minutes"].min(), cdf["wait_minutes"].max(), 22)
    cdf["wbin"] = pd.cut(cdf["wait_minutes"], bins=bins, include_lowest=True)
    trend = cdf.groupby("wbin", observed=True)[["wait_minutes", "event_score_mean"]].mean().dropna()
    ax.plot(trend["wait_minutes"], trend["event_score_mean"], color="#111111", linewidth=2.6, marker="o", markersize=4.5, label="Đường xu hướng phi tuyến (Binned Mean)", zorder=5)

    # Linear OLS trendline
    slope, intercept = np.polyfit(cdf["wait_minutes"], cdf["event_score_mean"], 1)
    xs = np.linspace(cdf["wait_minutes"].min(), cdf["wait_minutes"].max(), 200)
    ax.plot(xs, slope * xs + intercept, color="#C0392B", linestyle="--", linewidth=2.0, label=f"Hồi quy tuyến tính OLS (slope={slope:.3f}/phút)", zorder=5)

    stat_box = (
        f"Cặp hợp lệ COMPLETED: n = {corr_stats['n_pairs']:,}\n"
        f"Spearman ρ = {corr_stats['spearman_rho']:.4f} (p = {corr_stats['spearman_p']:.2e})\n"
        f"Pearson r  = {corr_stats['pearson_r']:.4f} (p = {corr_stats['pearson_p']:.2e})\n"
        f"*Lưu ý: Tương quan ≠ Nhân quả (mẫu tự nguyện)"
    )
    ax.text(
        0.98,
        0.96,
        stat_box,
        transform=ax.transAxes,
        ha="right",
        va="top",
        fontsize=9.2,
        fontweight="bold",
        color="#1B2631",
        bbox=dict(boxstyle="round,pad=0.45", fc="#FDFEFE", ec="#34495E", alpha=0.95),
        zorder=6,
    )

    ax.set_ylim(0.8, 5.3)
    ax.set_xlabel("Thời gian chờ phục vụ / giao hàng (wait_minutes - phút)", fontsize=10.2, fontweight="bold")
    ax.set_ylabel("Điểm đánh giá trung bình (event_score_mean, thang 1–5)", fontsize=10.2, fontweight="bold")
    ax.set_title("MỘC SÁNG (COMPLETED) — QUAN HỆ GIỮA THỜI GIAN CHỜ & ĐIỂM PHẢN HỒI KHÁCH HÀNG", fontsize=12.4, fontweight="bold", pad=12, color="#154360")
    ax.legend(loc="lower left", fontsize=8.6, frameon=True, ncol=2)
    ax.grid(True, linestyle=":", alpha=0.55, zorder=0)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    plt.tight_layout()
    fig.savefig(CHART_DIR / "chart4_wait_vs_score.png", dpi=300)
    plt.close(fig)


def main() -> None:
    df = pd.read_csv(OUT_DIR / "clean.csv")
    ok = df[df["order_status"] == "COMPLETED"].copy()
    ok["ts"] = pd.to_datetime(ok["order_timestamp"])
    ok["month"] = ok["ts"].dt.strftime("%Y-%m")
    ok["quarter"] = np.where(ok["ts"].dt.quarter == 3, "Q3", "Q4")
    ok["gp"] = ok["net_revenue"] - ok["cogs"]

    print("=" * 90)
    print("SKILL 2 (TASK 3): EDA TREN TAP COMPLETED (ddof=1), TUONG QUAN & NGOAI LAI")
    print("=" * 90)

    # 1. Descriptive stats
    desc = compute_descriptive_stats(ok)
    pty_split = ok.groupby(ok["party_id"] == "PTY_05")["net_revenue"].agg(["count", "mean", "median", lambda s: s.std(ddof=1), "max"])
    pty_split.columns = ["count", "mean", "median", "std_ddof1", "max"]
    print("\n1. Thong ke mo ta net_revenue (COMPLETED, ddof=1):")
    print(json.dumps(desc, indent=2))
    print("\nSo sanh PTY_05 vs Con lai:")
    print(pty_split.round(2).to_string())

    # 2. Monthly trend & Channel comparison
    monthly_ch = ok.groupby(["month", "sales_channel"], as_index=False).agg(
        orders=("record_id", "count"),
        net_rev=("net_revenue", "sum"),
        gp=("gp", "sum"),
        disc_amt=("discount_amount", "sum"),
        gross_rev=("gross_revenue", "sum"),
    )
    monthly_ch["net_rev_mil"] = monthly_ch["net_rev"] / 1e6
    monthly_ch["gp_mil"] = monthly_ch["gp"] / 1e6
    monthly_ch["gm_pct"] = monthly_ch["gp"] / monthly_ch["net_rev"] * 100.0
    print("\n2a. Xu huong thang x kenh (trieu VND):")
    print(monthly_ch[["month", "sales_channel", "orders", "net_rev_mil", "gp_mil", "gm_pct"]].round(2).to_string(index=False))

    ch_df = ok.groupby("sales_channel", as_index=False).agg(
        orders=("record_id", "count"),
        net_rev=("net_revenue", "sum"),
        gross_rev=("gross_revenue", "sum"),
        disc_amt=("discount_amount", "sum"),
        gp=("gp", "sum"),
        disc_pct_mean=("discount_pct", "mean"),
        wait_mean=("wait_minutes", "mean"),
        wait_std=("wait_minutes", lambda s: s.std(ddof=1)),
    )
    ch_df["aov"] = ch_df["net_rev"] / ch_df["orders"]
    ch_df["gm_pct"] = ch_df["gp"] / ch_df["net_rev"] * 100.0
    print("\n2b. So sanh 3 Kenh (COMPLETED):")
    print(ch_df.round(2).to_string(index=False))

    # Q3 vs Q4 by Channel & Category
    q_ch = ok.groupby(["quarter", "sales_channel"], as_index=False).agg(
        orders=("record_id", "count"),
        gross_rev=("gross_revenue", "sum"),
        disc_amt=("discount_amount", "sum"),
        net_rev=("net_revenue", "sum"),
        cogs=("cogs", "sum"),
        gp=("gp", "sum"),
        disc_pct_mean=("discount_pct", "mean"),
        wait_mean=("wait_minutes", "mean"),
    )
    q_ch["aov"] = q_ch["net_rev"] / q_ch["orders"]
    q_ch["gm_pct"] = q_ch["gp"] / q_ch["net_rev"] * 100.0
    q_ch["promo_dilution_pct"] = q_ch["disc_amt"] / (q_ch["gross_rev"] - q_ch["cogs"]) * 100.0
    print("\n2c. So sanh Q3 vs Q4 theo Kenh (minh chung H1 & H2):")
    print(q_ch.round(2).to_string(index=False))

    q_cat = ok.groupby(["quarter", "category"], as_index=False).agg(
        orders=("record_id", "count"),
        qty=("quantity", "sum"),
        avg_unit_price=("unit_price", "mean"),
        net_rev=("net_revenue", "sum"),
        gp=("gp", "sum"),
    )
    q_tot_orders = q_cat.groupby("quarter")["orders"].transform("sum")
    q_cat["order_share_pct"] = q_cat["orders"] / q_tot_orders * 100.0
    q_cat["gm_pct"] = q_cat["gp"] / q_cat["net_rev"] * 100.0
    print("\n2d. Dich chuyen co cau mon Q3 vs Q4 (minh chung H2):")
    print(q_cat.round(2).to_string(index=False))

    # 3. Correlation wait_minutes vs event_score_mean (COMPLETED complete pairs)
    corr_df = ok[["wait_minutes", "event_score_mean", "sales_channel", "is_outlier", "quarter"]].dropna(subset=["wait_minutes", "event_score_mean"])
    r_p, p_p = stats.pearsonr(corr_df["wait_minutes"], corr_df["event_score_mean"])
    rho_s, p_s = stats.spearmanr(corr_df["wait_minutes"], corr_df["event_score_mean"])
    corr_stats = {
        "n_pairs": int(len(corr_df)),
        "wait_mean": float(corr_df["wait_minutes"].mean()),
        "wait_std_ddof1": float(corr_df["wait_minutes"].std(ddof=1)),
        "wait_median": float(corr_df["wait_minutes"].median()),
        "wait_skew": float(corr_df["wait_minutes"].skew()),
        "score_mean": float(corr_df["event_score_mean"].mean()),
        "score_std_ddof1": float(corr_df["event_score_mean"].std(ddof=1)),
        "score_median": float(corr_df["event_score_mean"].median()),
        "pearson_r": float(r_p),
        "pearson_p": float(p_p),
        "spearman_rho": float(rho_s),
        "spearman_p": float(p_s),
    }
    print("\n3. Phan tich tuong quan wait_minutes vs event_score_mean:")
    print(json.dumps(corr_stats, indent=2))
    print("Tuong quan phan tang theo Kenh:")
    for ch, sub in corr_df.groupby("sales_channel"):
        rc, _ = stats.pearsonr(sub["wait_minutes"], sub["event_score_mean"])
        rhoc, _ = stats.spearmanr(sub["wait_minutes"], sub["event_score_mean"])
        print(f"  * {ch}: n={len(sub)}, wait_mean={sub['wait_minutes'].mean():.2f}, score_mean={sub['event_score_mean'].mean():.2f}, Pearson r={rc:.4f}, Spearman rho={rhoc:.4f}")

    # 4. Outlier inspection
    out_all = ok[ok["is_outlier"]].copy()
    top_qty_outliers = out_all.sort_values(["quantity", "net_revenue"], ascending=[False, False]).head(3)
    top_wait_outliers = out_all.sort_values("wait_minutes", ascending=False).head(3)
    print(f"\n4. Kiem tra ngoai lai hop le (is_outlier == True trong COMPLETED): {len(out_all)} don")
    print("Top don so luong lon (PTY_05):")
    print(top_qty_outliers[["record_id", "order_timestamp", "unit_id", "party_id", "segment_name", "sales_channel", "item_name", "quantity", "unit_price", "wait_minutes", "net_revenue", "event_score_mean"]].to_string(index=False))
    print("\nTop don thoi gian cho cao nhat:")
    print(top_wait_outliers[["record_id", "order_timestamp", "unit_id", "party_id", "segment_name", "sales_channel", "item_name", "quantity", "unit_price", "wait_minutes", "net_revenue", "event_score_mean"]].to_string(index=False))

    # Generate all 4 charts
    make_chart1(ok, desc)
    make_chart2(monthly_ch)
    make_chart3(ch_df)
    make_chart4(ok, corr_stats)
    print("\nDa tao du 4 bieu do PNG 300 DPI tai output/charts/.")

    # Save structured metrics JSON
    with open(OUT_DIR / "eda_metrics.json", "w", encoding="utf-8") as f:
        json.dump(
            {
                "descriptive_net_revenue_completed": desc,
                "correlation_wait_vs_score": corr_stats,
                "completed_outliers_count": int(len(out_all)),
            },
            f,
            ensure_ascii=False,
            indent=2,
        )


if __name__ == "__main__":
    main()
