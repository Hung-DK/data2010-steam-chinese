"""Method page: where the numbers come from, how good they are and what they cannot say."""
import pandas as pd
import streamlit as st

import core
from cached import load_tables

tables = load_tables()
games = tables["games"]

st.title("How we got the numbers")
st.markdown("This app shows the results of our student project in Data Science Programming (DATA2010). It uses the number of reviews to "
            "compare how many players games reach, because Steam does not publish sales.")

st.subheader("From the data to the advice")
st.markdown(
    f"1. **Data.** Two snapshots of the Steam catalogue, from 2024-01-11 and 2026-06-20. After removing games that cannot be "
    f"compared fairly, such as games made for China first or games with fewer than {core.MIN_REVIEWS} reviews, {len(games):,} games "
    f"are left. {games['has_zh'].sum():,} of them support Simplified Chinese.\n"
    "2. **Comparison of similar games.** Games with Chinese are also newer, more expensive and translated into more languages. "
    "A linear regression therefore compares games of the same genre, release years, price range and number of other languages.\n"
    "3. **Adding Chinese later.** Games that had no Chinese in January 2024 are followed until June 2026. Those that added it "
    "are compared with similar games that did not.\n"
    "4. **Advice.** Chinese is worth adding when even the lowest likely gain is above 20%. If that lowest gain is also higher than "
    "the highest likely gain of adding it later, the advice is to translate at launch. Otherwise, adding it later may also help.")

st.subheader("How good are the models?")
st.markdown("Each model was tested on games it had never seen. For most genres it does about as well on them as on the games it "
            "learned from. It explains only a part of the differences between games, because the rest depends on "
            "things like quality and marketing. **The numbers are typical values, not a forecast for one game.**")
with st.expander("Test results for each genre"):
    tests = tables["model_tests"]
    st.table(pd.DataFrame({
        "Test games": tests["number of test games"].map("{:,}".format),
        "Explained: known games": tests["R2 on the training games"].map("{:.0%}".format),
        "Explained: new games": tests["R2 on the test games"].map("{:.0%}".format)}))
    st.caption("Explained = the share of the differences in reviews per month that the model explains (R²). Massively Multiplayer "
               "and Sports do clearly worse on new games. Together with Racing, they get no advice because they have too few games.")

st.subheader("What the numbers cannot tell you")
st.markdown(
    "- **Cause.** The result does not prove that Chinese brings the extra reviews. Games with Chinese may also be better funded or "
    "better made, and the data has no marketing budget, studio size or game quality.\n"
    "- **Cost.** The data has no translation costs. Compare the advice with the price of your own translation.\n"
    "- **Players in China.** Steam does not publish sales or the language of each player, so it is unknown how many reviews come "
    "from Chinese players.\n"
    "- **Other changes.** After adding Chinese, part of the gain may come from a big update, a sale or promotion at the same time.\n"
    "- **Exact dates.** With only two snapshots, the day a game added Chinese is unknown, so part of its growth may have come before.\n"
    "- **Few late translations.** Only 321 games added Chinese after January 2024, so these results are less certain.\n"
    "- **Chinese studios.** They are found by their languages and developer names. One with an English name and an English release "
    "(such as Black Myth: Wukong) still counts as a translated game.")

st.subheader("Sources")
st.markdown(f"- [Project on GitHub]({core.REPO_URL}): report and results\n"
            f"- [Notebook]({core.NOTEBOOK_URL}): all the code, from the raw data to the advice\n"
            f"- [Steam Games Dataset]({core.DATASET_URL}) by FronkonGames, MIT license")
