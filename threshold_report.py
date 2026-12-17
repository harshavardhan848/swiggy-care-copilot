import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.metrics import precision_score, recall_score, f1_score, confusion_matrix
from src.train import prepare_model_data
import joblib

X, y = prepare_model_data()
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
artifact = joblib.load("models/model_v2.pkl")
model = artifact["model"]
probs = model.predict_proba(X_test)[:, 1]
lines=["", "## Measured decision-threshold table", "", "| threshold | TP | FP | TN | FN | precision | recall | F1 | total cost INR |", "|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
for threshold in [0.2,0.3,0.4,0.5]:
    pred=(probs>=threshold).astype(int)
    tn,fp,fn,tp=confusion_matrix(y_test,pred).ravel()
    precision=precision_score(y_test,pred,zero_division=0)
    recall=recall_score(y_test,pred,zero_division=0)
    f1=f1_score(y_test,pred,zero_division=0)
    cost=fp*15+fn*120
    lines.append(f"| {threshold:.1f} | {tp} | {fp} | {tn} | {fn} | {precision:.6f} | {recall:.6f} | {f1:.6f} | {cost} |")
open("docs/modelling_report.md","a",encoding="utf-8").write("\n"+"\n".join(lines))
