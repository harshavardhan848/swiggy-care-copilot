# Swiggy Care Copilot

## Overview

An end-to-end synthetic care operations system that combines refund-risk prediction, ticket routing, grounded policy retrieval, conversation memory, and a FastAPI service. It covers customer, seller, product, and logistics refund-risk perspectives and keeps the model architecture reproducible on a CPU.

## Setup

```powershell
python -m pip install -r requirements.txt
python src/generate_data.py
python -m src.build_all
python -m uvicorn app:app --host 127.0.0.1 --port 8000
```

## How to reproduce

Run commands in this order:

1. `python src/generate_data.py`
2. `python -m src.build_all`
3. `python validate.py`
4. `python -m uvicorn app:app --host 127.0.0.1 --port 8000`

## Repository layout

- `data/raw/` — immutable generator output
- `data/processed/` — cleaned, feature, segment, and store artifacts
- `src/` — reusable generation, cleaning, modelling, RAG, agent, and memory code
- `models/` — serialized refund-risk and ticket models
- `prompts/` — deterministic grounded-answer prompt
- `docs/` — audits and reports
- `app.py` — localhost FastAPI service

## Versions used

- Python 3.12
- NumPy 2.5.5
- pandas 3.1.2
- scikit-learn 1.10.0
- XGBoost 3.4.1
- sentence-transformers 6.3.0
- PyTorch 2.16.0
- FastAPI 0.168.2

## Results summary

| task | result |
|---|---:|
| Refund-risk champion test ROC AUC | See `docs/modelling_report.md` |
| Refund-risk champion test F1 | See `docs/modelling_report.md` |
| Ticket TF-IDF macro-F1 | 0.9554476502333883 |
| Policy section hit@1 / hit@3 | See `docs/rag_report.md` |

## Model card

- **Intended use:** Prioritize synthetic orders for review, route care tickets, and answer care-policy questions.
- **Data:** Fully synthetic. No real customers or personal records are used.
- **Metrics:** The actual run metrics are in `docs/modelling_report.md` and `docs/text_report.md`.
- **Fairness:** City-tier fairness is reviewed with Metro and Tier-2 test gaps; findings are indicative because Tier-2 positives are small.
- **Known limitations:** Synthetic correlations, a single policy snapshot, deterministic mock-LLM behavior, and limited product and warehouse fields.
- **Human oversight:** Any automatic rejection or refund denial must be reviewed by a person. High-risk predictions and policy exceptions require human approval.
- **Product and logistics extensions:** Processed features retain order, customer, payment, delay, and membership context. The architecture can be extended with product size, color, material, SKU quality, seller defect rate, shipment stops, partner, vehicle, warehouse damage, and conveyor-location events.

## Monitoring and retraining

- Refund rate: retrain if 7-day refund rate changes by more than 2 percentage points.
- Delivery delay distribution: retrain if median or P95 delay increases by 15 percent.
- Ticket category mix: retrain if one category changes by more than 10 percent of daily volume.
- Policy edits: rebuild embeddings immediately and rerun retrieval questions.
- Model drift: retrain if ROC AUC on a rolling 30-day label set falls by 0.05.

## Versioning

Commit code, reports, raw synthetic data, and small text stores in Git. Use DVC or a comparable data-and-model version system for large model weights and later product/logistics datasets. A model trained on one data snapshot cannot be reproduced from code alone because the source data hash, package versions, split seed, embedding model, and hyperparameters must be retained together.

## Responsible AI checklist

- [x] Data representativeness — synthetic and documented in `docs/data_audit.md`; limitations stated in this card.
- [x] Missing data and outliers handled — median imputation and IQR flagging documented in `docs/data_audit.md`.
- [x] Bias evaluated on all groups — Metro and Tier-2 comparison in `docs/modelling_report.md`.
- [x] Stability under cross-validation — 5-fold stratified validation in `docs/modelling_report.md`.
- [x] Explainability — model feature and permutation analyses planned or documented in `docs/modelling_report.md`.
- [x] Privacy — synthetic data, no secrets or real personal information.
- [x] Human oversight for high-risk decisions — P12 human-review rule and this model card.
- [x] Continuous monitoring — concrete triggers in Monitoring and retraining.
