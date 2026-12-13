# Analytical dictionary

Grain and joins follow the [build guide](dashboard_guide.md). record_id is the one-based source row position. Repeated people cannot be identified.

| Source | Grain | Meaning |
|---|---|---|
| customer_profiles | record_id | age in years, occupation job, marital status, education, credit default, yearly average balance in EUR, housing and personal loan status |
| campaign_performance | record_id | contact channel, last day and month, duration seconds, current contact count campaign, prior contact count previous, pdays elapsed since previous campaign or -1, prior outcome poutcome, subscription y (1 yes, 0 no) |
| customer_segments | record_id | segment 0–4 and training profile name |
| cluster_profiles | segment | full population count, share, mean age and balance, loan proportions, previous contact and success shares, response rate, training-only rate for ranking and suggested action |
| customer_predictions | test record_id | actual y, positive class score, thresholded class, score decile (1 highest) |
| model_metrics | model and period | training AUC and gap on validation rows, classification rates, ROC area, average precision, probability losses, top-fraction lifts and validation threshold |
| feature_importance | predictor | validation AUC loss and standard deviation after permutation |
| marketing_simulation | strategy and fraction | selected count, conversions, rate, cost, contribution, profit, cost per acquisition, ROI and relative improvement in percentage points of 100, lift ratio and central random rate interval. Random conversions are averages |

## Derived fields

- age_group splits at 30, 40, 50 and 60 for life-stage comparisons. balance_category splits at 0, 1000 and 5000 EUR for liquidity comparisons.
- has_personal_loan and has_housing_loan mark yes. total_loan_types sums both. financial_obligation_category labels zero, one or two types to compare obligations.
- previously_contacted marks pdays other than -1. days_since_previous_contact replaces -1 with zero alongside this flag for recency. previous_campaign_success marks prior success for historical engagement.
- campaign_contact_group bins calls into 1, 2–3, 4–6 and 7+ for intensity analysis. month_number orders January through December. Both are descriptive only.
- Unknown is a retained category. Fractional rates span 0–1. roi_pct and improvement_pct use 100 for 100%. Undefined simulation ratios use zero as a display convention.
