"""Streamlit version. Run with: streamlit run streamlit_app.py

Shows the same pages as the FastAPI app. The pages can't call the API directly here,
so app/static/api.js sends each request to this script and waits for the reply.
"""

import re

import streamlit as st
import streamlit.components.v1 as components
from fastapi import HTTPException
from pydantic import ValidationError

from app import main

st.set_page_config(page_title="meerkat-watch", page_icon="🐾", layout="wide")
st.markdown("""<style>
  [data-testid="stHeader"], [data-testid="stToolbar"]{display:none}
  [data-testid="stMainBlockContainer"]{padding:0;max-width:100%}
  [data-testid="stMain"]{overflow:hidden}
  [data-testid="stVerticalBlock"]{gap:0}
  iframe{height:100vh !important;display:block}
</style>""", unsafe_allow_html=True)

GET = {
    "inbox": main.inbox,
    "employees": main.employees,
    "stats": main.stats,
    "loop": main.self_improving_loop,
    "report": main.compliance_report,
}
POST = {
    "analyze": (main.analyze_one, main.EmailIn),
    "simulate": (main.simulate, main.SimIn),
}


def answer(path, body=None):
    """Return {"status", "data"} for one request, like the HTTP API would."""
    if path == "" and body is None:
        return {"status": 200, "data": main.clients()}
    match = re.fullmatch(r"/([\w-]+)/(\w+)", path)
    cid, action = match.groups() if match else (None, None)
    try:
        if body is None and action in GET:
            return {"status": 200, "data": GET[action](cid)}
        if body is not None and action in POST:
            handler, model = POST[action]
            return {"status": 200, "data": handler(cid, model(**body))}
    except HTTPException as err:
        return {"status": err.status_code, "data": None}
    except (ValidationError, TypeError):
        return {"status": 422, "data": None}
    return {"status": 404, "data": None}


pages = components.declare_component("meerkat_watch", path=str(main.STATIC))

batch = st.session_state.get("pages")
reply = None
if batch:
    reply = {"id": batch["id"],
             "results": [answer(r["path"], r.get("body")) for r in batch["requests"]]}
pages(reply=reply, key="pages")
