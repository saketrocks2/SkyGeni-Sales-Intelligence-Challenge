# Win Rate Driver Analysis

Model accuracy: 53.10%, ROC-AUC: 48.52%

Note: predictive signal is modest; use driver directions for guidance, not deterministic rules.
Note: sales_rep_id excluded from the driver model to keep drivers actionable at segment level.

## Top Positive Drivers
- cat__deal_stage_Negotiation (coef=0.084, odds=1.09)
- cat__industry_FinTech (coef=0.061, odds=1.06)
- cat__deal_stage_Closed (coef=0.060, odds=1.06)
- num__deal_amount (coef=0.034, odds=1.03)
- cat__lead_source_Inbound (coef=0.033, odds=1.03)

## Top Negative Drivers
- cat__deal_stage_Qualified (coef=-0.156, odds=0.86)
- cat__industry_EdTech (coef=-0.082, odds=0.92)
- cat__lead_source_Referral (coef=-0.071, odds=0.93)
- cat__lead_source_Partner (coef=-0.066, odds=0.94)
- cat__product_type_Enterprise (coef=-0.060, odds=0.94)

## Driver Stability (Bootstrap)
- cat__deal_stage_Negotiation (pos_sign_rate=0.84, neg_sign_rate=0.16)
- cat__industry_FinTech (pos_sign_rate=0.94, neg_sign_rate=0.06)
- cat__deal_stage_Closed (pos_sign_rate=0.78, neg_sign_rate=0.22)
- num__deal_amount (pos_sign_rate=0.94, neg_sign_rate=0.06)
- cat__lead_source_Inbound (pos_sign_rate=0.60, neg_sign_rate=0.40)