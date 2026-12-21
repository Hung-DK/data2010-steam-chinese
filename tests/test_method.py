"""The Method page: where the numbers come from and what they cannot say. Opened by its file, like the Explorer page."""
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import core

PAGE = Path(__file__).resolve().parent.parent / "app" / "pages" / "method.py"


@pytest.fixture(scope="module")
def page():
    page = AppTest.from_file(str(PAGE), default_timeout=60).run()
    assert not page.exception
    return page


@pytest.fixture(scope="module")
def text(page):
    return "\n".join(part.value for part in [*page.title, *page.subheader, *page.markdown, *page.caption, *page.info])


def test_the_page_explains_the_data_and_the_rule_of_the_advice(text):
    assert "2024-01-11" in text and "2026-06-20" in text
    assert "47,164" in text and "14,739" in text
    assert "20%" in text


def test_the_page_says_what_the_numbers_cannot_tell(text):
    assert "does not prove" in text
    assert "translation costs" in text
    assert "sales" in text


def test_the_test_result_of_every_genre_is_listed(page):
    table = page.table[0].value
    assert len(table) == 9
    assert table.loc["RPG"].tolist() == ["740", "39%", "39%"]  # README 5.1.3, sq1_test_per_genre.csv
    assert table.loc["Sports"].tolist() == ["131", "32%", "13%"]


def test_the_page_links_to_the_project_and_credits_the_dataset(text):
    assert core.REPO_URL in text and core.NOTEBOOK_URL in text and core.DATASET_URL in text
    assert "FronkonGames" in text and "MIT" in text
