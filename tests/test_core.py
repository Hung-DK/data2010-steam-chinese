"""The app's numbers must match the notebook's result files (outputs/results/)."""
from pathlib import Path

import pandas as pd
import pytest

import core

RESULTS = Path(__file__).resolve().parent.parent / "outputs" / "results"


# GAME PROFILE: a studio's raw answers go into the same ranges the models were trained on.

@pytest.mark.parametrize("price, expected", [(0, "free"), (4.99, "<$5"), (9.99, "$5-10"), (14.99, "$10-20"), (59.99, ">$20")])
def test_price_goes_into_its_range(models, price, expected):
    profile = core.to_profile(models, "RPG", 2020, price, 0)
    assert profile["price_tier"].iloc[0] == expected


@pytest.mark.parametrize("year, expected", [(2016, "<=2017"), (2017, "<=2017"), (2018, "2018-2019"), (2021, "2020-2021"),
                                            (2025, "2022+"), (None, "2022+")])
def test_release_year_goes_into_its_range_and_a_new_game_counts_as_2022_plus(models, year, expected):
    profile = core.to_profile(models, "RPG", year, 9.99, 0)
    assert profile["year_band"].iloc[0] == expected


@pytest.mark.parametrize("n, expected", [(0, "0"), (1, "1-4"), (3, "1-4"), (5, "5-9"), (9, "5-9"), (10, "10+"), (40, "10+")])
def test_number_of_other_languages_goes_into_its_range(models, n, expected):
    profile = core.to_profile(models, "RPG", 2020, 9.99, n)
    assert profile["n_other_langs_bin"].iloc[0] == expected


@pytest.mark.parametrize("genre, year, price, n", [("Puzzle", 2020, 9.99, 0), ("RPG", 2020, -1, 0),
                                                   ("RPG", 2020, 9.99, -1), ("RPG", 2200, 9.99, 0)])
def test_an_answer_outside_the_data_is_refused(models, genre, year, price, n):
    with pytest.raises(ValueError):
        core.to_profile(models, genre, year, price, n)


# ESTIMATE FOR A NEW GAME: typical reviews per month with and without Chinese, from the genre's SQ1 model.

SQ1 = pd.read_csv(RESULTS / "sq1_by_genre.csv", index_col="genre")


@pytest.mark.parametrize("genre", SQ1.index)
def test_new_game_gain_matches_the_report_for_every_genre(models, genre):
    estimate = core.estimate_new_game(models, core.to_profile(models, genre, None, 14.99, 2))
    report = SQ1.loc[genre]
    assert round(estimate.gain_pct, 1) == report["% more reviews per month with Chinese"]
    assert round(estimate.low_pct, 1) == report["could be as low as (%)"]
    assert round(estimate.high_pct, 1) == report["could be as high as (%)"]


def test_new_rpg_at_15_dollars_with_2_languages_gets_about_3_reviews_a_month_without_chinese_and_7_with(models):
    estimate = core.estimate_new_game(models, core.to_profile(models, "RPG", None, 14.99, 2))
    assert round(estimate.without_zh, 1) == 3.1
    assert round(estimate.with_zh, 1) == 6.9


# ESTIMATE FOR A RELEASED GAME: new reviews per month for each language choice, from the SQ2 choice model.

def test_released_game_language_choices_match_the_report_when_adding_nothing_is_set_to_10(models):
    profile = core.to_profile(models, "Casual", 2020, 7.99, 0)
    estimate = core.estimate_released_game(models, profile, current_reviews=800)
    per_10 = (10 * estimate / estimate["nothing"]).round().astype(int)
    # Expected values: outputs/results/sq2_by_languages_added.csv (with / without Chinese, by other languages added).
    assert per_10.to_dict() == {"nothing": 10, "Chinese only": 16, "Chinese + 1-4 other languages": 24,
                                "Chinese + 5+ other languages": 23, "1-4 other languages, no Chinese": 17,
                                "5+ other languages, no Chinese": 23}


def test_released_game_with_more_reviews_now_gets_more_new_reviews(models):
    profile = core.to_profile(models, "Casual", 2020, 7.99, 0)
    small = core.estimate_released_game(models, profile, current_reviews=100)
    big = core.estimate_released_game(models, profile, current_reviews=10_000)
    assert (big > small).all()


@pytest.mark.parametrize("reviews", [0, 9, -5])
def test_released_game_with_fewer_than_10_reviews_is_refused(models, reviews):
    profile = core.to_profile(models, "Casual", 2020, 7.99, 0)
    with pytest.raises(ValueError):
        core.estimate_released_game(models, profile, current_reviews=reviews)
