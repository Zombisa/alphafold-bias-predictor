import streamlit as st

from config import IMAGES

from utils.style import apply_style, top_brand

st.set_page_config(page_title="Predictor de confianza baja en AlphaFold", page_icon=str(IMAGES["logo"]), layout="wide")
apply_style()
top_brand()

pages = st.navigation([
    st.Page("pages/home.py", title="Inicio", icon=":material/home:", default=True),
    st.Page("pages/guide.py", title="Guía", icon=":material/menu_book:"),
    st.Page("pages/predict.py", title="Una proteína", icon=":material/science:"),
    st.Page("pages/batch.py", title="Lista de proteínas", icon=":material/table_view:"),
    st.Page("pages/performance.py", title="¿Qué tan bien funciona?", icon=":material/monitoring:"),
    st.Page("pages/findings.py", title="Hallazgos", icon=":material/lightbulb:"),
    st.Page("pages/monitoring.py", title="Monitoreo", icon=":material/fact_check:"),
    st.Page("pages/about.py", title="Acerca de", icon=":material/info:"),
], position="top")
pages.run()
