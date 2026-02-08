import pandas as pd
from pathlib import Path

from src.config import ROOT_DIR, OUTPUT_DIR, CHART_DIR
from src.data import load_data
from src.stats import (
    segment_stats,
    win_rate_by_period,
    pipeline_quality_index,
    stage_friction_score,
    stage_outcome_stats,
    mix_shift,
    actionable_segments,
    alert_priority,
    data_quality_report,
    two_prop_z_test,
)
from src.modeling import (
    build_driver_model,
    bootstrap_driver_stability,
    build_playbook_actions,
    time_split_eval,
)
from src.reports import (
    write_data_profile,
    write_insights,
    write_key_drivers,
    write_driver_narratives,
    write_data_quality_summary,
    write_model_eval_summary,
)
from src.charts import save_charts, save_driver_actions_pdf, save_architecture_diagram_pdf, save_cro_action_brief_pdf


def main():
    df = load_data()

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    win_by_quarter = win_rate_by_period(df, "created_quarter")
    win_by_quarter.to_csv(OUTPUT_DIR / "win_rate_by_quarter.csv", index=False)

    win_by_region = segment_stats(df, "region")
    win_by_lead = segment_stats(df, "lead_source")
    win_by_product = segment_stats(df, "product_type")
    win_by_industry = segment_stats(df, "industry")
    win_by_stage = segment_stats(df, "deal_stage")
    win_by_rep = segment_stats(df, "sales_rep_id")

    win_by_region.to_csv(OUTPUT_DIR / "segment_stats_region.csv", index=False)
    win_by_lead.to_csv(OUTPUT_DIR / "segment_stats_lead_source.csv", index=False)
    win_by_product.to_csv(OUTPUT_DIR / "segment_stats_product_type.csv", index=False)
    win_by_industry.to_csv(OUTPUT_DIR / "segment_stats_industry.csv", index=False)
    win_by_stage.to_csv(OUTPUT_DIR / "segment_stats_deal_stage.csv", index=False)
    win_by_rep.to_csv(OUTPUT_DIR / "segment_stats_sales_rep_id.csv", index=False)

    stage_stats = stage_outcome_stats(df)
    stage_stats.to_csv(OUTPUT_DIR / "stage_outcome_stats.csv", index=False)

    cycle_stats = df.groupby("outcome")["sales_cycle_days"].describe()

    pqi = pipeline_quality_index(df, by="region")
    sfs, overall_p75 = stage_friction_score(df)

    driver_df, acc, auc, clf = build_driver_model(df, include_rep=False)
    driver_df.to_csv(OUTPUT_DIR / "driver_analysis.csv", index=False)

    mix_shift_lead = mix_shift(df, "lead_source")
    mix_shift_region = mix_shift(df, "region")
    if mix_shift_lead is not None:
        mix_shift_lead[0].to_csv(OUTPUT_DIR / "mix_shift_lead_source.csv", index=False)
    if mix_shift_region is not None:
        mix_shift_region[0].to_csv(OUTPUT_DIR / "mix_shift_region.csv", index=False)

    actionable = actionable_segments(df, ["region", "lead_source", "industry", "product_type", "deal_stage"])
    actionable.to_csv(OUTPUT_DIR / "actionable_segments.csv", index=False)

    alerts = alert_priority(df, ["region", "lead_source", "industry", "product_type", "deal_stage"])
    if not alerts.empty:
        alerts.to_csv(OUTPUT_DIR / "alert_priority.csv", index=False)

    dq = data_quality_report(df)
    dq.to_csv(OUTPUT_DIR / "data_quality_report.csv", index=False)

    eval_row = time_split_eval(df)
    if eval_row is not None:
        pd.DataFrame([eval_row]).to_csv(OUTPUT_DIR / "model_eval.csv", index=False)

    top_features = driver_df.head(10)["feature"].tolist()
    cat_cols = ["industry", "region", "product_type", "lead_source", "deal_stage"]
    num_cols = ["deal_amount", "sales_cycle_days"]
    stability_df = bootstrap_driver_stability(df, clf, cat_cols, num_cols, top_features, n_iter=50)
    stability_df.to_csv(OUTPUT_DIR / "driver_stability.csv", index=False)

    playbook_df = build_playbook_actions(driver_df)
    if not playbook_df.empty:
        playbook_df.to_csv(OUTPUT_DIR / "playbook_actions.csv", index=False)
        write_driver_narratives(OUTPUT_DIR / "driver_narratives.md", playbook_df)
        save_driver_actions_pdf(CHART_DIR, df, playbook_df)
    save_architecture_diagram_pdf(CHART_DIR)

    pipeline_value = df["deal_amount"].sum()
    roi_rows = []
    for lift_pp in [0.5, 1.0, 2.0, 3.0]:
        roi_rows.append(
            {
                "lift_pp": lift_pp,
                "expected_revenue_impact": pipeline_value * (lift_pp / 100.0),
            }
        )
    pd.DataFrame(roi_rows).to_csv(OUTPUT_DIR / "roi_scenarios.csv", index=False)

    write_data_profile(ROOT_DIR / "data_profile.md", df, win_by_quarter)
    write_insights(
        ROOT_DIR / "insights.md",
        df,
        win_by_quarter,
        win_by_lead,
        win_by_industry,
        win_by_product,
        cycle_stats,
        pqi,
        sfs,
        overall_p75,
        mix_shift_lead,
        mix_shift_region,
        win_by_rep,
        actionable,
        two_prop_z_test,
    )
    write_key_drivers(OUTPUT_DIR / "key_drivers.md", driver_df, acc, auc, stability_df)
    write_data_quality_summary(ROOT_DIR / "data_quality.md", dq)
    write_model_eval_summary(ROOT_DIR / "model_eval.md", eval_row)

    save_charts(
        CHART_DIR,
        df,
        win_by_quarter,
        win_by_lead,
        win_by_industry,
        win_by_region,
        win_by_product,
        win_by_stage,
    )
    save_cro_action_brief_pdf(
        CHART_DIR,
        df,
        win_by_quarter,
        win_by_lead,
        win_by_industry,
        sfs,
        actionable,
        alerts,
    )


if __name__ == "__main__":
    main()
