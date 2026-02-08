from pathlib import Path


def write_data_profile(output_path, df, win_by_quarter):
    profile_lines = []
    profile_lines.append("# Data Profile")
    profile_lines.append("")
    profile_lines.append(f"Rows: {len(df)}")
    profile_lines.append(f"Columns: {len(df.columns)}")
    profile_lines.append(f"Date range (created): {df.created_date.min().date()} to {df.created_date.max().date()}")
    profile_lines.append(f"Date range (closed): {df.closed_date.min().date()} to {df.closed_date.max().date()}")
    profile_lines.append(f"Overall win rate: {(df.outcome=='Won').mean():.2%}")
    profile_lines.append(f"Deal amount range: {df.deal_amount.min()} to {df.deal_amount.max()}")
    profile_lines.append(f"Sales cycle range: {df.sales_cycle_days.min()} to {df.sales_cycle_days.max()} days")
    profile_lines.append("")
    profile_lines.append("## Win Rate by Created Quarter")
    for _, row in win_by_quarter.iterrows():
        profile_lines.append(f"- {row['period']}: {row['win_rate']:.2%} (n={int(row['count'])})")
    profile_lines.append("")
    profile_lines.append("## Sanity Check")
    diff = (df["sales_cycle_days"] - df["computed_cycle_days"]).abs().mean()
    profile_lines.append(f"Avg absolute difference between provided and computed sales_cycle_days: {diff:.2f}")

    Path(output_path).write_text("\n".join(profile_lines), encoding="utf-8")


def write_insights(output_path, df, win_by_quarter, win_by_lead, win_by_industry, win_by_product, cycle_stats, pqi, sfs, overall_p75, mix_shift_lead, mix_shift_region, rep_stats, actionable, two_prop_z_test):
    lines = []
    overall_win = (df["outcome"] == "Won").mean()
    lines.append("# Business Insights")
    lines.append("")
    lines.append("## Executive Summary")
    if len(win_by_quarter) >= 2:
        last = win_by_quarter.iloc[-1]
        prev = win_by_quarter.iloc[-2]
        delta = last["win_rate"] - prev["win_rate"]
        n_prev = int(prev["count"])
        n_last = int(last["count"])
        w_prev = int(((df["created_quarter"] == prev["period"]) & (df["outcome"] == "Won")).sum())
        w_last = int(((df["created_quarter"] == last["period"]) & (df["outcome"] == "Won")).sum())
        _, p = two_prop_z_test(w_prev, n_prev, w_last, n_last)
        lines.append(f"- Win rate fell {delta*100:.1f} pp from {prev['period']} to {last['period']} (p={p:.3f}).")
    if mix_shift_lead is not None:
        ms_df, _ = mix_shift_lead
        worst = ms_df.iloc[0]
        lines.append(f"- Mix shift in lead sources reduced win rate, led by {worst['lead_source']}.")
    sfs_top = sfs.iloc[0]
    lines.append(f"- Highest stage friction is at {sfs_top['deal_stage']}, indicating a pipeline bottleneck.")
    lines.append("")

    if len(win_by_quarter) >= 2:
        last = win_by_quarter.iloc[-1]
        prev = win_by_quarter.iloc[-2]
        delta = last["win_rate"] - prev["win_rate"]
        n_prev = int(prev["count"])
        n_last = int(last["count"])
        w_prev = int(((df["created_quarter"] == prev["period"]) & (df["outcome"] == "Won")).sum())
        w_last = int(((df["created_quarter"] == last["period"]) & (df["outcome"] == "Won")).sum())
        z, p = two_prop_z_test(w_prev, n_prev, w_last, n_last)
        lines.append("## Insight 1: Win rate dropped in the latest quarter")
        lines.append(
            f"Win rate moved from {prev['win_rate']:.1%} in {prev['period']} to {last['win_rate']:.1%} in {last['period']} ({delta:+.1%})."
        )
        lines.append(f"Stat check: z={z:.2f}, p={p:.3f}.")
        lines.append("**Why it matters:** the CRO complaint is visible in the data and needs driver analysis.")
        lines.append("**Action:** prioritize analysis on the latest quarter segments and stages.")
        lines.append("")

    low_lead = win_by_lead.iloc[0]
    high_lead = win_by_lead.iloc[-1]
    lines.append("## Insight 2: Lead source win rate gap")
    lines.append(
        f"Lowest win rate lead source: **{low_lead['lead_source']}** ({low_lead['win_rate']:.1%}, "
        f"CI {low_lead['ci_low']:.1%}-{low_lead['ci_high']:.1%}, n={int(low_lead['count'])}). "
        f"Highest: **{high_lead['lead_source']}** ({high_lead['win_rate']:.1%}, "
        f"CI {high_lead['ci_low']:.1%}-{high_lead['ci_high']:.1%})."
    )
    lines.append("**Why it matters:** lead quality differs by source.")
    lines.append("**Action:** tighten qualification for low-performing sources; invest in higher-converting sources.")
    lines.append("")

    low_ind = win_by_industry.iloc[0]
    high_ind = win_by_industry.iloc[-1]
    lines.append("## Insight 3: Industry performance gap")
    lines.append(
        f"Lowest win rate industry: **{low_ind['industry']}** ({low_ind['win_rate']:.1%}, "
        f"CI {low_ind['ci_low']:.1%}-{low_ind['ci_high']:.1%}). "
        f"Highest: **{high_ind['industry']}** ({high_ind['win_rate']:.1%}, "
        f"CI {high_ind['ci_low']:.1%}-{high_ind['ci_high']:.1%})."
    )
    lines.append("**Why it matters:** product-market fit varies by vertical.")
    lines.append("**Action:** tailor messaging and enablement by industry; prioritize high-performing verticals.")
    lines.append("")

    won_cycle = cycle_stats.loc["Won", "mean"]
    lost_cycle = cycle_stats.loc["Lost", "mean"]
    lines.append("## Insight 4: Sales cycle length correlates with loss")
    lines.append(
        f"Average cycle days: Won = {won_cycle:.1f}, Lost = {lost_cycle:.1f}. "
        "Longer cycles are associated with higher loss risk."
    )
    lines.append("**Why it matters:** cycle time is a leading indicator of deal health.")
    lines.append("**Action:** trigger early intervention when cycle time exceeds target.")
    lines.append("")

    prod_low = win_by_product.iloc[0]
    prod_high = win_by_product.iloc[-1]
    lines.append("## Insight 5: Product mix differences")
    lines.append(
        f"Best product win rate: **{prod_high['product_type']}** ({prod_high['win_rate']:.1%}). "
        f"Lowest: **{prod_low['product_type']}** ({prod_low['win_rate']:.1%})."
    )
    lines.append("**Why it matters:** product positioning/fit impacts close rates.")
    lines.append("**Action:** re-focus pipeline toward higher-converting products or improve messaging for low performers.")
    lines.append("")

    if mix_shift_lead is not None:
        ms_df, ms_meta = mix_shift_lead
        worst = ms_df.iloc[0]
        lines.append("## Insight 6: Mix-shift effect in lead sources")
        lines.append(
            f"Between {ms_meta['base_period']} and {ms_meta['cur_period']}, the largest negative contribution came from "
            f"**{worst['lead_source']}** (total_contrib={worst['total_contrib']:.3f})."
        )
        lines.append("**Why it matters:** a mix shift can lower win rate even if segment performance is stable.")
        lines.append("**Action:** rebalance pipeline mix or improve performance in the declining source.")
        lines.append("")

    if mix_shift_region is not None:
        msr_df, msr_meta = mix_shift_region
        worst_region = msr_df.iloc[0]
        lines.append("## Insight 7: Mix-shift effect in regions")
        lines.append(
            f"Between {msr_meta['base_period']} and {msr_meta['cur_period']}, the largest negative contribution came from "
            f"**{worst_region['region']}** (total_contrib={worst_region['total_contrib']:.3f})."
        )
        lines.append("**Why it matters:** regional mix shifts can mask or amplify performance issues.")
        lines.append("**Action:** revisit regional pipeline mix and capacity planning.")
        lines.append("")

    pqi_top = pqi.iloc[0]
    pqi_bottom = pqi.iloc[-1]
    lines.append("## Custom Metric 1: Pipeline Quality Index (PQI)")
    lines.append(
        f"Top PQI region: **{pqi_top['region']}** (PQI={pqi_top['pqi']:.2f}). "
        f"Bottom PQI: **{pqi_bottom['region']}** (PQI={pqi_bottom['pqi']:.2f})."
    )
    lines.append("**Why it matters:** PQI balances win rate, deal size, and velocity.")
    lines.append("**Action:** reallocate effort toward regions with high PQI or fix low PQI drivers.")
    lines.append("")

    sfs_top = sfs.iloc[0]
    lines.append("## Custom Metric 2: Stage Friction Score (SFS)")
    lines.append(
        f"Highest friction stage: **{sfs_top['deal_stage']}** (SFS={sfs_top['sfs']:.2f}). "
        f"Overall stagnation threshold: {overall_p75:.0f} days."
    )
    lines.append("**Why it matters:** stages with high SFS are bottlenecks.")
    lines.append("**Action:** review enablement, pricing, or legal blockers at that stage.")
    lines.append("")

    rep_focus = rep_stats[rep_stats["count"] >= 30]
    if not rep_focus.empty:
        low_rep = rep_focus.iloc[0]
        high_rep = rep_focus.iloc[-1]
        lines.append("## Rep-level variation (directional only)")
        lines.append(
            f"Lowest rep win rate (n>=30): **{low_rep['sales_rep_id']}** ({low_rep['win_rate']:.1%}). "
            f"Highest: **{high_rep['sales_rep_id']}** ({high_rep['win_rate']:.1%})."
        )
        lines.append("**Why it matters:** coaching and enablement can address execution gaps.")
        lines.append("**Action:** review playbooks and stage-specific support for low performers.")
        lines.append("")

    if actionable is not None and not actionable.empty:
        def action_for_dimension(dimension):
            if dimension == "lead_source":
                return "Tighten qualification and improve routing for this source."
            if dimension == "industry":
                return "Update vertical playbook and tailor messaging."
            if dimension == "deal_stage":
                return "Add enablement and time-based nudges to unblock stage."
            if dimension == "region":
                return "Localize playbook and rebalance capacity."
            if dimension == "product_type":
                return "Refine positioning and pricing guidance."
            return "Investigate and address root cause."

        lines.append("## Actionable segment priorities")
        bottom = actionable[["dimension", "segment", "count", "win_rate", "impact_score"]].head(5)
        top = actionable.tail(3)
        lines.append("### Action Plan (Top 5 Focus Segments)")
        lines.append("| Segment | Dimension | Win Rate | Expected Lift (pp) | Recommended Action |")
        lines.append("|---|---|---:|---:|---|")
        for _, row in bottom.iterrows():
            lift_pp = max(0.0, (overall_win - row["win_rate"]) * 100)
            lines.append(
                f"| {row['segment']} | {row['dimension']} | {row['win_rate']:.1%} | {lift_pp:.1f} | {action_for_dimension(row['dimension'])} |"
            )
        lines.append("Highest impact (double down):")
        for _, row in top.iterrows():
            lines.append(
                f"- {row['dimension']}={row['segment']} (impact_score={row['impact_score']:.0f}, win_rate={row['win_rate']:.1%}, n={row['count']})"
            )
        lines.append("")

    lines.append("## Note on signal strength")
    lines.append(
        "Win-rate gaps are relatively small across segments. This suggests the dataset may lack strong leading "
        "indicators (e.g., rep activities, product usage, pricing). In production, add richer behavioral features "
        "to improve driver strength."
    )

    Path(output_path).write_text("\n".join(lines), encoding="utf-8")


def write_key_drivers(output_path, driver_df, acc, auc, stability_df=None):
    top_pos = driver_df.head(5)
    top_neg = driver_df.tail(5).iloc[::-1]

    lines = []
    lines.append("# Win Rate Driver Analysis")
    lines.append("")
    lines.append(f"Model accuracy: {acc:.2%}, ROC-AUC: {auc:.2%}")
    lines.append("")
    lines.append("Note: predictive signal is modest; use driver directions for guidance, not deterministic rules.")
    lines.append("Note: sales_rep_id excluded from the driver model to keep drivers actionable at segment level.")
    lines.append("")
    lines.append("## Top Positive Drivers")
    for _, row in top_pos.iterrows():
        lines.append(f"- {row['feature']} (coef={row['coef']:.3f}, odds={row['odds_ratio']:.2f})")
    lines.append("")
    lines.append("## Top Negative Drivers")
    for _, row in top_neg.iterrows():
        lines.append(f"- {row['feature']} (coef={row['coef']:.3f}, odds={row['odds_ratio']:.2f})")

    if stability_df is not None and not stability_df.empty:
        lines.append("")
        lines.append("## Driver Stability (Bootstrap)")
        for _, row in stability_df.head(5).iterrows():
            lines.append(
                f"- {row['feature']} (pos_sign_rate={row['pos_sign_rate']:.2f}, neg_sign_rate={row['neg_sign_rate']:.2f})"
            )

    Path(output_path).write_text("\n".join(lines), encoding="utf-8")


def write_driver_narratives(output_path, playbook_df):
    top_pos = playbook_df[playbook_df["direction"] == "positive"].head(5)
    top_neg = playbook_df[playbook_df["direction"] == "negative"].head(5)

    lines = []
    lines.append("# Decision Engine Narratives")
    lines.append("")
    lines.append("## Top Positive Drivers (double down)")
    for _, row in top_pos.iterrows():
        lines.append(
            f"- {row['dimension']}={row['segment']} (odds={row['odds_ratio']:.2f}) -> {row['recommended_playbook']}"
        )
    lines.append("")
    lines.append("## Top Negative Drivers (fix now)")
    for _, row in top_neg.iterrows():
        lines.append(
            f"- {row['dimension']}={row['segment']} (odds={row['odds_ratio']:.2f}) -> {row['recommended_playbook']}"
        )

    Path(output_path).write_text("\n".join(lines), encoding="utf-8")


def write_data_quality_summary(output_path, dq_df):
    dq_lines = ["# Data Quality Summary", ""]
    for _, row in dq_df.iterrows():
        status = "PASS" if row["passed"] else "FAIL"
        dq_lines.append(f"- {row['rule']}: {status} (violations={row['violations']})")
    Path(output_path).write_text("\n".join(dq_lines), encoding="utf-8")


def write_model_eval_summary(output_path, eval_row):
    if eval_row is None:
        return
    eval_lines = [
        "# Model Evaluation (Time Split)",
        "",
        f"Test period: {eval_row['period']}",
        f"Test size: {eval_row['test_size']}",
        f"Accuracy: {eval_row['accuracy']:.2%}",
        f"ROC-AUC: {eval_row['roc_auc']:.2%}",
        "",
        "Note: Time-based evaluation better reflects real-world performance.",
    ]
    Path(output_path).write_text("\n".join(eval_lines), encoding="utf-8")
