import streamlit as st

st.set_page_config(page_title="Predictor de confianza baja en AlphaFold", layout="wide")

pages = st.navigation([
    st.Page("pages/home.py", title="Inicio", icon=":material/home:", default=True),
    st.Page("pages/predict.py", title="Predicción individual", icon=":material/science:"),
    st.Page("pages/batch.py", title="Predicción por lote", icon=":material/table_view:"),
    st.Page("pages/performance.py", title="Desempeño del modelo", icon=":material/monitoring:"),
    st.Page("pages/monitoring.py", title="Monitoreo", icon=":material/fact_check:"),
    st.Page("pages/about.py", title="Acerca de", icon=":material/info:"),
])
pages.run()