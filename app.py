import streamlit as st

st.set_page_config(page_title="Predictor de confianza baja en AlphaFold", layout="wide")

pages = st.navigation([
    st.Page("pages/home.py", title="Inicio", icon=":material/home:", default=True),
    st.Page("pages/predict.py", title="Predicción individual", icon=":material/science:"),
])
pages.run()