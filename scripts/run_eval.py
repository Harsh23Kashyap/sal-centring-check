"""Sealed evaluation runner. Checks the seal, refuses to reuse a run directory, keeps one receipt per call.

Usage: python scripts/run_eval.py <run_name>
"""
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ROOT = os.path.abspath(os.path.join(PKG, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "toolkit"))
from prt import integrity  # noqa: E402

DATA = os.path.join(ROOT, "cache", "datasets", "deepmoji-twitteraae-inlp", "rows-10000-20000")
PY = os.path.join(PKG, "environment", ".venv", "bin", "python")
RATIOS = ["0.5", "0.6", "0.7", "0.8"]


def main():
    changed = integrity.check_seal(PKG)
    if changed:
        raise SystemExit(f"seal check failed: {changed}")
    run_dir = os.path.join(PKG, "results", "runs", sys.argv[1])
    os.makedirs(run_dir)  # raises if the run directory already exists
    progress = os.path.join(run_dir, "progress.jsonl")
    if not os.path.exists(os.path.join(DATA, "MANIFEST.json")):
        rec = integrity.run_with_receipt(
            [PY, os.path.join(PKG, "scripts", "fetch_slice.py"), DATA, "10000", "20000"],
            os.path.join(run_dir, "receipt-fetch.json.gz"), timeout=1800)
        integrity.append_progress(progress, {"step": "fetch", "returncode": rec["returncode"], "seconds": rec["seconds"]})
        if rec["returncode"] != 0:
            raise SystemExit("fetch failed; see receipt")
    with open(os.path.join(DATA, "MANIFEST.json")) as f:
        manifest = json.load(f)
    if (manifest["row_start"], manifest["row_stop"]) != (10000, 20000):
        raise SystemExit("evaluation slice manifest has the wrong rows")
    for ratio in RATIOS:
        out = os.path.join(run_dir, f"ratio-{ratio}.json")
        rec = integrity.run_with_receipt(
            [PY, os.path.join(PKG, "scripts", "eval_worker.py"), DATA, ratio, out],
            os.path.join(run_dir, f"receipt-ratio-{ratio}.json.gz"), timeout=1800,
            inputs=[os.path.join(DATA, n + ".npy") for n in ("neg_neg", "neg_pos", "pos_neg", "pos_pos")])
        integrity.append_progress(progress, {"step": f"ratio {ratio}", "returncode": rec["returncode"], "seconds": rec["seconds"]})
        if rec["returncode"] != 0:
            raise SystemExit(f"ratio {ratio} failed; see receipt")
    with integrity.open_new(os.path.join(run_dir, "DONE")) as f:
        f.write("ok\n")


if __name__ == "__main__":
    main()
