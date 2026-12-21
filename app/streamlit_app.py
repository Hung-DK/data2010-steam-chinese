"""Start of the app: page settings and the list of pages. Run with: streamlit run app/streamlit_app.py"""
import logging
from pathlib import Path

import streamlit as st

import core

PAGES = Path(__file__).resolve().parent / "pages"

st.set_page_config(page_title="Should we translate into Chinese?", page_icon="🌏")
page = st.navigation([
    st.Page(PAGES / "estimator.py", title="Estimator", icon="🎮", default=True),
    st.Page(PAGES / "explorer.py", title="Explorer", icon="🔎"),
    st.Page(PAGES / "method.py", title="Method", icon="📖"),
])
try:
    page.run()
except Exception:
    # The studio sees a friendly message. The real error goes to the log (Streamlit Cloud: Manage app).
    logging.exception("The page %s failed", page.title)
    st.error("**Something went wrong**\n\nPlease reload the page. If it happens again, tell us on "
             f"[the project's GitHub page]({core.REPO_URL}).", icon="🚨")
