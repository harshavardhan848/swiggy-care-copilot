| file name | training data file | model type | key hyperparameters | test ROC AUC | test F1 | date |
|---|---|---|---|---:|---:|---|
| model_v1.pkl | data/processed/orders_model.csv | Logistic regression | max_iter=1000, random_state=42 | 0.789552 | 0.406250 | 2026-12-17 |
| model_v2.pkl | data/processed/orders_model.csv | Random forest | {'max_depth': 8, 'n_estimators': 350} | 0.774233 | 0.413223 | 2026-12-17 |