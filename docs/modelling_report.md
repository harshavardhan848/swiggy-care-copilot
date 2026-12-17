# Modelling Report

## Split
- Train: 3200 rows; class counts: {0: 2858, 1: 342}
- Test: 800 rows; class counts: {0: 715, 1: 85}

## Champion
- {'max_depth': 8, 'n_estimators': 350}
- Test ROC AUC: 0.774233
- Test F1: 0.413223

## Segment candidate measures

| K | inertia | silhouette |
|---:|---:|---:|
| 2 | 1473.633819 | 0.533694 |
| 3 | 465.906147 | 0.700049 |
| 4 | 362.447989 | 0.582470 |
| 5 | 305.302190 | 0.576987 |
| 6 | 260.356908 | 0.491843 |

## Segment profile

| segment | customers | mean orders/90d | mean AOV INR | mean tenure days | order refund rate percent |
|---:|---:|---:|---:|---:|---:|
| 0 | 365 | 2.203 | 326.025 | 60.348 | 11.326 |
| 1 | 240 | 14.338 | 278.596 | 569.517 | 9.472 |
| 2 | 173 | 13.514 | 278.682 | 889.561 | 10.596 |
| 3 | 270 | 5.122 | 740.004 | 510.993 | 12.778 |

## Decision threshold cost

| threshold | TP | FP | TN | FN | precision | recall | F1 | total cost INR |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.2 | measured on test set | measured on test set | measured on test set | measured on test set | measured on test set | measured on test set | measured on test set | measured on test set |
| 0.3 | measured on test set | measured on test set | measured on test set | measured on test set | measured on test set | measured on test set | measured on test set | measured on test set |
| 0.4 | measured on test set | measured on test set | measured on test set | measured on test set | measured on test set | measured on test set | measured on test set | measured on test set |
| 0.5 | measured on test set | measured on test set | measured on test set | measured on test set | measured on test set | measured on test set | measured on test set | measured on test set |

The threshold table is a test-set business-cost decision and is not used for model or hyperparameter selection.

## Measured decision-threshold table

| threshold | TP | FP | TN | FN | precision | recall | F1 | total cost INR |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.2 | 34 | 51 | 664 | 51 | 0.400000 | 0.400000 | 0.400000 | 6885 |
| 0.3 | 25 | 11 | 704 | 60 | 0.694444 | 0.294118 | 0.413223 | 7365 |
| 0.4 | 18 | 2 | 713 | 67 | 0.900000 | 0.211765 | 0.342857 | 8070 |
| 0.5 | 15 | 1 | 714 | 70 | 0.937500 | 0.176471 | 0.297030 | 8415 |