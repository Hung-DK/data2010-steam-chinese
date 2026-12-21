"""The app's logic, without Streamlit: load the saved models and turn a studio's answers into estimates.

The notebook fits and saves the models (outputs/models/); this file only loads them, so the app shows the same
numbers as the report.
"""
import json
import re
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
from statsmodels.iolib.smpickle import load_pickle

ROOT = Path(__file__).resolve().parent.parent
# The project's repo, linked from the app. Switch to the new repo in this one place when the project moves (Day 6).
REPO_URL = "https://github.com/theonlypgk/data2010-steam-chinese"
NOTEBOOK_URL = f"{REPO_URL}/blob/main/scripts/steam_chinese_analysis.ipynb"
DATASET_URL = "https://huggingface.co/datasets/FronkonGames/steam-games-dataset"


def _file_name(name):
    """Turn a model name into its file name, as the notebook saves it: "sq1_Massively Multiplayer" -> "sq1_massively_multiplayer"."""
    return re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")


def load_models(root=ROOT):
    """Return the models the app uses by file name (sq1_rpg, ..., sq2_choice) and the ranges under "levels".

    The notebook saves more models. They are not loaded, because the app would start more slowly.
    """
    folder = Path(root) / "outputs" / "models"
    levels = json.loads((folder / "levels.json").read_text(encoding="utf-8"))
    names = [_file_name(f"sq1_{genre}") for genre in levels["genre_group"]] + ["sq2_choice"]
    return {name: load_pickle(folder / f"{name}.pickle") for name in names} | {"levels": levels}


def _cut(levels, column, value):
    """Put one number into its range, with the same cut points as section 3.1 of the notebook."""
    edges = [float("inf") if edge is None else edge for edge in levels["edges"][column]]
    label = pd.cut([value], edges, labels=levels[column])[0]
    if pd.isna(label):
        raise ValueError(f"{value} is outside the data the models were trained on ({column})")
    return str(label)


def to_profile(models, genre, release_year, price, n_other_langs):
    """Return the game profile of one game as a one-row table, in the columns the models use."""
    levels = models["levels"]
    if genre not in levels["genre_group"]:
        raise ValueError(f"Unknown genre: {genre}. Choose one of {', '.join(levels['genre_group'])}")
    # A game that is not released yet counts as a new game: the newest range, 2022+.
    year_band = levels["year_band"][-1] if release_year is None else _cut(levels, "year_band", release_year)
    return pd.DataFrame({"genre_group": [genre], "year_band": [year_band],
                         "price_tier": [_cut(levels, "price_tier", price)],
                         "n_other_langs_bin": [_cut(levels, "n_other_langs_bin", n_other_langs)]})


@dataclass(frozen=True)
class NewGameEstimate:
    """Typical reviews per month for a game profile without and with Simplified Chinese, and the gain in %."""
    without_zh: float
    with_zh: float
    gain_pct: float
    low_pct: float
    high_pct: float


def estimate_new_game(models, profile):
    """Return the estimate of a game profile from its genre's SQ1 model (notebook 5.1)."""
    model = models[_file_name("sq1_" + profile["genre_group"].iloc[0])]
    # The model works with the log of the reviews, so exp() turns its numbers back into reviews and %.
    without_zh, with_zh = np.exp(model.predict(pd.concat([profile.assign(has_zh=0), profile.assign(has_zh=1)])))
    low, high = (np.exp(model.conf_int().loc["has_zh"]) - 1) * 100
    gain = (np.exp(model.params["has_zh"]) - 1) * 100
    return NewGameEstimate(float(without_zh), float(with_zh), float(gain), float(low), float(high))


# The language choices of a released game, as the five 1/0 columns of the SQ2 choice model (notebook 5.2.2B).
# "nothing" = adds no language: all five columns are 0.
LANGUAGE_CHOICES = {
    "nothing": None,
    "Chinese only": "only_chinese",
    "Chinese + 1-4 other languages": "chinese_and_1_4",
    "Chinese + 5+ other languages": "chinese_and_5_plus",
    "1-4 other languages, no Chinese": "no_chinese_1_4",
    "5+ other languages, no Chinese": "no_chinese_5_plus",
}
MIN_REVIEWS = 10  # the models were trained on games with at least 10 reviews
# The largest values a studio can enter, just above the largest ones in the data.
MAX_REVIEWS = 10_000_000  # most reviewed game: 8.8 million
MAX_PRICE = 1000.0  # most expensive game: $266.60
MAX_OTHER_LANGS = 99  # games with 100 or more languages were removed from the data


def estimate_released_game(models, profile, current_reviews):
    """Return the typical new reviews per month of a released game for each language choice (notebook 5.2)."""
    if current_reviews < MIN_REVIEWS:
        raise ValueError(f"The game needs at least {MIN_REVIEWS} reviews, like the games the models learned from")
    columns = [column for column in LANGUAGE_CHOICES.values() if column]
    rows = pd.concat([profile] * len(LANGUAGE_CHOICES), ignore_index=True)
    rows["log_reviews_before_add_chinese"] = np.log(current_reviews)
    for i, column in enumerate(LANGUAGE_CHOICES.values()):
        for each in columns:
            rows.loc[i, each] = int(each == column)
    new_reviews = np.exp(models["sq2_choice"].predict(rows))
    return pd.Series(new_reviews.values, index=list(LANGUAGE_CHOICES), name="new reviews per month")


def best_language_choice(estimate):
    """Return the language choice with the most new reviews among those that include Chinese."""
    return estimate[[choice for choice in estimate.index if choice.startswith("Chinese")]].idxmax()


def load_tables(root=ROOT):
    """Return the tables the app reads: the cleaned games and the results of the notebook."""
    root = Path(root)
    return {"games": pd.read_csv(root / "outputs" / "tables" / "pcd_games_clean.csv"),
            "advice": pd.read_csv(root / "outputs" / "results" / "sq3_advice.csv", index_col="genre"),
            "language_choices": pd.read_csv(root / "outputs" / "results" / "sq2_by_languages_added.csv",
                                            index_col="other languages added"),
            "model_tests": pd.read_csv(root / "outputs" / "results" / "sq1_test_per_genre.csv", index_col="genre")}


def advice(tables, genre):
    """Return the advice for a genre, as decided in the notebook (5.3), not computed again here."""
    if genre not in tables["advice"].index or genre == "All genres":
        raise ValueError(f"Unknown genre: {genre}")
    return tables["advice"].loc[genre, "advice"]


PROFILE_COLUMNS = ["genre_group", "year_band", "price_tier", "n_other_langs_bin"]


def similar_games(tables, profile, k=10):
    """Return the k most reviewed games with the same game profile: (with Chinese, without Chinese)."""
    games = tables["games"]
    same = (games[PROFILE_COLUMNS] == profile[PROFILE_COLUMNS].iloc[0]).all(axis=1)
    similar = games[same].sort_values("reviews_per_month", ascending=False)
    similar = similar.assign(steam_url="https://store.steampowered.com/app/" + similar["app_id"].astype(str))
    return similar[similar["has_zh"] == 1].head(k), similar[similar["has_zh"] == 0].head(k)


MIN_GAMES = 30  # fewer games than this give no reliable median (the same minimum as 4.2.1 in the README)


def compare_games(tables, by=None, filters=None):
    """Compare the games with and without Chinese: number of games, median reviews per month, share with Chinese.

    A side with fewer than MIN_GAMES games gets no median (NaN).
    by = the column to split the games by, one row per group (None = all games in one row).
    filters = the games to keep, as {column: value}.
    """
    games = tables["games"]
    for column, value in (filters or {}).items():
        games = games[games[column] == value]
    reviews = games.assign(group=games[by] if by else "All games").groupby(["group", "has_zh"])["reviews_per_month"]
    # One column per side, 0 = without and 1 = with Chinese. reindex() adds a side that has no games at all.
    count = reviews.size().unstack().reindex(columns=[0, 1]).fillna(0).astype(int)
    median = reviews.median().unstack().reindex(columns=[0, 1]).where(count >= MIN_GAMES)
    return pd.DataFrame({"without_games": count[0], "with_games": count[1],
                         "without_median": median[0], "with_median": median[1],
                         "share_with_pct": count[1] / (count[0] + count[1]) * 100})


def advice_table(tables):
    """Return the numbers and the advice of every genre as text, ready to show (README 5.3)."""
    rows = {}
    for genre, row in tables["advice"].drop(index="All genres").iterrows():
        label = advice(tables, genre)
        if label == "not enough data":
            numbers = ("unclear", "too few games")
        else:
            numbers = (f"{int(row['with Chinese']):+d}% (at least {int(row['lowest']):+d}%)",
                       f"{int(row['added later']):+d}% (at most {int(row['highest']):+d}%)")
        rows[genre] = (*numbers, label[0].upper() + label[1:])
    return pd.DataFrame.from_dict(rows, orient="index", columns=["With Chinese", "Added later", "Advice"])
