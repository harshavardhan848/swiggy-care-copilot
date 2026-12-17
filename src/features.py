import pandas as pd

MEMBERSHIP_MAP = {"Basic": 0, "Silver": 1, "Gold": 2}

def build_features(df):
    out = df.copy()
    out["order_month"] = out["order_date"].dt.month
    out["order_dayofweek"] = out["order_date"].dt.dayofweek
    out["is_weekend"] = out["order_dayofweek"].isin([5, 6]).astype(int)
    out["delay_min"] = out["actual_delivery_min"] - out["promised_eta_min"]
    out["delay_ratio"] = out["delay_min"] / out["promised_eta_min"]
    out["value_per_item"] = out["order_value_inr"] / out["items_count"]
    out["distance_band"] = pd.cut(
        out["delivery_distance_km"],
        bins=[-float("inf"), 2.0, 5.0, 8.0, float("inf")],
        labels=["0-2", "2-5", "5-8", "8+"],
        include_lowest=True,
    ).astype(str)
    out["membership_level_code"] = out["membership_level"].map(MEMBERSHIP_MAP)
    nominal = ["city_tier", "cuisine_category", "payment_mode", "weather"]
    out = pd.get_dummies(out, columns=nominal, prefix=nominal, dtype=int)
    keep = [c for c in out.columns if c not in {
        "order_date", "city", "membership_level", "distance_band"
    }]
    result = out[keep].copy()
    for required in ["customer_id", "order_id", "refund_requested"]:
        if required not in result:
            raise KeyError(required)
    return result
