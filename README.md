# Customer Segmentation & Marketing Response Prediction

Which records should a bank prioritize when it can contact only one in five? In a historical replay, the highest-scoring 1,356 records contained 892 subscribers. Repeated random selection averaged 533. The model achieved **0.659 test ROC-AUC**, below the 0.85 goal. The replay exceeded the 25% relative improvement objective. It cannot establish how many subscriptions a call would cause.

[Decision brief](reports/business_report.md) · [Model card](reports/model_card.md) · [Power BI setup](powerbi/dashboard_guide.md) · [Feature definitions](powerbi/data_dictionary.md)

![Observed subscriptions under equal contact budgets](reports/figures/rate.png)

## Run on Windows

Use Python 3.12 x64 and select `.venv312\Scripts\python.exe` in VS Code. From the repository root in PowerShell, these commands work without activating a shell script. RemoteSigned applies to the child process only.

```powershell
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File .\setup.ps1
$env:Path = (Join-Path $PWD '.venv312\Scripts') + ';' + $env:Path
python main.py --full
python -m pytest -v
python -m streamlit run dashboard/app.py
```

The existing workspace already has the environment and full outputs. Launch directly with `.\.venv312\Scripts\python.exe -m streamlit run dashboard/app.py`. Stop with Ctrl+C. For a new checkout, setup installs the pinned Windows environment. Use `python main.py` for full defaults, `python main.py --quick` for fewer search candidates, trees and cluster restarts, or `python main.py --cost 3 --value 80` for different economics. Each run replaces the generated analytics. The PowerShell alternative is `powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File .\run_pipeline.ps1 --full`.

## Source and preparation

[UCI Bank Marketing](https://archive.ics.uci.edu/dataset/222/bank+marketing), Moro, Laureano and Cortez (2011), *Using Data Mining for Bank Direct Marketing: An Application of the CRISP-DM Methodology*, ESM 2011. Preserve the source citation in bank-names.txt.

The supplied bank+marketing.zip is preferred and SHA-256 checked. On an empty checkout the loader tries [UCI's archive](https://archive.ics.uci.edu/static/public/222/bank+marketing.zip). If offline, copy the original ZIP to the project root and rerun. Only allowlisted members are extracted. The sole analytical source is semicolon-delimited bank-full.csv inside bank.zip. Archive, generated tables, local environments, SQLite and serialized models are excluded from Git. The earlier workspace outputs/ folder is unrelated to this run.

All 45,211 rows and 17 source columns passed validation. There were no nulls or exact duplicates. Keep the 3,766 negative balances and 4,729 IQR-flagged balances because extremes may be genuine. Preserve unknown categories. Distinguish no prior contact from zero elapsed days. Encode y as 1 for yes and 0 for no. record_id denotes source row order. There is no verified customer identifier.

## Architecture

```mermaid
flowchart LR
  A[Local UCI ZIP] --> B[Validate and engineer]
  B --> C[EDA and notebooks]
  B --> D[Training profiles and K-Means]
  B --> E[Chronological classification]
  D --> F[Historical simulation]
  E --> F
  F --> G[SQLite and reports]
  F --> H[Power BI exports]
  H --> I[Streamlit]
  E --> I
  B --> J[R checks]
```

| Directory | Contents |
|---|---|
| src, tests | Python pipeline, inference and unit and integration tests |
| data/raw, data/processed, data/powerbi | Source files, engineered records and eight reporting tables |
| notebooks | Six analyses in workflow order. Open with Jupyter after the pipeline |
| database, sql | marketing.db, schema and 29 reusable analytical queries |
| models | Fitted classification, clustering and PCA objects |
| reports | Metrics, figures, SQL exports, model card and business brief |
| dashboard, powerbi, r_analysis | Streamlit app, Desktop build assets and R checks |

Python uses pandas, NumPy, SciPy, scikit-learn, XGBoost, joblib, SQLAlchemy, Requests, Matplotlib, Seaborn, Plotly, Streamlit, Jupyter and pytest. Run [optional R analyses](r_analysis/README.md) with tidyverse, ggplot2, cluster and pROC.

## What the records show

The overall subscription rate was 11.70%. Prior successes converted at 64.7% versus 12.6% for prior failures. The highest rates by age and occupation were 60+ (33.6%) and students (28.7%). March reached 52.0% across only 477 records. Higher balances had a weak positive rank association with response. Personal loan holders converted at 6.7% versus 12.7% for others. Seven or more calls coincided with 5.3% conversion versus 14.6% for one call. Campaign mix and repeated attempts on harder cases could explain those differences.

![Subscription by previous campaign outcome](reports/figures/response_poutcome.png)

Explore [comparisons with group sizes](reports/business_insights/patterns.md). SQL exports in reports/business_insights are numbered by statement within each script. Open database/marketing.db with any SQLite client and run sql/marketing_kpis.sql for propensity deciles, volume and hypothetical ROI. Schema creation belongs to the rebuild step. Primary keys prevent duplicate facts and foreign keys enforce record lineage.

## Five segments

K-Means fits training-only standardized age, balance and prior-contact status plus one-hot profile and prior outcome fields. PCA visualizes the feature space. Two components explain 37.9% of variance. We compared k from 2 through 10 using inertia, sampled silhouette, Davies–Bouldin and Calinski–Harabasz. The five-group planning objective produced silhouette 0.165 versus 0.444 for two groups. Use the five profiles to design message experiments. Ranking by training segment rates alone underperformed random selection at 20% reach.

![Cluster profile differences](reports/figures/profiles.png)

## Ranking before outreach

The original order gives 31,647 training rows, 6,782 validation rows and 6,782 final test rows. Positive shares rose from 5.81% to 11.52% to 39.34%. This shift limits generalization. A separate [stratified benchmark](reports/metrics/random_development.csv) uses only the first 85%.

An explicit predictor list excludes the identifier, current day, month, channel, duration, current attempt count and target. Pipelines learn scaling and unknown-tolerant one-hot encoding on training rows. Balanced class weights support logistic and tree models. RandomizedSearchCV tunes XGBoost with three expanding windows. Validation ROC-AUC selects the model and validation F1 selects its threshold.

| Candidate | Validation ROC-AUC |
|---|---:|
| Logistic regression | 0.6811 |
| Random forest | 0.6735 |
| XGBoost | 0.6658 |
| Gradient boosting | 0.6575 |
| Decision tree | 0.6272 |
| Dummy prior | 0.5000 |

The selected logistic model reached precision 48.68%, recall 67.58%, F1 0.5659 and average precision 0.5617 on the final period. Recency and prior outcome led validation permutation importance. Treat scores as rankings until calibration is verified under current prevalence.

![Test precision and recall](reports/figures/pr.png)

## Contact strategy

The simulation uses 1,000 uniform draws without replacement per budget. Model ties and training-rate segment ties use seeded shuffling. At 20% reach random targeting averaged 39.28% conversion, segment ranking 38.50% and model ranking 65.78%. Relative improvement over random was 67.46%. EUR 2 per contact and EUR 100 contribution per observed subscription yield EUR 2,712 cost, EUR 86,488 estimated net contribution and 3,189.1% simulated ROI. That large number assumes full credit for every subscription. See [sensitivity scenarios](reports/metrics/sensitivity.csv).

Start with a randomized pilot and measure incremental conversions, opt-outs and realized margin. Compare recency-based follow-up messages with introductory savings information. Check subgroup errors, consent and score calibration before operational use. Future work should add customer-level grouping, a later campaign holdout and incremental response modeling.

## Interactive use

Streamlit includes overview, EDA, segmentation, performance, scoring and ROI pages. Use the prediction page's template for CSV scoring. Results follow input order. Only load locally trained joblib files. For Power BI, follow the [PBIP opening instructions](powerbi/opening.md). The project has 27 base measures and two additional chart measures. All four pages rendered in Desktop. The refreshed report reopened with data, and the ROI slicers matched the Python simulation. R 4.6.2 executed all analyses. See the [completion report](PROJECT_COMPLETION_REPORT.md).
