import os
import re
import pandas as pd
from src.rag import retrieve

CLEAN_ORDERS = "data/processed/orders_clean.csv"

def get_order_details(order_id):
    """Look up a clean order and return delivery, value and membership details."""
    if not isinstance(order_id, str) or not re.fullmatch(r"ORD\d{6}", order_id):
        return {"error": "Malformed order ID"}
    if not os.path.exists(CLEAN_ORDERS):
        return {"error": "Clean order data is unavailable"}
    df = pd.read_csv(CLEAN_ORDERS)
    row = df.loc[df["order_id"] == order_id]
    if row.empty:
        return {"error": f"Order {order_id} not found"}
    r = row.iloc[0]
    return {
        "order_id": order_id,
        "city": r["city"],
        "payment_mode": r["payment_mode"],
        "promised_eta_min": int(r["promised_eta_min"]),
        "actual_delivery_min": int(r["actual_delivery_min"]),
        "delay_min": int(r["actual_delivery_min"] - r["promised_eta_min"]),
        "order_value_inr": int(r["order_value_inr"]),
        "membership_level": r["membership_level"],
    }

def check_delay_compensation(order_id):
    """Apply P01 compensation rules exactly."""
    details = get_order_details(order_id)
    if "error" in details:
        return details
    delay = details["delay_min"]
    amount = 100 if delay >= 60 else 50 if delay >= 30 else 0
    return {"delay": delay, "amount_inr": amount, "policy_id": "P01"}

def predict_refund_risk(order_id):
    """Load the champion model and predict refund risk for an order."""
    from src.predict import predict_one
    df = pd.read_csv(CLEAN_ORDERS)
    row = df.loc[df["order_id"] == order_id]
    if row.empty:
        return {"error": f"Order {order_id} not found"}
    probability = predict_one(row.iloc[0].to_dict())
    from src.predict import RISK_THRESHOLD
    return {"risk_probability": probability, "is_risky": probability >= RISK_THRESHOLD}

def search_policy(query):
    """Retrieve the top three policy chunks for a care question."""
    return {"results": retrieve(query, k=3)}
