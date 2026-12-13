# Technical interview guide

1. **What is predicted?** Whether a term deposit subscription was recorded, using information available before outreach.
2. **What is the analytical unit?** A source row. The data cannot establish unique customer identity.
3. **How is the source protected?** The loader verifies SHA-256, checks exact archive members and refuses conflicting files.
4. **Why retain negative balances?** They may represent genuine overdrafts and contain liquidity information.
5. **How is missing history encoded?** A separate contact flag distinguishes pdays of -1 from an elapsed value of zero.
6. **Why exclude duration?** It becomes known after the call and would leak future information.
7. **Why omit campaign counts?** They describe attempts during the campaign being planned.
8. **How are unseen occupations handled?** OneHotEncoder ignores new levels and emits zeros for that feature block.
9. **Why preserve order?** Testing later records approximates scoring a future period under changing response rates.
10. **How large was the shift?** Positive prevalence rose from 5.81% in training to 39.34% in testing.
11. **How is the benchmark isolated?** Its stratified random split uses the development period only.
12. **Which model won?** Logistic regression led validation ROC-AUC at 0.6811.
13. **What does the dummy classifier show?** Constant probabilities yield ROC-AUC 0.5 regardless of the dominant class.
14. **How was XGBoost tuned?** RandomizedSearchCV sampled depth, learning rate and minimum child weight using three forward splits.
15. **How was imbalance addressed?** Balanced class weights, average precision and validation threshold selection reduce reliance on accuracy.
16. **How was the threshold chosen?** The validation precision-recall curve gave maximum F1 near 0.5344.
17. **What suggests overfitting?** Forest training AUC exceeded validation by about 0.144. Drift may also contribute.
18. **What does permutation importance measure?** The validation ROC-AUC decrease when one input is shuffled, conditional on the other available signals.
19. **Why five segments?** The brief requires five messaging groups. Two had stronger sampled separation.
20. **What did PCA preserve?** The first two axes explained 37.9% of training variance. Clustering used the full transformed space.
21. **How are segments ranked?** Only training outcomes determine the segment rates. Ties are shuffled with seed 42.
22. **How is random uncertainty estimated?** A thousand hypergeometric draws reproduce equal-size random selections without replacement.
23. **How is lift calculated?** Divide the selected response rate by the baseline rate. At 20% reach the simulated ratio was about 1.67.
24. **How does SQL avoid duplicate counts?** Unique row keys and separate strategy-by-budget facts keep scenarios out of record joins.
25. **Why is simulated ROI insufficient for rollout?** Some subscribers would convert anyway. A randomized control is needed to estimate incremental profit.
