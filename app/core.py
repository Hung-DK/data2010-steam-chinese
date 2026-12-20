"""The app's logic, without Streamlit: load the saved models and turn a studio's answers into estimates.

The notebook fits and saves the models (outputs/models/); this file only loads them, so the app shows the same
numbers as the report.
"""
import json
from pathlib import Path

import pandas as pd
from statsmodels.iolib.smpickle import load_pickle

ROOT = Path(__file__).resolve().parent.parent


def load_models(root=ROOT):
    """Return the saved models by file name (sq1_total, sq1_rpg, ...) and the ranges under "levels"."""
    folder = Path(root) / "outputs" / "models"
    models = {path.stem: load_pickle(path) for path in folder.glob("*.pickle")}
    models["levels"] = json.loads((folder / "levels.json").read_text(encoding="utf-8"))
    return models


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
