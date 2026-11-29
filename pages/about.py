import hashlib

import sklearn
import streamlit as st

from config import MASCOT_CREDIT, MODEL_PATH, MODEL_SHA256, THRESHOLD
from utils.formatting import comma
from utils.style import eyebrow

eyebrow("acerca de")
st.title("Sobre este prototipo")
st.write("Prototipo académico que despliega el clasificador de un proyecto CRISP-DM sobre sesgos de "
         "confianza estructural en AlphaFold para proteínas de humano, ratón y vaca.")

col1, col2, col3 = st.columns(3)
with col1.container(border=True):
    st.subheader("Datos")
    st.write("5914 proteínas de UniProtKB con modelo en AlphaFold DB. El objetivo es si el pLDDT "
             "medio es menor que 70.")
with col2.container(border=True):
    st.subheader("Atributos")
    st.write("11 atributos calculados solo desde la secuencia y la anotación de UniProt: longitud, "
             "desorden, hidropatía, carga, entropía, homopolímeros, revisión, repeticiones y especie.")
with col3.container(border=True):
    st.subheader("Modelo")
    st.write("Random Forest (400 árboles, profundidad 8) elegido en la Fase 4 y evaluado una sola "
             "vez en el test de la Fase 5.")

st.subheader("Condiciones de uso")
st.markdown(
    "1. Usar el resultado para **priorizar** la validación experimental, no para reemplazarla.\n"
    f"2. Mantener el umbral de **{comma(THRESHOLD, 3)}**; cambiarlo exige recalcularlo con costos reales.\n"
    "3. En proteínas **no revisadas**, tratar las alarmas con más cuidado: tienen casi el doble de falsas alarmas.\n"
    "4. No dar por confiable una proteína no señalada solo porque tiene **poco desorden**: ahí se "
    "concentran los falsos negativos.\n"
    "5. Reevaluar el modelo cuando cambie la versión de **AlphaFold DB** o de **UniProt**, y revisar si aumenta "
    "la representación de *Bos taurus* (plan de monitoreo de la Fase 1)."
)

st.subheader("Limitaciones")
st.markdown(
    "- Solo humano, ratón y vaca, y solo proteínas con modelo en AlphaFold DB.\n"
    "- Precisión moderada (0,56): cerca de la mitad de las alarmas son falsas.\n"
    "- Los atributos de desorden son propensiones de composición, no desorden medido por residuo.\n"
    "- No predice el valor exacto del pLDDT: la regresión no alcanzó los criterios y no se despliega."
)

st.subheader("Mantenimiento")
st.markdown(
    "- **Monitoreo:** con cada lote nuevo de pLDDT conocido, usar la página *Monitoreo*.\n"
    "- **Reentrenamiento:** repetir las Fases 3 a 5, reemplazar los archivos de `models/` y "
    "actualizar el hash en `config.py`.\n"
    "- **Mejora prevista:** atributos de homología y alineamiento."
)

with st.expander("Información técnica"):
    file_hash = hashlib.sha256(MODEL_PATH.read_bytes()).hexdigest()
    status = "coincide con el de la Fase 5" if file_hash == MODEL_SHA256 else "NO coincide: el archivo cambió"
    st.markdown(f"- scikit-learn {sklearn.__version__} (el modelo se guardó con 1.6.1)\n"
                f"- Huella SHA-256 del modelo: `{file_hash[:16]}…`, **{status}**\n"
                "- Fuentes: UniProtKB y AlphaFold DB (licencia CC BY 4.0)")

if MASCOT_CREDIT:
    st.markdown(f"<p class='credit'>{MASCOT_CREDIT}</p>", unsafe_allow_html=True)
