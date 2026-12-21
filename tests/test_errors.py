"""When something breaks, the studio reads a friendly message and never sees code."""
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import cached
import core

APP = Path(__file__).resolve().parent.parent / "app" / "streamlit_app.py"


@pytest.fixture
def broken_models(monkeypatch):
    """Make loading the models fail, and forget the models that other tests loaded."""
    def fail():
        raise FileNotFoundError("sq1_rpg.pickle is missing")
    monkeypatch.setattr(core, "load_models", fail)
    cached.load_models.clear()
    yield
    cached.load_models.clear()


def test_a_failure_shows_a_friendly_message_and_is_logged(broken_models, caplog):
    page = AppTest.from_file(str(APP), default_timeout=60).run()
    assert not page.exception
    [message] = [error.value for error in page.error]
    assert "Something went wrong" in message and "reload" in message and core.REPO_URL in message
    assert "pickle" not in message
    assert "sq1_rpg.pickle is missing" in caplog.text  # we can still find the cause
