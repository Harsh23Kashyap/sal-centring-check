"""Primary endpoint and secondary measures from a finished run directory.

Usage: python scripts/analyse.py <run_dir>
Writes <run_dir>/analysis.json and refuses to overwrite it.
"""
import json
import os
import sys

import numpy as np
from scipy import stats

MARGIN = 0.03


def summarise(diffs):
    d = np.asarray(diffs)
    n = len(d)
    se = d.std(ddof=1) / np.sqrt(n)
    t90 = stats.t.ppf(0.95, n - 1)
    lo, hi = d.mean() - t90 * se, d.mean() + t90 * se
    if lo > -MARGIN and hi < MARGIN:
        verdict = "equivalent"
    elif lo > MARGIN or hi < -MARGIN:
        verdict = "different"
    else:
        verdict = "inconclusive"
    return {"n": n, "mean": float(d.mean()), "sd": float(d.std(ddof=1)), "ci90": [float(lo), float(hi)], "verdict": verdict}


def main():
    run_dir = sys.argv[1]
    out = {"margin": MARGIN, "ratios": {}}
    for ratio in ("0.5", "0.6", "0.7", "0.8"):
        with open(os.path.join(run_dir, f"ratio-{ratio}.json")) as f:
            runs = json.load(f)["runs"]
        g = {c: [r["results"][c]["tpr_gap"] for r in runs] for c in runs[0]["results"]}
        a = {c: [r["results"][c]["acc"] for r in runs] for c in runs[0]["results"]}
        out["ratios"][ratio] = {
            "primary_centred_k1_minus_released_k2": summarise(np.subtract(g["centred_k1"], g["released_k2"])),
            "original_minus_released_k2": summarise(np.subtract(g["original"], g["released_k2"])),
            "released_k1_minus_released_k2": summarise(np.subtract(g["released_k1"], g["released_k2"])),
            "mean_gap": {c: float(np.mean(v)) for c, v in g.items()},
            "mean_acc": {c: float(np.mean(v)) for c, v in a.items()},
            "mechanism_min_span_cos": float(min(min(r["mechanism"]["span_u12_vs_group_means_cos"]) for r in runs)),
            "mechanism_min_centred_cos": float(min(r["mechanism"]["abs_cos_u1_centred_vs_mean_difference"] for r in runs)),
        }
    with open(os.path.join(run_dir, "analysis.json"), "x") as f:
        json.dump(out, f, indent=1)
    print(json.dumps({r: v["primary_centred_k1_minus_released_k2"] for r, v in out["ratios"].items()}, indent=1))


if __name__ == "__main__":
    main()
