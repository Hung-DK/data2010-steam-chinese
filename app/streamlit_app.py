"""Start of the app: page settings and the list of pages. Run with: streamlit run app/streamlit_app.py"""
from pathlib import Path

import streamlit as st

PAGES = Path(__file__).resolve().parent / "pages"

st.set_page_config(page_title="Should we translate into Chinese?", page_icon="🌏")
st.navigation([
    st.Page(PAGES / "estimator.py", title="Estimator", icon="🎮", default=True),
    st.Page(PAGES / "explorer.py", title="Explorer", icon="🔎"),
    st.Page(PAGES / "method.py", title="Method", icon="📖"),
]).run()
