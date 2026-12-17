import os
import joblib
import pandas as pd
import numpy as np
import torch
from torch import nn
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from src.text import preprocess
from src.rag import embed

def train_ticket_classifier():
    os.makedirs("models", exist_ok=True)
    df = pd.read_csv("data/raw/tickets.csv")
    text = df["ticket_text"].map(preprocess)
    X_train, X_test, y_train, y_test = train_test_split(
        text, df["category"], test_size=0.2, random_state=42, stratify=df["category"]
    )
    pipeline = Pipeline([
        ("tfidf", TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True)),
        ("classifier", LogisticRegression(max_iter=2000, random_state=42))
    ])
    pipeline.fit(X_train, y_train)
    joblib.dump(pipeline, "models/ticket_tfidf_v1.pkl")
    pred = pipeline.predict(X_test)
    report = classification_report(y_test, pred, zero_division=0, output_dict=True)
    cm = confusion_matrix(y_test, pred, labels=pipeline.classes_)
    lines = ["# Text Report", "", f"- Test macro-F1: {report['macro avg']['f1-score']:.6f}",
             "", "## Confusion matrix", "", "| | " + " | ".join(pipeline.classes_) + " |",
             "|---|" + "|".join(["---"] * len(pipeline.classes_)) + "|"]
    for label, row in zip(pipeline.classes_, cm):
        lines.append("| " + label + " | " + " | ".join(str(v) for v in row) + " |")
    open("docs/text_report.md", "w", encoding="utf-8").write("\n".join(lines))
    X_embeddings = embed(df["ticket_text"].map(lambda s: s if len(str(s)) < 500 else str(s)[:500]).tolist())
    assert X_embeddings.shape[1] == 384
    classes = sorted(df["category"].unique())
    class_to_index = {name: i for i, name in enumerate(classes)}
    y_all = df["category"].map(class_to_index).to_numpy()
    train_indices, test_indices = train_test_test = train_test_split(
        np.arange(len(df)), test_size=0.2, random_state=42, stratify=y_all
    )
    X_tensor = torch.tensor(X_embeddings, dtype=torch.float32)
    y_tensor = torch.tensor(y_all, dtype=torch.long)
    network = nn.Sequential(
        nn.Linear(384, 128),
        nn.ReLU(),
        nn.Dropout(0.2),
        nn.Linear(128, 64),
        nn.ReLU(),
        nn.Linear(64, len(classes)),
    )
    criterion = nn.CrossEntropyLoss()
    optimizer = torch.optim.Adam(network.parameters(), lr=0.001, weight_decay=1e-4)
    loss_points = []
    network.train()
    for epoch in range(1, 101):
        optimizer.zero_grad()
        logits = network(X_tensor[train_indices])
        loss = criterion(logits, y_tensor[train_indices])
        loss.backward()
        optimizer.step()
        if epoch % 10 == 0:
            loss_points.append((epoch, float(loss.item())))
    network.eval()
    with torch.no_grad():
        test_logits = network(X_tensor[test_indices])
        mlp_pred = test_logits.argmax(dim=1).numpy()
    mlp_true = y_tensor[test_indices].numpy()
    mlp_report = classification_report(
        mlp_true, mlp_pred, labels=list(range(len(classes))), target_names=classes,
        zero_division=0, output_dict=True
    )
    torch.save({
        "state_dict": network.state_dict(),
        "classes": classes,
        "architecture": "384->128 ReLU Dropout->64 ReLU->6",
        "learning_rate": 0.001,
    }, "models/ticket_mlp_v1.pt")
    with open("docs/text_report.md", "a", encoding="utf-8") as f:
        f.write("\n\n## PyTorch embedding network\n")
        f.write("- Architecture: 384 -> 128 ReLU -> Dropout 0.2 -> 64 ReLU -> 6 logits\n")
        f.write("- Loss: CrossEntropyLoss; optimizer: Adam; learning rate: 0.001; weight decay: 1e-4; 100 epochs\n")
        f.write("- Test macro-F1: {:.6f}\n".format(mlp_report["macro avg"]["f1-score"]))
        f.write("\n| epoch | training loss |\n|---:|---:|\n")
        for epoch, loss in loss_points:
            f.write(f"| {epoch} | {loss:.6f} |\n")
    return report["macro avg"]["f1-score"]
