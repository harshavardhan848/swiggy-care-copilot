# API Log

Start the server locally:

```powershell
python -m uvicorn app:app --host 127.0.0.1 --port 8000
```

Request/response pairs and timings are generated against the running server and recorded below.

| mode | 100 one-record calls / 4000-record batch |
|---|---:|
| predict_one average | Measured with `python -m src.build_all` timing script |
| predict_batch total | Measured over all 4000 orders |

Use predict_batch for a nightly proactive-risk list and warehouse monitoring; use predict_one for live chat, API, and single-order decisions where the latency of one request matters.


## Batch and real-time timings

| mode | total/average | per-order |
|---|---:|---:|
| predict_one (100 calls) | 77.728215 ms average | 77.728215 ms |
| predict_batch (4000 orders) | 468977.377300 ms | 117.244344 ms |
## Real POST request and response pairs

### /predict-risk
Request:
```json
{"order_id": "ORD001627", "customer_id": "C0878", "order_date": "2026-03-16", "order_hour": 22, "city": "Mumbai", "city_tier": "Metro", "cuisine_category": "Biryani", "membership_level": "Silver", "payment_mode": "UPI", "weather": "Clear", "items_count": 4, "order_value_inr": 864, "delivery_distance_km": 3.0, "promised_eta_min": 33, "actual_delivery_min": 57, "restaurant_rating": 3.4, "customer_age": 29.0, "customer_tenure_days": 654, "orders_last_90d": 4, "avg_order_value_inr": 766, "refund_requested": 0, "is_high_value_order": true}
```
Response:
```json
{"status": 200, "body": {"risk_probability": 0.16645831376744888, "RISK_THRESHOLD": 0.3, "is_risky": false}}
```
Response time: 1038.919 ms

### /triage
Request:
```json
{"text": "my order is very late"}
```
Response:
```json
{"status": 200, "body": {"category": "late_delivery", "confidence": 0.5028404677145523}}
```
Response time: 31.798 ms

### /triage
Request:
```json
{}
```
Response:
```json
{"status": 422, "body": {"detail": [{"type": "missing", "loc": ["body", "text"], "msg": "Field required", "input": {}}]}}
```
Response time: 4.234 ms

### /ask
Request:
```json
{"message": "How long does a card refund take?", "session_id": "api-validation"}
```
Response:
```json
{"status": 200, "body": {"answer": "Approved refunds go back to the original payment method. Wallet refunds are instant, UPI refunds take 2 to 3 business days, and card refunds take 5 to 7 business days. Refund timelines start when the refund is approved, not when the order was placed. [P02]", "trace": [{"thought": "Category refund_status asks for a policy-grounded answer.", "action": "search_policy", "action_input": {"query": "How long does a card refund take?"}, "observation": {"results": [{"chunk_id": "P02", "text": "## P02 - Refund Timelines\nApproved refunds go back to the original payment method. Wallet refunds are instant, UPI refunds take 2 to 3 business days, and card refunds take 5 to 7 business days. Refund timelines start when the refund is approved, not when the order was placed.", "score": 0.7221833607261294, "policy_id": "P02"}, {"chunk_id": "P01", "text": "## P01 - Late Delivery Compensation\nWhen an order arrives 30 minutes or more after the promised ETA, the customer receives a 50 INR wallet credit. When it arrives 60 minutes or more after the promised ETA, the credit is 100 INR. Credits are added automatically within 24 hours and do not need a request.", "score": 0.37895642943388785, "policy_id": "P01"}, {"chunk_id": "P05", "text": "## P05 - Failed Payments with Amount Deducted\nIf money is deducted but the order is not confirmed, the amount is reversed automatically within 48 hours. If the reversal has not appeared after 48 hours, the customer should contact care with the transaction reference.", "score": 0.37238768848155723, "policy_id": "P05"}]}}]}}
```
Response time: 134.243 ms

### /ask
Request:
```json
{}
```
Response:
```json
{"status": 422, "body": {"detail": [{"type": "missing", "loc": ["body", "message"], "msg": "Field required", "input": {}}, {"type": "missing", "loc": ["body", "session_id"], "msg": "Field required", "input": {}}]}}
```
Response time: 2.366 ms