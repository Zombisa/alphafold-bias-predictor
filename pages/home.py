import streamlit as st

from config import PHASE5_SUMMARY
from utils.formatting import pct
from utils.glossary import explain
from utils.style import beads, hero, tip

clf = PHASE5_SUMMARY["clasificacion"]

hero("AlphaFold · ¿puedo confiar en esta forma?",
     "Antes de usar una proteína de AlphaFold, mira su riesgo.",
     "AlphaFold predice la forma 3D de las proteínas, pero no siempre acierta. Esta app estima, "
     "solo con la secuencia, qué tan probable es que AlphaFold tenga poca confianza en una proteína "
     "de humano, ratón o vaca, para que sepas cuáles revisar primero.")

st.page_link("pages/guide.py", label="¿Primera vez? Lee la guía de 1 minuto", icon=":material/menu_book:")

st.markdown("#### Qué tan bien funciona, en proteínas que nunca había visto")
col1, col2, col3 = st.columns(3)
col1.metric("Encuentra", f"9 de cada 10", help=explain("detecta") + f" Valor exacto: {pct(clf['Recall'], 1)}.")
col2.metric("De las que marca, aciertan", f"{pct(clf['Precisión'])}",
            help=explain("aciertos"))
col3.metric("Ordena mejor que el azar", "2,2 veces",
            help="Revisando primero las de mayor riesgo, encuentras el doble de casos que eligiendo al azar. "
                 + explain("ordena"))

tip("home")
beads()

col1, col2, col3 = st.columns(3, gap="large")
with col1:
    st.markdown("### :material/biotech: Para qué sirve")
    st.write("Para decidir qué proteínas comprobar primero en el laboratorio, cuando no se pueden revisar todas.")
with col2:
    st.markdown("### :material/genetics: Qué necesita")
    st.write("El código de la proteína en UniProt (por ejemplo P69905), o su secuencia de letras y su especie.")
with col3:
    st.markdown("### :material/block: Lo que no hace")
    st.write("No dice la nota exacta de AlphaFold ni reemplaza la comprobación: ordena por riesgo.")
