# Subscription propensity | Logistic

Full run. Rank records before outreach. Historical fields must be available at scoring. No call date, channel, contact count, duration, identifier or label enters the model. Assess fairness and calibration on a later campaign before deployment. Class weighting and changing prevalence can distort probabilities.

| split      |     n |      rate |   first |   last |
|:-----------|------:|----------:|--------:|-------:|
| train      | 31647 | 0.0581414 |       1 |  31647 |
| validation |  6782 | 0.115158  |   31648 |  38429 |
| test       |  6782 | 0.393394  |   38430 |  45211 |

## Validation selection by ROC-AUC

| model            |   train_auc |     gap |   accuracy |   precision |   recall |     f1 |   roc_auc |   average_precision |   log_loss |   brier |   lift10 |   lift20 |   threshold |
|:-----------------|------------:|--------:|-----------:|------------:|---------:|-------:|----------:|--------------------:|-----------:|--------:|---------:|---------:|------------:|
| Logistic         |      0.6049 | -0.0763 |     0.79   |      0.2474 |   0.4033 | 0.3067 |    0.6811 |              0.2591 |     0.5882 |  0.1996 |   2.7665 |   2.0749 |      0.5344 |
| Forest           |      0.8172 |  0.1437 |     0.7782 |      0.2412 |   0.4315 | 0.3095 |    0.6735 |              0.2388 |     0.5105 |  0.1641 |   2.536  |   2.1005 |      0.4664 |
| XGBoost          |      0.642  | -0.0238 |     0.8313 |      0.2811 |   0.2983 | 0.2894 |    0.6658 |              0.2345 |     0.3646 |  0.1016 |   2.6128 |   1.9084 |      0.0776 |
| GradientBoosting |      0.6775 |  0.02   |     0.6794 |      0.1875 |   0.5352 | 0.2777 |    0.6575 |              0.2114 |     0.3625 |  0.1015 |   2.1645 |   1.8507 |      0.0592 |
| Tree             |      0.643  |  0.0158 |     0.738  |      0.1978 |   0.4174 | 0.2684 |    0.6272 |              0.1901 |     0.8267 |  0.2215 |   1.7163 |   1.8764 |      0.5849 |
| Dummy            |      0.5    |  0      |     0.1152 |      0.1152 |   1      | 0.2065 |    0.5    |              0.1152 |     0.3806 |  0.1051 |   1.4729 |   1.0118 |      0.0581 |

Gap is training minus validation AUC. A positive gap can reflect overfitting or drift. Negative gaps can reflect an easier later period. The largest gap was 0.144. XGBoost uses expanding training windows. The secondary random benchmark uses development rows only and fixed defaults at 0.5.

## Locked chronological test

Validation F1 threshold 0.5344. Test ROC-AUC 0.6586 (0.85 goal missed), average precision 0.5617, precision 0.4868, recall 0.6758, F1 0.5659, Brier 0.2489. Confusion matrix by actual class [[2213, 1901], [865, 1803]]. Permutation drops measure reliance, not causal effects.

![ROC](figures/roc.png)
![Precision and recall](figures/pr.png)
