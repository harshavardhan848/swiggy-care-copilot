import re
from src.rag import embed, cosine_sim

MAX_CONTEXT_TOKENS = 150

class Memory:
    def __init__(self):
        self.buffer = []
        self.key_facts = {}
        self.vector_memory = []
        self.turn_number = 0

    def update(self, role, text):
        self.buffer.append({"role": role, "text": text})
        if role == "user":
            self.turn_number += 1
            name = re.search(r"(?:I am|My name is)\s+([A-Z][a-z]+)", text)
            city = re.search(r"\bfrom\s+(Bengaluru|Mumbai|Delhi|Hyderabad|Pune|Chennai|Jaipur|Lucknow|Indore|Coimbatore)\b", text, re.I)
            order = re.search(r"\bORD\d{6}\b", text)
            if name:
                self.key_facts["name"] = name.group(1)
            if city:
                self.key_facts["city"] = city.group(1)
            if order:
                self.key_facts["last_order_id"] = order.group(0)
            self.vector_memory.append({
                "turn": self.turn_number,
                "text": text,
                "vector": embed([text])[0].tolist(),
            })
        return self.history_for_prompt()

    def history_for_prompt(self):
        selected = []
        tokens = 0
        dropped = 0
        for turn in reversed(self.buffer):
            count = len(str(turn["text"]).split())
            if tokens + count > MAX_CONTEXT_TOKENS:
                dropped += 1
                continue
            selected.append(turn)
            tokens += count
        selected.reverse()
        return selected, tokens, dropped

    def recall(self, query, k=2):
        if not self.vector_memory:
            return []
        query_vector = embed([query])[0]
        scored = []
        for item in self.vector_memory:
            score = cosine_sim(query_vector, item["vector"])
            scored.append({"turn": item["turn"], "text": item["text"], "score": score})
        return sorted(scored, key=lambda x: x["score"], reverse=True)[:k]
