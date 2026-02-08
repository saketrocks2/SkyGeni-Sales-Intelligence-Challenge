# Part 1 - Problem Framing

## 1) What is the real business problem
Win rate is falling while pipeline volume looks healthy. That combination points to conversion efficiency and predictability problems rather than a demand shortfall. The likely drivers are a mix shift (more low-quality sources, weaker regions or verticals) and execution friction (stage delays, inconsistent playbooks). The CRO needs a clear diagnosis of where the drop is coming from and which interventions deliver the highest revenue impact.

## 2) What key questions should  an AI system answer for the CRO
- Which segments (region, industry, lead source, product, stage) are below baseline and large enough to matter
- Is the win-rate decline driven by mix shift versus performance deterioration within the same segments
- Where is stage friction increasing (conversion and dwell time), and which cohorts are most affected
- Which actions yield the highest expected revenue lift (dollars at risk) and should be prioritized now
- Are drivers stable or drifting over time, and when should we intervene or re-tune playbooks

## 3) What metrics matter most for diagnosing win-rate issues
- Win rate by cohort (created quarter or month) and by segment
- Stage conversion and dwell time distribution (p50 and p75) by stage
- Stage Friction Score (SFS) to detect bottlenecks
- Pipeline Quality Index (PQI) = win rate * median deal size / median cycle
- Mix-shift contribution by segment (to separate mix versus performance)
- Revenue at risk and expected lift by segment (action prioritization)

## 4) What assumptions are you making
- Outcomes are final and correctly labeled (Won or Lost).
- Stage definitions are consistent across reps and time.
- Dataset reflects current GTM motions and is not missing major channels.
- No leakage from closed_date or post-close signals in the decision engine.
- This is correlation-based analysis; interventions require causal validation before scaling.
