import pandas as pd

def read_orders(path):
    return pd.read_csv(path)

def read_tickets(path):
    return pd.read_csv(path)

def audit_orders(df):
    return {
        "shape": df.shape,
        "dtypes": df.dtypes.astype(str).to_dict(),
        "missing": df.isna().sum().to_dict(),
        "duplicated_rows": int(df.duplicated().sum()),
        "numeric_description": df.describe(include="number"),
    }

def clean_orders(df):
    out = df.drop_duplicates().copy()
    out["order_date"] = pd.to_datetime(out["order_date"], format="%d-%m-%Y", errors="raise")
    out["restaurant_rating"] = out["restaurant_rating"].fillna(out["restaurant_rating"].median())
    out["customer_age"] = out["customer_age"].fillna(out["customer_age"].median())
    q1 = out["order_value_inr"].quantile(0.25)
    q3 = out["order_value_inr"].quantile(0.75)
    iqr = q3 - q1
    out["is_high_value_order"] = (
        (out["order_value_inr"] < q1 - 1.5 * iqr) |
        (out["order_value_inr"] > q3 + 1.5 * iqr)
    )
    out = out.drop_duplicates(subset=["order_id"], keep="first")
    out = out.reset_index(drop=True)
    if len(out) != 4000:
        raise ValueError(f"Expected 4000 cleaned orders, found {len(out)}")
    if out.isna().any().any():
        raise ValueError("Cleaned orders contain missing values")
    return out
