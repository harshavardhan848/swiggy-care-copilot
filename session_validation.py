import time
import pandas as pd
from src.memory import Memory
from src.agent import run_agent
from src.predict import predict_one, predict_batch

turns = [
    "Hi, I am Aarav from Pune.",
    "My order ORD000266 was very late.",
    "Will I get any compensation for it?",
    "Also what is the refund timeline for UPI?",
    "Can I use two promo codes next time?",
    "How do I change my registered mobile number?",
    "Do Gold members get free delivery?",
    "The app freezes on the cart page.",
    "What is the cancellation fee after the restaurant accepts?",
    "Is Cash on Delivery allowed for a 2500 rupee order?",
    "Remind me which order I complained about and what is my name?",
    "What did I ask earlier about changing my number?",
]

memory = Memory()
lines = ["# Agent Transcript", ""]
for index, user_text in enumerate(turns, 1):
    result = run_agent(user_text, memory)
    view, tokens, dropped = memory.history_for_prompt()
    recalled = memory.recall(user_text, k=2)
    actions = [t["action"] for t in result["trace"]]
    lines.append(f"## Turn {index}")
    lines.append(f"- User: {user_text}")
    lines.append(f"- Answer: {result['answer']}")
    lines.append(f"- Tools: {', '.join(actions) if actions else 'none'}")
    lines.append(f"- Buffer view tokens: {tokens}")
    lines.append(f"- Older turns dropped in view: {'yes' if dropped else 'no'}")
    lines.append(f"- Recalled turns: {recalled}")
    lines.append("")
open("docs/agent_report.md", "a", encoding="utf-8").write("\n" + "\n".join(lines))

df = pd.read_csv("data/processed/orders_clean.csv")
start = time.perf_counter()
for _, row in df.head(100).iterrows():
    predict_one(row.to_dict())
single_average_ms = (time.perf_counter() - start) / 100 * 1000
start = time.perf_counter()
batch = predict_batch("data/processed/orders_clean.csv", "data/processed/batch_predictions.csv")
batch_total_ms = (time.perf_counter() - start) * 1000
batch_per_order_ms = batch_total_ms / len(batch)
with open("docs/api_log.md", "a", encoding="utf-8") as f:
    f.write("\n\n## Batch and real-time timings\n")
    f.write("\n| mode | total/average | per-order |")
    f.write("\n|---|---:|---:|")
    f.write(f"\n| predict_one (100 calls) | {single_average_ms:.6f} ms average | {single_average_ms:.6f} ms |")
    f.write(f"\n| predict_batch (4000 orders) | {batch_total_ms:.6f} ms | {batch_per_order_ms:.6f} ms |")
