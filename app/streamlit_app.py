"""Hello-world page used to test the deployment. The real app replaces it."""
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st
from statsmodels.iolib.smpickle import load_pickle

ROOT = Path(__file__).resolve().parent.parent
MODELS = ROOT / "outputs" / "models"

st.set_page_config(page_title="Translate into Chinese?", page_icon="🌏")
st.title("Should we translate into Chinese?")
st.write("Deployment test page.")

# Check that a saved model loads and predicts here: an RPG from 2022+, $10-20, with 1-4 other languages.
model = load_pickle(MODELS / "sq1_rpg.pickle")
game = pd.DataFrame({"has_zh": [0, 1], "year_band": "2022+", "price_tier": "$10-20", "n_other_langs_bin": "1-4"})
without_zh, with_zh = np.exp(model.predict(game))
low, high = (np.exp(model.conf_int().loc["has_zh"]) - 1) * 100
st.metric("Typical reviews per month without Chinese", f"{without_zh:.1f}")
st.metric("Typical reviews per month with Chinese", f"{with_zh:.1f}", f"{(with_zh / without_zh - 1) * 100:+.0f}%")
st.caption(f"Range of the gain: +{low:.0f}% to +{high:.0f}% (expected about +123%, +91% to +161%)")

st.dataframe(pd.read_csv(ROOT / "outputs" / "results" / "sq3_advice.csv"))
