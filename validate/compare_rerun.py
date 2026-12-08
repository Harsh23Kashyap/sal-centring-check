"""Compare a clean rerun with the sealed run by the PROTOCOL.md rerun rule.

Rule: every TPR-gap and accuracy within 0.005, and the same primary verdict per ratio.
Usage: python3 validate/compare_rerun.py <run_a> <run_b> <out_json> <command> [<command> ...]
"""
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
RATIOS = ["0.5", "0.6", "0.7", "0.8"]
TOL = 0.005


def main():
    a_name, b_name, out_path, commands = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]
    a_dir, b_dir = (os.path.join(PKG, "results", "runs", n) for n in (a_name, b_name))
    diffs, compared, max_abs = [], [], 0.0
    for r in RATIOS:
        with open(os.path.join(a_dir, f"ratio-{r}.json")) as f:
            ra = {x["seed"]: x for x in json.load(f)["runs"]}
        with open(os.path.join(b_dir, f"ratio-{r}.json")) as f:
            rb = {x["seed"]: x for x in json.load(f)["runs"]}
        if sorted(ra) != sorted(rb):
            diffs.append({"field": f"ratio-{r}.json:seeds", "a": sorted(ra), "b": sorted(rb)})
            continue
        for s in sorted(ra):
            for c, va in ra[s]["results"].items():
                for k in ("tpr_gap", "acc"):
                    path = f"ratio-{r}.json:runs[seed={s}].results.{c}.{k}"
                    compared.append(path)
                    d = abs(va[k] - rb[s]["results"][c][k])
                    max_abs = max(max_abs, d)
                    if d > TOL:
                        diffs.append({"field": path, "a": va[k], "b": rb[s]["results"][c][k]})
    with open(os.path.join(a_dir, "analysis.json")) as f:
        aa = json.load(f)
    with open(os.path.join(b_dir, "analysis.json")) as f:
        ab = json.load(f)
    for r in RATIOS:
        path = f"analysis.json:ratios.{r}.primary_centred_k1_minus_released_k2.verdict"
        compared.append(path)
        va = aa["ratios"][r]["primary_centred_k1_minus_released_k2"]["verdict"]
        vb = ab["ratios"][r]["primary_centred_k1_minus_released_k2"]["verdict"]
        if va != vb:
            diffs.append({"field": path, "a": va, "b": vb})
    record = {
        "label": "clean rerun",
        "environment": "same locked environment (environment/.venv from uv.lock, no rebuild); python -B, PYTHONDONTWRITEBYTECODE=1, "
                       "PYTHONPYCACHEPREFIX set to an empty location so no existing bytecode is read; evaluation slice reused from its hashed cache",
        "runs": {"original": f"results/runs/{a_name}", "rerun": f"results/runs/{b_name}"},
        "commands": commands,
        "compared": compared,
        "excluded_fields": ["seconds", "mlp_epochs","boot_sd", "singular values", "mechanism cosines"],
        "tolerances": {"tpr_gap": TOL, "acc": TOL, "verdict": "exact"},
        "max_abs_difference": max_abs,
        "matched": not diffs,
        "differences": diffs,
    }
    with open(out_path, "x") as f:
        json.dump(record, f, indent=1)
    print(json.dumps({"matched": record["matched"], "n_compared": len(compared), "max_abs_difference": max_abs, "differences": diffs}, indent=1))


if __name__ == "__main__":
    main()
