import streamlit as st

from config import THRESHOLD
from utils.explain import disorder_level, notes
from utils.features import SPECIES, build_row, clean_sequence, to_dataframe, validate_sequence
from utils.formatting import pct
from utils.glossary import explain
from utils.model import load_model
from utils.style import eyebrow, result_card, tip
from utils.uniprot import fetch_entry

model = load_model()


def show_result(seq: str, species: str, reviewed: bool, has_repeats: bool):
    """Predicts and explains the result (shared by both tabs)."""
    row = build_row(seq, species, reviewed, has_repeats)
    proba = model.predict_proba(to_dataframe([row]))[0, 1]
    result_card(proba, high=proba >= THRESHOLD)

    level, share = disorder_level(row["frac_aa_desorden"])
    st.markdown("**¿En qué se fijó el modelo?**")
    col1, col2, col3 = st.columns(3)
    col1.metric("Desorden", level.capitalize(), help=explain("desorden"))
    col1.caption(f"Entre las proteínas con desorden {level}, el {share} % tiene confianza baja.")
    col2.metric("Longitud", f"{len(seq)} aminoácidos")
    col2.caption("Las proteínas muy largas suelen tener algo menos de confianza.")
    col3.metric("Revisada en UniProt", "Sí" if reviewed else "No", help=explain("revisada"))
    col3.caption("Las no revisadas tienden a tener más confianza baja.")
    for note in notes(proba, reviewed, row["frac_aa_desorden"]):
        st.warning(note + ".", icon=":material/info:")


eyebrow("una proteína")
st.title("Evalúa una proteína")
st.write("Escribe el código de una proteína o pega su secuencia, y la app te dice qué tan probable es que "
         "AlphaFold tenga poca confianza en su forma.")
tip("predict")

tab_code, tab_seq = st.tabs(["Tengo el código de UniProt", "Tengo la secuencia"])

with tab_code:
    accession = st.text_input("Código de UniProt", placeholder="Por ejemplo P69905 (hemoglobina humana)",
                              help=explain("uniprot") + " Lo encuentras buscando el nombre de la proteína en uniprot.org.")
    if st.button("Calcular riesgo", type="primary"):
        try:
            with st.spinner("Buscando la proteína en UniProt..."):
                entry = fetch_entry(accession)
            st.markdown(f"**{entry['name']}** ({entry['accession']}) · {entry['species'].lower()} "
                        f"(*{entry['organism']}*) · {'revisada' if entry['reviewed'] else 'no revisada'} · "
                        f"{len(entry['sequence'])} aminoácidos")
            problems = validate_sequence(entry["sequence"])
            if problems:
                st.error(" ".join(problems))
            else:
                show_result(entry["sequence"], entry["species"], entry["reviewed"], entry["has_repeats"])
        except ValueError as error:
            st.error(str(error))

with tab_seq:
    text = st.text_area("Secuencia de aminoácidos", height=150,
                        placeholder="MVLSPADKTNVKAAWGKVGAHAGEYGAEALERMFLSFPTTKTYFPHF…",
                        help=explain("secuencia") + " También sirve el formato FASTA (con la línea que empieza por >).")
    col1, col2, col3 = st.columns(3)
    species = col1.selectbox("Especie", SPECIES, help="El modelo solo funciona con estas tres especies.")
    reviewed = col2.toggle("Revisada en UniProt", help=explain("revisada") + " Si no lo sabes, déjalo apagado.")
    has_repeats = col3.toggle("Tiene repeticiones", help=explain("repeticiones"))
    if st.button("Calcular riesgo", type="primary", key="predict_sequence"):
        seq = clean_sequence(text)
        problems = validate_sequence(seq)
        if problems:
            st.error(" ".join(problems))
        else:
            show_result(seq, species, reviewed, has_repeats)

st.caption(f"Punto de corte: {pct(THRESHOLD)}. {explain('corte')}")
