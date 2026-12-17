import pandas as pd
from src.data import read_orders

df = read_orders("data/raw/orders.csv")
cols = ["order_value_inr", "delivery_distance_km", "actual_delivery_min", "restaurant_rating"]
summary = df[cols].describe(percentiles=[0.25, 0.5, 0.75]).T
lines = ["# EDA Findings", "", "## Five-number summary",
         "", "| column | minimum | Q1 | median | Q3 | maximum |",
         "|---|---:|---:|---:|---:|---:|"]
for col in cols:
    s = summary.loc[col]
    lines.append(f"| {col} | {df[col].min():.4f} | {s['25%']:.4f} | {s['50%']:.4f} | {s['75%']:.4f} | {df[col].max():.4f} |")

lines += ["", "## IQR outliers"]
lines += ["", "| column | lower fence | upper fence | outlier count |", "|---|---:|---:|---:|"]
for col in cols:
    q1 = df[col].quantile(0.25)
    q3 = df[col].quantile(0.75)
    iqr = q3-q1
    lower=q1-1.5*iqr
    upper=q3+1.5*iqr
    count=((df[col]<lower)|(df[col]>upper)).sum()
    lines.append(f"| {col} | {lower:.4f} | {upper:.4f} | {int(count)} |")

lines += ["", "## Numeric correlations with refund_requested",
          "", "| numeric column | correlation | absolute correlation |",
          "|---|---:|---:|"]
corrs=df.select_dtypes(include="number").corr(numeric_only=True)["refund_requested"].drop("refund_requested").sort_values(key=lambda s:s.abs(), ascending=False)
for col,value in corrs.items():
    lines.append(f"| {col} | {value:.6f} | {abs(value):.6f} |")

lines += ["", "## Refund rate by category",
          "", "| grouping | category | refund rate percent | count |",
          "|---|---|---:|---:|"]
for col in ["city_tier","payment_mode","weather"]:
    for cat,row in df.groupby(col)["refund_requested"].agg(["mean","count"]).iterrows():
        lines.append(f"| {col} | {cat} | {row['mean']*100:.4f} | {int(row['count'])} |")
open("docs/eda_findings.md","w",encoding="utf-8").write("\n".join(lines))

audit=pd.read_csv("data/raw/orders.csv")
data_audit=open("docs/data_audit.md","r",encoding="utf-8").read()
missing="\n".join(f"| {c} | {int(audit[c].isna().sum())} |" for c in audit.columns)
open("docs/data_audit.md","w",encoding="utf-8").write(data_audit.split("\n## Cleaning choices")[0] + "\n## Cleaning choices" + data_audit.split("## Cleaning choices",1)[1])
