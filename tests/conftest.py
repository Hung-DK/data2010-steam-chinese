"""Shared test setup: import the app's code and load its saved files once."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "app"))

import core  # noqa: E402  (needs the path above)


@pytest.fixture(scope="session")
def models():
    return core.load_models(ROOT)


@pytest.fixture(scope="session")
def tables():
    return core.load_tables(ROOT)
