import hashlib

import sklearn
import streamlit as st

from config import (AUTHOR, COURSE, MASCOT_CREDIT, MODEL_PATH, MODEL_SHA256, PROFESSOR, REPO_URL,
                    THRESHOLD, UNIVERSITY)
from utils.formatting import pct
from utils.glossary import FEATURE_NAMES, explain
from utils.style import eyebrow

eyebrow("acerca de")
st.title("Sobre esta app")
st.write("Es un prototipo académico: la etapa final de un proyecto de ciencia de datos (metodología CRISP-DM) "
         "que estudió cuándo AlphaFold tiene poca confianza en sus predicciones para proteínas de humano, ratón y vaca.")

with st.container(border=True):
    who, course, teacher = st.columns(3)
    who.markdown(f":material/person: **Hecha por**  \n{AUTHOR}")
    course.markdown(f":material/school: **Para la clase**  \n{COURSE}" + (f"  \n{UNIVERSITY}" if UNIVERSITY else ""))
    teacher.markdown(f":material/co_present: **Profesor**  \n{PROFESSOR}")
    st.caption(f"Código fuente: [{REPO_URL.removeprefix('https://')}]({REPO_URL})")

col1, col2, col3 = st.columns(3)
with col1.container(border=True):
    st.subheader(":material/database: Con qué aprendió")
    st.write("Con 5914 proteínas de UniProt de las que ya se conocía la nota de AlphaFold. "
             "Aprendió a reconocer cuáles tenían una nota menor que 70.")
with col2.container(border=True):
    st.subheader(":material/visibility: Qué mira")
    st.write("Datos que salen de la secuencia y de UniProt: "
             + ", ".join(v[0].lower() + v[1:] for v in FEATURE_NAMES.values()) + ".")
with col3.container(border=True):
    st.subheader(":material/forest: Cómo decide")
    st.write(explain("modelo") + " Se eligió entre varios porque era el más simple de los que mejor funcionaban.")

st.subheader("Cómo usarla bien")
st.markdown(
    "1. Úsala para **decidir qué revisar primero**, no para saltarte la comprobación.\n"
    f"2. El punto de corte ({pct(THRESHOLD)}) está elegido a propósito; no lo cambies sin conocer los costos reales.\n"
    "3. Si una proteína **no revisada** sale marcada, tómalo con calma: ahí hay más falsas alarmas.\n"
    "4. Si una proteína con **poco desorden** sale con riesgo bajo, no lo tomes como garantía: "
    "ahí se escapan la mayoría de los casos.\n"
    "5. Úsala solo con proteínas de **humano, ratón o vaca**."
)

st.subheader("Lo que no puede hacer")
st.markdown(
    "- No sirve para otras especies ni para proteínas que no estén en AlphaFold DB.\n"
    "- Casi la mitad de las proteínas que marca son falsas alarmas.\n"
    "- El desorden se estima por los tipos de aminoácidos, no se mide directamente.\n"
    "- No dice la nota exacta de AlphaFold: se intentó, pero el error era demasiado grande."
)

st.subheader("Mantenimiento")
st.markdown(
    "- **Comprobar que sigue funcionando:** cada vez que salga una versión nueva de AlphaFold DB o de UniProt, "
    "usar la página *Monitoreo* con proteínas nuevas, y revisar si aumentó la cantidad de proteínas de vaca.\n"
    "- **Reentrenar:** si el monitoreo lo indica, repetir la preparación, el entrenamiento y la evaluación, "
    "reemplazar los archivos de `models/` y actualizar la huella en `config.py`.\n"
    "- **Próxima mejora:** añadir datos de proteínas parecidas (homología), que ayudarían con los casos que hoy se escapan."
)

with st.expander("Información técnica"):
    file_hash = hashlib.sha256(MODEL_PATH.read_bytes()).hexdigest()
    status = "coincide con el modelo evaluado" if file_hash == MODEL_SHA256 else "NO coincide: el archivo cambió"
    st.markdown(f"- Modelo: Random Forest (400 árboles, profundidad máxima 8), punto de corte {THRESHOLD:.3f}\n"
                f"- scikit-learn {sklearn.__version__} (el modelo se guardó con 1.6.1)\n"
                f"- Huella SHA-256 del modelo: `{file_hash[:16]}…`, **{status}**\n"
                "- Fuentes: UniProtKB y AlphaFold DB (licencia CC BY 4.0)")

if MASCOT_CREDIT:
    st.markdown(f"<p class='credit'>{MASCOT_CREDIT}</p>", unsafe_allow_html=True)
