"""One ratio of the sealed evaluation: 5 encoder seeds, four conditions each. Called by run_eval.py.

Usage: python scripts/eval_worker.py <data_dir> <ratio> <out_json>
"""
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import salcheck as sc  # noqa: E402

SEEDS = [0, 1, 2, 3, 4]
SIZE = 20000
TRAIN_ROWS = (0, 8000)   # file-relative rows 10,000 to 17,999 of the released arrays
TEST_ROWS = (8000, 10000)  # rows 18,000 to 19,999


def main():
    data_dir, ratio, out_path = sys.argv[1], float(sys.argv[2]), sys.argv[3]
    arrays = sc.load_rows(data_dir)
    for a in arrays.values():
        if a.shape != (10000, 2304) or not np.isfinite(a).all():
            raise SystemExit("evaluation slice has the wrong shape or non-finite values")
    xte = np.concatenate([arrays[n][TEST_ROWS[0]:TEST_ROWS[1]] for n in sc.NAMES])
    yte = np.repeat([sc.MAIN[n] for n in sc.NAMES], 2000)
    ypte = np.repeat([sc.PROT[n] for n in sc.NAMES], 2000)
    runs = []
    for seed in SEEDS:
        t0 = time.time()
        xtr, ytr, yptr = sc.assemble(arrays, {n: TRAIN_ROWS for n in sc.NAMES}, SIZE, ratio, seed=seed)
        mlp = sc.train_encoder(xtr, ytr, seed=seed)
        htr, hte = sc.hidden(mlp, xtr), sc.hidden(mlp, xte)
        if not (np.isfinite(htr).all() and np.isfinite(hte).all()):
            raise SystemExit(f"non-finite hidden states at seed {seed}")
        res, extra = sc.run_condition_set(htr, ytr, yptr, hte, yte, ypte)
        boot = sc.bootstrap_gap_diff(yte, ypte, res["centred_k1"]["pred"], res["released_k2"]["pred"], 1000, seed)
        runs.append({
            "seed": seed, "mlp_epochs": int(mlp.n_iter_), "seconds": round(time.time() - t0, 1),
            "results": {k: {"acc": v["acc"], "tpr_gap": v["tpr_gap"]} for k, v in res.items()},
            "singular_values_released": extra["singular_values_released"][:2],
            "singular_values_centred": extra["singular_values_centred"],
            "mechanism": extra["mechanism"],
            "boot_sd_centred_k1_minus_released_k2": float(boot.std(ddof=1)),
        })
        print(ratio, seed, json.dumps(runs[-1]["results"]), flush=True)
    with open(out_path, "x") as f:
        json.dump({"ratio": ratio, "size": SIZE, "runs": runs}, f, indent=1)


if __name__ == "__main__":
    main()
