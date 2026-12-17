import re
from src.rag import retrieve

MIN_SCORE = 0.15

SYSTEM_PROMPT = open("prompts/system_prompt.md", "r", encoding="utf-8") if False else None

def build_prompt(query, chunks, history):
    context_lines = []
    for chunk in chunks:
        source = chunk.get("policy_id") or chunk.get("source") or "UNKNOWN"
        text = chunk.get("text", "")
        context_lines.append(f"[{source}] {text}")
    static = ""
    try:
        with open("prompts/system_prompt.md", "r", encoding="utf-8") as f:
            static = f.read().strip()
    except FileNotFoundError:
        static = "Answer only from the supplied context."
    return (
        f"Goal: Answer the care question grounded in retrieved context.\n"
        f"Context:\n" + "\n".join(context_lines) + "\n"
        f"Constraint: Answer only from the context, cite the policy ID, say plainly when the context does not contain the answer, and keep the answer under 80 words.\n"
        f"Format: Brief answer, followed by the source tag in square brackets.\n"
        f"Example 1: UPI refunds take 2 to 3 business days. [P02]\n"
        f"Example 2: No policy found for this question. [UNKNOWN]\n"
        f"History:\n{history}\n"
        f"Query: {query}\n"
        f"Static prompt:\n{static}"
    )

def mock_llm(prompt):
    if "Context:\n" not in prompt:
        return "No policy found for this question."
    context = prompt.split("Context:\n", 1)[1].split("\nConstraint:", 1)[0].strip()
    if not context or "[INSUFFICIENT]" in context:
        return "No policy found for this question."
    lines = [line for line in context.splitlines() if line.strip()]
    first = lines[0]
    match = re.match(r"\[(P\d{2}|MEMORY)\]\s*(.*)", first)
    if not match:
        return "No policy found for this question."
    source, text = match.groups()
    return f"{text} [{source}]"

def answer(query):
    results = retrieve(query, k=3)
    if not results or results[0]["score"] < MIN_SCORE:
        prompt = build_prompt(query, [{"policy_id": "INSUFFICIENT", "text": ""}], "")
        return {"answer": mock_llm(prompt), "results": results}
    prompt = build_prompt(query, results, "")
    return {"answer": mock_llm(prompt), "results": results}
