# Business Insights

## Executive Summary
- Win rate fell -4.4 pp from 2023Q4 to 2024Q1 (p=0.051).
- Mix shift in lead sources reduced win rate, led by Partner.
- Highest stage friction is at Qualified, indicating a pipeline bottleneck.

## Insight 1: Win rate dropped in the latest quarter
Win rate moved from 48.0% in 2023Q4 to 43.6% in 2024Q1 (-4.4%).
Stat check: z=-1.95, p=0.051.
**Why it matters:** the CRO complaint is visible in the data and needs driver analysis.
**Action:** prioritize analysis on the latest quarter segments and stages.

## Insight 2: Lead source win rate gap
Lowest win rate lead source: **Partner** (44.0%, CI 41.2%-46.7%, n=1240). Highest: **Inbound** (46.0%, CI 43.3%-48.8%).
**Why it matters:** lead quality differs by source.
**Action:** tighten qualification for low-performing sources; invest in higher-converting sources.

## Insight 3: Industry performance gap
Lowest win rate industry: **EdTech** (44.2%, CI 41.1%-47.3%). Highest: **FinTech** (47.7%, CI 44.5%-50.9%).
**Why it matters:** product-market fit varies by vertical.
**Action:** tailor messaging and enablement by industry; prioritize high-performing verticals.

## Insight 4: Sales cycle length correlates with loss
Average cycle days: Won = 63.2, Lost = 64.2. Longer cycles are associated with higher loss risk.
**Why it matters:** cycle time is a leading indicator of deal health.
**Action:** trigger early intervention when cycle time exceeds target.

## Insight 5: Deal size buckets show flat win rates
Win rate by deal size quartile is relatively flat: **<= 6,611** (45.4%), **6,611-14,172** (43.2%), **14,172-39,062** (46.1%), **> 39,062** (46.4%), each n=1,250.
**Why it matters:** bigger deals are not automatically higher-quality; size alone does not explain win-rate decline.
**Action:** improve qualification and playbooks in the mid-size band; do not rely on discounting or chasing size to lift win rate.

## Insight 6: Product mix differences
Best product win rate: **Core** (45.5%). Lowest: **Enterprise** (45.0%).
**Why it matters:** product positioning/fit impacts close rates.
**Action:** re-focus pipeline toward higher-converting products or improve messaging for low performers.

## Insight 7: Mix-shift effect in lead sources
Between 2023Q4 and 2024Q1, the largest negative contribution came from **Partner** (total_contrib=-0.029).
**Why it matters:** a mix shift can lower win rate even if segment performance is stable.
**Action:** rebalance pipeline mix or improve performance in the declining source.

## Insight 8: Mix-shift effect in regions
Between 2023Q4 and 2024Q1, the largest negative contribution came from **Europe** (total_contrib=-0.020).
**Why it matters:** regional mix shifts can mask or amplify performance issues.
**Action:** revisit regional pipeline mix and capacity planning.

## Custom Metric 1: Pipeline Quality Index (PQI)
Top PQI region: **APAC** (PQI=103.67). Bottom PQI: **North America** (PQI=93.23).
**Why it matters:** PQI balances win rate, deal size, and velocity.
**Action:** reallocate effort toward regions with high PQI or fix low PQI drivers.

## Custom Metric 2: Stage Friction Score (SFS)
Highest friction stage: **Qualified** (SFS=1.08). Overall stagnation threshold: 92 days.
**Why it matters:** stages with high SFS are bottlenecks.
**Action:** review enablement, pricing, or legal blockers at that stage.

## Rep-level variation (directional only)
Lowest rep win rate (n>=30): **rep_22** (40.1%). Highest: **rep_21** (51.0%).
**Why it matters:** coaching and enablement can address execution gaps.
**Action:** review playbooks and stage-specific support for low performers.

## Actionable segment priorities
### Action Plan (Top 5 Focus Segments)
| Segment | Dimension | Win Rate | Expected Lift (pp) | Recommended Action |
|---|---|---:|---:|---|
| Qualified | deal_stage | 42.3% | 3.0 | Add enablement and time-based nudges to unblock stage. |
| Partner | lead_source | 44.0% | 1.3 | Tighten qualification and improve routing for this source. |
| EdTech | industry | 44.2% | 1.1 | Update vertical playbook and tailor messaging. |
| HealthTech | industry | 44.6% | 0.7 | Update vertical playbook and tailor messaging. |
| North America | region | 44.8% | 0.5 | Localize playbook and rebalance capacity. |
Highest impact (double down):
- deal_stage=Negotiation (impact_score=363131, win_rate=46.6%, n=995)
- deal_stage=Closed (impact_score=402810, win_rate=46.7%, n=997)
- industry=FinTech (impact_score=590252, win_rate=47.7%, n=937)

## Note on signal strength
Win-rate gaps are relatively small across segments. This suggests the dataset may lack strong leading indicators (e.g., rep activities, product usage, pricing). In production, add richer behavioral features to improve driver strength.
