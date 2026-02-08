import numpy as np
import pandas as pd
from math import sqrt, erf


def wilson_ci(wins, n, z=1.96):
    if n == 0:
        return 0.0, 0.0
    p = wins / n
    denom = 1 + z ** 2 / n
    center = (p + z ** 2 / (2 * n)) / denom
    margin = z * sqrt((p * (1 - p) + z ** 2 / (4 * n)) / n) / denom
    return max(0.0, center - margin), min(1.0, center + margin)


def normal_cdf(x):
    return 0.5 * (1 + erf(x / sqrt(2)))


def two_prop_z_test(w1, n1, w2, n2):
    if n1 == 0 or n2 == 0:
        return 0.0, 1.0
    p1 = w1 / n1
    p2 = w2 / n2
    p_pool = (w1 + w2) / (n1 + n2)
    se = sqrt(p_pool * (1 - p_pool) * (1 / n1 + 1 / n2))
    if se == 0:
        return 0.0, 1.0
    z = (p2 - p1) / se
    p = 2 * (1 - normal_cdf(abs(z)))
    return z, p


def segment_stats(df, by):
    grp = df.groupby(by)
    counts = grp.size()
    wins = grp["outcome"].apply(lambda x: (x == "Won").sum())
    win_rate = wins / counts
    avg_deal = grp["deal_amount"].mean()
    median_deal = grp["deal_amount"].median()
    avg_cycle = grp["sales_cycle_days"].mean()

    ci_low = []
    ci_high = []
    for key in counts.index:
        low, high = wilson_ci(int(wins.loc[key]), int(counts.loc[key]))
        ci_low.append(low)
        ci_high.append(high)

    out = pd.DataFrame(
        {
            by: counts.index,
            "count": counts.values,
            "wins": wins.values,
            "win_rate": win_rate.values,
            "ci_low": ci_low,
            "ci_high": ci_high,
            "avg_deal": avg_deal.values,
            "median_deal": median_deal.values,
            "avg_cycle_days": avg_cycle.values,
        }
    )
    return out.sort_values("win_rate")


def win_rate_by_period(df, period_col):
    grp = df.groupby(period_col)
    counts = grp.size()
    wins = grp["outcome"].apply(lambda x: (x == "Won").sum())
    win_rate = wins / counts
    out = pd.DataFrame({"period": counts.index, "count": counts.values, "win_rate": win_rate.values})
    return out.sort_values("period")


def pipeline_quality_index(df, by="region"):
    grp = df.groupby(by)
    win_rate = grp["outcome"].apply(lambda x: (x == "Won").mean())
    median_deal = grp["deal_amount"].median()
    median_cycle = grp["sales_cycle_days"].median()
    pqi = (win_rate * median_deal) / median_cycle
    return (
        pd.DataFrame({"win_rate": win_rate, "median_deal": median_deal, "median_cycle": median_cycle, "pqi": pqi})
        .reset_index()
        .sort_values("pqi", ascending=False)
    )


def stage_friction_score(df):
    overall_p75 = df["sales_cycle_days"].quantile(0.75)
    overall_stagnant = (df["sales_cycle_days"] > overall_p75).mean()
    grp = df.groupby("deal_stage")
    stage_stagnant = grp["sales_cycle_days"].apply(lambda x: (x > overall_p75).mean())
    sfs = stage_stagnant / overall_stagnant
    out = pd.DataFrame({"deal_stage": stage_stagnant.index, "stage_stagnant_rate": stage_stagnant.values, "sfs": sfs.values})
    return out.sort_values("sfs", ascending=False), overall_p75


def stage_outcome_stats(df):
    grp = df.groupby("deal_stage")
    counts = grp.size()
    wins = grp["outcome"].apply(lambda x: (x == "Won").sum())
    win_rate = wins / counts
    avg_cycle = grp["sales_cycle_days"].mean()
    out = pd.DataFrame({"deal_stage": counts.index, "count": counts.values, "win_rate": win_rate.values, "avg_cycle_days": avg_cycle.values})
    return out.sort_values("win_rate")


def mix_shift(df, by, period_col="created_quarter"):
    periods = sorted(df[period_col].unique())
    if len(periods) < 2:
        return None
    base_period = periods[-2]
    cur_period = periods[-1]

    base = df[df[period_col] == base_period]
    cur = df[df[period_col] == cur_period]

    base_counts = base.groupby(by).size()
    cur_counts = cur.groupby(by).size()
    base_share = base_counts / base_counts.sum()
    cur_share = cur_counts / cur_counts.sum()

    base_win = base.groupby(by)["outcome"].apply(lambda x: (x == "Won").mean())
    cur_win = cur.groupby(by)["outcome"].apply(lambda x: (x == "Won").mean())

    categories = sorted(set(base_counts.index).union(set(cur_counts.index)))
    rows = []
    for cat in categories:
        b_share = float(base_share.get(cat, 0.0))
        c_share = float(cur_share.get(cat, 0.0))
        b_win = float(base_win.get(cat, 0.0))
        c_win = float(cur_win.get(cat, 0.0))
        mix_effect = (c_share - b_share) * b_win
        perf_effect = c_share * (c_win - b_win)
        total = mix_effect + perf_effect
        rows.append(
            {
                by: cat,
                "base_share": b_share,
                "cur_share": c_share,
                "base_win": b_win,
                "cur_win": c_win,
                "mix_effect": mix_effect,
                "perf_effect": perf_effect,
                "total_contrib": total,
            }
        )
    out = pd.DataFrame(rows).sort_values("total_contrib")
    meta = {"base_period": base_period, "cur_period": cur_period}
    return out, meta


def actionable_segments(df, dimensions):
    overall_win = (df["outcome"] == "Won").mean()
    rows = []
    for dim in dimensions:
        stats = segment_stats(df, dim)
        for _, row in stats.iterrows():
            impact = (row["win_rate"] - overall_win) * row["count"] * row["avg_deal"]
            rows.append(
                {
                    "dimension": dim,
                    "segment": row[dim],
                    "count": int(row["count"]),
                    "win_rate": row["win_rate"],
                    "impact_score": impact,
                }
            )
    out = pd.DataFrame(rows).sort_values("impact_score")
    return out


def alert_priority(df, dimensions):
    overall_win = (df["outcome"] == "Won").mean()
    rows = []
    for dim in dimensions:
        grp = df.groupby(dim)
        win_rate = grp["outcome"].apply(lambda x: (x == "Won").mean())
        pipeline_value = grp["deal_amount"].sum()
        counts = grp.size()
        for segment in win_rate.index:
            seg_win = float(win_rate.loc[segment])
            seg_value = float(pipeline_value.loc[segment])
            delta = max(0.0, overall_win - seg_win)
            revenue_at_risk = seg_value * delta
            rows.append(
                {
                    "dimension": dim,
                    "segment": segment,
                    "count": int(counts.loc[segment]),
                    "win_rate": seg_win,
                    "delta_vs_overall": delta,
                    "pipeline_value": seg_value,
                    "revenue_at_risk": revenue_at_risk,
                }
            )
    out = pd.DataFrame(rows)
    out = out.sort_values("revenue_at_risk", ascending=False)
    if not out.empty:
        q_high = out["revenue_at_risk"].quantile(0.8)
        q_med = out["revenue_at_risk"].quantile(0.5)
        out["severity"] = np.where(
            out["revenue_at_risk"] >= q_high,
            "high",
            np.where(out["revenue_at_risk"] >= q_med, "medium", "low"),
        )
    return out


def data_quality_report(df):
    rules = []
    rules.append(("deal_amount_positive", (df["deal_amount"] > 0).all(), (df["deal_amount"] <= 0).sum()))
    rules.append(("sales_cycle_nonnegative", (df["sales_cycle_days"] >= 0).all(), (df["sales_cycle_days"] < 0).sum()))
    rules.append(("created_before_closed", (df["created_date"] <= df["closed_date"]).all(), (df["created_date"] > df["closed_date"]).sum()))
    rules.append(("outcome_valid", df["outcome"].isin(["Won", "Lost"]).all(), (~df["outcome"].isin(["Won", "Lost"])).sum()))
    rules.append(("stage_valid", df["deal_stage"].isin(["Qualified", "Proposal", "Negotiation", "Closed", "Demo"]).all(), (~df["deal_stage"].isin(["Qualified", "Proposal", "Negotiation", "Closed", "Demo"])).sum()))
    rules.append(("lead_source_valid", df["lead_source"].isin(["Inbound", "Outbound", "Partner", "Referral"]).all(), (~df["lead_source"].isin(["Inbound", "Outbound", "Partner", "Referral"])).sum()))
    rules.append(("product_type_valid", df["product_type"].isin(["Core", "Growth", "Enterprise", "Pro"]).all(), (~df["product_type"].isin(["Core", "Growth", "Enterprise", "Pro"])).sum()))

    report = pd.DataFrame(
        [{"rule": r[0], "passed": bool(r[1]), "violations": int(r[2])} for r in rules]
    )
    return report
