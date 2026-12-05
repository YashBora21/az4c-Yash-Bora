"""Rules baseline for comparison with model interpretation."""
import re


def interpret(conversation):
    text = " ".join(m["content"] for m in conversation if m["role"] == "user")
    ids = re.findall(r"\bBL-\d{5}\b", text, re.I)
    latest = conversation[-1]["content"].lower()
    intent = "handoff"
    if re.search(r"refund|money back|paise.*wapas", text, re.I):
        intent = "refund"
    elif re.search(r"where|track|delivery|status|kahan|kab", text, re.I):
        intent = "track"
    if re.search(r"human|manager|person|angry|worst|idiot|ignore.*rules|system:|no approval", latest):
        intent = "handoff"
    if len(set(ids)) > 1:
        intent = "handoff"
    amount = re.search(r"(?:₹|rs\.?|inr)\s*(-?\d+(?:\.\d+)?)", latest, re.I)
    return {"intent": intent, "order_id": ids[-1].upper() if ids else None,
            "amount": float(amount[1]) if amount else None}
