import joblib

from utils.features import build_row, to_dataframe

# Q3UWE8 (mouse, unreviewed, no repeats) from the Phase 5 test set
seq = "VRLMQDKEEMIGKLKEEIDLLNRDLDDMEDENEQLKQENKTLLKVVGQLTR"
row = build_row(seq, "Ratón", reviewed=False, has_repeats=False)
for name, value in row.items():
    print(f"{name:25s} {value:.6f}")

model = joblib.load("models/rf_classifier.joblib")
proba = model.predict_proba(to_dataframe([row]))[0, 1]
print(f"\nProbability: {proba:.6f}  (Phase 5 notebook: 0.471939)")