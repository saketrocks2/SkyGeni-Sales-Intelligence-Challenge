# ROI Model (Phase 2)

## Purpose
Quantify expected revenue impact from win-rate lift.

## Formula
Expected Revenue Impact = Pipeline Value * Win Rate Lift

## Inputs
- Pipeline Value = sum(deal_amount) in current period
- Lift (pp) = expected win-rate improvement from interventions

## Outputs
- `outputs/roi_scenarios.csv`

## Example
- Pipeline Value: 131.4M
- 1 pp lift = 1.31M revenue impact
- 2 pp lift = 2.63M revenue impact

Note: This is directional. Final ROI must be validated via causal experiments.
