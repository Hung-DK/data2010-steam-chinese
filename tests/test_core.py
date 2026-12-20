"""The app's numbers must match the notebook's result files (outputs/results/)."""
import pytest

import core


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
