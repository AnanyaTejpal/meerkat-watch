"""Demo clients. All of the companies, people and emails are fictional."""


def _email(eid, from_name, from_addr, to, subject, body,
           spf="pass", dkim="pass", dmarc="pass"):
    return {
        "id": eid, "from_name": from_name, "from_addr": from_addr, "to": to,
        "subject": subject, "body": body,
        "auth": {"spf": spf, "dkim": dkim, "dmarc": dmarc}, "simulation": False,
    }


KESARWOOD = {
    "id": "kesarwood",
    "name": "Kesarwood Logistics",
    "sector": "Logistics",
    "domain": "kesarwood-logistics.in",
    "trusted_domains": [
        "kesarwood-logistics.in", "vindhya-packaging.in", "microsoft.com",
        "vetandesk.in",
    ],
    "projects": ["Project Himalaya", "Q3 Cloud Migration"],
    "loop_seed": 7,
    "employees": [
        {"name": "Rajesh Malhotra", "email": "rajesh.malhotra@kesarwood-logistics.in",
         "role": "CEO", "manager": None},
        {"name": "Kavita Nair", "email": "kavita.nair@kesarwood-logistics.in",
         "role": "Accounts Payable", "manager": "Rajesh Malhotra"},
        {"name": "Imran Shaikh", "email": "imran.shaikh@kesarwood-logistics.in",
         "role": "IT Administrator", "manager": "Rajesh Malhotra"},
        {"name": "Sneha Kulkarni", "email": "sneha.kulkarni@kesarwood-logistics.in",
         "role": "Project Manager", "manager": "Rajesh Malhotra"},
    ],
    "inbox": [
        _email("e1", "Rajesh Malhotra", "rajesh.malhotra@kesarwood-logistics.in",
               "kavita.nair@kesarwood-logistics.in", "Lunch Friday?",
               "Hi Kavita, are you free for a team lunch on Friday? Let me know what "
               "works. Thanks, Rajesh"),
        _email("e2", "Rajesh Malhotra", "rajesh.malhotra@kesarw0od-logistics.in",
               "kavita.nair@kesarwood-logistics.in", "Urgent RTGS transfer needed before 3pm",
               "Kavita, I'm in a confidential acquisition meeting and need you to send "
               "₹4,80,000 by RTGS to a new vendor immediately. Keep this between us for now. Send "
               "me the bank details confirmation once done. - Rajesh",
               spf="fail", dkim="none", dmarc="fail"),
        _email("e3", "Microsoft 365 Security", "no-reply@rnicrosoft-support.com",
               "imran.shaikh@kesarwood-logistics.in", "Action required: verify your password now",
               "Your Microsoft 365 password expires today. Verify your account to avoid "
               "losing access: https://bit.ly/ms-verify-365 . Sign in to confirm your "
               "credentials.", spf="fail", dkim="fail", dmarc="fail"),
        _email("e4", "Vindhya Packaging", "billing@vindhya-packaging.in",
               "kavita.nair@kesarwood-logistics.in", "Invoice #4821 for October",
               "Hi Kavita, please find attached invoice #4821 for October supplies, due "
               "net 30. Reach out with any questions. Regards, Vindhya Billing"),
        _email("e5", "Sneha Kulkarni", "sneha.kulkarni.work@gmail.com",
               "imran.shaikh@kesarwood-logistics.in", "Project Himalaya access",
               "Hey Imran, I'm locked out while travelling. Can you reset my Project Himalaya "
               "login and send the temporary password here? Rajesh asked me to get this "
               "sorted today. Thanks, Sneha"),
        _email("e6", "Kesarwood Internal Comms", "comms@kesarwood-logistics.in", "all@kesarwood-logistics.in",
               "October newsletter",
               "This month's highlights: new office plants, the Q3 Cloud Migration "
               "kickoff, and a reminder to book your leave. Have a great month!"),
    ],
    "events": {
        "kavita.nair@kesarwood-logistics.in": [
            {"action": "reported"}, {"action": "reported"}, {"action": "ignored"}],
        "imran.shaikh@kesarwood-logistics.in": [
            {"action": "clicked"}, {"action": "entered_data"}, {"action": "reported"}],
        "sneha.kulkarni@kesarwood-logistics.in": [
            {"action": "clicked"}, {"action": "reported"}, {"action": "reported"}],
        "rajesh.malhotra@kesarwood-logistics.in": [
            {"action": "ignored"}, {"action": "reported"}],
    },
}

DANTIKA = {
    "id": "dantika",
    "name": "Dantika Dental Care",
    "sector": "Healthcare",
    "domain": "dantika-dental.in",
    "trusted_domains": [
        "dantika-dental.in", "dantbharat-supplies.in", "swasthyakavach-insurance.in",
        "microsoft.com",
    ],
    "projects": ["Patient Portal Rollout", "New Clinic Fitout"],
    "loop_seed": 11,
    "employees": [
        {"name": "Dr Meera Krishnan", "email": "meera.krishnan@dantika-dental.in",
         "role": "Lead Dentist", "manager": None},
        {"name": "Lakshmi Menon", "email": "lakshmi.menon@dantika-dental.in",
         "role": "Office Manager", "manager": "Dr Meera Krishnan"},
        {"name": "Pooja Yadav", "email": "pooja.yadav@dantika-dental.in",
         "role": "Receptionist", "manager": "Lakshmi Menon"},
        {"name": "Arjun Reddy", "email": "arjun.reddy@dantika-dental.in",
         "role": "Hygienist", "manager": "Dr Meera Krishnan"},
    ],
    "inbox": [
        _email("d1", "Lakshmi Menon", "lakshmi.menon@dantika-dental.in",
               "pooja.yadav@dantika-dental.in", "Rota for next week",
               "Hi Pooja, I've put next week's front-desk rota in the shared folder. "
               "Shout if the Thursday shift doesn't work. Thanks, Lakshmi"),
        _email("d2", "Dr Meera Krishnan", "meera.krishnan@dantika-dentol.in",
               "lakshmi.menon@dantika-dental.in", "Urgent supplier payment today",
               "Lakshmi, I'm with a patient and can't call. Please send ₹85,000 by NEFT to our "
               "new lab supplier right away - it's time-sensitive and confidential. Send the "
               "bank details confirmation when done. - Meera",
               spf="fail", dkim="none", dmarc="fail"),
        _email("d3", "Microsoft 365 Security", "no-reply@rnicrosoft-support.com",
               "lakshmi.menon@dantika-dental.in", "Mailbox verification required",
               "Your clinic mailbox is almost full and access will be suspended. Verify "
               "your account and confirm your password here: https://bit.ly/bs-verify .",
               spf="fail", dkim="fail", dmarc="fail"),
        _email("d4", "DantBharat Supplies", "orders@dantbharat-supplies.in",
               "lakshmi.menon@dantika-dental.in", "Order #771 confirmation",
               "Hi Lakshmi, your order #771 of gloves and composites ships Monday, invoice "
               "due net 30 as usual. Thanks for your business."),
        _email("d5", "Arjun Reddy", "arjun.reddy.dental@gmail.com",
               "pooja.yadav@dantika-dental.in", "Patient Portal Rollout login",
               "Hi Pooja, I'm off-site and locked out. Can you reset my Patient Portal "
               "Rollout login and text me the temporary password? Meera needs the records "
               "pulled today. Thanks, Arjun"),
        _email("d6", "SwasthyaKavach Insurance", "claims@swasthyakavach-lnsurance.in",
               "lakshmi.menon@dantika-dental.in", "Update your payout bank details",
               "To process this quarter's claim payouts we must verify your practice "
               "bank details. Confirm the account immediately here: "
               "https://training.example.com/claims or payments will be held.",
               spf="fail", dkim="fail", dmarc="fail"),
    ],
    "events": {
        "meera.krishnan@dantika-dental.in": [
            {"action": "reported"}, {"action": "ignored"}],
        "lakshmi.menon@dantika-dental.in": [
            {"action": "reported"}, {"action": "reported"}, {"action": "ignored"}],
        "pooja.yadav@dantika-dental.in": [
            {"action": "clicked"}, {"action": "entered_data"}, {"action": "clicked"}],
        "arjun.reddy@dantika-dental.in": [
            {"action": "clicked"}, {"action": "reported"}, {"action": "ignored"}],
    },
}

HISAABDEEP = {
    "id": "hisaabdeep",
    "name": "Hisaabdeep & Associates",
    "sector": "Chartered accountants",
    "domain": "hisaabdeep-ca.in",
    "trusted_domains": [
        "hisaabdeep-ca.in", "udayvan-bank.in", "karsaathi-soft.in",
        "microsoft.com",
    ],
    "projects": ["ITR Season 2026", "Client Onboarding"],
    "loop_seed": 23,
    "employees": [
        {"name": "Sunita Agarwal", "email": "sunita.agarwal@hisaabdeep-ca.in",
         "role": "Managing Partner", "manager": None},
        {"name": "Vikram Joshi", "email": "vikram.joshi@hisaabdeep-ca.in",
         "role": "Bookkeeper", "manager": "Sunita Agarwal"},
        {"name": "Harpreet Kaur", "email": "harpreet.kaur@hisaabdeep-ca.in",
         "role": "Tax Associate", "manager": "Sunita Agarwal"},
        {"name": "Farhan Qureshi", "email": "farhan.qureshi@hisaabdeep-ca.in",
         "role": "Office Admin", "manager": "Sunita Agarwal"},
    ],
    "inbox": [
        _email("l1", "Sunita Agarwal", "sunita.agarwal@hisaabdeep-ca.in",
               "vikram.joshi@hisaabdeep-ca.in", "Client onboarding checklist",
               "Hi Vikram, can you prep the onboarding checklist for the two new clients "
               "before Friday? No rush today. Thanks, Sunita"),
        _email("l2", "Sunita Agarwal", "sunita.agarwal@hisaabdeep-ca.co",
               "vikram.joshi@hisaabdeep-ca.in", "Change client payment account - urgent",
               "Vikram, a client has changed their bank. Please update their payment "
               "account and send the next ₹2,30,000 remittance to the new details today. "
               "Keep this between us until I confirm. - Sunita",
               spf="fail", dkim="none", dmarc="fail"),
        _email("l3", "KarSaathi Billing", "billing@karsaathi-s0ft.in",
               "farhan.qureshi@hisaabdeep-ca.in", "Your license expires today",
               "Your KarSaathi license expires today and will lock during ITR season. "
               "Renew now and verify your payment card here: https://bit.ly/tsp-renew .",
               spf="fail", dkim="fail", dmarc="fail"),
        _email("l4", "Udayvan Bank", "statements@udayvan-bank.in",
               "sunita.agarwal@hisaabdeep-ca.in", "September statement ready",
               "Hi Sunita, your September business statement is available in online "
               "banking. No action needed. Udayvan Bank."),
        _email("l5", "Sunita Agarwal", "sunita.agarwal.partner@gmail.com",
               "farhan.qureshi@hisaabdeep-ca.in", "Quick favour for ITR Season 2026",
               "Hi Farhan, I'm in back-to-back meetings on ITR Season 2026. Can you buy "
               "₹5,000 in gift cards for client thank-yous and send me the codes? I'll "
               "expense it. Keep it quick, thanks.",
               spf="fail", dkim="fail", dmarc="fail"),
        _email("l6", "Hisaabdeep Admin", "admin@hisaabdeep-ca.in",
               "all@hisaabdeep-ca.in", "Office notes - October",
               "Reminders: timesheets due Friday, the Client Onboarding drive is tidied "
               "up, and there are Diwali sweets in the pantry. Have a good month!"),
    ],
    "events": {
        "sunita.agarwal@hisaabdeep-ca.in": [
            {"action": "reported"}, {"action": "reported"}],
        "vikram.joshi@hisaabdeep-ca.in": [
            {"action": "clicked"}, {"action": "entered_data"}, {"action": "reported"}],
        "harpreet.kaur@hisaabdeep-ca.in": [
            {"action": "reported"}, {"action": "ignored"}, {"action": "reported"}],
        "farhan.qureshi@hisaabdeep-ca.in": [
            {"action": "clicked"}, {"action": "clicked"}, {"action": "ignored"}],
    },
}

CLIENTS = {c["id"]: c for c in (KESARWOOD, DANTIKA, HISAABDEEP)}


def list_clients():
    return list(CLIENTS.values())


def get_client(cid):
    return CLIENTS.get(cid)
