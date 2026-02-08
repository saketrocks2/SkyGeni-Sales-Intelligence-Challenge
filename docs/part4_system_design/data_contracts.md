# Data Contracts (Phase 1)

## Schema expectations
- created_date: ISO date
- closed_date: ISO date
- outcome: Won | Lost
- deal_amount: positive numeric
- sales_cycle_days: integer days
- deal_stage: one of {Qualified, Proposal, Negotiation, Closed}
- lead_source: one of {Inbound, Outbound, Partner, Referral}
- product_type: one of {Core, Growth, Enterprise}

## Validation rules
1) deal_amount > 0
2) sales_cycle_days == (closed_date - created_date) within tolerance
3) created_date <= closed_date
4) outcome in allowed values
5) deal_stage in allowed list
6) lead_source in allowed list
7) product_type in allowed list

## Data quality checks
- Missing rate < 1% for any critical field
- Outlier detection for deal_amount (99th percentile review)
- Stage transition consistency (no backward jumps)
- Quarter-over-quarter volume deltas monitored

## Failure handling
- Reject rows violating schema
- Quarantine rows violating date consistency
- Alert on spikes in missing values or outliers
