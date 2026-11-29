import pandas as pd
import streamlit as st

from config import CHART_COLORS, DATA_DIR, PHASE5_SUMMARY, THRESHOLD
from utils.formatting import comma
from utils.style import beads, eyebrow, tip

clf = PHASE5_SUMMARY["clasificacion"]
reg = PHASE5_SUMMARY["regresion"]

eyebrow("desempeño del modelo")
st.title("Lo que se midió en el test de la Fase 5")
st.write("881 proteínas de 788 genes, evaluadas una sola vez, con el modelo y el umbral decididos antes. "
         "Los intervalos son IC 95 % por bootstrap de genes.")

col1, col2, col3, col4 = st.columns(4)
col1.metric("AUC-ROC", comma(clf["AUC-ROC"], 3), help=f"IC 95 %: {comma(clf['AUC-ROC_inf'], 3)} – {comma(clf['AUC-ROC_sup'], 3)}")
col2.metric("AUC-PR", comma(clf["AUC-PR"], 3), help=f"IC 95 %: {comma(clf['AUC-PR_inf'], 3)} – {comma(clf['AUC-PR_sup'], 3)}. Azar: 0,350")
col3.metric("Recall", comma(clf["Recall"], 3), help="Proporción de proteínas de confianza baja que el modelo señala.")
col4.metric("Precisión", comma(clf["Precisión"], 3), help="Proporción de alarmas que son reales.")
st.caption(f"Criterio de la Fase 1 (AUC-ROC ≥ 0,80): cumple, incluso con el límite inferior del intervalo "
           f"({comma(clf['AUC-ROC_inf'], 3)}). Umbral: {comma(THRESHOLD, 3)}.")

tip("performance")

left, right = st.columns(2, gap="large")
with left:
    st.subheader("Matriz de confusión")
    confusion = pd.DataFrame([[clf["TN"], clf["FP"]], [clf["FN"], clf["TP"]]],
                             index=["Real: confianza aceptable", "Real: confianza baja"],
                             columns=["Predicha: sin señal", "Predicha: prioridad alta"])
    st.dataframe(confusion)
    st.caption(f"Detecta {clf['TP']} de {clf['TP'] + clf['FN']} proteínas de confianza baja; "
               f"de {clf['TP'] + clf['FP']} alarmas, {clf['TP']} son reales.")
with right:
    st.subheader("Frente a modelos más simples")
    models = pd.read_csv(DATA_DIR / "test_clasificacion.csv")
    st.dataframe(models[["modelo", "AUC-ROC", "AUC-PR", "Recall", "Precisión"]].round(3), hide_index=True)

beads()
left, right = st.columns(2, gap="large")
with left:
    st.subheader("Utilidad: validar primero lo más riesgoso")
    gain = pd.read_csv(DATA_DIR / "curva_ganancia.csv").set_index("se valida el top")
    gain = gain[["% de severas capturadas", "captura al azar (%)"]].rename(
        columns={"% de severas capturadas": "Modelo", "captura al azar (%)": "Al azar"})
    st.line_chart(gain, color=[CHART_COLORS["model"], CHART_COLORS["random"]],
                  x_label="Proteínas validadas (top)", y_label="% de confianza baja capturadas")
    st.caption("Validando el 30 % de mayor riesgo se captura el 61 % de las proteínas de confianza baja; al azar, el 30 %.")
with right:
    st.subheader("Qué atributos pesan más")
    importance = pd.read_csv(DATA_DIR / "importancia_clasificacion_test.csv").set_index("atributo")["caída media"]
    st.bar_chart(importance.clip(lower=0).sort_values(), horizontal=True,
                 x_label="Caída del AUC-PR al barajar el atributo")
    st.caption("El desorden domina (0,249), cuatro veces más que la longitud. La especie aporta muy poco (0,008).")

beads()
st.subheader("Dónde falla el modelo")
left, right = st.columns(2, gap="large")
with left:
    st.dataframe(pd.read_csv(DATA_DIR / "desorden_cuartiles.csv").round(2), hide_index=True)
    st.caption("21 de los 30 falsos negativos del test están en los dos cuartiles con menos desorden.")
with right:
    subgroups = pd.read_csv(DATA_DIR / "subgrupos_clasificacion_test.csv")
    st.dataframe(subgroups[["subgrupo", "n", "positivos", "AUC-ROC", "Recall", "Precisión"]], hide_index=True)
    st.caption("Sin diferencias claras por especie. En proteínas no revisadas hay casi el doble de falsas alarmas.")

beads()
st.subheader("Costos (supuesto ilustrativo)")
st.dataframe(pd.read_csv(DATA_DIR / "costos_relativos.csv"), hide_index=True)
st.caption("Validar solo las señaladas es más barato que validar todo mientras omitir una proteína de confianza baja "
           "cueste menos de 12,8 veces validar una. La razón de costos es un supuesto, no un costo real del laboratorio.")

with st.expander("¿Y la predicción del valor exacto del pLDDT? (no desplegada)"):
    st.write(f"La regresión obtuvo R² {comma(reg['R2'], 3)}, MAE {comma(reg['MAE'])} y RMSE {comma(reg['RMSE'])}, "
             "lejos de los criterios de la Fase 1 (R² ≥ 0,70, MAE ≤ 5, RMSE ≤ 7,5). Por eso no se incluye en la app.")
