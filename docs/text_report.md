# Text Report

- Test macro-F1: 0.955448

## Confusion matrix

| | app_or_account | food_quality | late_delivery | payment_failure | refund_status | wrong_or_missing_item |
|---|---|---|---|---|---|---|
| app_or_account | 29 | 0 | 0 | 1 | 0 | 0 |
| food_quality | 0 | 29 | 0 | 0 | 1 | 0 |
| late_delivery | 1 | 0 | 29 | 0 | 0 | 0 |
| payment_failure | 0 | 0 | 0 | 30 | 0 | 0 |
| refund_status | 1 | 0 | 0 | 1 | 27 | 1 |
| wrong_or_missing_item | 0 | 0 | 1 | 0 | 1 | 28 |

## PyTorch embedding network
- Architecture: 384 -> 128 ReLU -> Dropout 0.2 -> 64 ReLU -> 6 logits
- Loss: CrossEntropyLoss; optimizer: Adam; learning rate: 0.001; weight decay: 1e-4; 100 epochs
- Test macro-F1: 0.988886

| epoch | training loss |
|---:|---:|
| 10 | 1.734537 |
| 20 | 1.590599 |
| 30 | 1.314900 |
| 40 | 0.944350 |
| 50 | 0.598695 |
| 60 | 0.358075 |
| 70 | 0.222521 |
| 80 | 0.147623 |
| 90 | 0.101528 |
| 100 | 0.080968 |
