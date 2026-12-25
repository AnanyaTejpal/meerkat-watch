# meerkat-watch

**Live Dashboard:** https://meerkat-watch.streamlit.app/

Phishing detection and staff training for small businesses, run from one console by the
IT provider that looks after them. It's a prototype: the companies, people and emails
in it are all made up.

[![The client console, with the inbox and staff risk scores](images/console.png)](https://meerkat-watch.streamlit.app/)

## Running it

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Then open http://127.0.0.1:8000. The console is at `/console`, and there's a printable
report per client at `/report?client=kesarwood` (or `dantika`, `hisaabdeep`).

The same pages also run on Streamlit: `streamlit run streamlit_app.py`

Tests: `python -m pytest -q`

## How detection works

`app/detector.py` scores each email from 0 to 100 using fixed rules:

- pressure in the wording: urgency, secrecy, payment or password requests
- the sender and links: lookalike domains, failed SPF/DKIM/DMARC, shorteners, raw IPs
- staff names or project names used by someone outside the company

25 and up is suspicious, 60 and up is dangerous.

## Retraining loop

The loop is separate from the inbox rules. It trains a small text classifier on three
phishing tactics, adds a new tactic each round and retrains on what it missed. After five
rounds it catches 88% of the test emails, compared with 38-50% (depending on the client's
seed) for a copy that isn't retrained, with no false positives. The test emails use
different wording from the training ones, but they come from the same small set of
templates, so don't expect these numbers on real mail.

## Known gaps

- The weights behind the email score and the staff risk score were picked by hand. They
  don't come from a study.
- The lookalike check flags any domain containing a trusted brand name. Add legitimate
  ones to the client's `trusted_domains`.

## Sources

The figures at the top of the landing page:

- Rs 55,050 crore reported lost and 65.8 lakh complaints, 2021 to 2025:
  [Ministry of Home Affairs, 21 July 2026](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2287039)
- Rs 25.5 crore average breach cost and 19% starting with phishing, 2026:
  [IBM Cost of a Data Breach, India](https://in.newsroom.ibm.com/India-Records-its-Highest-Average-Cost-of-a-Data-Breach-2026)

The retraining results are this project's own, measured on made-up emails.

## Deploying

On Streamlit Community Cloud, pick this repo and set the main file to `streamlit_app.py`.

`render.yaml` works as a Render blueprint. `Procfile` and `runtime.txt` cover
Heroku-style hosts.

## Author

AnanyaTejpal
