import streamlit as st

from config import THRESHOLD
from utils.features import SPECIES, build_row, clean_sequence, to_dataframe, validate_sequence
from utils.model import load_model

model = load_model()

st.title("Predicción individual")
st.write("Pega la secuencia de una proteína de humano, ratón o vaca.")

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
        proba_text = f"{proba:.2f}".replace(".", ",")
        if proba >= THRESHOLD:
            st.error(f"Prioridad alta: probable confianza baja (probabilidad {proba_text})")
        else:
            st.success(f"Sin señal de confianza baja (probabilidad {proba_text})")
        st.caption(f"Umbral de decisión: {THRESHOLD:.3f}".replace(".", ",") + " (Fase 5). "
                   "Es una herramienta para priorizar; no reemplaza la validación experimental.")