import json

import pandas as pd
import streamlit as st

from config import CHART_COLORS, DATA_DIR, PHASE5_SUMMARY
from utils.formatting import comma
from utils.style import beads, eyebrow, tip, verdict

with open(DATA_DIR / "hallazgos.json", encoding="utf-8") as f:
    F = json.load(f)
sp, dis, rep = F["especies"], F["desorden"], F["repeticiones"]
clf, reg = PHASE5_SUMMARY["clasificacion"], PHASE5_SUMMARY["regresion"]
n_total = f"{F['n']:,}".replace(",", " ")


def p_text(p):
    return "p < 0,001" if p < 0.001 else f"p = {comma(p, 3)}"


eyebrow("hallazgos")
st.title("¿Qué descubrimos?")
st.write(f"Antes de construir la app nos hicimos tres preguntas sobre cuándo AlphaFold tiene poca confianza. "
         f"Estas son las respuestas, con las {n_total} proteínas del proyecto. Dos de nuestras ideas iniciales "
         "resultaron falsas, y eso también es un resultado.")
tip("findings")

# 1. Species
with st.container(border=True):
    verdict("rejected", "Nuestra idea era falsa")
    st.subheader("¿AlphaFold se equivoca más con la vaca?")
    st.write("Pensábamos que sí, porque hay muchos menos datos de vaca que de humano o ratón. "
             "Pero es al revés: la vaca es la especie con **menos** proteínas de confianza baja.")
    left, right = st.columns(2, gap="large")
    with left:
        table = pd.DataFrame(sp["tabla"]).set_index("especie")
        cols = st.columns(3)
        for col, (name, row) in zip(cols, table.iterrows()):
            col.metric(name, f"{comma(row['pct_baja'], 0)} %",
                       help=f"Nota media de AlphaFold: {comma(row['plddt_medio'], 1)} de 100.")
        st.caption("Porcentaje de proteínas de cada especie con confianza baja.")
        st.write("Lo que más importa no es la especie, sino si la proteína está **revisada** por un experto en "
                 "UniProt: en la vaca, las revisadas casi nunca tienen confianza baja (gráfico).")
    with right:
        review = pd.DataFrame(sp["por_revision"]).set_index("especie")
        st.bar_chart(review, stack=False, color=[CHART_COLORS["model"], CHART_COLORS["random"]],
                     y_label="% con confianza baja")
    with st.expander("Detalle técnico"):
        low, high = sp["vaca_or_ic"]
        st.write(f"Regresión logística ajustada por desorden, longitud, revisión y repeticiones: la vaca tiene "
                 f"{comma((1 - sp['vaca_or']) * 100, 0)} % menos probabilidad de confianza baja que el humano "
                 f"(OR {comma(sp['vaca_or'])}, IC 95 % {comma(low)}–{comma(high)}, {p_text(sp['vaca_or_p'])}).")

# 2. Disorder
with st.container(border=True):
    verdict("confirmed", "Nuestra idea era cierta")
    st.subheader("¿Las proteínas «desordenadas» confunden a AlphaFold?")
    st.write("Sí, y es lo que más influye. Las partes desordenadas de una proteína no tienen una forma fija, "
             "como un hilo suelto, así que AlphaFold no puede predecir una forma que no existe.")
    left, right = st.columns(2, gap="large")
    with left:
        drop = -dis["pendiente_10pp"]
        st.metric("Por cada 10 % más de desorden, la nota de AlphaFold baja", f"{comma(drop, 1)} puntos",
                  help="Sobre una nota de 0 a 100. Si se descuentan los demás datos de la proteína, que "
                       "comparten parte del efecto, baja unos 5,6 puntos.")
        st.write("Entre las proteínas con menos desorden, solo 13 de cada 100 tienen confianza baja. "
                 "Entre las que tienen más, **67 de cada 100**.")
    with right:
        quart = pd.read_csv(DATA_DIR / "desorden_cuartiles.csv")
        quart["desorden"] = ["1 · Bajo", "2 · Medio-bajo", "3 · Medio-alto", "4 · Alto"]
        st.bar_chart(quart.set_index("desorden")["pct_severa"], color=CHART_COLORS["model"],
                     x_label="Nivel de desorden", y_label="% con confianza baja")
    with st.expander("Detalle técnico"):
        low, high = (-v for v in reversed(dis["pendiente_10pp_ic"]))
        st.write(f"Pendiente de la regresión lineal del pLDDT medio sobre la fracción de aminoácidos que favorecen el "
                 f"desorden (A, R, G, Q, S, P, E, K): −{comma(drop, 1)} por cada +0,10 (IC 95 % {comma(low, 1)}–"
                 f"{comma(high, 1)}), un {comma(drop / dis['plddt_medio'] * 100, 0)} % del pLDDT medio. "
                 "Ajustada por los 11 atributos (Fase 5): −5,6. Es una propensión de composición, no desorden "
                 "medido residuo a residuo.")

# 3. Tandem repeats
with st.container(border=True):
    verdict("rejected", "Nuestra idea era falsa")
    st.subheader("¿Las proteínas con fragmentos repetidos hacen fallar más al modelo?")
    st.write(f"No. Solo {rep['n_con']} proteínas tienen repeticiones anotadas, y en ellas los resultados son "
             "incluso **más estables** que en las demás. Por eso este dato casi no cambia el riesgo.")
    with st.expander("Detalle técnico"):
        st.write(f"Desviación estándar del pLDDT: {comma(rep['de_con'], 1)} con repeticiones frente a "
                 f"{comma(rep['de_sin'], 1)} sin ellas (residuos ajustados, Levene {p_text(rep['levene_resid_p'])}). "
                 "En el test de la Fase 5 el error también varió menos (8,2 frente a 11,0; p = 0,015). "
                 "Las repeticiones de UniProt suelen ser dominios estructurados, no regiones desordenadas.")

# 4. Goals
beads()
st.subheader("¿Logramos lo que nos propusimos?")
n_test = clf["TP"] + clf["FP"] + clf["FN"] + clf["TN"]
saved = 1 - (clf["TP"] + clf["FP"]) / n_test
criteria = pd.DataFrame([
    ["Distinguir bien las proteínas de confianza baja (capacidad de distinguir ≥ 0,80)",
     comma(clf["AUC-ROC"], 2), "Sí"],
    ["Ahorrar un 45 % en comprobaciones de laboratorio",
     f"{comma(saved * 100, 0)} % menos comprobaciones, pero solo entre 27 % y 40 % de ahorro según los costos estimados",
     "No"],
    ["Predecir la nota exacta de AlphaFold con un error de 5 puntos o menos",
     f"Error medio de {comma(reg['MAE'], 1)} puntos", "No"],
], columns=["Meta", "Resultado", "¿Se logró?"])
st.dataframe(criteria, hide_index=True)
st.caption(f"Revisando solo las {clf['TP'] + clf['FP']} proteínas marcadas, en lugar de las {n_test}, se evitan "
           f"{n_test - clf['TP'] - clf['FP']} comprobaciones, pero se escapan {clf['FN']} casos de confianza baja. "
           "Ese costo hace que el ahorro real quede por debajo de la meta. Por eso la app ordena por riesgo, "
           "pero no dice la nota exacta.")

# 5. Who can use it
beads()
st.subheader("¿A quién le sirve?")
c1, c2, c3 = st.columns(3)
c1.markdown("**:material/science: Laboratorios**  \nPara decidir qué proteínas comprobar primero, cuando comprobar "
            "una sola puede costar entre USD 30 000 y 50 000.")
c2.markdown("**:material/medication: Desarrollo de medicamentos**  \nPara revisar la forma de una proteína antes "
            "de diseñar un fármaco que se le una.")
c3.markdown("**:material/agriculture: Investigación veterinaria y agrícola**  \nEn la vaca, AlphaFold no salió "
            "peor: el riesgo depende más del desorden y de si la proteína está revisada.")

with st.expander("Cuidado al leer estos números"):
    st.markdown(
        "- Muchas proteínas son «la misma» en las tres especies (el mismo gen), así que no son del todo "
        "independientes. Las diferencias grandes, como la del desorden, son sólidas; las pequeñas, como la de "
        "la especie, deben leerse con cautela.\n"
        "- Humano, ratón y vaca son mamíferos parecidos. Para saber si AlphaFold falla más en especies muy "
        "lejanas harían falta levaduras, plantas o bacterias.\n"
        "- El desorden se estima a partir de los tipos de aminoácidos, no se mide directamente.\n"
        "- Los cálculos se pueden repetir con `scripts/compute_findings.py`.")
