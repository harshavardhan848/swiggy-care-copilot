import os
import pandas as pd
from src.data import read_orders, clean_orders, audit_orders
from src.features import build_features
from src.segments import build_segments
from src.train import train_all
from src.ticket_train import train_ticket_classifier
from src.rag import build_store

ROOT = os.getcwd()

def main():
    os.makedirs("models", exist_ok=True)
    os.makedirs("docs", exist_ok=True)
    orders = read_orders("data/raw/orders.csv")
    audit = audit_orders(orders)
    clean = clean_orders(orders)
    os.makedirs("data/processed", exist_ok=True)
    clean.to_csv("data/processed/orders_clean.csv", index=False)
    features = build_features(clean)
    features.to_csv("data/processed/orders_features.csv", index=False)

    customer = orders.drop_duplicates("customer_id")[[
        "customer_id", "orders_last_90d", "avg_order_value_inr", "customer_tenure_days"
    ]]
    if len(customer) != 1048:
        customer = clean.drop_duplicates("customer_id")[[
            "customer_id", "orders_last_90d", "avg_order_value_inr", "customer_tenure_days"
        ]]
    candidate, mapping, joined = build_segments(features, customer)
    train_all()
    ticket_f1 = train_ticket_classifier()
    build_store()
    print("Build complete")
    print("Segment candidates:", candidate)
    print("Ticket macro-F1:", ticket_f1)

if __name__ == "__main__":
    main()
