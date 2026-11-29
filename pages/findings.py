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
st.title("Lo que respondimos")
st.write(f"Las preguntas que planteamos en la Fase 1, respondidas con las {n_total} proteínas del proyecto. "
         "Algunas hipótesis se confirmaron y otras salieron al revés: las dos cosas son resultados.")
tip("findings")

# 1. Species
with st.container(border=True):
    verdict("rejected", "Se rechaza")
    st.subheader("¿AlphaFold confía menos en la vaca que en humano y ratón?")
    st.write("No. La vaca, la especie menos representada, es la que tiene **menos** proteínas de confianza baja.")
    left, right = st.columns(2, gap="large")
    with left:
        table = pd.DataFrame(sp["tabla"]).set_index("especie")
        cols = st.columns(3)
        for col, (name, row) in zip(cols, table.iterrows()):
            col.metric(name, f"{comma(row['pct_baja'], 1)} %", help=f"pLDDT medio {comma(row['plddt_medio'], 1)}")
        st.caption("Porcentaje de proteínas con confianza baja (pLDDT medio < 70).")
        low, high = sp["vaca_or_ic"]
        st.write(f"Comparando proteínas con el mismo desorden, longitud y revisión, la vaca tiene "
                 f"**{comma((1 - sp['vaca_or']) * 100, 0)} % menos** probabilidad de confianza baja que el humano "
                 f"(OR {comma(sp['vaca_or'])}, IC 95 % {comma(low)}–{comma(high)}, {p_text(sp['vaca_or_p'])}). "
                 "La diferencia es real, pero en la dirección contraria a la hipótesis.")
    with right:
        review = pd.DataFrame(sp["por_revision"]).set_index("especie")
        st.bar_chart(review, stack=False, color=[CHART_COLORS["model"], CHART_COLORS["random"]],
                     y_label="% con confianza baja")
        st.caption("Lo que más separa a las especies es si la entrada está revisada en UniProt: "
                   "en la vaca, las revisadas casi nunca tienen confianza baja.")

# 2. Disorder
with st.container(border=True):
    verdict("confirmed", "Se confirma")
    st.subheader("¿Cuánto baja el pLDDT por cada 10 % más de desorden?")
    left, right = st.columns([1, 1], gap="large")
    with left:
        drop = -dis["pendiente_10pp"]
        low, high = (-v for v in reversed(dis["pendiente_10pp_ic"]))
        st.metric("Caída por cada +10 puntos de desorden", f"{comma(drop, 1)} puntos de pLDDT",
                  help=f"IC 95 %: {comma(low, 1)}–{comma(high, 1)}. Con los demás atributos fijos: "
                       f"{comma(-dis['pendiente_ajustada_10pp'], 1)}.")
        st.write(f"Equivale a un **{comma(drop / dis['plddt_medio'] * 100, 0)} %** del pLDDT medio "
                 f"({comma(dis['plddt_medio'], 1)}). Es el factor más fuerte del proyecto: pesa cuatro veces más "
                 "que la longitud en el modelo.")
        st.caption("El desorden se mide como la fracción de aminoácidos que favorecen el desorden (A, R, G, Q, S, P, E, K), "
                   f"una aproximación calculada desde la secuencia. En los datos casi todas están entre 43 % y 58 %, "
                   "así que 10 puntos es un salto grande.")
    with right:
        quart = pd.read_csv(DATA_DIR / "desorden_cuartiles.csv")
        quart["cuartil"] = quart["cuartil_desorden"].str.split(" ").str[0]
        st.bar_chart(quart.set_index("cuartil")["pct_severa"], color=CHART_COLORS["model"],
                     x_label="Cuartil de desorden (Q1 = menos)", y_label="% con confianza baja")
        st.caption("Del cuartil con menos desorden al de más, la confianza baja pasa de 13 % a 67 %.")

# 3. Tandem repeats
with st.container(border=True):
    verdict("rejected", "Se rechaza")
    st.subheader("¿Las proteínas con repeticiones en tándem tienen un error más variable?")
    st.write(f"No. Las {rep['n_con']} proteínas con repeticiones varían **menos**: su dispersión del pLDDT es "
             f"{comma(rep['de_con'], 1)} frente a {comma(rep['de_sin'], 1)} en las demás, y sigue siendo menor al "
             f"descontar el desorden y la especie ({p_text(rep['levene_resid_p'])}). Tampoco bajan la confianza: "
             f"con lo demás igual, su efecto es de {comma(rep['efecto_ajustado_puntos'], 1)} puntos y no es "
             f"significativo ({p_text(rep['efecto_ajustado_p'])}). Por eso casi no pesan en el modelo.")

# 4. Business and technical criteria
beads()
st.subheader("¿Se cumplieron los criterios de éxito?")
n_test = clf["TP"] + clf["FP"] + clf["FN"] + clf["TN"]
saved = 1 - (clf["TP"] + clf["FP"]) / n_test
criteria = pd.DataFrame([
    ["Negocio", "Reducir ~45 % las validaciones", f"{comma(saved * 100, 0)} % menos, capturando el {comma(clf['Recall'] * 100, 0)} %", "Casi"],
    ["Clasificación", "AUC-ROC ≥ 0,80", comma(clf["AUC-ROC"], 3), "Sí"],
    ["Regresión", "R² ≥ 0,70", comma(reg["R2"], 3), "No"],
    ["Regresión", "MAE ≤ 5,0", comma(reg["MAE"], 2), "No"],
    ["Regresión", "RMSE ≤ 7,5", comma(reg["RMSE"], 2), "No"],
], columns=["Tipo", "Criterio de la Fase 1", "Resultado", "¿Cumple?"])
st.dataframe(criteria, hide_index=True)
st.caption(f"Validar solo las {clf['TP'] + clf['FP']} proteínas señaladas en lugar de las {n_test} del test evita "
           f"{n_test - clf['TP'] - clf['FP']} validaciones; el costo es dejar pasar {clf['FN']} de confianza baja. "
           "Por eso se despliega el clasificador y no la regresión.")

# 5. Who can use it
beads()
st.subheader("Para qué sirve esto en la práctica")
c1, c2, c3 = st.columns(3)
c1.markdown("**:material/science: Antes de un ensayo**  \nPriorizar qué estructuras validar en el laboratorio, "
            "donde caracterizar una proteína cuesta entre USD 30 000 y 50 000.")
c2.markdown("**:material/medication: Dianas terapéuticas**  \nRevisar la confianza antes de diseñar fármacos, "
            "también en especies no modelo como la vaca.")
c3.markdown("**:material/agriculture: Biotecnología agrícola y veterinaria**  \nEn la vaca, AlphaFold no salió "
            "peor: el riesgo depende más del desorden y de si la entrada está revisada.")

with st.expander("Cuidado al leer estos números"):
    st.markdown(
        "- Muchas proteínas son el mismo gen en las tres especies, así que no son del todo independientes: "
        "los valores p son optimistas. Las diferencias grandes (desorden) no cambian; las pequeñas (especie) "
        "deben leerse con cautela.\n"
        "- Humano, ratón y vaca son mamíferos cercanos. Para hablar de distancia evolutiva en general "
        "harían falta especies lejanas (levaduras, plantas, bacterias).\n"
        "- El desorden es una aproximación desde la secuencia, no la anotación de MobiDB planeada en la Fase 1.\n"
        "- Cálculos reproducibles con `scripts/compute_findings.py`.")
