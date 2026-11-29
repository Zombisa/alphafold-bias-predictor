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