import pandas as pd
import streamlit as st

from config import LOW_DISORDER_MAX, THRESHOLD
from utils.batch import MAX_ACCESSIONS, process
from utils.model import load_model
from utils.style import empty_state, eyebrow, tip

model = load_model()

eyebrow("predicción por lote")
st.title("Ordena muchas proteínas por riesgo")
st.write("Sube un CSV y descarga la lista ordenada de mayor a menor riesgo: "
         "las primeras son las que conviene validar antes.")
tip("batch")

with st.expander("Formato del archivo"):
    st.markdown(
        f"**Opción A, por código:** una columna `accession` (máximo {MAX_ACCESSIONS} códigos).\n\n"
        "**Opción B, por secuencia:** columnas `secuencia`, `especie` (humano, ratón o vaca), "
        "`revisada` (si/no) y `tiene_repeats` (si/no). La columna `id` es opcional."
    )

uploaded = st.file_uploader("Archivo CSV", type="csv")

if uploaded is None:
    empty_state("Sube tu CSV y te digo cuáles proteínas conviene revisar primero.")

if uploaded is not None:
    try:
        bar = st.progress(0.0, text="Procesando proteínas...")
        info, X = process(pd.read_csv(uploaded), progress=lambda f: bar.progress(f, text="Procesando proteínas..."))
        bar.empty()
    except ValueError as error:
        st.error(str(error))
        st.stop()

    errors = info[info["error"].notna()]
    results = info[info["error"].isna()].drop(columns="error")
    if results.empty:
        st.error("Ninguna fila se pudo procesar.")
        st.dataframe(errors, hide_index=True)
        st.stop()

    results["probabilidad"] = model.predict_proba(X)[:, 1]
    results["prioridad"] = results["probabilidad"].ge(THRESHOLD).map({True: "Alta", False: "Sin señal"})
    results["advertencia"] = ""
    results.loc[results["prioridad"].eq("Alta") & results["revisada"].eq("no"),
                "advertencia"] = "No revisada: más falsas alarmas"
    results.loc[results["prioridad"].eq("Sin señal") & results["desorden"].lt(LOW_DISORDER_MAX),
                "advertencia"] = "Poco desorden: posible falso negativo"
    results = results.sort_values("probabilidad", ascending=False).drop(columns="desorden")
    results.insert(0, "orden", range(1, len(results) + 1))

    col1, col2, col3 = st.columns(3)
    col1.metric("Evaluadas", len(results))
    col2.metric("Prioridad alta", int(results["prioridad"].eq("Alta").sum()))
    col3.metric("Con error", len(errors))

    st.dataframe(results, hide_index=True, width="stretch",
                 column_config={"probabilidad": st.column_config.ProgressColumn(
                     "probabilidad", min_value=0.0, max_value=1.0, format="%.2f")})
    st.download_button("Descargar resultados (CSV)", results.to_csv(index=False).encode("utf-8"),
                       "predicciones.csv", "text/csv", type="primary")

    if not errors.empty:
        with st.expander(f"Filas con error ({len(errors)})"):
            st.dataframe(errors[["id", "error"]], hide_index=True)
