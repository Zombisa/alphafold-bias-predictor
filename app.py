import streamlit as st

from config import IMAGES

from utils.style import apply_style, top_brand

st.set_page_config(page_title="Predictor de confianza baja en AlphaFold", page_icon=str(IMAGES["logo"]), layout="wide")
apply_style()
top_brand()

pages = st.navigation([
    st.Page("pages/home.py", title="Inicio", icon=":material/home:", default=True),
    st.Page("pages/predict.py", title="Predicción individual", icon=":material/science:"),
    st.Page("pages/batch.py", title="Predicción por lote", icon=":material/table_view:"),
    st.Page("pages/performance.py", title="Desempeño del modelo", icon=":material/monitoring:"),
    st.Page("pages/findings.py", title="Hallazgos", icon=":material/lightbulb:"),
    st.Page("pages/monitoring.py", title="Monitoreo", icon=":material/fact_check:"),
    st.Page("pages/about.py", title="Acerca de", icon=":material/info:"),
], position="top")
pages.run()
