"""Hello-world page used to test the deployment. The real app replaces it."""
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent.parent

st.set_page_config(page_title="Translate into Chinese?", page_icon="🌏")
st.title("Should we translate into Chinese?")
st.write("Deployment test page.")
st.dataframe(pd.read_csv(ROOT / "outputs" / "results" / "sq3_advice.csv"))
