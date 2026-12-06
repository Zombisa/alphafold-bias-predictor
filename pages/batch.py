import pandas as pd
import streamlit as st

from config import BASE_DIR, THRESHOLD
from utils.batch import MAX_ACCESSIONS, parse_accessions, process
from utils.explain import notes
from utils.formatting import pct
from utils.glossary import explain
from utils.model import load_model
from utils.style import empty_state, eyebrow, tip

model = load_model()
EXAMPLE = BASE_DIR / "examples" / "batch_accessions.csv"


def fill_example():
    """Puts the example codes in the text box (no need to open GitHub)."""
    codes, _ = parse_accessions(EXAMPLE.read_text(encoding="utf-8"))
    st.session_state["pasted_codes"] = "\n".join(codes)


def use_uploaded_file():
    """The last action wins: a new (or removed) file replaces whatever was pasted before."""
    file = st.session_state.get("batch_file")
    st.session_state["batch_input"] = None
    st.session_state["batch_error"] = None
    if file is not None:
        try:
            st.session_state["batch_input"] = pd.read_csv(file)
        except Exception:
            st.session_state["batch_error"] = "No pude leer el archivo. Revisa que sea un CSV (se guarda desde Excel con Guardar como → CSV)."

eyebrow("lista de proteínas")
st.title("Ordena muchas proteínas por riesgo")
st.write("Pega una lista de proteínas (o sube un archivo) y recíbela ordenada de mayor a menor riesgo. "
         "Las primeras de la lista son las que conviene revisar antes.")
tip("batch")

tab_paste, tab_file = st.tabs(["Pegar códigos", "Subir archivo CSV"])

with tab_paste:
    pasted = st.text_area(
        "Códigos de UniProt", height=160, key="pasted_codes",
        placeholder="P69905\nQ3UWE8\nP02639\n…",
        help="Uno por línea, o separados por comas o espacios. Puedes copiarlos de una columna de Excel. "
             + explain("uniprot"))
    col_go, col_example = st.columns([1, 3])
    col_example.button("Probar con un ejemplo", on_click=fill_example, icon=":material/science:",
                       help="Llena el cuadro con 13 proteínas de ejemplo de humano, ratón y vaca "
                            "(y una de levadura, para ver qué pasa con otras especies).")
    if col_go.button("Analizar estas proteínas", type="primary"):
        codes, ignored = parse_accessions(pasted)
        if ignored:
            st.warning(f"No reconocí estos textos como códigos de UniProt y los dejé fuera: {', '.join(ignored[:10])}"
                       + (f" y {len(ignored) - 10} más" if len(ignored) > 10 else "") + ".")
        if not codes:
            st.error("No encontré ningún código de UniProt. Un código se ve así: P69905.")
        elif len(codes) > MAX_ACCESSIONS:
            st.error(f"Son {len(codes)} códigos; el máximo es {MAX_ACCESSIONS} por vez.")
        else:
            st.session_state["batch_input"] = pd.DataFrame({"accession": codes})

with tab_file:
    with st.expander("Cómo preparar el archivo", icon=":material/help:"):
        st.markdown(
            "Un archivo **CSV** (se puede guardar desde Excel con *Guardar como → CSV*) con una de estas dos opciones:\n\n"
            f"**Opción A:** una sola columna llamada `accession` con los códigos de UniProt, "
            f"uno por fila (máximo {MAX_ACCESSIONS}). La app busca todo lo demás.\n\n"
            "**Opción B, si tienes las secuencias:** columnas `secuencia`, `especie` (humano, ratón o vaca), "
            "`revisada` (si/no) y `tiene_repeats` (si/no). Puedes añadir una columna `id` con un nombre para cada fila."
        )
        st.download_button("Descargar un archivo de ejemplo (opción A)", EXAMPLE.read_bytes(),
                           "ejemplo_proteinas.csv", "text/csv", icon=":material/download:")
    st.file_uploader("Sube tu archivo CSV", type="csv", key="batch_file", on_change=use_uploaded_file)
    if st.session_state.get("batch_error"):
        st.error(st.session_state["batch_error"])

table = st.session_state.get("batch_input")
if table is None:
    empty_state("Pega códigos o sube un archivo, y te digo cuáles proteínas conviene revisar primero.")
else:
    try:
        bar = st.progress(0.0, text="Analizando proteínas...")
        info, X = process(table, progress=lambda f: bar.progress(f, text="Analizando proteínas..."))
        bar.empty()
    except ValueError as error:
        st.error(str(error))
        st.stop()

    errors = info[info["error"].notna()]
    results = info[info["error"].isna()].drop(columns="error")
    if results.empty:
        st.error("No se pudo analizar ninguna fila. Abajo está el motivo de cada una.")
        st.dataframe(errors[["id", "error"]], hide_index=True)
        st.stop()

    proba = model.predict_proba(X)[:, 1]
    results["revisar primero"] = ["Sí" if pr >= THRESHOLD else "No" for pr in proba]
    results["ojo"] = ["; ".join(notes(pr, rev == "sí", dis, short=True))
                      for pr, rev, dis in zip(proba, results["revisada"], results["desorden"])]
    results["riesgo"] = (proba * 100).round().astype(int)  # shown as a whole percentage
    results = (results.assign(_p=proba).sort_values("_p", ascending=False)
               .drop(columns=["_p", "desorden"]))
    results.insert(0, "puesto", range(1, len(results) + 1))
    results = results.rename(columns={"id": "proteína", "longitud": "aminoácidos"})
    last = ["riesgo", "revisar primero", "ojo"]
    results = results[[c for c in results.columns if c not in last] + last]

    n_high = int(results["revisar primero"].eq("Sí").sum())
    col1, col2, col3 = st.columns(3)
    col1.metric("Proteínas analizadas", len(results))
    col2.metric("Para revisar primero", n_high, help=f"Las que tienen un riesgo de {pct(THRESHOLD)} o más. "
                + explain("corte"))
    col3.metric("No se pudieron analizar", len(errors), help="Mira el motivo al final de la página.")
    st.write(f"**Cómo leer la tabla:** las proteínas están ordenadas de mayor a menor riesgo. "
             f"Las {n_high} primeras superan el punto de corte ({pct(THRESHOLD)}) y conviene comprobar su forma "
             "antes de usarla. La columna **ojo** avisa cuando el resultado es menos fiable.")

    st.dataframe(results, hide_index=True, width="stretch", column_config={
        "puesto": st.column_config.NumberColumn("puesto", help="1 = la de mayor riesgo"),
        "riesgo": st.column_config.ProgressColumn("riesgo", min_value=0, max_value=100, format="%d %%",
                                                  help=explain("riesgo")),
        "revisada": st.column_config.TextColumn("revisada", help=explain("revisada")),
        "revisar primero": st.column_config.TextColumn("revisar primero", help=explain("corte")),
        "ojo": st.column_config.TextColumn("ojo", help="Casos en los que el modelo se equivoca más seguido."),
    })
    st.download_button("Descargar la lista ordenada (CSV)", results.to_csv(index=False).encode("utf-8"),
                       "proteinas_por_riesgo.csv", "text/csv", type="primary", icon=":material/download:")

    if not errors.empty:
        with st.expander(f"Proteínas que no se pudieron analizar ({len(errors)})"):
            st.dataframe(errors[["id", "error"]].rename(columns={"id": "proteína", "error": "motivo"}), hide_index=True)
