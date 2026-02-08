# Alert Policy (Phase 4)

## Objective
Prioritize alerts by revenue risk and operational bottlenecks.

## Alert Severity
- **High:** top 20% revenue_at_risk
- **Medium:** 50–80% percentile
- **Low:** bottom 50%

## Triggers
1) Revenue-at-risk for a segment exceeds threshold.
2) Win rate drops by >2 pp QoQ in a key segment.
3) Stage friction exceeds 75th percentile baseline.

## Example Alerts
- "Partner lead source revenue-at-risk is 1.1M (high)."
- "Qualified stage friction +12% vs baseline (medium)."
- "Europe region win rate drop -3.5 pp QoQ (high)."

## Cadence
- **Daily**: detect high-severity alerts
- **Weekly**: consolidated summary
- **Monthly**: baseline recalibration

## Output
- `outputs/alert_priority.csv`
