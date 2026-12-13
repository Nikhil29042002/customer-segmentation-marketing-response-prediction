# Campaign decision brief

The 45,211 records contain 5,289 subscriptions, 0 exact duplicate rows and 3,766 negative balances. We retained all records. The database refresh executed 29 queries.

At 20% reach (1356 contacts), model ranking selected 892 historical subscribers (65.78%) versus 39.28% for random targeting. The central 95% range of 1,000 random draws was 37.02% to 41.74%. Relative improvement was 67.46% (25% goal met).

Assuming EUR 2 per contact and EUR 100 per subscription gives EUR 86,488 net contribution and 3189.1% ROI. These hypothetical figures credit every observed conversion. Run a randomized holdout pilot to measure incremental returns before scaling.

| strategy   |   fraction |   random_low |   random_high |   targeted |   conversions |   rate |   cost |   contribution |   profit |    cpa |   roi_pct |   lift |   improvement_pct |
|:-----------|-----------:|-------------:|--------------:|-----------:|--------------:|-------:|-------:|---------------:|---------:|-------:|----------:|-------:|------------------:|
| Random     |        0.1 |       0.3599 |        0.4277 |        678 |       266.986 | 0.3938 |   1356 |        26698.6 |  25342.6 | 5.0789 |   1868.92 | 1      |            0      |
| Model      |        0.1 |       0.3599 |        0.4277 |        678 |       465     | 0.6858 |   1356 |        46500   |  45144   | 2.9161 |   3329.2  | 1.7417 |           74.1664 |
| Segment    |        0.1 |       0.3599 |        0.4277 |        678 |       251     | 0.3702 |   1356 |        25100   |  23744   | 5.4024 |   1751.03 | 0.9401 |           -5.9876 |
| Random     |        0.2 |       0.3702 |        0.4174 |       1356 |       532.658 | 0.3928 |   2712 |        53265.8 |  50553.8 | 5.0914 |   1864.08 | 1      |            0      |
| Model      |        0.2 |       0.3702 |        0.4174 |       1356 |       892     | 0.6578 |   2712 |        89200   |  86488   | 3.0404 |   3189.09 | 1.6746 |           67.462  |
| Segment    |        0.2 |       0.3702 |        0.4174 |       1356 |       522     | 0.385  |   2712 |        52200   |  49488   | 5.1954 |   1824.78 | 0.98   |           -2.0009 |
| Random     |        0.3 |       0.3754 |        0.4108 |       2035 |       800.418 | 0.3933 |   4070 |        80041.8 |  75971.8 | 5.0848 |   1866.63 | 1      |            0      |
| Model      |        0.3 |       0.3754 |        0.4108 |       2035 |      1185     | 0.5823 |   4070 |       118500   | 114430   | 3.4346 |   2811.55 | 1.4805 |           48.0476 |
| Segment    |        0.3 |       0.3754 |        0.4108 |       2035 |       768     | 0.3774 |   4070 |        76800   |  72730   | 5.2995 |   1786.98 | 0.9595 |           -4.0501 |
| Random     |        0.5 |       0.3816 |        0.4052 |       3391 |      1334.17  | 0.3934 |   6782 |       133417   | 126635   | 5.0833 |   1867.23 | 1      |            0      |
| Model      |        0.5 |       0.3816 |        0.4052 |       3391 |      1692     | 0.499  |   6782 |       169200   | 162418   | 4.0083 |   2394.84 | 1.2682 |           26.8201 |
| Segment    |        0.5 |       0.3816 |        0.4052 |       3391 |      1129     | 0.3329 |   6782 |       112900   | 106118   | 6.0071 |   1564.7  | 0.8462 |          -15.3783 |

## Segments

Five groups serve campaign planning. Training silhouette 0.1649 versus a peak of 0.4435 at k=2. Separation alone does not support choosing five. Treat overlapping profiles as messaging hypotheses.

|   segment |   records |    age |   balance |   personal |   housing |   prior_contact |   prior_success |   conversion |   share | name                        | action                                  |   training_rate |
|----------:|----------:|-------:|----------:|-----------:|----------:|----------------:|----------------:|-------------:|--------:|:----------------------------|:----------------------------------------|----------------:|
|         0 |     14704 | 34.883 |   812.849 |      0.176 |     1     |           0     |           0     |        0.067 |   0.325 | Housing borrowers           | Offer a low-minimum savings explanation |           0.053 |
|         1 |       940 | 43.865 | 15981.7   |      0.054 |     0.436 |           0.076 |           0.017 |        0.123 |   0.021 | Higher balances             | Test deposit term comparisons           |           0.068 |
|         2 |     12314 | 52.861 |  1193.46  |      0.171 |     0.398 |           0     |           0     |        0.091 |   0.272 | Older, mixed housing status | Test an introductory savings guide      |           0.054 |
|         3 |      8186 | 40.908 |  1373.63  |      0.137 |     0.625 |           1     |           0.183 |        0.231 |   0.181 | Prior contacts              | Test a follow-up message                |           0.048 |
|         4 |      9067 | 34.28  |   956.653 |      0.152 |     0     |           0     |           0     |        0.13  |   0.201 | Younger, no housing loan    | Test an introductory savings guide      |           0.073 |

See [historical patterns](business_insights/patterns.md) and [model evaluation](model_card.md).
