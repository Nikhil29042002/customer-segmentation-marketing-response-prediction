# Project completion report

Verified on 13 December 2026 in the existing Windows workspace. Python 3.12 full mode, SQLite and R 4.6.2 completed. Power BI Desktop loaded all four pages.

| Measure | Result |
|---|---:|
| Records analyzed | 45,211 |
| Original columns | 17 |
| Subscriptions | 5,289 (11.70%) |
| Customer segments | 5 |
| Training silhouette on 3,000 seeded rows | 0.1649 |
| Selected classifier | Logistic regression |
| Test ROC-AUC | 0.6586 |
| Accuracy | 59.22% |
| Precision | 48.68% |
| Recall | 67.58% |
| F1 | 0.5659 |
| Random baseline at 20% reach | 39.28% |
| Segment targeting | 38.50% |
| Model targeting | 65.78% |
| Relative conversion improvement | 67.46% |
| Estimated marketing ROI | 3,189.09% |
| SQL analyses executed and replayed | 29 |
| Pytest | 47 passed |

## Decision and limitations

The 0.85 AUC goal was missed. The simulation met the 25% relative improvement objective. Among 1,356 selected test records, 892 subscribed versus 532.658 on average across 1,000 random draws. The central 95% random rate range was 37.02%–41.74%. Hypothetical EUR 2 per contact and EUR 100 contribution per success give EUR 2,712 cost and EUR 86,488 net contribution. This credits every observed subscription. Use a randomized pilot to measure incremental returns.

## Verification

- Source ZIP SHA-256 matched prepare.py. No dataset download occurred. Zero exact duplicates and zero nulls. Retained 3,766 negative balances, 4,729 balance IQR flags and unknown levels.
- Training, validation and test sizes were 31,647, 6,782 and 6,782. Positive prevalence rose from 5.81% to 11.52% to 39.34%. File order approximates time. Customer overlap cannot be ruled out without unique customer IDs.
- No row-level leakage detected. Predictor allowlists exclude label, ID, duration, current date, contact count and channel. [Audit tests](tests/test_audit.py) verified training-only scaler moments, categories, PCA sample count, segment priorities, disjoint test rows and metrics recomputed from predictions. Validation selected model and threshold. The secondary random benchmark uses development rows only. Availability of prior history and balance at scoring is assumed.
- Two clusters had stronger silhouette (0.4435) than the required five. Treat profiles as messaging hypotheses. Check calibration and subgroup performance before deployment.
- All 29 SQL results matched CSV exports. Integrity and foreign key checks passed. Two isolated quick rebuilds reproduced predictions. README figures were checked against [quality](reports/metrics/quality.json), [historical rates](reports/business_insights/patterns.md), [clusters](reports/metrics/clusters.csv), [validation](reports/metrics/model_comparison.csv), [test scores](reports/metrics/model_metrics.json) and [simulation](reports/business_report.md).
- R 4.6.2 executed package setup, exploratory analysis, inference and independent numeric clustering. Personal loan holders had a 5.97 percentage-point lower observed response (chi-square 210.19, Cramér's V 0.068). Subscribers averaged EUR 500.55 higher balances (Welch 95% CI 401.77–599.33). The separate R logistic validation AUC was 0.6426 (95% CI 0.6206–0.6647). See [inference](reports/r_analysis/inference.txt), [session](reports/r_analysis/session.txt) and [cluster sensitivity](reports/r_analysis/numeric_validation.csv).
- Streamlit AppTest exercised six pages, individual scoring, valid and invalid uploads, probability agreement and budget changes. Local server health was checked separately. Browser layout was not manually reviewed.
- [Power BI project](powerbi/Marketing.pbip) has four pages, 55 visual containers and 20 slicers. Desktop loaded seven tables, three relationships and 29 measures. All four pages rendered after refresh. Selecting 0.20 and Model showed 1,356 contacts, 65.78% simulated response and 3,189.09% ROI. The saved project reopened with populated cards. See [opening instructions](powerbi/opening.md).
