"""What all pages share: the saved models and tables, loaded only once, and the chart colours."""
import streamlit as st

import core

GREY = "#9a9a9a"  # the comparison
TEXT = "#808080"  # readable on a light and on a dark page


def blue():
    """Return the colour of what to look at: the blue of the report, or a lighter one on a dark page."""
    return "#5c5cff" if st.context.theme.type == "dark" else "#2626ff"


@st.cache_resource(show_spinner="Loading the models...")
def load_models():
    return core.load_models()


@st.cache_data(show_spinner="Loading the games...")
def load_tables():
    return core.load_tables()
