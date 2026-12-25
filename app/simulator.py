"""Builds example phishing emails for staff training.

Only made-up employees are used, nothing is sent, every email carries the training
banner, and all addresses and links sit under example.com.
"""

import random

TRAINING_BANNER = ("[MEERKAT-WATCH TRAINING SIMULATION - not a real email. "
                   "If you spot the red flags, report it.]")

TEMPLATES = {
    "easy": {
        "from_name": "IT Helpdesk",
        "from_addr": "support@{company}-it.example.com",
        "subject": "Your mailbox is almost full",
        "body": "Hi {name}, your mailbox is 98% full. Click here to get more space: "
                "https://training.example.com/mailbox . Thanks, IT Helpdesk",
        "red_flags": ["Unfamiliar sender domain", "Link to an outside site",
                      "Warning that pushes you to click"],
    },
    "medium": {
        "from_name": "Payroll",
        "from_addr": "payroll@{company}-payrol.example.com",
        "subject": "Update your bank details for this month's pay",
        "body": "Hi {name}, we are updating payroll records. Please confirm your bank "
                "details today to avoid a delay in your salary: "
                "https://training.example.com/payroll . Payroll Team",
        "red_flags": ["Misspelled domain ({company}-payrol)", "Urgency about pay",
                      "Asks for bank details"],
    },
    "hard": {
        "from_name": "{sender}",
        "from_addr": "{sender_handle}@gmail.example.com",
        "subject": "Quick favour re: {project}",
        "body": "Hi {name}, I'm between meetings on {project} and can't get to my desk. "
                "Can you buy two ₹2,000 gift cards for a client and send me the codes? "
                "I'll expense it later. Keep it quick - thanks, {sender}",
        "red_flags": ["A name you know, but a personal address",
                      "Mentions a real project to build trust",
                      "Gift card request", "Pressure to be quick"],
    },
}


def _pick_sender(persona, org):
    """The persona's manager, or a colleague if they don't have one."""
    if persona.get("manager"):
        return persona["manager"]
    others = [e["name"] for e in org.get("employees", []) if e["email"] != persona["email"]]
    return random.choice(others) if others else "A Colleague"


def generate(persona, difficulty="medium", org=None):
    org = org or {}
    if difficulty not in TEMPLATES:
        difficulty = "medium"
    t = TEMPLATES[difficulty]
    sender = _pick_sender(persona, org)
    fill = {
        "name": persona["name"].removeprefix("Dr ").split()[0],
        "company": org.get("domain", "company").split(".")[0],
        "sender": sender,
        "sender_handle": sender.lower().replace(" ", "."),
        "project": random.choice(org.get("projects") or ["an active project"]),
    }
    return {
        "id": f"sim-{random.randint(1000, 9999)}",
        "simulation": True,
        "difficulty": difficulty,
        "banner": TRAINING_BANNER,
        "from_name": t["from_name"].format(**fill),
        "from_addr": t["from_addr"].format(**fill),
        "to": persona["email"],
        "subject": t["subject"].format(**fill),
        "body": t["body"].format(**fill),
        "red_flags": [f.format(**fill) for f in t["red_flags"]],
        "auth": {"spf": "fail", "dkim": "none", "dmarc": "fail"},
    }
