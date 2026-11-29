"""Loads the Phase 5 model once and reuses it."""
import joblib
import streamlit as st

from config import MODEL_PATH


@st.cache_resource
def load_model():
    return joblib.load(MODEL_PATH)
