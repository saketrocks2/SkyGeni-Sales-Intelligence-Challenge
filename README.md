# Sales Intelligence & Revenue Analytics Platform

This repo contains a complete ML-driven sales intelligence solution with production-grade decision engine and system design, optimized for business clarity and actionable insights.

## Executive Summary (CRO View)
1) Win rate dipped in the latest quarter, confirming the CRO complaint in the data.
2) Lead source and industry segments show persistent win-rate gaps that can be acted on.
3) Stage friction and cycle time are leading indicators for proactive intervention.

See `docs/part1_problem_framing/executive_summary.md` for a CEO/CRO brief with ROI framing.
See `docs/part1_problem_framing/problem_framing.md` for the full senior-level problem framing.

## Part 1 – Problem Framing
1) **Business problem:** win rate is falling while pipeline volume looks healthy, pointing to conversion efficiency and predictability problems (mix shift + execution friction) rather than top-of-funnel scarcity.
2) **Key questions for the CRO:**
   - Which segments (region, industry, lead source, product, stage) are below baseline and large enough to matter
   - Is the decline driven by mix shift vs performance deterioration within segments
   - Where is stage friction increasing (conversion + dwell time), and which cohorts are most affected
   - Which actions yield the highest expected revenue lift (dollars at risk) and should be prioritized now
   - Are drivers stable or drifting over time, and when should we intervene or re-tune playbooks
3) **Critical metrics:** win rate by cohort/segment, stage conversion + dwell-time distribution, SFS, PQI, mix-shift contribution, and revenue at risk by segment.
4) **Assumptions:** outcomes are final, stage definitions are consistent, no leakage from closed_date/post-close signals, dataset reflects current GTM motions, and this is correlation-based analysis pending causal validation.

## Part 2 – EDA + Insights
See `docs/part2_eda_insights/insights.md` for business-language insights and custom metrics (PQI and SFS).
Key outputs:
- `outputs/win_rate_by_quarter.csv`
- `outputs/segment_stats_*.csv`
- `outputs/mix_shift_*.csv`
- `outputs/actionable_segments.csv`
- Charts in `outputs/charts/` (if matplotlib is installed)
- Optional EDA notebook: `notebooks/eda.ipynb`

## Part 3 – Decision Engine (Option B: Win Rate Driver Analysis)
- Model: **Logistic Regression** with explainability (coefficients + odds ratios).
- `sales_rep_id` is excluded from driver modeling to keep drivers actionable at segment level.
- Output: `outputs/driver_analysis.csv`, `outputs/key_drivers.md`, `outputs/driver_stability.csv`.
- Playbook mapping: `outputs/playbook_actions.csv` + `outputs/driver_narratives.md`
- Usage notes: `docs/part3_decision_engine/decision_engine.md`

## Part 4 – Production-Grade Insights
- Alert prioritization by revenue risk: `outputs/alert_priority.csv`
- Alert policy: `docs/part4_system_design/alert_policy.md`
- System design: `docs/part4_system_design/system_design.md`

## Part 5 – Reflection
See `docs/part5_reflection/reflection.md`.

## Partwise File Map (Where to Look)
**Part 1 – Problem Framing**
- `docs/part1_problem_framing/executive_summary.md`
- `docs/part1_problem_framing/problem_framing.md`

**Part 2 – EDA + Insights**
- `docs/part2_eda_insights/insights.md`
- `docs/part2_eda_insights/data_profile.md`
- `notebooks/eda.ipynb`
- `outputs/charts/*`

**Part 3 – Decision Engine (Option B)**
- `docs/part3_decision_engine/decision_engine.md`
- `docs/part3_decision_engine/cro_action_brief.md`
- `outputs/driver_analysis.csv`
- `outputs/driver_stability.csv`
- `outputs/playbook_actions.csv`
- `outputs/driver_narratives.md`

**Part 4 – System Design**
- `docs/part4_system_design/system_design.md`
- `docs/part4_system_design/alert_policy.md`
- `docs/part4_system_design/data_contracts.md`
- `docs/part4_system_design/stakeholder_workflow.md`
- `outputs/charts/architecture_diagram_with_rationale.pdf`

**Part 5 – Reflection**
- `docs/part5_reflection/reflection.md`

**Extras (Phase 0–2 + Robustness)**
- `docs/extras_phase0_1/feature_catalog.md`
- `docs/extras_phase2/causal_plan.md`
- `docs/extras_phase2/roi_model.md`
- `docs/robustness/data_quality.md`
- `docs/robustness/model_eval.md`
- `docs/robustness/fairness_checks.md`
- `docs/robustness/benchmarking.md`
- `docs/robustness/drift_monitoring.md`
- CRO PDF: `outputs/charts/cro_action_brief.pdf`

## Code Structure (Refactor)
- `analysis.py` = Orchestrator entrypoint
- `src/config.py` = paths + config
- `src/data.py` = load + date features
- `src/stats.py` = EDA metrics + segment stats
- `src/modeling.py` = driver model + stability
- `src/reports.py` = markdown outputs
- `src/charts.py` = PNG + PDF chart outputs

## How to Run
```powershell
cd D:\Agentic_AI\SKYGEN_AGENT
& "C:\Users\30164983\AppData\Local\anaconda3\python.exe" -m pip install pandas numpy scikit-learn matplotlib seaborn
& "C:\Users\30164983\AppData\Local\anaconda3\python.exe" analysis.py
```

Primary outputs:
- `data_profile.md`
- `insights.md`
- `outputs/driver_analysis.csv`
- `outputs/key_drivers.md`
- `outputs/driver_stability.csv`

## Key Decisions
- Chose **Option B** to directly address win-rate drop.
- Chose **logistic regression** for interpretability over accuracy.
- Designed **custom metrics** PQI and SFS for actionable pipeline quality and friction.
- Added mix-shift analysis and segment impact scoring to drive prioritized actions.
