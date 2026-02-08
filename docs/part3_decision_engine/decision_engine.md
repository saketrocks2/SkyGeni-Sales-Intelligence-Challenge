# Decision Engine (Phase 3 – Option B: Win Rate Driver Analysis)

## Problem definition
Identify which factors are **hurting or improving win rate**, and translate those factors into
actionable playbooks that a CRO/RevOps team can execute.

## Modeling approach (simple + interpretable)
- **Model:** Logistic Regression with one‑hot encoded categorical features.
- **Why:** Clear coefficients and odds ratios make it easy to interpret and explain.
- **Not the goal:** Kaggle‑style accuracy. We prioritize interpretability and business usefulness.

## Why this model (and why not accuracy‑optimized)
This decision engine is meant to **drive action**, not win benchmarks. Logistic regression is the right tradeoff because it is stable, interpretable, and easy to map to playbooks. A more complex model might marginally improve AUC, but would reduce transparency, complicate governance, and slow adoption by CRO/RevOps. In a real sales org, **trust and explainability beat small accuracy gains**.

## What it does
The decision engine identifies win-rate drivers and maps them to actionable playbooks.
It outputs:
- Driver coefficients and odds ratios
- Driver stability (sign agreement)
- Playbook actions by segment

## How a sales leader uses it
1) Review `outputs/driver_narratives.md` for top positive/negative drivers.
2) Apply the recommended playbook to top negative drivers.
3) Use `outputs/playbook_actions.csv` to prioritize by segment size and odds ratio.

## Example
If `lead_source=Partner` is a negative driver, the playbook is:
- tighten qualification criteria
- improve routing rules
- add enablement for partner sales motion

## Limitations (important)
- **Correlation only:** drivers indicate association, not causal impact.
- **Feature limits:** missing activity, pricing, and product‑usage signals reduce explanatory power.
- **Segment bias risk:** some segments may have small sample sizes; interpret with care.
- **No intervention proof:** playbook actions should be validated with experiments.

## Outputs
- `outputs/driver_analysis.csv`
- `outputs/driver_stability.csv`
- `outputs/playbook_actions.csv`
- `outputs/driver_narratives.md`
