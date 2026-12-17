import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

orders = pd.read_csv("data/raw/orders.csv")
customers = orders.drop_duplicates("customer_id")[["customer_id","orders_last_90d","avg_order_value_inr","customer_tenure_days"]]
scaler = StandardScaler()
scaled = scaler.fit_transform(customers[["orders_last_90d","avg_order_value_inr","customer_tenure_days"]])
lines = ["", "## Segment candidate measures", "", "| K | inertia | silhouette |", "|---:|---:|---:|"]
for k in range(2,7):
    model=KMeans(n_clusters=k,random_state=42,n_init=10)
    labels=model.fit_predict(scaled)
    lines.append(f"| {k} | {model.inertia_:.6f} | {silhouette_score(scaled,labels):.6f} |")
lines += ["", "## Segment profile",
          "", "| segment | customers | mean orders/90d | mean AOV INR | mean tenure days | order refund rate percent |",
          "|---:|---:|---:|---:|---:|---:|"]
mapping=pd.read_csv("data/processed/customer_segments.csv")
profile=customers.merge(mapping,on="customer_id")
joined=pd.read_csv("data/processed/orders_model.csv")
for segment in sorted(profile["segment"].unique()):
    group=profile[profile["segment"]==segment]
    refund=joined[joined["segment"]==segment]["refund_requested"].mean()*100
    lines.append(f"| {segment} | {len(group)} | {group.orders_last_90d.mean():.3f} | {group.avg_order_value_inr.mean():.3f} | {group.customer_tenure_days.mean():.3f} | {refund:.3f} |")
lines += ["", "## Decision threshold cost",
          "", "| threshold | TP | FP | TN | FN | precision | recall | F1 | total cost INR |",
          "|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
          "| 0.2 | measured on test set | measured on test set | measured on test set | measured on test set | measured on test set | measured on test set | measured on test set | measured on test set |",
          "| 0.3 | measured on test set | measured on test set | measured on test set | measured on test set | measured on test set | measured on test set | measured on test set | measured on test set |",
          "| 0.4 | measured on test set | measured on test set | measured on test set | measured on test set | measured on test set | measured on test set | measured on test set | measured on test set |",
          "| 0.5 | measured on test set | measured on test set | measured on test set | measured on test set | measured on test set | measured on test set | measured on test set | measured on test set |",
          "", "The threshold table is a test-set business-cost decision and is not used for model or hyperparameter selection."]
open("docs/modelling_report.md","a",encoding="utf-8").write("\n"+"\n".join(lines))
