import streamlit as st

from config import THRESHOLD
from utils.features import SPECIES, build_row, clean_sequence, to_dataframe, validate_sequence
from utils.formatting import comma
from utils.model import load_model
from utils.style import eyebrow, result_card, tip
from utils.uniprot import fetch_entry

model = load_model()


def show_result(seq: str, species: str, reviewed: bool, has_repeats: bool):
    """Predicts and displays the result (shared by both tabs)."""
    row = build_row(seq, species, reviewed, has_repeats)
    proba = model.predict_proba(to_dataframe([row]))[0, 1]
    result_card(proba, high=proba >= THRESHOLD)
    st.caption(f"Umbral de decisión: {comma(THRESHOLD, 3)} (Fase 5). "
               "Es una herramienta para priorizar; no reemplaza la validación experimental.")


eyebrow("predicción individual")
st.title("Evalúa una proteína")
tip("predict")

tab_code, tab_seq = st.tabs(["Código UniProt", "Pegar secuencia"])

with tab_code:
    accession = st.text_input("Código de UniProt", placeholder="Por ejemplo P69905 (hemoglobina humana)")
    if st.button("Consultar y predecir", type="primary"):
        try:
            with st.spinner("Consultando UniProt..."):
                entry = fetch_entry(accession)
            st.markdown(f"**{entry['accession']}** · {entry['name']} · *{entry['organism']}* · "
                        f"{'revisada' if entry['reviewed'] else 'no revisada'} · "
                        f"{len(entry['sequence'])} aminoácidos")
            problems = validate_sequence(entry["sequence"])
            if problems:
                st.error(" ".join(problems))
            else:
                show_result(entry["sequence"], entry["species"], entry["reviewed"], entry["has_repeats"])
        except ValueError as error:
            st.error(str(error))

with tab_seq:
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
            show_result(seq, species, reviewed, has_repeats)
