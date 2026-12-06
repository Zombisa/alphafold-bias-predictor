"""Turns a protein sequence into the 11 features the model expects.

The sequence features are copied verbatim from the Phase 3 notebook
(CRISP_DM_Phase_3_Data_Preparation_Optuna_V3, sequence-features cell).
Feature names stay in Spanish because the trained pipeline requires them.
"""
import math
import re
from collections import Counter

import pandas as pd

# Disorder-promoting amino acids and Kyte-Doolittle hydropathy scale (Phase 3)
DISORDER_AA = set("ARGQSPEK")
KD = {"A": 1.8, "R": -4.5, "N": -3.5, "D": -3.5, "C": 2.5, "Q": -3.5, "E": -3.5, "G": -0.4,
      "H": -3.2, "I": 4.5, "L": 3.8, "K": -3.9, "M": 1.9, "F": 2.8, "P": -1.6, "S": -0.8,
      "T": -0.7, "W": -0.9, "Y": -1.3, "V": 4.2}

SPECIES = ["Humano", "Ratón", "Vaca"]

# Exact column order of the trained model (model.feature_names_in_)
FEATURES = ["log10_length", "frac_aa_desorden", "hidropatia_norm", "carga_abs_norm",
            "entropia_shannon", "log1p_max_homopolimero", "reviewed_bin", "tiene_repeats",
            "sp_humano", "sp_raton", "sp_vaca"]

MIN_LENGTH = 16  # shortest protein in the Phase 5 test set


def clean_sequence(text: str) -> str:
    """Accepts a plain or FASTA sequence; returns only uppercase letters."""
    lines = [line.strip() for line in str(text).strip().splitlines()]
    lines = [line for line in lines if line and not line.startswith(">")]
    return re.sub(r"[^A-Za-z]", "", "".join(lines)).upper()


def validate_sequence(seq: str) -> list:
    """Returns a list of user-facing problems (empty if the sequence is usable)."""
    if not seq:
        return ["No hay secuencia: pega las letras de la proteína."]
    problems = []
    if set(seq) <= set("ACGTUN"):
        problems.append("Esto parece ADN o ARN (solo letras A, C, G, T o U). La app necesita la secuencia de la proteína, que usa 20 letras distintas.")
    if len(seq) < MIN_LENGTH:
        problems.append(f"La secuencia es muy corta ({len(seq)} letras): se necesitan al menos {MIN_LENGTH}.")
    non_standard = sum(aa not in KD for aa in seq) / len(seq)
    if non_standard > 0.05:
        problems.append("Más del 5 % de las letras no corresponden a aminoácidos. Revisa que hayas pegado una proteína completa.")
    return problems


def sequence_features(seq: str) -> dict:
    """Features that depend only on the sequence (identical to Phase 3)."""
    counts = Counter(aa for aa in seq if aa in KD)  # only the 20 standard amino acids
    n = sum(counts.values())
    freq = {aa: c / n for aa, c in counts.items()}
    hydropathy = (sum(KD[aa] * c for aa, c in counts.items()) / n + 4.5) / 9
    charge = abs((counts["K"] + counts["R"]) - (counts["D"] + counts["E"])) / n
    entropy = -sum(p * math.log2(p) for p in freq.values())
    longest_run = max(len(m.group(0)) for m in re.finditer(r"(.)\1*", seq))
    return {
        "frac_aa_desorden": sum(freq.get(aa, 0) for aa in DISORDER_AA),
        "hidropatia_norm": hydropathy,
        "carga_abs_norm": charge,
        "entropia_shannon": entropy,
        "log1p_max_homopolimero": math.log1p(longest_run),
    }


def build_row(seq: str, species: str, reviewed: bool, has_repeats: bool) -> dict:
    """Combines sequence features with species, review status and repeats."""
    if species not in SPECIES:
        raise ValueError(f"Especie fuera del alcance del modelo: {species}")
    row = sequence_features(seq)
    row["log10_length"] = math.log10(len(seq))  # in Phase 3, Length == sequence length
    row["reviewed_bin"] = int(reviewed)
    row["tiene_repeats"] = int(has_repeats)
    row["sp_humano"] = int(species == "Humano")
    row["sp_raton"] = int(species == "Ratón")
    row["sp_vaca"] = int(species == "Vaca")
    return row


def to_dataframe(rows: list) -> pd.DataFrame:
    """One row per protein, columns in the model's order."""
    return pd.DataFrame(rows)[FEATURES]
