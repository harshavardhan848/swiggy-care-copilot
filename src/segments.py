import joblib
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler
import pandas as pd

BUSINESS_NAMES = {}

def build_segments(orders_model, customer_table):
    cols = ["orders_last_90d", "avg_order_value_inr", "customer_tenure_days"]
    scaler = StandardScaler()
    scaled = scaler.fit_transform(customer_table[cols])
    candidate = {}
    for k in range(2, 7):
        model = KMeans(n_clusters=k, random_state=42, n_init=10)
        labels = model.fit_predict(scaled)
        candidate[k] = (model.inertia_, silhouette_score(scaled, labels))
    final = KMeans(n_clusters=4, random_state=42, n_init=10)
    labels = final.fit_predict(scaled)
    mapping = pd.DataFrame({"customer_id": customer_table["customer_id"], "segment": labels})
    joined = orders_model.merge(mapping, on="customer_id", how="left", validate="many_to_one")
    joblib.dump({"scaler": scaler, "kmeans": final}, "models/segmenter.pkl")
    mapping.to_csv("data/processed/customer_segments.csv", index=False)
    joined.to_csv("data/processed/orders_model.csv", index=False)
    return candidate, mapping, joined
