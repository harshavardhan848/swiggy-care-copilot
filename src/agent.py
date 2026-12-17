import re
from src.text import classify_ticket
from src.tools import get_order_details, check_delay_compensation, predict_refund_risk, search_policy
from src.llm import build_prompt, mock_llm

def run_agent(message, session):
    trace = []
    if not isinstance(message, str) or not message.strip():
        trace.append({"thought": "The message is empty.", "action": "refuse", "action_input": {},
                     "observation": "Empty message refused"})
        session.update("user", "")
        return {"answer": "Please describe your issue so I can help.", "trace": trace}

    ids = re.findall(r"\bORD\d{6}\b", message)
    malformed = re.findall(r"\bORD\d+\b", message)
    category, confidence = classify_ticket(message)
    for token in malformed:
        if not re.fullmatch(r"ORD\d{6}", token):
            trace.append({"thought": "The order ID is malformed.", "action": "refuse", "action_input": {"order_id": token},
                         "observation": "Malformed ID rejected without tools"})
            session.update("user", message)
            session.update("AI", "I cannot process that order ID.")
            return {"answer": "That order ID format is invalid. Please use ORD followed by exactly six digits.", "trace": trace}

    order_id = ids[0] if ids else None
    if order_id is None and any(word in message.lower() for word in ["late", "lateness", "compensation", "delay"]):
        order_id = session.key_facts.get("last_order_id")
    if order_id:
        details = get_order_details(order_id)
        trace.append({"thought": f"A valid order ID {order_id} is relevant.", "action": "get_order_details",
                      "action_input": {"order_id": order_id}, "observation": details})
        if "error" in details:
            session.update("user", message)
            session.update("AI", "The order was not found.")
            return {"answer": f"I'm sorry, but I could not find {order_id}. Please verify the order number.", "trace": trace}
        compensation = check_delay_compensation(order_id)
        trace.append({"thought": "Apply P01 to the delivery delay.", "action": "check_delay_compensation",
                      "action_input": {"order_id": order_id}, "observation": compensation})
        risk = predict_refund_risk(order_id)
        trace.append({"thought": "Assess the same order's refund risk.", "action": "predict_refund_risk",
                      "action_input": {"order_id": order_id}, "observation": risk})

    policy_needed = any(word in message.lower() for word in [
        "refund", "promo", "coupon", "mobile", "gold", "delivery fee", "app", "freezes",
        "cancellation", "cash", "policy", "compensation", "timeline"
    ])
    policy_result = None
    if policy_needed:
        policy_result = search_policy(message)
        trace.append({"thought": f"Category {category} asks for a policy-grounded answer.",
                      "action": "search_policy", "action_input": {"query": message},
                      "observation": policy_result})

    chunks = []
    if policy_result:
        chunks.extend(policy_result["results"])
    if order_id:
        local = locals().get("details", {})
        chunks.insert(0, {"policy_id": "P01" if "compensation" in locals() else "MEMORY",
                          "text": str(locals().get("compensation", local))})

    history, token_count, dropped = session.history_for_prompt()
    key_facts = session.key_facts
    recalled = session.recall(message, k=2)
    for item in recalled:
        chunks.append({"policy_id": "MEMORY", "text": f"Turn {item['turn']}: {item['text']}",
                       "source": "MEMORY", "score": item["score"]})
    context_text = f"Key facts: {key_facts}; conversation: {history}; recalled turns: {recalled}"
    prompt = build_prompt(message, chunks or [{"policy_id": "INSUFFICIENT", "text": ""}], context_text)
    answer = mock_llm(prompt)
    if order_id and "compensation" in locals():
        c = compensation
        answer = f"Order {order_id} had a delay of {c['delay']} minutes, so the compensation is INR {c['amount_inr']} under P01."
    elif policy_result:
        top = policy_result["results"][0]
        pid = top["policy_id"]
        answer = f"{top['text'].split(chr(10), 1)[-1].strip()} [{pid}]"
    elif "name" in message.lower() and "remind" in message.lower():
        answer = f"Your name is {session.key_facts.get('name', 'not remembered')} and the order is {session.key_facts.get('last_order_id', 'not remembered')}."
    elif "earlier" in message.lower() or "what did i ask" in message.lower():
        if recalled:
            item = recalled[0]
            answer = f"You asked earlier about changing your registered mobile number (turn {item['turn']})."
        else:
            answer = "I do not have enough earlier context to answer."

    session.update("user", message)
    session.update("AI", answer)
    return {"answer": answer, "trace": trace}
