"""The Explorer page as a studio uses it: set filters, compare the real games.

AppTest does not support the menu (st.navigation), so the page is opened directly by its file.
"""
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

PAGE = Path(__file__).resolve().parent.parent / "app" / "pages" / "explorer.py"


def open_page(by=None, **filters):
    """Open the page and set the filters, for example genre_group="RPG"."""
    page = AppTest.from_file(str(PAGE), default_timeout=60).run()
    if by:
        page.selectbox(key="by").set_value(by).run()
    for key, value in filters.items():
        page.selectbox(key=key).set_value(value)
    page.run()
    assert not page.exception
    return page


def text_of(page):
    parts = [*page.title, *page.subheader, *page.markdown, *page.caption, *page.info, *page.warning]
    return "\n".join(part.value for part in parts)


def test_all_games_are_compared_and_the_page_says_it_is_not_a_fair_comparison():
    page = open_page()
    assert [tile.value for tile in page.metric] == ["0.7", "3.4", "31%"]
    text = text_of(page)
    assert "32,425" in text and "14,739" in text
    assert "not a fair comparison" in text and "+101%" in text
    assert len(page.get("vega_lite_chart")) == 1


def test_filters_change_the_numbers():
    page = open_page(genre_group="RPG", price_tier="$10-20", by="year_band")
    assert [tile.value for tile in page.metric] == ["2.5", "7.8", "53%"]  # 488 games without and 545 with Chinese


@pytest.mark.parametrize("by", ["genre_group", "year_band", "price_tier", "n_other_langs_bin"])
def test_every_way_to_compare_shows_a_chart_and_switches_its_own_filter_off(by):
    page = open_page(by=by)
    assert len(page.get("vega_lite_chart")) == 1
    assert [box.key for box in page.selectbox if box.disabled] == [f"{by}_off"]
    assert [tile.value for tile in page.metric] == ["0.7", "3.4", "31%"]


def test_a_filter_that_is_switched_off_no_longer_counts():
    page = open_page(by="year_band", genre_group="RPG")
    page.selectbox(key="by").set_value("genre_group").run()
    assert page.metric[0].value == "0.7"
    assert page.selectbox(key="genre_group_off").value == "All"  # and it does not show the old choice


@pytest.mark.parametrize("filters", [
    {"genre_group": "Massively Multiplayer", "price_tier": ">$20", "n_other_langs_bin": "10+"},  # a few games
    {"genre_group": "Sports", "price_tier": "$10-20", "n_other_langs_bin": "10+"}])
def test_too_few_games_says_so_instead_of_showing_a_median(filters):
    page = open_page(by="year_band", **filters)
    assert "too few games" in text_of(page).lower()
    assert not page.metric
    assert not page.get("vega_lite_chart")


def test_the_advice_of_all_genres_is_listed():
    table = open_page().table[0].value
    assert len(table) == 9
    assert table.loc["RPG", "Advice"] == "Translate at launch, later may also help"


def test_the_genre_chart_warns_about_genres_with_too_few_games_for_advice():
    warning = "Too few games for advice: Massively Multiplayer, Racing, Sports"
    assert warning in text_of(open_page())
    assert warning not in text_of(open_page(by="price_tier"))


def test_the_page_tells_a_new_visitor_what_to_do():
    text = text_of(open_page())
    assert "How to use it" in text and "what to compare by" in text and "other filters" in text
