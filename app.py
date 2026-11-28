import json

import joblib
import streamlit as st

from utils.features import SPECIES, build_row, clean_sequence, to_dataframe, validate_sequence

st.set_page_config(page_title="Predictor de confianza baja en AlphaFold", layout="centered")


@st.cache_resource
def load_model():
    """Loaded once and reused across interactions."""
    model = joblib.load("models/rf_classifier.joblib")
    with open("models/phase5_summary.json", encoding="utf-8") as f:
        threshold = json.load(f)["clasificacion"]["umbral"]
    return model, threshold


model, THRESHOLD = load_model()

st.title("Predictor de confianza baja en AlphaFold")
st.write("Pega la secuencia de una proteína de humano, ratón o vaca. El modelo estima la "
         "probabilidad de que AlphaFold le asigne una confianza baja (pLDDT medio < 70).")

text = st.text_area("Secuencia de aminoácidos (texto simple o FASTA)", height=150)
col1, col2, col3 = st.columns(3)
species = col1.selectbox("Especie", SPECIES)
reviewed = col2.toggle("Revisada en UniProt")
has_repeats = col3.toggle("Tiene repeticiones anotadas")

if st.button("Predecir", type="primary"):
    seq = clean_sequence(text)
    problems = validate_sequence(seq)
    if problems:
        st.error(" ".join(problems))
    else:
        row = build_row(seq, species, reviewed, has_repeats)
        proba = model.predict_proba(to_dataframe([row]))[0, 1]
        if proba >= THRESHOLD:
            st.error(f"Prioridad alta: probable confianza baja (probabilidad {proba:.2f})")
        else:
            st.success(f"Sin señal de confianza baja (probabilidad {proba:.2f})")
        st.caption(f"Umbral de decisión: {THRESHOLD:.3f} (Fase 5). "
                   "Es una herramienta para priorizar; no reemplaza la validación experimental.")