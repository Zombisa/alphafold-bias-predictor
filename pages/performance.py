import altair as alt
import pandas as pd
import streamlit as st

from config import CHART_COLORS, DATA_DIR, PHASE5_SUMMARY, THRESHOLD
from utils.formatting import comma, pct
from utils.glossary import FEATURE_NAMES, explain
from utils.style import beads, eyebrow, section, tip

clf = PHASE5_SUMMARY["clasificacion"]
reg = PHASE5_SUMMARY["regresion"]
n_low = clf["TP"] + clf["FN"]
n_flagged = clf["TP"] + clf["FP"]
n_total = n_low + clf["FP"] + clf["TN"]

eyebrow("qué tan bien funciona")
st.title("¿Qué tan bien funciona?")
st.write(f"Para medirlo se usaron {n_total} proteínas que el modelo **nunca había visto**, y se compararon sus "
         "predicciones con la nota real de AlphaFold. Así se sabe cómo le irá con proteínas nuevas.")

st.caption(f"Modelo: Random Forest · punto de corte {comma(THRESHOLD, 3)} · conjunto de prueba con {n_total} "
           "proteínas · rangos IC 95 % por bootstrap de genes (al pasar el mouse por el ícono ?).")


# 95 % intervals of the deployed model (gene bootstrap, Phase 5)
rf = pd.read_csv(DATA_DIR / "test_clasificacion.csv").query("modelo == 'Random Forest'").iloc[0]


def ci(name, d=3):
    return f"IC 95 %: {comma(rf[name + '_inf'], d)}–{comma(rf[name + '_sup'], d)}."


cols = st.columns(4)
cols[0].metric("Recall", comma(clf["Recall"], 3), help=ci("Recall") + " " + explain("detecta"))
cols[0].caption(f"Encuentra 9 de cada 10 proteínas con confianza baja ({clf['TP']} de {n_low}).")
cols[1].metric("Precisión", comma(clf["Precisión"], 3), help=ci("Precisión") + " " + explain("aciertos"))
cols[1].caption(f"De las que marca, 56 de cada 100 de verdad tienen confianza baja ({clf['TP']} de {n_flagged}).")
cols[2].metric("AUC-ROC", comma(clf["AUC-ROC"], 3), help=ci("AUC-ROC") + " " + explain("distingue"))
cols[2].caption("Qué tan bien separa las proteínas buenas de las de confianza baja (0,5 = adivinar, 1 = perfecto). "
                "Se pedía al menos 0,80.")
cols[3].metric("AUC-PR", comma(clf["AUC-PR"], 3), help=ci("AUC-PR") + " " + explain("ordena"))
cols[3].caption(f"Qué tan arriba de la lista quedan los casos de confianza baja. Al azar sería "
                f"{comma(n_low / n_total, 2)}: el modelo es 2,2 veces mejor.")

tip("performance")
beads()

section("Matriz de confusión", f"Aciertos y errores, uno por uno, en las {n_total} proteínas de la prueba.")
boxes = [
    (":material/check_circle: Verdaderos positivos (VP)", clf["TP"], "Marcadas y de verdad con confianza baja: el modelo avisó y tenía razón."),
    (":material/notifications_off: Falsos positivos (FP)", clf["FP"], "Falsas alarmas: el modelo las marcó, pero AlphaFold sí tenía buena confianza en ellas."),
    (":material/report: Falsos negativos (FN)", clf["FN"], "Se escaparon: el modelo no las marcó, pero tenían confianza baja. Es el error más delicado."),
    (":material/thumb_up: Verdaderos negativos (VN)", clf["TN"], "No marcadas y AlphaFold sí acertaba: el modelo no avisó y no hacía falta."),
]
for row in (boxes[:2], boxes[2:]):
    for col, (label, value, text) in zip(st.columns(2), row):
        with col.container(border=True):
            st.metric(label, value)
            st.caption(text)
st.caption(f"El modelo prefiere dar falsas alarmas a dejar escapar casos: por eso el punto de corte es bajo ({pct(THRESHOLD)}).")

beads()
left, right = st.columns(2, gap="large")
with left:
    section("Curva de ganancia", "¿Sirve para ordenar qué revisar? Revisando primero las de mayor riesgo, ¿cuántos casos encuentro?")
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
    section("Importancia por permutación", "¿En qué se fija el modelo? Cuánto empeora si se le quita cada dato.")
    importance = (pd.read_csv(DATA_DIR / "importancia_clasificacion_test.csv")
                  .assign(dato=lambda d: d["atributo"].map(FEATURE_NAMES),
                          peso=lambda d: d["caída media"].clip(lower=0)))
    chart = (alt.Chart(importance)
             .mark_bar(color=CHART_COLORS["model"], cornerRadiusEnd=4)
             .encode(x=alt.X("peso:Q", title="Caída del AUC-PR al permutar el atributo"),
                     y=alt.Y("dato:N", sort="-x", title=None, axis=alt.Axis(labelLimit=220)),
                     tooltip=[alt.Tooltip("dato:N", title="dato"), alt.Tooltip("peso:Q", format=".3f")]))
    st.altair_chart(chart, width="stretch")
    st.caption("El desorden es, por mucho, lo más importante: pesa cuatro veces más que la longitud. "
               "La especie casi no influye.")

beads()
section("Análisis de errores por subgrupo", "¿Cuándo se equivoca más?")
left, right = st.columns(2, gap="large")
with left:
    st.markdown("**Por cuartil de desorden**")
    quart = pd.read_csv(DATA_DIR / "desorden_cuartiles.csv")
    quart = pd.DataFrame({
        "cuartil de desorden": ["Q1 · bajo", "Q2 · medio-bajo", "Q3 · medio-alto", "Q4 · alto"],
        "n": quart["n"],
        "pLDDT medio": quart["pLDDT_medio"].map(lambda v: comma(v, 1)),
        "% pLDDT < 70": quart["pct_severa"].round(0).astype(int),
    })
    st.dataframe(quart, hide_index=True, column_config={
        "n": st.column_config.NumberColumn("n", help="Número de proteínas en el grupo."),
        "pLDDT medio": st.column_config.TextColumn("pLDDT medio", help="Nota media de AlphaFold (0 a 100)."),
        "% pLDDT < 70": st.column_config.NumberColumn("% pLDDT < 70", help="Porcentaje de proteínas con confianza baja."),
    })
    st.caption(f"A más desorden, más confianza baja. Ojo: 21 de los {clf['FN']} casos que se escaparon tenían "
               "desorden bajo o medio-bajo. Que una proteína tenga poco desorden no garantiza que esté bien.")
with right:
    st.markdown("**Por especie y estado de revisión**")
    sub = pd.read_csv(DATA_DIR / "subgrupos_clasificacion_test.csv")
    sub = sub[sub["subgrupo"] != "Todas"]
    first = lambda col: sub[col].astype(str).str.split(" ").str[0].astype(float)
    sub = pd.DataFrame({
        "subgrupo": sub["subgrupo"].str.replace(" | reviewed", ", revisadas").str.replace(" | unreviewed", ", no revisadas"),
        "n": sub["n"],
        "AUC-ROC": first("AUC-ROC").map(lambda v: comma(v, 3)),
        "Recall": first("Recall").map(lambda v: comma(v, 3)),
        "Precisión": first("Precisión").map(lambda v: comma(v, 3)),
    })
    st.dataframe(sub, hide_index=True, column_config={
        "AUC-ROC": st.column_config.TextColumn("AUC-ROC", help=explain("distingue")),
        "Recall": st.column_config.TextColumn("Recall", help=explain("detecta")),
        "Precisión": st.column_config.TextColumn("Precisión", help=explain("aciertos")),
    })
    st.caption("Funciona parecido en las tres especies. Con proteínas no revisadas da más falsas alarmas: "
               "si una no revisada sale marcada, tómalo con más calma.")

beads()
section("Análisis de costo-beneficio", "¿Ahorra dinero?")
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

with st.expander("Regresión del pLDDT (no desplegada)"):
    c1, c2, c3 = st.columns(3)
    c1.metric("R²", comma(reg["R2"], 3), help="Meta: 0,70 o más.")
    c2.metric("MAE", comma(reg["MAE"], 2), help="Meta: 5,0 o menos.")
    c3.metric("RMSE", comma(reg["RMSE"], 2), help="Meta: 7,5 o menos.")
    st.markdown(f"<p class='plain'>También se intentó predecir la nota exacta de AlphaFold (de 0 a 100), pero se "
                f"equivocaba en promedio por {comma(reg['MAE'], 1)} puntos. La meta era 5 puntos como máximo, así que "
                "esa parte no se incluyó en la app.</p>", unsafe_allow_html=True)
