"""Turns a prediction into plain-language context (shared by single and batch prediction)."""
from config import LOW_DISORDER_MAX, THRESHOLD

# Disorder quartiles of the 5914 proteins (data/desorden_cuartiles.csv):
# (upper limit, label, % of proteins in that group with low AlphaFold confidence)
DISORDER_LEVELS = [
    (0.462, "bajo", 13),
    (0.502, "medio-bajo", 17),
    (0.549, "medio-alto", 34),
    (1.000, "alto", 67),
]

# Long versions (single protein) and short versions (batch table column)
NOTE_UNREVIEWED = ("Ningún experto ha revisado esta proteína en UniProt, y en esos casos el modelo "
                   "exagera el riesgo más seguido. Puede ser una falsa alarma")
SHORT_UNREVIEWED = "No revisada: puede ser falsa alarma"
NOTE_LOW_DISORDER = ("Esta proteína tiene poco desorden. Ahí es donde el modelo más a menudo no ve los "
                     "problemas, así que el riesgo bajo no es garantía")
SHORT_LOW_DISORDER = "Poco desorden: el riesgo podría ser mayor"


def disorder_level(fraction: float):
    """Returns (label, % low confidence among similar proteins)."""
    for limit, label, share in DISORDER_LEVELS:
        if fraction < limit:
            return label, share
    return DISORDER_LEVELS[-1][1:]


def notes(probability: float, reviewed: bool, disorder: float, short: bool = False) -> list:
    """Cautions that apply to this prediction (the conditions of use from Phase 5)."""
    out = []
    if probability >= THRESHOLD and not reviewed:
        out.append(SHORT_UNREVIEWED if short else NOTE_UNREVIEWED)
    if probability < THRESHOLD and disorder < LOW_DISORDER_MAX:
        out.append(SHORT_LOW_DISORDER if short else NOTE_LOW_DISORDER)
    return out
