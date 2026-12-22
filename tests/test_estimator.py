"""The Estimator page as a studio uses it: fill in the game, read the result."""
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

APP = Path(__file__).resolve().parent.parent / "app" / "streamlit_app.py"


def open_page(genre, price, languages, released=False, year=None, reviews=None):
    """Open the app and fill in one game."""
    page = AppTest.from_file(str(APP), default_timeout=60).run()
    page.selectbox(key="genre").set_value(genre)
    page.number_input(key="price").set_value(price)
    page.number_input(key="languages").set_value(languages)
    page.toggle(key="released").set_value(released).run()
    if released:
        page.number_input(key="year").set_value(year)
        page.number_input(key="reviews").set_value(reviews).run()
    assert not page.exception and not page.error  # streamlit_app.py turns an exception into a friendly error
    return page


def text_of(page):
    """Return all text on the page, to check what the studio can read."""
    parts = [*page.title, *page.subheader, *page.markdown, *page.caption, *page.success, *page.info, *page.warning]
    return "\n".join(part.value for part in parts)


# A GAME THAT IS NOT RELEASED YET

def test_new_rpg_shows_reviews_with_and_without_chinese_the_gain_and_the_advice():
    page = open_page("RPG", 15.0, 2)
    assert [tile.value for tile in page.metric] == ["3.1", "6.9"]
    text = text_of(page)
    assert "+123%" in text and "+91%" in text and "+161%" in text
    assert "Translate at launch" in text and "later may also help" in text


# A GAME THAT IS ALREADY ON STEAM WITHOUT CHINESE

def test_released_casual_game_shows_the_best_language_choice_and_how_sure_it_is():
    page = open_page("Casual", 7.99, 0, released=True, year=2020, reviews=800)
    text = text_of(page)
    assert "Add Chinese together with 1-4 other languages" in text
    assert "not guaranteed" in text
    assert "+39% (5% to 84%)" in text
    # The chart replaces the two tiles, and the launch advice makes no sense after the launch.
    assert len(page.get("vega_lite_chart")) == 1
    assert not page.metric
    assert "Translate at launch" not in text


# GENRES WITH TOO FEW GAMES

@pytest.mark.parametrize("released", [False, True])
@pytest.mark.parametrize("genre", ["Massively Multiplayer", "Racing", "Sports"])
def test_small_genre_shows_not_enough_data_instead_of_numbers(genre, released):
    page = open_page(genre, 9.99, 2, released=released, year=2020, reviews=500)
    assert "Not enough data" in text_of(page)
    assert not page.metric
    assert not page.get("vega_lite_chart")


# SIMILAR GAMES AND THE LIMITS OF THE NUMBERS

def test_similar_games_are_listed_with_and_without_chinese():
    page = open_page("RPG", 15.0, 2)
    with_zh, without_zh = [table.value for table in page.dataframe]
    assert 0 < len(with_zh) <= 10 and 0 < len(without_zh) <= 10
    assert with_zh["steam_url"].str.startswith("https://store.steampowered.com/app/").all()


def test_a_profile_without_similar_games_says_so():
    page = open_page("Sports", 15.0, 10, released=True, year=2016, reviews=500)
    text = text_of(page)
    assert "No similar games with Chinese" in text and "No similar games without Chinese" in text


def test_the_page_says_the_numbers_do_not_prove_that_chinese_is_the_cause():
    text = text_of(open_page("RPG", 15.0, 2))
    assert "does not prove" in text and "2026-06-20" in text


@pytest.mark.parametrize("released", [False, True])
@pytest.mark.parametrize("genre", ["Action", "Adventure", "Casual", "RPG", "Simulation", "Strategy"])
def test_every_other_genre_gives_a_result(genre, released):
    page = open_page(genre, 0.0, 12, released=released, year=2016, reviews=10)
    assert page.metric or page.get("vega_lite_chart")


# INPUT LIMITS: no value a studio can type may break the page.

@pytest.mark.parametrize("released", [False, True])
def test_the_largest_values_a_studio_can_enter_give_a_result(released):
    page = open_page("Action", 1000.0, 99, released=released, year=2026, reviews=10_000_000)
    assert page.metric or page.get("vega_lite_chart")
    limits = {box.key: (box.min, box.max) for box in page.number_input}
    assert limits["price"] == (0, 1000) and limits["languages"] == (0, 99)
    if released:
        assert limits["reviews"] == (10, 10_000_000)


def test_the_page_starts_with_what_the_studio_can_find_out():
    assert "Find out in 30 seconds" in text_of(open_page("RPG", 15.0, 2))


def test_the_page_tells_a_new_visitor_what_to_do():
    text = text_of(open_page("RPG", 15.0, 2))
    assert "How to use it" in text and "switch on the toggle" in text and "updates as you change a value" in text
