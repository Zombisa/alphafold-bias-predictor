import altair as alt
import pandas as pd
import streamlit as st

from config import CHART_COLORS, DATA_DIR, PHASE5_SUMMARY, THRESHOLD
from utils.formatting import comma, pct
from utils.glossary import FEATURE_NAMES, explain
from utils.style import beads, eyebrow, tip

clf = PHASE5_SUMMARY["clasificacion"]
reg = PHASE5_SUMMARY["regresion"]
n_low = clf["TP"] + clf["FN"]
n_flagged = clf["TP"] + clf["FP"]
n_total = n_low + clf["FP"] + clf["TN"]

eyebrow("qué tan bien funciona")
st.title("¿Qué tan bien funciona?")
st.write(f"Para medirlo se usaron {n_total} proteínas que el modelo **nunca había visto**, y se compararon sus "
         "predicciones con la nota real de AlphaFold. Así se sabe cómo le irá con proteínas nuevas.")

col1, col2, col3 = st.columns(3)
col1.metric("Encuentra", pct(clf["Recall"]), help=explain("detecta"))
col1.caption(f"{clf['TP']} de las {n_low} proteínas con confianza baja.")
col2.metric("De las que marca, aciertan", pct(clf["Precisión"]), help=explain("aciertos"))
col2.caption(f"{clf['TP']} de {n_flagged} marcadas; las otras {clf['FP']} fueron falsas alarmas.")
col3.metric("Capacidad de distinguir", comma(clf["AUC-ROC"], 2), help=explain("distingue"))
col3.caption(f"Se pedía al menos 0,80: cumple (rango probable {comma(clf['AUC-ROC_inf'], 2)}–{comma(clf['AUC-ROC_sup'], 2)}).")

tip("performance")
beads()

st.subheader("Aciertos y errores, uno por uno")
st.write(f"Así le fue con las {n_total} proteínas de la prueba:")
c1, c2 = st.columns(2)
with c1.container(border=True):
    st.metric(":material/check_circle: Marcadas y de verdad con confianza baja", clf["TP"])
    st.caption("Aciertos: el modelo avisó y tenía razón.")
with c2.container(border=True):
    st.metric(":material/notifications_off: Marcadas, pero AlphaFold sí acertaba", clf["FP"])
    st.caption(explain("falsa_alarma"))
c3, c4 = st.columns(2)
with c3.container(border=True):
    st.metric(":material/report: No marcadas, pero tenían confianza baja", clf["FN"])
    st.caption(explain("se_escapa"))
with c4.container(border=True):
    st.metric(":material/thumb_up: No marcadas y AlphaFold acertaba", clf["TN"])
    st.caption("Aciertos: el modelo no avisó y no hacía falta.")
st.caption(f"El modelo prefiere dar falsas alarmas a dejar escapar casos: por eso el punto de corte es bajo ({pct(THRESHOLD)}).")

beads()
left, right = st.columns(2, gap="large")
with left:
    st.subheader("¿Sirve para ordenar qué revisar?")
    gain = pd.read_csv(DATA_DIR / "curva_ganancia.csv").set_index("se valida el top")
    gain = gain[["% de severas capturadas", "captura al azar (%)"]].rename(
        columns={"% de severas capturadas": "Siguiendo el modelo", "captura al azar (%)": "Eligiendo al azar"})
    gain.index.name = "% de proteínas revisadas"
    st.line_chart(gain, color=[CHART_COLORS["model"], CHART_COLORS["random"]],
                  x_label="% de proteínas revisadas (empezando por las de mayor riesgo)",
                  y_label="% de casos encontrados")
    st.caption("Si solo puedes revisar el 30 % de las proteínas, siguiendo el orden del modelo encuentras el 61 % "
               "de los casos de confianza baja; eligiendo al azar, solo el 30 %.")
with right:
    st.subheader("¿En qué se fija el modelo?")
    importance = (pd.read_csv(DATA_DIR / "importancia_clasificacion_test.csv")
                  .assign(dato=lambda d: d["atributo"].map(FEATURE_NAMES),
                          peso=lambda d: d["caída media"].clip(lower=0)))
    chart = (alt.Chart(importance)
             .mark_bar(color=CHART_COLORS["model"], cornerRadiusEnd=4)
             .encode(x=alt.X("peso:Q", title="Cuánto empeora el modelo sin ese dato"),
                     y=alt.Y("dato:N", sort="-x", title=None, axis=alt.Axis(labelLimit=220)),
                     tooltip=[alt.Tooltip("dato:N", title="dato"), alt.Tooltip("peso:Q", format=".3f")]))
    st.altair_chart(chart, width="stretch")
    st.caption("El desorden es, por mucho, lo más importante: pesa cuatro veces más que la longitud. "
               "La especie casi no influye.")

beads()
st.subheader("¿Cuándo se equivoca más?")
left, right = st.columns(2, gap="large")
with left:
    st.markdown("**Según el desorden de la proteína**")
    quart = pd.read_csv(DATA_DIR / "desorden_cuartiles.csv")
    quart = pd.DataFrame({
        "desorden": ["Bajo", "Medio-bajo", "Medio-alto", "Alto"],
        "proteínas": quart["n"],
        "nota media de AlphaFold": quart["pLDDT_medio"].round(1),
        "% con confianza baja": quart["pct_severa"].round(0).astype(int),
    })
    st.dataframe(quart, hide_index=True)
    st.caption(f"A más desorden, más confianza baja. Ojo: 21 de los {clf['FN']} casos que se escaparon tenían "
               "desorden bajo o medio-bajo. Que una proteína tenga poco desorden no garantiza que esté bien.")
with right:
    st.markdown("**Según la especie y si está revisada**")
    sub = pd.read_csv(DATA_DIR / "subgrupos_clasificacion_test.csv")
    sub = sub[sub["subgrupo"] != "Todas"]
    first = lambda col: sub[col].astype(str).str.split(" ").str[0].astype(float)
    sub = pd.DataFrame({
        "grupo": sub["subgrupo"].str.replace(" | reviewed", ", revisadas").str.replace(" | unreviewed", ", no revisadas"),
        "proteínas": sub["n"],
        "encuentra": (first("Recall") * 100).round(0).astype(int).astype(str) + " %",
        "aciertan al marcar": (first("Precisión") * 100).round(0).astype(int).astype(str) + " %",
    })
    st.dataframe(sub, hide_index=True)
    st.caption("Funciona parecido en las tres especies. Con proteínas no revisadas da más falsas alarmas: "
               "si una no revisada sale marcada, tómalo con más calma.")

beads()
st.subheader("¿Ahorra dinero?")
st.write("Revisar una proteína cuesta dinero, pero dejar pasar una con problemas también (por ejemplo, un "
         "experimento que falla). La tabla compara tres estrategias según qué tan caro sea dejar pasar un caso, "
         "comparado con revisar una proteína.")
costs = pd.read_csv(DATA_DIR / "costos_relativos.csv")
costs.columns = ["dejar pasar un caso cuesta lo mismo que…", "revisar todas",
                 "revisar solo las marcadas", "no revisar ninguna", "opción más barata"]
costs["dejar pasar un caso cuesta lo mismo que…"] = costs["dejar pasar un caso cuesta lo mismo que…"].map(
    lambda n: f"{n} revisión" if n == 1 else f"{n} revisiones")
costs["opción más barata"] = costs["opción más barata"].replace({
    "no validar nada": "no revisar ninguna", "validar solo las señaladas": "revisar solo las marcadas",
    "validar todo": "revisar todas"})
st.dataframe(costs, hide_index=True)
st.caption("Costo total por cada 1000 proteínas, contado en revisiones (revisarlas todas cuesta 1000). Revisar solo "
           "las marcadas es lo más barato mientras dejar pasar un caso cueste menos que unas 13 revisiones. "
           "Estos costos son una estimación: el ahorro real depende de cada laboratorio.")

with st.expander("¿Por qué la app no dice la nota exacta de AlphaFold?"):
    st.write(f"También se intentó predecir la nota exacta (de 0 a 100), pero se equivocaba en promedio por "
             f"{comma(reg['MAE'], 1)} puntos. La meta era equivocarse por 5 puntos como máximo, así que esa parte "
             "no se incluyó en la app.")
