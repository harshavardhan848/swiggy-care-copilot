import os
from datetime import date
import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, f1_score, precision_score, recall_score, confusion_matrix
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score, GridSearchCV
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier

def prepare_model_data(path="data/processed/orders_model.csv"):
    df = pd.read_csv(path)
    y = df["refund_requested"]
    excluded = ["refund_requested", "order_id", "customer_id", "order_date", "city",
                "membership_level", "distance_band"]
    X = df.drop(columns=[c for c in excluded if c in df])
    X = pd.get_dummies(X, columns=["segment"] if "segment" in X else [], dtype=int)
    return X, y

def train_all():
    os.makedirs("models", exist_ok=True)
    X, y = prepare_model_data()
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    numeric = X_train.columns.tolist()
    pipe = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
        ("model", LogisticRegression(max_iter=1000, random_state=42))
    ])
    pipe.fit(X_train, y_train)
    artifact = {"model": pipe, "columns": numeric}
    joblib.dump(artifact, "models/model_v1.pkl")

    rf = RandomForestClassifier(n_estimators=250, oob_score=True, random_state=42, n_jobs=-1,
                                class_weight="balanced")
    rf.fit(X_train, y_train)
    rf_probs = rf.predict_proba(X_test)[:, 1]
    rf_pred = (rf_probs >= 0.3).astype(int)

    grid = GridSearchCV(
        RandomForestClassifier(random_state=42, oob_score=False, n_jobs=-1),
        {"n_estimators": [150, 250, 350], "max_depth": [None, 8, 16]},
        scoring="roc_auc", cv=5
    )
    grid.fit(X_train, y_train)
    champion = grid.best_estimator_
    champion.fit(X_train, y_train)
    joblib.dump({"model": champion, "columns": numeric}, "models/model_v2.pkl")

    def metrics(model, Xtest, ytest):
        probs = model.predict_proba(Xtest)[:, 1]
        pred = (probs >= 0.3).astype(int)
        return {
            "precision": precision_score(ytest, pred, zero_division=0),
            "recall": recall_score(ytest, pred, zero_division=0),
            "f1": f1_score(ytest, pred, zero_division=0),
            "roc_auc": roc_auc_score(ytest, probs),
        }
    champion_metrics = metrics(champion, X_test, y_test)
    baseline_metrics = metrics(pipe, X_test, y_test)
    lines = [
        "# Modelling Report",
        "",
        "## Split",
        f"- Train: {len(y_train)} rows; class counts: {y_train.value_counts().to_dict()}",
        f"- Test: {len(y_test)} rows; class counts: {y_test.value_counts().to_dict()}",
        "",
        "## Champion",
        f"- {grid.best_params_}",
        f"- Test ROC AUC: {champion_metrics['roc_auc']:.6f}",
        f"- Test F1: {champion_metrics['f1']:.6f}",
    ]
    open("docs/modelling_report.md", "w", encoding="utf-8").write("\n".join(lines))

    registry = [
        "| file name | training data file | model type | key hyperparameters | test ROC AUC | test F1 | date |",
        "|---|---|---|---|---:|---:|---|",
        f"| model_v1.pkl | data/processed/orders_model.csv | Logistic regression | max_iter=1000, random_state=42 | {baseline_metrics['roc_auc']:.6f} | {baseline_metrics['f1']:.6f} | {date.today().isoformat()} |",
        f"| model_v2.pkl | data/processed/orders_model.csv | Random forest | {grid.best_params_} | {champion_metrics['roc_auc']:.6f} | {champion_metrics['f1']:.6f} | {date.today().isoformat()} |",
    ]
    open("models/model_registry.md", "w", encoding="utf-8").write("\n".join(registry))
    return champion_metrics
