import streamlit as st

from config import THRESHOLD
from utils.formatting import pct
from utils.glossary import TERMS
from utils.style import beads, eyebrow, tip

eyebrow("guía")
st.title("¿Qué hace esta app, en palabras simples?")
tip("guide")

st.subheader("La historia en 4 pasos")
steps = st.columns(4, gap="medium")
story = [
    (":material/genetics:", "1. Las proteínas tienen forma",
     "Una proteína es una cadena de piezas (aminoácidos) que se pliega en una forma 3D. "
     "Su forma decide qué trabajo hace."),
    (":material/smart_toy:", "2. AlphaFold adivina esa forma",
     "AlphaFold es una inteligencia artificial que predice la forma a partir de la cadena, "
     "y le pone una nota de confianza de 0 a 100 (pLDDT)."),
    (":material/warning:", "3. A veces no hay que creerle",
     "Si la nota es menor que 70, la forma puede estar mal. Usarla sin revisar puede arruinar un "
     "experimento que cuesta miles de dólares."),
    (":material/checklist:", "4. Esta app avisa antes",
     "Mirando solo la cadena, estima el riesgo de que AlphaFold tenga confianza baja. "
     "Así sabes qué proteínas revisar primero."),
]
for col, (icon, title, text) in zip(steps, story):
    with col.container(border=True):
        st.markdown(f"#### {icon} {title}")
        st.write(text)

beads()
st.subheader("Cómo leer un resultado")
left, right = st.columns(2, gap="large")
with left:
    st.markdown(
        f"- **Riesgo (%):** la probabilidad de que AlphaFold tenga confianza baja en esa proteína.\n"
        f"- **Punto de corte ({pct(THRESHOLD)}):** desde ese riesgo, la proteína se marca como "
        "**revisar primero**. Es bajo a propósito: preferimos revisar una proteína de más que dejar pasar una con problemas.\n"
        "- **Revisar primero:** antes de usar su forma, conviene comprobarla (en el laboratorio o con otra herramienta).\n"
        "- **Riesgo bajo:** no hace falta revisarla primero. Pero no es una garantía: de cada 10 proteínas con problemas, el modelo no reconoce 1."
    )
with right:
    with st.container(border=True):
        st.markdown("**Ejemplo**")
        st.write("Una proteína de ratón sale con **riesgo 47 %**. Como supera el punto de corte, se marca para "
                 "revisar primero. En la realidad, AlphaFold le había puesto una nota de 95,9 sobre 100: era una **falsa alarma**. "
                 "Por eso la app sirve para ordenar qué revisar, no para decidir sola.")

beads()
st.subheader("¿Qué puedo hacer en cada página?")
pages = [
    ("Una proteína", "Evaluar una proteína: escribe su código de UniProt (por ejemplo P69905) o pega su secuencia."),
    ("Lista de proteínas", "Subir una lista (archivo CSV) y recibirla ordenada de mayor a menor riesgo."),
    ("¿Qué tan bien funciona?", "Ver qué tan seguido acierta y en qué se equivoca."),
    ("Hallazgos", "Las respuestas del proyecto: qué hace que AlphaFold tenga confianza baja."),
    ("Monitoreo", "Para quien mantiene la app: comprobar si el modelo sigue funcionando con datos nuevos."),
]
for title, text in pages:
    st.markdown(f"**{title}:** {text}")

beads()
st.subheader("Diccionario")
st.caption("Estas mismas explicaciones aparecen al pasar el mouse por el ícono ? junto a cada dato.")
items = list(TERMS.values())
half = (len(items) + 1) // 2
for col, chunk in zip(st.columns(2, gap="large"), (items[:half], items[half:])):
    with col:
        for term, text in chunk:
            with st.expander(term):
                st.write(text)
