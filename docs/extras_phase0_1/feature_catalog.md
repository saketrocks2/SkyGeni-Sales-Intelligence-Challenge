# Feature Catalog (Phase 1)

## Current fields (from dataset)
- deal_id
- created_date
- closed_date
- deal_stage
- deal_amount (ACV)
- sales_rep_id
- industry
- region
- product_type
- lead_source
- sales_cycle_days
- outcome (Won/Lost)

## Derived features (already used)
- created_month
- created_quarter
- closed_month
- closed_quarter
- computed_cycle_days

## High-value missing features (add next)
1) Sales activity signals
   - calls_count, emails_count, meetings_count
   - days_since_last_activity
   - activity_velocity (activities per week)

2) Pricing and commercial signals
   - discount_rate
   - list_price vs final_price
   - payment_terms

3) Product engagement
   - POC_started, POC_completed
   - product_usage_score
   - trial_length_days

4) Competitive and loss reasons
   - primary_competitor
   - loss_reason

5) Rep and account context
   - rep_tenure_months
   - account_size (employees, revenue)
   - expansion vs new logo

## Feature intent
- Activity features improve early risk and cycle prediction.
- Pricing features explain win/loss variance.
- Product engagement shows purchase readiness.
- Competitive features clarify deal risk in late stages.
- Rep/context features support coaching and enablement.
