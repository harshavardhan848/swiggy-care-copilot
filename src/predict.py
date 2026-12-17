import os
import re
import joblib
import pandas as pd
from functools import lru_cache
from src.data import clean_orders
from src.features import build_features

RISK_THRESHOLD = 0.2

@lru_cache(maxsize=2)
def load_model(version):
    path = f"models/model_{version}.pkl"
    if not os.path.exists(path):
        raise FileNotFoundError(path)
    return joblib.load(path)

def _order_frame(order_dict):
    row = dict(order_dict)
    if "order_date" in row:
        row["order_date"] = pd.to_datetime(row["order_date"], format="%d-%m-%Y", errors="coerce")
    frame = pd.DataFrame([row])
    if "order_date" not in row:
        frame["order_date"] = pd.Timestamp("2026-01-01")
    return frame

def predict_one(order_dict):
    artifact = load_model("v2")
    frame = _order_frame(order_dict)
    frame["delay_min"] = frame["actual_delivery_min"] - frame["promised_eta_min"]
    frame["delay_ratio"] = frame["delay_min"] / frame["promised_eta_min"]
    frame["value_per_item"] = frame["order_value_inr"] / frame["items_count"]
    frame["order_month"] = frame["order_date"].dt.month
    frame["order_dayofweek"] = frame["order_date"].dt.dayofweek
    frame["is_weekend"] = frame["order_dayofweek"].isin([5, 6]).astype(int)
    frame["is_high_value_order"] = bool(frame["order_value_inr"].iloc[0] > frame["order_value_inr"].median())
    frame["membership_level_code"] = {"Basic": 0, "Silver": 1, "Gold": 2}.get(
        frame.get("membership_level", pd.Series(["Basic"])).iloc[0], 0
    )
    frame = pd.get_dummies(frame)
    mapping_path = "data/processed/customer_segments.csv"
    if os.path.exists(mapping_path):
        mapping = pd.read_csv(mapping_path)
        segment = mapping.loc[mapping["customer_id"] == order_dict["customer_id"], "segment"]
        if not segment.empty:
            frame[f"segment_{int(segment.iloc[0])}"] = 1
    columns = artifact["columns"]
    frame = frame.reindex(columns=columns, fill_value=0)
    probability = float(artifact["model"].predict_proba(frame)[0, 1])
    return probability

def predict_batch(input_csv, output_csv):
    df = pd.read_csv(input_csv)
    probabilities = [predict_one(row.to_dict()) for _, row in df.iterrows()]
    result = pd.DataFrame({
        "order_id": df["order_id"],
        "risk_probability": probabilities,
        "is_risky": [p >= RISK_THRESHOLD for p in probabilities],
    })
    os.makedirs(os.path.dirname(output_csv) or ".", exist_ok=True)
    result.to_csv(output_csv, index=False)
    return result
