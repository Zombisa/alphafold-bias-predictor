"""Paths and constants shared by all pages."""
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
MODELS_DIR = BASE_DIR / "models"
DATA_DIR = BASE_DIR / "data"

MODEL_PATH = MODELS_DIR / "rf_classifier.joblib"
SUMMARY_PATH = MODELS_DIR / "phase5_summary.json"

with open(SUMMARY_PATH, encoding="utf-8") as f:
    PHASE5_SUMMARY = json.load(f)

THRESHOLD = PHASE5_SUMMARY["clasificacion"]["umbral"]  # 0.208, fixed in Phase 5

# SHA-256 of the model file saved in Phase 5 (renaming the file does not change it)
MODEL_SHA256 = "394729ff675b94c505e24e71989d86632c514c37e248efd55347bfc4a759a618"

# Phase 5 conditions of use
LOW_DISORDER_MAX = 0.502  # upper limit of disorder quartile 2: Q1-Q2 held 21 of the 30 false negatives

# Phase 5 monitoring plan: retrain if any metric falls below its limit
MONITORING_LIMITS = {"AUC-ROC": 0.80, "Recall": 0.85, "Precisión": 0.51}
FALSE_ALARM_OR = 1.96  # adjusted odds ratio of false alarms, unreviewed vs reviewed (Phase 5)

# =====================================================================
# APPEARANCE: everything you may want to swap lives here.
# =====================================================================
ASSETS_DIR = BASE_DIR / "assets"
STYLE_PATH = ASSETS_DIR / "style.css"

BRAND_NAME = "AlphaFold"
# Credits shown on the "Acerca de" page
AUTHOR = "Isabela Sánchez Saavedra"
COURSE = "Electiva de Inteligencia Artificial"
PROFESSOR = "Nestor Milciades Diaz Marino"
UNIVERSITY = "Universidad del Cauca"
REPO_URL = "https://github.com/Zombisa/alphafold-bias-predictor"

BRAND_SUBTITLE = "¿puedo confiar en la forma de esta proteína?"

# Images: put any .png, .svg, .jpg or .webp in assets/ (or assets/stickers/)
# and point to it here. Each spot can use a different sticker.
STICKERS = ASSETS_DIR / "stickers"
IMAGES = {
    "logo": STICKERS / "hamster_graduate_cap.png",      # top bar, next to the menu
    "hero": ASSETS_DIR / "hero.svg",                    # home banner background
    "mascot_home": STICKERS / "hamster_dna_board.png",  # big sticker on the home banner
    "empty": STICKERS / "hamster_sleepy.png",           # waiting for a file (batch, monitoring)
    # sticker that "says" the ¿sabías que…? note on each page
    "tip_home": STICKERS / "hamster_flask_green.png",
    "tip_predict": STICKERS / "hamster_idea.png",
    "tip_batch": STICKERS / "hamster_ranking.png",
    "tip_performance": STICKERS / "hamster_bar_chart.png",
    "tip_monitoring": STICKERS / "hamster_gears_checklist.png",
    "tip_findings": STICKERS / "hamster_report.png",
    "tip_guide": STICKERS / "hamster_teacher.png",
}

# Credit required by the license of downloaded stickers (shown in "Acerca de").
# Example for Flaticon: "Stickers: <author> en Flaticon (flaticon.com)". Leave "" if not needed.
MASCOT_CREDIT = ""

# One fact per page, said by the mascot. Edit the text freely.
TIPS = {
    "home": "si solo puedes revisar 3 de cada 10 proteínas, siguiendo el orden de la app encuentras el doble de casos problemáticos que eligiendo al azar.",
    "guide": "AlphaFold le pone una nota de confianza a cada proteína. Esta app intenta adivinar esa nota antes de mirarla.",
    "predict": "si una proteína sale con riesgo bajo pero tiene poco desorden, revísala igual: ahí es donde el modelo más se equivoca.",
    "batch": "de las proteínas que quedan en el primer 10 % de la lista, 9 de cada 10 de verdad tienen confianza baja.",
    "performance": "el desorden pesa cuatro veces más que cualquier otro dato; la especie casi no importa.",
    "findings": "creíamos que AlphaFold fallaría más con la vaca, y resultó ser la especie con menos problemas.",
    "monitoring": "si subes el archivo de ejemplo, la app debe dar exactamente los mismos resultados que en la evaluación original.",
}

# Chart colors (model vs. random baseline in the gain curve)
CHART_COLORS = {"model": "#F4A6C8", "random": "#A9C47F"}
