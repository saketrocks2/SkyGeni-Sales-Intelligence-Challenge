from matplotlib.backends.backend_pdf import PdfPages
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from pathlib import Path
import base64
import io
import re
from urllib.request import Request, urlopen
from PIL import Image

BRAND = "Sales Intelligence"

PALETTE = {
    "primary": "#1B6CA8",
    "accent": "#FFB000",
    "neutral": "#6C757D",
    "good": "#2E7D32",
    "bad": "#C62828",
}


def _top_n(df, col, n=6):
    order = df.sort_values("count", ascending=False)
    return order.head(n)


def _annotate_bars(ax, values, fmt="{:.0%}"):
    for i, val in enumerate(values):
        ax.text(i, val + 0.01, fmt.format(val), ha="center", va="bottom", fontsize=8, color=PALETTE["neutral"])


def _brand(ax):
    ax.text(0.99, 0.02, BRAND, transform=ax.transAxes, ha="right", va="bottom", fontsize=8, color=PALETTE["neutral"])


def save_charts(chart_dir, df, win_by_quarter, win_by_lead, win_by_industry, win_by_region, win_by_product, win_by_stage):
    chart_dir.mkdir(parents=True, exist_ok=True)
    pdf_path = chart_dir / "charts_report.pdf"
    pdf = PdfPages(pdf_path)

    plt.rcParams.update({
        "axes.titlesize": 12,
        "axes.labelsize": 10,
        "xtick.labelsize": 8,
        "ytick.labelsize": 8,
    })

    fig, ax = plt.subplots(figsize=(6.5, 4))
    ax.plot(win_by_quarter["period"], win_by_quarter["win_rate"], marker="o", color=PALETTE["primary"])
    ax.set_title("Win Rate by Created Quarter")
    ax.set_ylabel("Win Rate")
    ax.set_xlabel("Quarter")
    ax.set_ylim(0, 1)
    if len(win_by_quarter) >= 2:
        prev = win_by_quarter.iloc[-2]
        last = win_by_quarter.iloc[-1]
        delta = last["win_rate"] - prev["win_rate"]
        ax.annotate(
            f"- {abs(delta)*100:.1f} pp vs prior quarter",
            xy=(len(win_by_quarter) - 1, last["win_rate"]),
            xytext=(0.5, 0.15),
            textcoords="axes fraction",
            arrowprops=dict(arrowstyle="->", color=PALETTE["accent"]),
            fontsize=9,
            color=PALETTE["accent"],
        )
    _brand(ax)
    fig.tight_layout()
    fig.savefig(chart_dir / "win_rate_by_quarter.png", dpi=160)
    pdf.savefig(fig)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(6.5, 4))
    ax.bar(win_by_lead["lead_source"], win_by_lead["win_rate"], color=PALETTE["primary"])
    ax.set_title("Win Rate by Lead Source")
    ax.set_ylabel("Win Rate")
    ax.set_ylim(0, 1)
    _annotate_bars(ax, win_by_lead["win_rate"].values)
    _brand(ax)
    fig.tight_layout()
    fig.savefig(chart_dir / "win_rate_by_lead_source.png", dpi=160)
    pdf.savefig(fig)
    plt.close(fig)

    top_industry = _top_n(win_by_industry, "industry", n=6)
    fig, ax = plt.subplots(figsize=(6.5, 4))
    ax.bar(top_industry["industry"], top_industry["win_rate"], color=PALETTE["primary"])
    ax.set_title("Win Rate by Industry (Top 6 by volume)")
    ax.set_ylabel("Win Rate")
    ax.set_ylim(0, 1)
    ax.tick_params(axis="x", rotation=25)
    _annotate_bars(ax, top_industry["win_rate"].values)
    _brand(ax)
    fig.tight_layout()
    fig.savefig(chart_dir / "win_rate_by_industry.png", dpi=160)
    pdf.savefig(fig)
    plt.close(fig)

    top_region = _top_n(win_by_region, "region", n=6)
    fig, ax = plt.subplots(figsize=(6.5, 4))
    ax.bar(top_region["region"], top_region["win_rate"], color=PALETTE["primary"])
    ax.set_title("Win Rate by Region (Top 6 by volume)")
    ax.set_ylabel("Win Rate")
    ax.set_ylim(0, 1)
    _annotate_bars(ax, top_region["win_rate"].values)
    _brand(ax)
    fig.tight_layout()
    fig.savefig(chart_dir / "win_rate_by_region.png", dpi=160)
    pdf.savefig(fig)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(6.5, 4))
    ax.bar(win_by_product["product_type"], win_by_product["win_rate"], color=PALETTE["primary"])
    ax.set_title("Win Rate by Product Type")
    ax.set_ylabel("Win Rate")
    ax.set_ylim(0, 1)
    _annotate_bars(ax, win_by_product["win_rate"].values)
    _brand(ax)
    fig.tight_layout()
    fig.savefig(chart_dir / "win_rate_by_product.png", dpi=160)
    pdf.savefig(fig)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(6.5, 4))
    ax.bar(win_by_stage["deal_stage"], win_by_stage["win_rate"], color=PALETTE["primary"])
    ax.set_title("Win Rate by Stage")
    ax.set_ylabel("Win Rate")
    ax.set_ylim(0, 1)
    _annotate_bars(ax, win_by_stage["win_rate"].values)
    _brand(ax)
    fig.tight_layout()
    fig.savefig(chart_dir / "win_rate_by_stage.png", dpi=160)
    pdf.savefig(fig)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(6.5, 4))
    cycle = df.groupby("outcome")["sales_cycle_days"].mean()
    ax.bar(cycle.index, cycle.values, color=PALETTE["primary"])
    ax.set_title("Average Sales Cycle by Outcome")
    ax.set_ylabel("Days")
    for i, val in enumerate(cycle.values):
        ax.text(i, val + 0.5, f"{val:.1f}d", ha="center", va="bottom", fontsize=8, color=PALETTE["neutral"])
    _brand(ax)
    fig.tight_layout()
    fig.savefig(chart_dir / "cycle_days_by_outcome.png", dpi=160)
    pdf.savefig(fig)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(6.5, 4))
    ax.hist(df["deal_amount"], bins=30, color=PALETTE["primary"])
    ax.set_title("Deal Amount Distribution")
    ax.set_xlabel("Deal Amount")
    ax.set_ylabel("Count")
    _brand(ax)
    fig.tight_layout()
    fig.savefig(chart_dir / "deal_amount_distribution.png", dpi=160)
    pdf.savefig(fig)
    plt.close(fig)

    q = df["deal_amount"].quantile([0.25, 0.5, 0.75])
    labels = [
        f"<= {q.loc[0.25]:.0f}",
        f"{q.loc[0.25]:.0f}-{q.loc[0.5]:.0f}",
        f"{q.loc[0.5]:.0f}-{q.loc[0.75]:.0f}",
        f"> {q.loc[0.75]:.0f}",
    ]
    deal_bucket = np.select(
        [
            df["deal_amount"] <= q.loc[0.25],
            (df["deal_amount"] > q.loc[0.25]) & (df["deal_amount"] <= q.loc[0.5]),
            (df["deal_amount"] > q.loc[0.5]) & (df["deal_amount"] <= q.loc[0.75]),
            df["deal_amount"] > q.loc[0.75],
        ],
        labels,
        default="Unknown"
    )
    bucket_stats = (
        pd.DataFrame({"deal_bucket": deal_bucket, "outcome": df["outcome"]})
        .groupby("deal_bucket")["outcome"]
        .apply(lambda x: (x == "Won").mean())
    )
    fig, ax = plt.subplots(figsize=(6.5, 4))
    ax.bar(bucket_stats.index, bucket_stats.values, color=PALETTE["primary"])
    ax.set_title("Win Rate by Deal Size Bucket (Quartiles)")
    ax.set_ylabel("Win Rate")
    ax.set_ylim(0, 1)
    _annotate_bars(ax, bucket_stats.values)
    _brand(ax)
    fig.tight_layout()
    fig.savefig(chart_dir / "win_rate_by_deal_bucket.png", dpi=160)
    pdf.savefig(fig)
    plt.close(fig)

    pdf.close()


def save_driver_actions_pdf(chart_dir, df, playbook_df):
    if playbook_df is None or playbook_df.empty:
        return

    chart_dir.mkdir(parents=True, exist_ok=True)
    pdf_path = chart_dir / "driver_actions_brief.pdf"

    overall_win = (df["outcome"] == "Won").mean()
    pipeline_value = df["deal_amount"].sum()

    rows = []
    for _, row in playbook_df.iterrows():
        dim = row["dimension"]
        seg = row["segment"]
        if dim not in df.columns:
            continue
        seg_df = df[df[dim] == seg]
        if seg_df.empty:
            continue
        win_rate = (seg_df["outcome"] == "Won").mean()
        count = len(seg_df)
        seg_value = seg_df["deal_amount"].sum()
        lift_pp = max(0.0, (overall_win - win_rate) * 100)
        expected_revenue = seg_value * (lift_pp / 100.0)
        rows.append(
            {
                "dimension": dim,
                "segment": seg,
                "direction": row["direction"],
                "odds_ratio": row["odds_ratio"],
                "recommended_playbook": row["recommended_playbook"],
                "count": count,
                "win_rate": win_rate,
                "expected_lift_pp": lift_pp,
                "expected_revenue": expected_revenue,
            }
        )

    if not rows:
        return

    metrics = pd.DataFrame(rows)
    neg = metrics[metrics["direction"] == "negative"].sort_values("expected_revenue", ascending=False).head(5)
    pos = metrics[metrics["direction"] == "positive"].sort_values("odds_ratio", ascending=False).head(5)

    def fmt_money(val):
        if val >= 1_000_000:
            return f"{val/1_000_000:.1f}M"
        if val >= 1_000:
            return f"{val/1_000:.1f}K"
        return f"{val:.0f}"

    fig, ax = plt.subplots(figsize=(8.27, 11.69))
    ax.axis("off")

    ax.text(0.5, 0.97, "Driver & Actions Brief", ha="center", va="top", fontsize=16, fontweight="bold", color=PALETTE["primary"])
    ax.text(0.5, 0.945, "Top drivers, expected lift, and recommended actions", ha="center", va="top", fontsize=10, color=PALETTE["neutral"])

    kpi_text = f"Overall win rate: {overall_win:.1%} | Pipeline value: {fmt_money(pipeline_value)}"
    ax.text(0.05, 0.91, kpi_text, ha="left", va="top", fontsize=9, color=PALETTE["neutral"])

    ax.text(0.05, 0.87, "Fix Now - Negative Drivers", ha="left", va="top", fontsize=12, color=PALETTE["bad"], fontweight="bold")
    neg_table = neg[["dimension", "segment", "win_rate", "expected_lift_pp", "expected_revenue", "recommended_playbook"]].copy()
    neg_table["win_rate"] = neg_table["win_rate"].map(lambda x: f"{x:.1%}")
    neg_table["expected_lift_pp"] = neg_table["expected_lift_pp"].map(lambda x: f"{x:.1f} pp")
    neg_table["expected_revenue"] = neg_table["expected_revenue"].map(fmt_money)

    table1 = ax.table(
        cellText=neg_table.values,
        colLabels=["Dimension", "Segment", "Win Rate", "Lift", "Revenue", "Action"],
        bbox=[0.05, 0.61, 0.9, 0.24],
        cellLoc="left",
    )
    table1.auto_set_font_size(False)
    table1.set_fontsize(8)

    ax.text(0.05, 0.56, "Double Down - Positive Drivers", ha="left", va="top", fontsize=12, color=PALETTE["good"], fontweight="bold")
    pos_table = pos[["dimension", "segment", "odds_ratio", "recommended_playbook"]].copy()
    pos_table["odds_ratio"] = pos_table["odds_ratio"].map(lambda x: f"{x:.2f}x")

    table2 = ax.table(
        cellText=pos_table.values,
        colLabels=["Dimension", "Segment", "Odds", "Action"],
        bbox=[0.05, 0.31, 0.9, 0.2],
        cellLoc="left",
    )
    table2.auto_set_font_size(False)
    table2.set_fontsize(8)

    ax.text(
        0.05,
        0.05,
        "Notes: expected lift uses segment win-rate gap vs overall; revenue impact is directional. Validate via controlled interventions.",
        ha="left",
        va="bottom",
        fontsize=8,
        color=PALETTE["neutral"],
    )
    ax.text(0.95, 0.03, BRAND, ha="right", va="bottom", fontsize=8, color=PALETTE["neutral"])

    fig.savefig(pdf_path, dpi=200)
    plt.close(fig)


def _extract_mermaid_block(md_text):
    match = re.search(r"```mermaid\r?\n(.*?)```", md_text, re.S)
    if not match:
        return None
    return match.group(1).strip()


def _extract_rationale(md_text):
    lines = md_text.splitlines()
    start = None
    for i, line in enumerate(lines):
        if line.strip().startswith("## 9a)"):
            start = i + 1
            break
    if start is None:
        return []
    bullets = []
    for line in lines[start:]:
        if line.strip().startswith("## "):
            break
        if line.strip().startswith("- "):
            bullets.append(line.strip()[2:])
    return bullets


def save_architecture_diagram_pdf(chart_dir):
    chart_dir.mkdir(parents=True, exist_ok=True)
    pdf_path = chart_dir / "architecture_diagram_with_rationale.pdf"

    root = Path(chart_dir).parents[1]
    md_path = root / "docs" / "part4_system_design" / "system_design.md"
    md_text = md_path.read_text(encoding="utf-8")
    mermaid = _extract_mermaid_block(md_text)
    rationale = _extract_rationale(md_text)

    if not mermaid:
        return

    payload = base64.b64encode(mermaid.encode("utf-8")).decode("ascii")
    url = f"https://mermaid.ink/img/{payload}"
    req = Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urlopen(req) as resp:
        img_data = resp.read()

    img = Image.open(io.BytesIO(img_data)).convert("RGB")
    img = np.array(img)

    fig = plt.figure(figsize=(11.69, 8.27))
    ax_img = fig.add_axes([0.03, 0.08, 0.58, 0.86])
    ax_txt = fig.add_axes([0.64, 0.08, 0.33, 0.86])
    ax_img.axis("off")
    ax_txt.axis("off")

    ax_img.imshow(img)
    ax_img.set_title("Sales Insight & Alert System - Architecture", fontsize=12, color=PALETTE["primary"], pad=10)

    ax_txt.text(0, 0.95, "Why these choices", fontsize=11, fontweight="bold", color=PALETTE["primary"], va="top")
    y = 0.90
    for bullet in rationale[:8]:
        ax_txt.text(0.0, y, f"- {bullet}", fontsize=8.5, color="#1F2933", va="top", wrap=True)
        y -= 0.09

    ax_txt.text(0, 0.18, "Cadence", fontsize=10, fontweight="bold", color=PALETTE["primary"], va="top")
    ax_txt.text(0, 0.14, "- Real-time: SLA breaches\n- Daily: driver refresh\n- Weekly: exec review\n- Monthly: drift + baseline", fontsize=8.5, color="#1F2933", va="top")

    fig.text(0.97, 0.02, BRAND, ha="right", va="bottom", fontsize=8, color=PALETTE["neutral"])
    fig.savefig(pdf_path, dpi=200)
    plt.close(fig)


def save_cro_action_brief_pdf(chart_dir, df, win_by_quarter, win_by_lead, win_by_industry, sfs, actionable, alerts):
    chart_dir.mkdir(parents=True, exist_ok=True)
    pdf_path = chart_dir / "cro_action_brief.pdf"

    overall_win = (df["outcome"] == "Won").mean()
    pipeline_value = df["deal_amount"].sum()
    last_delta = 0.0
    last_period = None
    prev_period = None
    if len(win_by_quarter) >= 2:
        prev = win_by_quarter.iloc[-2]
        last = win_by_quarter.iloc[-1]
        last_delta = last["win_rate"] - prev["win_rate"]
        last_period = last["period"]
        prev_period = prev["period"]

    top_alert = None
    if alerts is not None and not alerts.empty:
        top_alert = alerts.sort_values("revenue_at_risk", ascending=False).iloc[0]

    low_lead = win_by_lead.iloc[0]
    low_ind = win_by_industry.iloc[0]
    top_stage = sfs.iloc[0] if sfs is not None and not sfs.empty else None

    fig = plt.figure(figsize=(8.27, 11.69))
    gs = fig.add_gridspec(3, 1, height_ratios=[1.0, 2.3, 1.2])

    ax_title = fig.add_subplot(gs[0])
    ax_title.axis("off")
    ax_title.text(0.5, 0.9, "CRO Action Brief", ha="center", va="top",
                  fontsize=16, fontweight="bold", color=PALETTE["primary"])

    kpi_line = f"Overall win rate: {overall_win:.1%} | Pipeline value: {pipeline_value/1_000_000:.1f}M"
    if last_period and prev_period:
        kpi_line += f" | Latest delta: {last_delta*100:+.1f} pp ({prev_period}→{last_period})"
    ax_title.text(0.5, 0.6, kpi_line, ha="center", va="top", fontsize=9, color=PALETTE["neutral"])
    if top_alert is not None:
        ax_title.text(
            0.5,
            0.4,
            f"Top risk: {top_alert['dimension']}={top_alert['segment']} | Revenue at risk ≈ {top_alert['revenue_at_risk']/1_000_000:.2f}M",
            ha="center",
            va="top",
            fontsize=9,
            color=PALETTE["bad"],
        )

    ax_body = fig.add_subplot(gs[1])
    ax_body.axis("off")
    ax_body.text(0.02, 0.98, "Key Insights", fontsize=12, fontweight="bold", color=PALETTE["primary"], va="top")
    insights = [
        f"Win rate trend: {last_delta*100:+.1f} pp in the latest quarter.",
        f"Lowest lead source: {low_lead['lead_source']} (win rate {low_lead['win_rate']:.1%}).",
        f"Lowest industry: {low_ind['industry']} (win rate {low_ind['win_rate']:.1%}).",
    ]
    if top_stage is not None:
        insights.append(f"Highest stage friction: {top_stage['deal_stage']} (SFS {top_stage['sfs']:.2f}).")
    ax_body.text(0.02, 0.9, "\n".join([f"- {x}" for x in insights]), fontsize=9, va="top", color="#1F2933")

    ax_body.text(0.02, 0.55, "Action Plan (Top 5 Focus Segments)", fontsize=12, fontweight="bold", color=PALETTE["primary"], va="top")
    if actionable is not None and not actionable.empty:
        table_df = actionable.sort_values("impact_score").head(5)[["dimension", "segment", "win_rate", "count"]].copy()
        table_df["win_rate"] = table_df["win_rate"].map(lambda x: f"{x:.1%}")
        table = ax_body.table(
            cellText=table_df.values,
            colLabels=["Dimension", "Segment", "Win Rate", "Count"],
            bbox=[0.02, 0.15, 0.96, 0.32],
            cellLoc="left",
        )
        table.auto_set_font_size(False)
        table.set_fontsize(8)

    ax_chart = fig.add_subplot(gs[2])
    ax_chart.plot(win_by_quarter["period"], win_by_quarter["win_rate"], marker="o", color=PALETTE["primary"])
    ax_chart.set_title("Win Rate by Created Quarter", fontsize=11)
    ax_chart.set_ylabel("Win Rate")
    ax_chart.set_ylim(0, 1)
    if len(win_by_quarter) >= 2:
        ax_chart.annotate(
            f"{last_delta*100:+.1f} pp",
            xy=(len(win_by_quarter) - 1, win_by_quarter.iloc[-1]["win_rate"]),
            xytext=(0.6, 0.2),
            textcoords="axes fraction",
            arrowprops=dict(arrowstyle="->", color=PALETTE["accent"]),
            fontsize=8,
            color=PALETTE["accent"],
        )
    fig.text(0.97, 0.02, BRAND, ha="right", va="bottom", fontsize=8, color=PALETTE["neutral"])
    fig.savefig(pdf_path, dpi=200)
    plt.close(fig)
