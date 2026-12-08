"""Independent validator for one evaluation run directory.

Written from PROTOCOL.md, the raw run outputs and the metric definition (sentiment accuracy on
8,000 test rows; TPR-gap as the root mean square over the two sentiment classes of the per-group
TPR difference, 2,000 test rows per class and group cell). It imports nothing from src/ or scripts/.

Usage: python3 validate/validate_eval.py <run_name> <out_json>
"""
import copy
import gzip
import hashlib
import json
import math
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DATA = os.path.abspath(os.path.join(PKG, "..", "..", "cache", "datasets", "deepmoji-twitteraae-inlp", "rows-10000-20000"))
RATIOS = ["0.5", "0.6", "0.7", "0.8"]
CONDITIONS = ["original", "released_k1", "released_k2", "centred_k1"]
SEEDS = [0, 1, 2, 3, 4]
FILES = ["neg_neg", "neg_pos", "pos_neg", "pos_pos"]
N_TEST, N_CELL = 8000, 2000
MARGIN, FLOOR = 0.03, 0.015
T95_DF4 = 2.1318467863266504  # one-sided 95 percent t quantile, 4 degrees of freedom


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def load(run_dir):
    bundle = {"ratios": {}, "receipts": {}}
    for r in RATIOS:
        with open(os.path.join(run_dir, f"ratio-{r}.json")) as f:
            bundle["ratios"][r] = json.load(f)
        with gzip.open(os.path.join(run_dir, f"receipt-ratio-{r}.json.gz")) as f:
            bundle["receipts"][r] = json.load(f)
    with open(os.path.join(run_dir, "analysis.json")) as f:
        bundle["analysis"] = json.load(f)
    with open(os.path.join(DATA, "MANIFEST.json")) as f:
        bundle["manifest"] = json.load(f)
    return bundle


def interval(diffs):
    n = len(diffs)
    mean = sum(diffs) / n
    sd = math.sqrt(sum((d - mean) ** 2 for d in diffs) / (n - 1))
    half = T95_DF4 * sd / math.sqrt(n)
    lo, hi = mean - half, mean + half
    if lo > -MARGIN and hi < MARGIN and half <= FLOOR:
        verdict = "equivalent"
    elif lo > MARGIN or hi < -MARGIN:
        verdict = "different"
    else:
        verdict = "inconclusive"
    return {"n": n, "mean": mean, "sd": sd, "ci90": [lo, hi], "half_width": half, "verdict": verdict}


def check(bundle, npy_hashes):
    out = []

    def add(name, ok, detail=""):
        out.append({"name": name, "ok": bool(ok), "detail": detail})

    # membership and order: 4 ratios, seeds 0 to 4 in order, 4 conditions each
    for r in RATIOS:
        d = bundle["ratios"][r]
        seeds = [run["seed"] for run in d["runs"]]
        add(f"{r}: ratio field", str(d["ratio"]) == r, str(d["ratio"]))
        add(f"{r}: training size 20000", d["size"] == 20000, str(d["size"]))
        add(f"{r}: seeds 0 to 4 in order", seeds == SEEDS, str(seeds))
        add(f"{r}: conditions", all(sorted(run["results"]) == sorted(CONDITIONS) for run in d["runs"]), "")

    # counts: accuracy is k/8000; 2 * gap^2 * 2000^2 is a sum of two squared integer count differences,
    # and its parity equals the parity of the correct-prediction count
    bad_acc, bad_gap, bad_parity = [], [], []
    for r in RATIOS:
        for run in bundle["ratios"][r]["runs"]:
            for c, v in run["results"].items():
                tag = f"{r}/{run['seed']}/{c}"
                k = v["acc"] * N_TEST
                if abs(k - round(k)) > 1e-6:
                    bad_acc.append(tag)
                s = 2 * v["tpr_gap"] ** 2 * N_CELL ** 2
                if abs(s - round(s)) > 1e-3 or not two_squares(round(s), N_CELL):
                    bad_gap.append(tag)
                elif round(s) % 2 != round(k) % 2:
                    bad_parity.append(tag)
    add("accuracy is an integer count over 8000 test rows (80 values)", not bad_acc, ",".join(bad_acc[:5]))
    add("TPR-gap is the RMS of two integer count differences over 2000-row cells (80 values)", not bad_gap, ",".join(bad_gap[:5]))
    add("TPR-gap count parity equals correct-count parity (80 values)", not bad_parity, ",".join(bad_parity[:5]))

    # identity: every per-seed value equals the value the worker printed in its receipt
    for r in RATIOS:
        printed = {}
        for line in bundle["receipts"][r]["stdout"].splitlines():
            ratio, seed, payload = line.split(" ", 2)
            printed[int(seed)] = (ratio, json.loads(payload))
        ok = [s for s, _ in printed.items()] == SEEDS and all(
            printed[run["seed"]][0] == r and printed[run["seed"]][1] == run["results"] for run in bundle["ratios"][r]["runs"])
        add(f"{r}: values equal the receipt stdout", ok, "")
        add(f"{r}: receipt exit code 0", bundle["receipts"][r]["returncode"] == 0, "")

    # split and hashes: the evaluation slice is rows 10,000 to 19,999, never the development slice
    m = bundle["manifest"]
    add("manifest rows 10000 to 20000", (m["row_start"], m["row_stop"]) == (10000, 20000), "")
    for r in RATIOS:
        rc = bundle["receipts"][r]
        add(f"{r}: worker read the evaluation slice", os.path.abspath(rc["cmd"][2]) == DATA and "rows-0-10000" not in " ".join(rc["cmd"]), rc["cmd"][2])
        for n in FILES:
            want = m["files"][n]["npy_sha256"]
            got = rc["input_sha256"].get(os.path.join(DATA, n + ".npy"))
            add(f"{r}: receipt hash {n} equals manifest", got == want, "")
    for n in FILES:
        add(f"on-disk hash {n} equals manifest", npy_hashes[n] == m["files"][n]["npy_sha256"], npy_hashes[n][:12])

    # recompute the primary endpoint and secondary contrasts, compare with analysis.json
    recomputed = {}
    for r in RATIOS:
        runs = bundle["ratios"][r]["runs"]
        g = {c: [run["results"][c]["tpr_gap"] for run in runs] for c in CONDITIONS}
        a = {c: [run["results"][c]["acc"] for run in runs] for c in CONDITIONS}
        prim = interval([x - y for x, y in zip(g["centred_k1"], g["released_k2"])])
        recomputed[r] = prim
        rep = bundle["analysis"]["ratios"][r]
        rp = rep["primary_centred_k1_minus_released_k2"]
        same = (rp["n"] == prim["n"] and abs(rp["mean"] - prim["mean"]) < 1e-12 and abs(rp["sd"] - prim["sd"]) < 1e-12
                and all(abs(x - y) < 1e-9 for x, y in zip(rp["ci90"], prim["ci90"])))
        add(f"{r}: primary endpoint recomputed equals analysis.json", same, f"mean {prim['mean']:.6f} ci90 [{prim['ci90'][0]:.6f}, {prim['ci90'][1]:.6f}]")
        add(f"{r}: verdict (with 0.015 precision floor) equals analysis.json", rp["verdict"] == prim["verdict"], prim["verdict"])
        for key, (c1, c2) in {"original_minus_released_k2": ("original", "released_k2"),
                              "released_k1_minus_released_k2": ("released_k1", "released_k2")}.items():
            sec = interval([x - y for x, y in zip(g[c1], g[c2])])
            add(f"{r}: {key} mean recomputed", abs(rep[key]["mean"] - sec["mean"]) < 1e-12, f"{sec['mean']:.6f}")
        add(f"{r}: mean gaps recomputed", all(abs(rep["mean_gap"][c] - sum(g[c]) / 5) < 1e-12 for c in CONDITIONS), "")
        add(f"{r}: mean accuracies recomputed", all(abs(rep["mean_acc"][c] - sum(a[c]) / 5) < 1e-12 for c in CONDITIONS), "")
        mech = min(min(min(run["mechanism"]["span_u12_vs_group_means_cos"]), run["mechanism"]["abs_cos_u1_centred_vs_mean_difference"]) for run in runs)
        add(f"{r}: mechanism cosines above 0.999 in 5 of 5 runs", mech > 0.999, f"min {mech:.6f}")
    r8 = bundle["ratios"]["0.8"]["runs"]
    mean8 = {c: sum(run["results"][c]["tpr_gap"] for run in r8) / 5 for c in CONDITIONS}
    add("0.8: centred k1 and released k2 mean gaps below released k1",
        mean8["centred_k1"] < mean8["released_k1"] and mean8["released_k2"] < mean8["released_k1"],
        ", ".join(f"{c} {v:.4f}" for c, v in mean8.items()))
    return out, recomputed


def two_squares(s, bound):
    for a in range(0, bound + 1):
        b2 = s - a * a
        if b2 < 0:
            return False
        b = math.isqrt(b2)
        if b * b == b2 and b <= bound:
            return True
    return False


def corruptions(bundle):
    def reorder(b):
        runs = b["ratios"]["0.8"]["runs"]
        runs[0], runs[1] = runs[1], runs[0]

    def score_change(b):
        b["ratios"]["0.6"]["runs"][2]["results"]["centred_k1"]["tpr_gap"] += 0.001

    def membership_drop(b):
        b["ratios"]["0.7"]["runs"].pop(4)

    def membership_duplicate(b):
        runs = b["ratios"]["0.5"]["runs"]
        runs[4] = copy.deepcopy(runs[3])

    def label_flip(b):
        res = b["ratios"]["0.8"]["runs"][3]["results"]
        res["centred_k1"], res["released_k2"] = res["released_k2"], res["centred_k1"]

    def manifest_hash(b):
        b["manifest"]["files"]["pos_pos"]["npy_sha256"] = "0" * 64

    def dev_slice(b):
        b["receipts"]["0.5"]["cmd"][2] = b["receipts"]["0.5"]["cmd"][2].replace("rows-10000-20000", "rows-0-10000")

    return [("swap two seeds' order", reorder), ("change one TPR-gap by 0.001", score_change),
            ("drop one seed", membership_drop), ("duplicate one seed over another", membership_duplicate),
            ("flip the centred k1 and released k2 labels in one run", label_flip),
            ("change one manifest hash", manifest_hash), ("point one worker at the development slice", dev_slice)]


def main():
    run_name, out_path = sys.argv[1], sys.argv[2]
    run_dir = os.path.join(PKG, "results", "runs", run_name)
    bundle = load(run_dir)
    npy_hashes = {n: sha256(os.path.join(DATA, n + ".npy")) for n in FILES}
    checks, recomputed = check(bundle, npy_hashes)
    tests = []
    for name, fn in corruptions(bundle):
        b = copy.deepcopy(bundle)
        fn(b)
        try:
            bad, _ = check(b, npy_hashes)
            rejected = not all(c["ok"] for c in bad)
        except (KeyError, IndexError, ValueError):
            rejected = True
        tests.append({"name": name, "rejected": rejected})
    inputs = {}
    for f in sorted(os.listdir(run_dir)):
        if f.endswith(".json") or f.endswith(".json.gz"):
            inputs[os.path.relpath(os.path.join(run_dir, f), PKG)] = sha256(os.path.join(run_dir, f))
    inputs[os.path.relpath(os.path.join(DATA, "MANIFEST.json"), PKG)] = sha256(os.path.join(DATA, "MANIFEST.json"))
    record = {
        "validator": "validate/validate_eval.py",
        "run": f"results/runs/{run_name}",
        "inputs": inputs,
        "passed": all(c["ok"] for c in checks) and all(t["rejected"] for t in tests),
        "checks": checks,
        "corruption_tests": tests,
        "recomputed": {"primary_endpoint": {r: {k: v for k, v in p.items()} for r, p in recomputed.items()}},
        "not_checked": ["per-example predictions (not saved by the run), so TPR-gap and accuracy are checked by count identities, not recomputed from predictions",
                        "the in-slice split (training rows 10,000 to 17,999, test rows 18,000 to 19,999): row indices are not saved; the 8,000 and 2,000 denominators are consistent with it"],
    }
    with open(out_path, "x") as f:
        json.dump(record, f, indent=1)
    print(json.dumps({"passed": record["passed"], "failed_checks": [c["name"] for c in checks if not c["ok"]],
                      "corruption_tests": tests}, indent=1))


if __name__ == "__main__":
    main()
