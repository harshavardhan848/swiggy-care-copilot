from src.memory import Memory
from src.agent import run_agent
from src.text import classify_ticket

scenarios = [
    "ORD000266 was delivered so late, what do I get?",
    "Order ORD000047 arrived late",
    "ORD000009 reached after a long wait",
    "ORD000001 was a bit late",
    "ORD000002 was fine, just checking the status",
    "ORD999999 never reached me",
    "Where is ORD00026?",
    "How long does a card refund take?",
]
for message in scenarios:
    result = run_agent(message, Memory())
    actions = [entry["action"] for entry in result["trace"]]
    print(message)
    print(result["answer"])
    print(actions)

print(classify_ticket("my order has not arrived and it is late"))
