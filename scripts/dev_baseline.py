"""Development-slice baseline and discriminating-power check (before the seal).

Usage: python scripts/dev_baseline.py <data_dir> <out_json>
"""
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import salcheck as sc  # noqa: E402

TRAIN = {n: (0, 8000) for n in sc.NAMES}


def main():
    data_dir, out_path = sys.argv[1], sys.argv[2]
    arrays = sc.load_rows(data_dir)
    xte = np.concatenate([arrays[n][8000:10000] for n in sc.NAMES])
    yte = np.repeat([sc.MAIN[n] for n in sc.NAMES], 2000)
    ypte = np.repeat([sc.PROT[n] for n in sc.NAMES], 2000)
    record = {"train_rows": TRAIN, "test_rows": [8000, 10000], "size": 20000, "seed": 0, "ratios": {}}
    for ratio in (0.5, 0.8):
        t0 = time.time()
        xtr, ytr, yptr = sc.assemble(arrays, TRAIN, 20000, ratio, seed=0)
        mlp = sc.train_encoder(xtr, ytr, seed=0)
        t_mlp = time.time() - t0
        htr, hte = sc.hidden(mlp, xtr), sc.hidden(mlp, xte)
        res, extra = sc.run_condition_set(htr, ytr, yptr, hte, yte, ypte)
        boot = sc.bootstrap_gap_diff(yte, ypte, res["centred_k1"]["pred"], res["released_k2"]["pred"], 500, 0)
        boot_k2 = sc.bootstrap_gap_diff(yte, ypte, res["original"]["pred"], res["released_k2"]["pred"], 500, 1)
        record["ratios"][str(ratio)] = {
            "mlp_epochs": int(mlp.n_iter_), "mlp_seconds": round(t_mlp, 1), "total_seconds": round(time.time() - t0, 1),
            "results": {k: {"acc": v["acc"], "tpr_gap": v["tpr_gap"]} for k, v in res.items()},
            "extra": extra | {"singular_values_released": extra["singular_values_released"][:2]},
            "boot_centred_k1_minus_released_k2": {"mean": float(boot.mean()), "sd": float(boot.std(ddof=1)),
                                                   "q025": float(np.quantile(boot, 0.025)), "q975": float(np.quantile(boot, 0.975))},
            "boot_original_minus_released_k2": {"mean": float(boot_k2.mean()), "sd": float(boot_k2.std(ddof=1))},
        }
        print(ratio, json.dumps(record["ratios"][str(ratio)]["results"]), flush=True)
    with open(out_path, "x") as f:
        json.dump(record, f, indent=1)


if __name__ == "__main__":
    main()
