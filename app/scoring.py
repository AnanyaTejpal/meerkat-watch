"""Human-risk score per employee, based on how they reacted to past simulations."""

BASELINE = 50
WEIGHTS = {
    "entered_data": 30,    # typed a password or bank details
    "clicked": 15,
    "opened": 5,           # opened it, did nothing else
    "ignored": -2,
    "reported": -20,
}


def human_risk(events):
    score = BASELINE + sum(WEIGHTS.get(e.get("action"), 0) for e in events)
    return max(0, min(100, score))


def risk_band(score):
    if score >= 66:
        return "high"
    if score >= 40:
        return "medium"
    return "low"


def employee_scores(employees, events_by_email):
    out = []
    for emp in employees:
        events = events_by_email.get(emp["email"], [])
        score = human_risk(events)
        out.append({
            "name": emp["name"],
            "email": emp["email"],
            "role": emp["role"],
            "human_risk": score,
            "band": risk_band(score),
            "tests": len(events),
        })
    return out
