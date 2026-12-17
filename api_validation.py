import json
import time
import urllib.request
import urllib.error
import pandas as pd

BASE = "http://127.0.0.1:8000"

def call(path, payload):
    data = json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(BASE + path, data=data, headers={"Content-Type": "application/json"}, method="POST")
    start = time.perf_counter()
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            status = response.status
            body = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as error:
        status = error.code
        body = json.loads(error.read().decode("utf-8"))
    elapsed = (time.perf_counter() - start) * 1000
    return status, body, elapsed

row = pd.read_csv("data/processed/orders_clean.csv").iloc[0].to_dict()
pair_payloads = [
    ("/predict-risk", row),
    ("/triage", {"text": "my order is very late"}),
    ("/triage", {}),
    ("/ask", {"message": "How long does a card refund take?", "session_id": "api-validation"}),
    ("/ask", {}),
]
lines = ["", "## Real POST request and response pairs"]
for path, payload in pair_payloads:
    status, body, elapsed = call(path, payload)
    lines.append("")
    lines.append(f"### {path}")
    lines.append("Request:")
    lines.append("```json")
    lines.append(json.dumps(payload, default=str))
    lines.append("```")
    lines.append("Response:")
    lines.append("```json")
    lines.append(json.dumps({"status": status, "body": body}, default=str))
    lines.append("```")
    lines.append(f"Response time: {elapsed:.3f} ms")
open("docs/api_log.md", "a", encoding="utf-8").write("\n".join(lines))
