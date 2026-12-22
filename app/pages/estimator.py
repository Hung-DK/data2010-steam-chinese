"""Estimator page: a studio enters its game and sees what Simplified Chinese could bring.

Only the layout is here. All numbers come from core.py.
"""
from datetime import date

import altair as alt
import streamlit as st

import core
from cached import GREY, TEXT, blue, load_models, load_tables

# What to show for each advice of the report: the box, its icon, the title and the explanation.
ADVICE = {
    "translate at launch": (
        st.success, "✅", "Translate at launch",
        "Even in the low case, games of this genre with Chinese get clearly more reviews than similar games without it. "
        "Adding Chinese after launch brought less."),
    "translate at launch, later may also help": (
        st.success, "✅", "Translate at launch, later may also help",
        "Even in the low case, games of this genre with Chinese get clearly more reviews than similar games without it. "
        "Adding Chinese after launch may bring as much, but that result is less certain."),
    "not a priority": (
        st.info, "ℹ️", "Not a priority",
        "Even in the high case, games of this genre with Chinese get only a few more reviews than similar games without it."),
    "not enough data": (
        st.warning, "⚠️", "Not enough data",
        "There are too few games of this genre to give a reliable number. If similar games are listed below, they may still help."),
}

# What to tell the studio of a released game, for each language choice that includes Chinese.
CHOICE_TITLES = {
    "Chinese only": "Add Chinese on its own",
    "Chinese + 1-4 other languages": "Add Chinese together with 1-4 other languages",
    "Chinese + 5+ other languages": "Add Chinese together with 5 or more other languages",
}


def ask_for_the_game(genres):
    """Show the questions about the game and return the answers."""
    left, right = st.columns(2)
    genre = left.selectbox("Genre", genres, key="genre",
                           help="The first genre in your Steam tags. For a new game, use the genre of the most similar games.")
    price = right.number_input("List price (USD)", min_value=0.0, max_value=core.MAX_PRICE, value=14.99, step=1.0, key="price",
                               help="The full price without a discount. 0 = free game.")
    languages = left.number_input("Number of other languages", min_value=0, max_value=core.MAX_OTHER_LANGS, value=0, step=1, key="languages",
                                  help="All languages the game has or will have, without Simplified Chinese.")
    released = st.toggle("The game is already on Steam, without Chinese", key="released")
    year = reviews = None
    if released:
        left, right = st.columns(2)
        year = left.number_input("Release year", min_value=1990, max_value=date.today().year, value=2022, step=1, key="year")
        reviews = right.number_input("Number of reviews now", min_value=core.MIN_REVIEWS, max_value=core.MAX_REVIEWS, value=100,
                                     step=10, key="reviews",
                                     help=f"Positive and negative reviews together. At least {core.MIN_REVIEWS}, "
                                          "like the games in the data.")
    return genre, price, languages, year, reviews


def show_advice(advice):
    """Show the advice of a genre as a box with an icon, a title and the reason."""
    box, icon, title, reason = ADVICE[advice]
    box(f"**{title}**\n\n{reason}", icon=icon)


def show_new_game(models, profile):
    """Show the estimate of a game that is not released yet."""
    estimate = core.estimate_new_game(models, profile)
    st.subheader("Typical reviews per month")
    without_zh, with_zh = st.columns(2)
    without_zh.metric("Without Chinese", f"{estimate.without_zh:,.1f}", border=True)
    with_zh.metric("With Chinese", f"{estimate.with_zh:,.1f}", border=True)
    st.markdown(f"**{estimate.gain_pct:+.0f}%** reviews per month with Chinese "
                f"(could be as low as {estimate.low_pct:+.0f}% or as high as {estimate.high_pct:+.0f}%).")


def show_released_game(models, tables, profile, reviews):
    """Show which languages to add to a game that is already on Steam."""
    estimate = core.estimate_released_game(models, profile, reviews)
    best = core.best_language_choice(estimate)
    st.success(f"**{CHOICE_TITLES[best]}**\n\nOf the choices with Chinese, similar games got the most new reviews with "
               "this one. The gain is not guaranteed.", icon="✅")

    st.subheader("Typical new reviews per month, by languages added")
    data = estimate.rename_axis("languages added").reset_index()
    order = list(estimate.index)
    bars = alt.Chart(data).encode(
        y=alt.Y("languages added:N", sort=order, title=None, axis=alt.Axis(labelLimit=260, ticks=False, domain=False)),
        x=alt.X("new reviews per month:Q", title=None, axis=None),
        tooltip=["languages added", alt.Tooltip("new reviews per month:Q", format=",.1f")])
    color = alt.condition(alt.datum["languages added"] == best, alt.value(blue()), alt.value(GREY))
    chart = bars.mark_bar(size=20, cornerRadiusEnd=4).encode(color=color) + bars.mark_text(
        align="left", dx=6, fontSize=14, color=TEXT).encode(text=alt.Text("new reviews per month:Q", format=",.1f"))
    st.altair_chart(chart.properties(height=230))

    ranges = tables["language_choices"]["with Chinese compared to without (lowest to highest)"]
    st.markdown("**How sure is this?** New reviews with Chinese compared to adding the same number of other languages "
                "without it, with the lowest and highest value:\n"
                f"- Chinese on its own: {ranges['0']}\n"
                f"- with 1-4 other languages: {ranges['1-4']}\n"
                f"- with 5 or more other languages: {ranges['5+']}")
    st.caption("These numbers come from all genres together, because too few games per genre added Chinese after launch.")


def show_similar_games(tables, profile):
    """List real games with the same game profile, with and without Chinese."""
    st.subheader("Similar games")
    row = profile.iloc[0]
    years = row["year_band"].replace("<=", "up to ").replace("2022+", "in 2022 or later")
    st.caption(f"{row['genre_group']} games released {years}, price {row['price_tier']}, "
               f"{row['n_other_langs_bin']} other languages. Most reviews per month first.".replace("$", "\\$"))
    for title, games in zip(("With Chinese", "Without Chinese"), core.similar_games(tables, profile)):
        st.markdown(f"**{title}**")
        if games.empty:
            st.markdown(f"No similar games {title.replace('With', 'with')} in the data.")
            continue
        st.dataframe(games[["name", "reviews_per_month", "steam_url"]], hide_index=True, column_config={
            "name": st.column_config.TextColumn("Game", width=190),
            "reviews_per_month": st.column_config.NumberColumn("Per month", format="%.1f", width=80, help="Reviews per month"),
            "steam_url": st.column_config.LinkColumn("Steam", display_text="Open", width=60)})


st.title("Should we translate into Chinese?")
st.markdown("Find out in 30 seconds whether games like yours reach more players with a Simplified Chinese translation.")
st.markdown("**How to use it:** Enter the genre, price and number of other languages of your game. If it is already on Steam "
            "without Chinese, switch on the toggle and add its release year and number of reviews. The answer appears below "
            "and updates as you change a value.")
models, tables = load_models(), load_tables()
genre, price, languages, year, reviews = ask_for_the_game(models["levels"]["genre_group"])
profile = core.to_profile(models, genre, year, price, languages)

advice = core.advice(tables, genre)
if advice == "not enough data":
    show_advice(advice)
elif reviews is None:
    show_advice(advice)
    show_new_game(models, profile)
else:
    show_released_game(models, tables, profile, reviews)
show_similar_games(tables, profile)

st.info("**Keep in mind**\n"
        "- The numbers compare similar games. This does not prove that Chinese is the cause: games with Chinese may also "
        "be better funded or better made.\n"
        "- They are typical values. Single games can get far more or far fewer reviews.\n"
        "- They come from the Steam catalogue of 2026-06-20 and do not include the cost of a translation.", icon="ℹ️")
