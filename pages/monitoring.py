import numpy as np
import pandas as pd
import streamlit as st
from sklearn.metrics import precision_score, recall_score, roc_auc_score

from config import FALSE_ALARM_OR, MONITORING_LIMITS, THRESHOLD
from utils.batch import process
from utils.formatting import comma
from utils.model import load_model
from utils.style import empty_state, eyebrow, tip

model = load_model()

eyebrow("monitoreo")
st.title("¿El modelo sigue funcionando?")
st.write("Sube proteínas nuevas con pLDDT conocido (por ejemplo, de una nueva versión de AlphaFold DB). "
         "La app recalcula las métricas y aplica las reglas del plan de monitoreo de la Fase 5.")
st.markdown("**Regla:** reentrenar y recalcular el umbral si "
            + ", ".join(f"{name} < {comma(limit)}" for name, limit in MONITORING_LIMITS.items()) + ".")
tip("monitoring")

with st.expander("Formato del archivo"):
    st.markdown("Las mismas columnas de la predicción por lote, más `mean_plddt` con el pLDDT medio real. "
                "El archivo de ejemplo es el test de la Fase 5: la app debe reproducir AUC-ROC 0,852.")

uploaded = st.file_uploader("Archivo CSV con pLDDT conocido", type="csv")

if uploaded is None:
    empty_state("Cuando tengas proteínas con pLDDT conocido, súbelas aquí y reviso si el modelo sigue cumpliendo.")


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
        st.error("Falta la columna 'mean_plddt'.")
        st.stop()
    try:
        bar = st.progress(0.0, text="Calculando atributos...")
        info, X = process(df, progress=lambda f: bar.progress(f, text="Calculando atributos..."))
        bar.empty()
    except ValueError as error:
        st.error(str(error))
        st.stop()

    valid = info["error"].isna().to_numpy()
    y = (df.loc[valid, "mean_plddt"].astype(float) < 70).astype(int).to_numpy()
    if len(np.unique(y)) < 2:
        st.error("Se necesitan proteínas de confianza baja y de confianza aceptable.")
        st.stop()
    proba = model.predict_proba(X)[:, 1]
    pred = (proba >= THRESHOLD).astype(int)
    metrics = {"AUC-ROC": roc_auc_score(y, proba), "Recall": recall_score(y, pred),
               "Precisión": precision_score(y, pred, zero_division=0)}
    ci = bootstrap_ci(y, proba, THRESHOLD)

    st.write(f"**{valid.sum()} proteínas evaluadas**, {y.sum()} de confianza baja "
             f"(prevalencia {comma(y.mean())}).")
    below = []
    for col, (name, value) in zip(st.columns(3), metrics.items()):
        limit = MONITORING_LIMITS[name]
        col.metric(name, comma(value, 3), delta=f"{comma(value - limit, 3)} frente al límite")
        col.caption(f"IC 95 %: {comma(ci[name][0], 3)} – {comma(ci[name][1], 3)}")
        if value < limit:
            below.append(name)

    if below:
        st.error(f"Reentrenar y recalcular el umbral: {', '.join(below)} por debajo del límite.")
    else:
        st.success("El modelo cumple el plan de monitoreo. No hace falta reentrenarlo.")

    reviewed = info.loc[valid, "revisada"].eq("sí").to_numpy()
    negatives = y == 0
    fa_unrev, fa_rev = pred[negatives & ~reviewed].mean(), pred[negatives & reviewed].mean()
    if 0 < fa_rev < 1 and 0 < fa_unrev < 1:
        odds_ratio = (fa_unrev / (1 - fa_unrev)) / (fa_rev / (1 - fa_rev))
        st.caption(f"Razón de momios de falsas alarmas, no revisadas frente a revisadas: {comma(odds_ratio)} "
                   f"(sin ajustar por especie; en la Fase 5 fue {comma(FALSE_ALARM_OR)}, ajustada).")
    st.caption("Los intervalos se calculan remuestreando proteínas, porque el archivo no trae el gen. "
               "En la Fase 5 se remuestrearon genes completos, lo que da intervalos algo más anchos.")
