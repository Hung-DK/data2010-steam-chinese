"""Explorer page: filter the real games and compare those with and without Simplified Chinese.

Only the layout is here. All numbers come from core.py.
"""
import altair as alt
import streamlit as st

import core
from cached import GREY, TEXT, blue, load_models, load_tables

ALL = "All"
# The four things a game is compared on: column in the data -> name on the page.
COLUMNS = {"genre_group": "Genre", "year_band": "Release year", "price_tier": "Price", "n_other_langs_bin": "Other languages"}


def range_text(value):
    """Turn a range of the data into plain words: "<=2017" -> "up to 2017"."""
    return value.replace("<=", "up to ").replace("<", "under ").replace(">", "over ")


def ask_for_the_games(levels):
    """Show the filters and return the column to compare by and the chosen filters."""
    by = st.selectbox("Compare by", list(COLUMNS), format_func=COLUMNS.get, key="by",
                      help="The chart shows one pair of bars for each group.")
    filters = {}
    for i, column in enumerate(COLUMNS):
        if i % 2 == 0:
            sides = st.columns(2)
        if column == by:
            sides[i % 2].selectbox(COLUMNS[column], [ALL], key=f"{column}_off", disabled=True,
                                   help="Off, because the chart shows all groups.")
            continue
        value = sides[i % 2].selectbox(COLUMNS[column], [ALL, *levels[column]], format_func=range_text, key=column)
        if value != ALL:
            filters[column] = value
    return by, filters


def show_tiles(games, gain):
    """Show the numbers of all chosen games together."""
    st.subheader("Reviews per month of the middle game")
    without_zh, with_zh, share = st.columns(3)
    without_zh.metric("Without Chinese", f"{games['without_median']:,.1f}", border=True)
    with_zh.metric("With Chinese", f"{games['with_median']:,.1f}", border=True)
    share.metric("Games with Chinese", f"{games['share_with_pct']:.0f}%", border=True)
    st.caption(f"{games['without_games']:,.0f} games without and {games['with_games']:,.0f} with Chinese. "
               "The middle game (median): half of the games get more reviews, half get fewer.")
    st.info(f"**This is not a fair comparison yet.** Games with Chinese are also newer, more expensive and translated into more "
            f"languages. Between similar games of all genres, the difference is about {gain:+d}%. "
            "The Estimator page makes that fair comparison for your game.", icon="ℹ️")


def show_chart(groups, by, order, no_advice):
    """Show a pair of bars, without and with Chinese, for each group. no_advice = the groups too small for advice."""
    st.subheader(f"By {COLUMNS[by].lower()}")
    enough = groups.dropna(subset=["without_median", "with_median"])
    if not enough.empty:
        sides = ["Without Chinese", "With Chinese"]
        data = enough.rename_axis("group").reset_index().melt(
            ["group", "without_games", "with_games"], ["without_median", "with_median"], "side", "reviews per month")
        data["games"] = data["without_games"].where(data["side"] == "without_median", data["with_games"])
        data["side"] = data["side"].map(dict(zip(["without_median", "with_median"], sides)))
        data["group"] = data["group"].map(range_text)
        bars = alt.Chart(data).encode(
            y=alt.Y("group:N", sort=[range_text(level) for level in order], title=None,
                    axis=alt.Axis(labelLimit=160, ticks=False, domain=False)),
            yOffset=alt.YOffset("side:N", sort=sides),
            x=alt.X("reviews per month:Q", title=None, axis=None),
            tooltip=[alt.Tooltip("group:N", title=COLUMNS[by]), alt.Tooltip("side:N", title="Games"),
                     alt.Tooltip("reviews per month:Q", format=",.1f"), alt.Tooltip("games:Q", title="number of games", format=",")])
        color = alt.Color("side:N", scale=alt.Scale(domain=sides, range=[GREY, blue()]),
                          legend=alt.Legend(title=None, orient="top"))
        chart = bars.mark_bar(size=14, cornerRadiusEnd=4).encode(color=color) + bars.mark_text(
            align="left", dx=6, fontSize=13, color=TEXT).encode(text=alt.Text("reviews per month:Q", format=",.1f"))
        st.altair_chart(chart.properties(height=50 + 46 * len(enough)))
        st.caption("Reviews per month of the middle game in each group.")
        small = [group for group in enough.index if group in no_advice]
        if small:
            st.caption(f"⚠️ Too few games for advice: {', '.join(small)}. A few popular games can change their bars a lot.")
    missing = [range_text(group) for group in order if group not in enough.index]
    if missing:
        st.caption(f"Too few games to compare (fewer than {core.MIN_GAMES} with or without Chinese): "
                   f"{', '.join(missing)}.".replace("$", "\\$"))


def show_advice_table(tables):
    """Show the answer of the report for every genre."""
    st.subheader("Advice for each genre")
    st.table(core.advice_table(tables))
    st.caption("Extra reviews per month compared with similar games without Chinese. \"With Chinese\" = games that have it, "
               "\"Added later\" = games that added it after January 2024. A negative number comes from a few unusual games in a "
               "small group. It does not mean that players avoid games with Chinese.")


st.title("Explore the games")
st.markdown("See how many reviews real Steam games get with and without Simplified Chinese.")
st.markdown("**How to use it:** Choose what to compare by (genre, release year, price or other languages). The chart then shows "
            "one pair of bars for each group. Use the other filters to narrow down to games like yours.")
models, tables = load_models(), load_tables()
levels = models["levels"]
by, filters = ask_for_the_games(levels)

total = core.compare_games(tables, filters=filters)
if total.empty or total[["without_median", "with_median"]].isna().any(axis=None):
    counts = "No games" if total.empty else (f"{total['without_games'].iloc[0]:,} games without and "
                                             f"{total['with_games'].iloc[0]:,} with Chinese")
    st.warning(f"**Too few games to compare**\n\nThese filters leave: {counts}. At least {core.MIN_GAMES} on each side are "
               "needed. Set one of the filters back to All.", icon="⚠️")
else:
    show_tiles(total.iloc[0], int(tables["advice"].loc["All genres", "with Chinese"]))
    no_advice = [genre for genre in levels["genre_group"] if core.advice(tables, genre) == "not enough data"]
    show_chart(core.compare_games(tables, by=by, filters=filters), by, levels[by], no_advice)
show_advice_table(tables)
