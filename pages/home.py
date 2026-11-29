import streamlit as st

from config import THRESHOLD
from utils.formatting import comma
from utils.style import beads, hero, tip

hero("AlphaFold · predictor de confianza",
     "Mira la secuencia antes de confiar en el plegamiento.",
     "Estima, solo con la secuencia, la probabilidad de que AlphaFold le asigne a una proteína de "
     "humano, ratón o vaca una confianza baja (pLDDT medio &lt; 70).")

col1, col2, col3, col4 = st.columns(4)
col1.metric("AUC-ROC en test", "0,852", help="IC 95 %: 0,823 – 0,878. Criterio de la Fase 1: ≥ 0,80.")
col2.metric("Recall", "0,90", help="De cada 10 proteínas de confianza baja, el modelo señala 9.")
col3.metric("Precisión", "0,56", help="De cada 10 alarmas, algo menos de 6 son reales.")
col4.metric("Umbral", comma(THRESHOLD, 3), help="Se señala la proteína si su probabilidad es igual o mayor.")

tip("home")
beads()

col1, col2, col3 = st.columns(3, gap="large")
with col1:
    st.markdown("### :material/biotech: Prioriza")
    st.write("Ordena proteínas por riesgo para decidir cuáles validar primero en el laboratorio.")
with col2:
    st.markdown("### :material/genetics: Desde la secuencia")
    st.write("Solo necesita el código de UniProt o la secuencia, con su especie, revisión y repeticiones.")
with col3:
    st.markdown("### :material/block: Lo que no hace")
    st.write("No predice el valor exacto del pLDDT ni reemplaza la validación experimental.")
