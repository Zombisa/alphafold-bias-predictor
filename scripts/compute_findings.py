"""Answers the Phase 1 analytical questions and saves the numbers to data/hallazgos.json.

Usage (from the repo root):
    python scripts/compute_findings.py <folder with modelado_train.csv, modelado_val.csv, modelado_test.csv>

Needs statsmodels (only for this script, not for the app): pip install statsmodels
"""
import json
import math
import sys
from pathlib import Path

import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats

folder = Path(sys.argv[1])
df = pd.concat([pd.read_csv(folder / f"modelado_{s}.csv") for s in ("train", "val", "test")], ignore_index=True)
df["especie"] = pd.Categorical(df["especie"], ["Humano", "Ratón", "Vaca"])
df["desorden10"] = df["frac_aa_desorden"] * 10  # +1 = +10 percentage points of disorder-promoting residues
controls = "reviewed_bin + log10_length + tiene_repeats + frac_aa_desorden"

# Q1: do species differ (human/mouse vs cow)?
by_species = (df.groupby("especie", observed=True)
                .agg(n=("mean_plddt", "size"), plddt_medio=("mean_plddt", "mean"), pct_baja=("y_severa", "mean")))
by_species["pct_baja"] *= 100
by_review = (df.groupby(["especie", "reviewed_bin"], observed=True)["y_severa"].mean().mul(100)
               .unstack().rename(columns={0: "no revisada", 1: "revisada"}))
kruskal = stats.kruskal(*[g["mean_plddt"] for _, g in df.groupby("especie", observed=True)])
ols_sp = smf.ols(f"mean_plddt ~ C(especie) + {controls}", df).fit(cov_type="HC3")
logit_sp = smf.logit(f"y_severa ~ C(especie) + {controls}", df).fit(disp=0)
ci = logit_sp.conf_int()

# Q3: pLDDT drop per +10 points of disorder
slope = smf.ols("mean_plddt ~ desorden10", df).fit(cov_type="HC3")
slope_adj = smf.ols("mean_plddt ~ desorden10 + C(especie) + reviewed_bin + log10_length + tiene_repeats", df).fit(cov_type="HC3")
spearman = stats.spearmanr(df["frac_aa_desorden"], df["mean_plddt"])

# Q4: do tandem-repeat proteins vary more?
rep, no_rep = df[df["tiene_repeats"] == 1], df[df["tiene_repeats"] == 0]
resid = smf.ols("mean_plddt ~ frac_aa_desorden + C(especie) + reviewed_bin + log10_length", df).fit().resid
levene_resid = stats.levene(resid[df["tiene_repeats"] == 1], resid[df["tiene_repeats"] == 0])

out = {
    "n": len(df),
    "especies": {
        "tabla": by_species.round(2).reset_index().to_dict("records"),
        "por_revision": by_review.round(1).reset_index().to_dict("records"),
        "kruskal_p": float(kruskal.pvalue),
        "vaca_vs_humano_puntos": float(ols_sp.params["C(especie)[T.Vaca]"]),
        "vaca_vs_humano_puntos_ic": [float(v) for v in ols_sp.conf_int().loc["C(especie)[T.Vaca]"]],
        "vaca_or": math.exp(logit_sp.params["C(especie)[T.Vaca]"]),
        "vaca_or_ic": [math.exp(v) for v in ci.loc["C(especie)[T.Vaca]"]],
        "vaca_or_p": float(logit_sp.pvalues["C(especie)[T.Vaca]"]),
    },
    "desorden": {
        "pendiente_10pp": float(slope.params["desorden10"]),
        "pendiente_10pp_ic": [float(v) for v in slope.conf_int().loc["desorden10"]],
        "pendiente_ajustada_10pp": float(slope_adj.params["desorden10"]),
        "plddt_medio": float(df["mean_plddt"].mean()),
        "spearman": float(spearman.statistic),
        "desorden_de": float(df["frac_aa_desorden"].std()),
    },
    "repeticiones": {
        "n_con": len(rep), "n_sin": len(no_rep),
        "de_con": float(rep["mean_plddt"].std()), "de_sin": float(no_rep["mean_plddt"].std()),
        "de_resid_con": float(resid[df["tiene_repeats"] == 1].std()),
        "de_resid_sin": float(resid[df["tiene_repeats"] == 0].std()),
        "levene_resid_p": float(levene_resid.pvalue),
        "efecto_ajustado_puntos": float(ols_sp.params["tiene_repeats"]),
        "efecto_ajustado_p": float(ols_sp.pvalues["tiene_repeats"]),
    },
}
target = Path(__file__).resolve().parents[1] / "data" / "hallazgos.json"
target.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"Saved {target}")
