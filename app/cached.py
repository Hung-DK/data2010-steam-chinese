"""What all pages share: the saved models and tables, loaded only once, and the chart colours."""
import streamlit as st

import core

BLUE, GREY = "#2626ff", "#9a9a9a"  # blue = what to look at (the same blue as in the report), grey = the comparison
TEXT = "#808080"  # readable on a light and on a dark page


@st.cache_resource(show_spinner="Loading the models...")
def load_models():
    return core.load_models()


@st.cache_data(show_spinner="Loading the games...")
def load_tables():
    return core.load_tables()
