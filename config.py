"""Paths and constants shared by all pages."""
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
MODELS_DIR = BASE_DIR / "models"

MODEL_PATH = MODELS_DIR / "rf_classifier.joblib"
SUMMARY_PATH = MODELS_DIR / "phase5_summary.json"

with open(SUMMARY_PATH, encoding="utf-8") as f:
    PHASE5_SUMMARY = json.load(f)

THRESHOLD = PHASE5_SUMMARY["clasificacion"]["umbral"]  # 0.208, fixed in Phase 5

# Phase 5 conditions of use
LOW_DISORDER_MAX = 0.502  # upper limit of disorder quartile 2: Q1-Q2 held 21 of the 30 false negatives

DATA_DIR = BASE_DIR / "data"

# Phase 5 monitoring plan: retrain if any metric falls below its limit
MONITORING_LIMITS = {"AUC-ROC": 0.80, "Recall": 0.85, "Precisión": 0.51}
FALSE_ALARM_OR = 1.96  # adjusted odds ratio of false alarms, unreviewed vs reviewed (Phase 5)

# SHA-256 of the model file saved in Phase 5 (renaming the file does not change it)
MODEL_SHA256 = "394729ff675b94c505e24e71989d86632c514c37e248efd55347bfc4a759a618"