"""The app's numbers must match the notebook's result files (outputs/results/)."""
from pathlib import Path

import pandas as pd
import pytest

import core

RESULTS = Path(__file__).resolve().parent.parent / "outputs" / "results"


# MODELS: only the ones the app uses, because loading all of them makes the start slow.

def test_only_the_models_the_app_uses_are_loaded(models):
    assert set(models) == {"sq1_action", "sq1_adventure", "sq1_casual", "sq1_massively_multiplayer", "sq1_racing", "sq1_rpg",
                           "sq1_simulation", "sq1_sports", "sq1_strategy", "sq2_choice", "levels"}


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


def test_best_language_choice_is_chinese_with_1_to_4_other_languages_as_in_the_report(models):
    profile = core.to_profile(models, "Casual", 2020, 7.99, 0)
    estimate = core.estimate_released_game(models, profile, current_reviews=800)
    assert core.best_language_choice(estimate) == "Chinese + 1-4 other languages"


def test_best_language_choice_always_includes_chinese():
    estimate = pd.Series({"nothing": 5, "Chinese only": 8, "Chinese + 1-4 other languages": 7,
                          "Chinese + 5+ other languages": 6, "1-4 other languages, no Chinese": 9,
                          "5+ other languages, no Chinese": 10})
    assert core.best_language_choice(estimate) == "Chinese only"


def test_ranges_of_the_language_choices_are_the_ones_in_the_report(tables):
    assert tables["language_choices"]["with Chinese compared to without (lowest to highest)"].to_dict() == {
        "0": "+61% (23% to 110%)", "1-4": "+39% (5% to 84%)", "5+": "+0% (-36% to 57%)"}


# ADVICE: the SQ3 answer for a genre (notebook 5.3).

@pytest.mark.parametrize("genre, expected", [("Casual", "translate at launch"),
                                             ("RPG", "translate at launch, later may also help"),
                                             ("Action", "translate at launch, later may also help"),
                                             ("Sports", "not enough data"),
                                             ("Massively Multiplayer", "not enough data")])
def test_advice_for_a_genre_is_the_one_in_the_report(tables, genre, expected):
    assert core.advice(tables, genre) == expected


def test_advice_for_an_unknown_genre_is_refused(tables):
    with pytest.raises(ValueError):
        core.advice(tables, "Puzzle")


# SIMILAR GAMES: real games with the same game profile, with and without Chinese.

def test_similar_games_have_the_same_profile_and_are_split_by_chinese(models, tables):
    profile = core.to_profile(models, "RPG", 2020, 14.99, 2)
    with_zh, without_zh = core.similar_games(tables, profile, k=10)
    for games, has_zh in ((with_zh, 1), (without_zh, 0)):
        assert 0 < len(games) <= 10
        assert (games["has_zh"] == has_zh).all()
        for column in ("genre_group", "year_band", "price_tier", "n_other_langs_bin"):
            assert (games[column] == profile[column].iloc[0]).all()


def test_similar_games_come_most_reviewed_first_with_a_steam_link(models, tables):
    profile = core.to_profile(models, "RPG", 2020, 14.99, 2)
    with_zh, _ = core.similar_games(tables, profile)
    assert with_zh["reviews_per_month"].is_monotonic_decreasing
    first = with_zh.iloc[0]
    assert first["steam_url"] == f"https://store.steampowered.com/app/{first['app_id']}"


# COMPARE GAMES: the real games behind the advice, for the Explorer page.
# The expected medians were worked out from the csv file without the app's code.

def test_all_games_compared_with_and_without_chinese(tables):
    games = core.compare_games(tables).iloc[0]
    assert (games["without_games"], games["with_games"]) == (32425, 14739)  # 47,164 games in the README
    assert games["without_median"] == pytest.approx(0.731, abs=0.001)
    assert games["with_median"] == pytest.approx(3.437, abs=0.001)
    assert games["share_with_pct"] == pytest.approx(31, abs=0.5)  # 4.1.1 in the README


def test_games_are_compared_within_each_group_and_filters_combine(tables):
    genres = core.compare_games(tables, by="genre_group")
    assert len(genres) == 9
    assert (genres.loc["RPG", "without_games"], genres.loc["RPG", "with_games"]) == (2438, 1433)
    assert genres.loc["RPG", "with_median"] == pytest.approx(7.750, abs=0.001)

    rpg = core.compare_games(tables, filters={"genre_group": "RPG", "price_tier": "$10-20"}).iloc[0]
    assert (rpg["without_games"], rpg["with_games"]) == (488, 545)
    assert rpg["without_median"] == pytest.approx(2.458, abs=0.001)


def test_a_side_with_fewer_than_30_games_has_a_count_but_no_median():
    games = pd.DataFrame({"has_zh": [0] * 30 + [1] * 29, "genre_group": "RPG", "reviews_per_month": 2.0})
    row = core.compare_games({"games": games}).iloc[0]
    assert (row["without_games"], row["with_games"]) == (30, 29)
    assert row["without_median"] == 2.0
    assert pd.isna(row["with_median"])


def test_groups_without_games_on_one_side_or_at_all_are_no_error():
    games = pd.DataFrame({"has_zh": [0] * 30, "genre_group": "RPG", "reviews_per_month": 2.0})
    row = core.compare_games({"games": games}).iloc[0]
    assert (row["with_games"], row["share_with_pct"]) == (0, 0)
    assert core.compare_games({"games": games}, filters={"genre_group": "Sports"}).empty


# ADVICE TABLE: the SQ3 table of the report, with one row per genre.

def test_advice_table_shows_the_numbers_of_the_report(tables):
    table = core.advice_table(tables)
    assert len(table) == 9
    assert table.loc["Casual"].to_dict() == {"With Chinese": "+151% (at least +128%)",
                                             "Added later": "+21% (at most +93%)",
                                             "Advice": "Translate at launch"}
    assert table.loc["Simulation", "Added later"] == "-26% (at most +28%)"


@pytest.mark.parametrize("genre", ["Massively Multiplayer", "Racing", "Sports"])
def test_advice_table_shows_no_numbers_for_a_small_genre(tables, genre):
    assert core.advice_table(tables).loc[genre].to_dict() == {
        "With Chinese": "unclear", "Added later": "too few games", "Advice": "Not enough data"}
