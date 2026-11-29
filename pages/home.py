import streamlit as st

st.title("Predictor de confianza baja en AlphaFold")
st.write("Prioriza qué estructuras de humano, ratón y vaca conviene validar en el laboratorio. "
         "A partir de la secuencia de una proteína, el modelo estima la probabilidad de que "
         "AlphaFold le asigne una confianza baja (pLDDT medio < 70).")

col1, col2, col3 = st.columns(3)
col1.metric("AUC-ROC en test", "0,852", help="IC 95 %: 0,823 – 0,878. Criterio de la Fase 1: ≥ 0,80.")
col2.metric("Recall", "0,90", help="De cada 10 proteínas de confianza baja, el modelo señala 9.")
col3.metric("Precisión", "0,56", help="De cada 10 alarmas, algo menos de 6 son reales.")

st.info("Es una herramienta para priorizar la validación experimental, no para reemplazarla.")