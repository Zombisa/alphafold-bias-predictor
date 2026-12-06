import numpy as np
import pandas as pd
import streamlit as st
from sklearn.metrics import precision_score, recall_score, roc_auc_score

from config import FALSE_ALARM_OR, MONITORING_LIMITS, THRESHOLD
from utils.batch import process
from utils.formatting import comma
from utils.glossary import explain
from utils.model import load_model
from utils.style import empty_state, eyebrow, tip

model = load_model()

LABELS = {"AUC-ROC": ("Capacidad de distinguir", "distingue"), "Recall": ("Encuentra", "detecta"),
          "Precisión": ("Aciertan al marcar", "aciertos")}

eyebrow("monitoreo")
st.title("¿El modelo sigue funcionando bien?")
st.write("AlphaFold y UniProt se actualizan, y un modelo que funcionaba bien puede empezar a fallar. "
         "Esta página sirve para comprobarlo: subes proteínas cuya nota real de AlphaFold ya conoces, "
         "la app las predice sin mirar esa nota, y compara sus predicciones con la realidad.")
st.markdown("**Cuándo hay que reentrenarlo:** si alguna de estas medidas baja de su límite: "
            + ", ".join(f"{LABELS[name][0].lower()} < {comma(limit)}" for name, limit in MONITORING_LIMITS.items())
            + ". Son los mínimos que se exigieron al modelo al evaluarlo.")
tip("monitoring")

with st.expander("Cómo preparar el archivo", icon=":material/help:"):
    st.markdown("Las mismas columnas de la página Lista de proteínas, más una columna `mean_plddt` con la nota media real "
                "de AlphaFold de cada proteína (de 0 a 100). Para probar, usa `examples/monitoring_phase5_test.csv`: "
                "son las proteínas de la prueba final, y la app debe dar exactamente 0,852 en capacidad de distinguir.")

uploaded = st.file_uploader("Archivo CSV con la nota real de AlphaFold", type="csv")

if uploaded is None:
    empty_state("Cuando tengas proteínas con su nota real de AlphaFold, súbelas aquí y reviso si el modelo sigue cumpliendo.")


@st.cache_data(show_spinner=False)
def bootstrap_ci(y, proba, threshold, n_boot=1000, seed=42):
    """95 % CI by resampling proteins (the file has no gene column)."""
    rng = np.random.RandomState(seed)
    pred = (proba >= threshold).astype(int)
    samples = {"AUC-ROC": [], "Recall": [], "Precisión": []}
    for _ in range(n_boot):
        idx = rng.randint(0, len(y), len(y))
        if y[idx].min() == y[idx].max():
            continue
        samples["AUC-ROC"].append(roc_auc_score(y[idx], proba[idx]))
        samples["Recall"].append(recall_score(y[idx], pred[idx]))
        samples["Precisión"].append(precision_score(y[idx], pred[idx], zero_division=0))
    return {name: np.percentile(values, [2.5, 97.5]) for name, values in samples.items()}


if uploaded is not None:
    df = pd.read_csv(uploaded).rename(columns=lambda c: c.strip().lower())
    if "mean_plddt" not in df.columns:
        st.error("Falta la columna 'mean_plddt' con la nota real de AlphaFold.")
        st.stop()
    try:
        bar = st.progress(0.0, text="Analizando proteínas...")
        info, X = process(df, progress=lambda f: bar.progress(f, text="Analizando proteínas..."))
        bar.empty()
    except ValueError as error:
        st.error(str(error))
        st.stop()

    valid = info["error"].isna().to_numpy()
    y = (df.loc[valid, "mean_plddt"].astype(float) < 70).astype(int).to_numpy()
    if len(np.unique(y)) < 2:
        st.error("El archivo necesita proteínas con nota menor que 70 y también con nota de 70 o más, para poder comparar.")
        st.stop()
    proba = model.predict_proba(X)[:, 1]
    pred = (proba >= THRESHOLD).astype(int)
    metrics = {"AUC-ROC": roc_auc_score(y, proba), "Recall": recall_score(y, pred),
               "Precisión": precision_score(y, pred, zero_division=0)}
    ci = bootstrap_ci(y, proba, THRESHOLD)

    st.write(f"**{valid.sum()} proteínas analizadas**, de las cuales {y.sum()} tienen confianza baja "
             f"({round(y.mean() * 100)} %).")
    below = []
    for col, (name, value) in zip(st.columns(3), metrics.items()):
        limit = MONITORING_LIMITS[name]
        label, key = LABELS[name]
        col.metric(label, comma(value, 3), delta=f"{comma(value - limit, 3)} sobre el límite" if value >= limit
                   else f"{comma(value - limit, 3)} bajo el límite", help=explain(key))
        col.caption(f"Límite {comma(limit)} · rango probable {comma(ci[name][0], 2)}–{comma(ci[name][1], 2)}")
        if value < limit:
            below.append(name)

    if below:
        st.error("Hay que reentrenar el modelo y recalcular el punto de corte: "
                 + ", ".join(LABELS[n][0].lower() for n in below) + " quedó por debajo del límite.")
    else:
        st.success("Todo en orden: el modelo sigue cumpliendo los mínimos. No hace falta reentrenarlo.")

    reviewed = info.loc[valid, "revisada"].eq("sí").to_numpy()
    negatives = y == 0
    fa_unrev, fa_rev = pred[negatives & ~reviewed].mean(), pred[negatives & reviewed].mean()
    if 0 < fa_rev < 1 and 0 < fa_unrev < 1:
        odds_ratio = (fa_unrev / (1 - fa_unrev)) / (fa_rev / (1 - fa_rev))
        st.caption(f"En proteínas no revisadas, las falsas alarmas son unas {comma(odds_ratio)} veces más "
                   f"frecuentes que en las revisadas (razón de momios; en la evaluación original fue {comma(FALSE_ALARM_OR)}). Si este número sube mucho, "
                   "conviene tratar por separado las proteínas no revisadas.")
    st.caption("El rango probable se calcula repitiendo la medición muchas veces con distintas mezclas de las proteínas del archivo.")
