"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
RATIOS = ("0.5", "0.6", "0.7", "0.8")
METHODS = ("original", "released_k1", "released_k2", "centred_k1")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def load(rel):
    return json.load(open(os.path.join(PKG, rel)))


def f3(x):
    return f"{x:.3f}"


def f4(x):
    return f"{x:.4f}"


def project(analysis, validation, rerun):
    """The fields the page shows, as the strings it shows them. Shared with check_projection.py."""
    primary = validation["recomputed"]["primary_endpoint"]
    ratios = []
    for r in RATIOS:
        p = primary[r]
        ratios.append({
            "ratio": r,
            "primary": {"mean": f4(p["mean"]), "lo": f4(p["ci90"][0]), "hi": f4(p["ci90"][1]),
                        "half": f4(p["half_width"]), "verdict": p["verdict"],
                        "mean_num": p["mean"], "lo_num": p["ci90"][0], "hi_num": p["ci90"][1]},
            "gaps": {m: f3(analysis["ratios"][r]["mean_gap"][m]) for m in METHODS},
        })
    acc = analysis["ratios"]["0.8"]["mean_acc"]
    return {
        "ratios": ratios,
        "band": "0.03", "floor": "0.015", "seeds": "5", "test_rows": "8,000", "level": "90",
        "acc_08": {"centred_k1": f3(acc["centred_k1"]), "released_k2": f3(acc["released_k2"])},
        "paper_08": {"original": "0.40", "released_k1": "0.36", "released_k2": "0.18"},
        "checks": {"validator_passed": str(sum(1 for c in validation["checks"] if c.get("ok", c.get("passed")))),
                   "corruptions": str(len(validation["corruption_tests"])),
                   "rerun_values": str(len(rerun["compared"]) - len(RATIOS)),
                   "rerun_max_diff": str(int(rerun["max_abs_difference"])) if rerun["max_abs_difference"] == 0 else str(rerun["max_abs_difference"])},
    }


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = load(os.path.join("results", name))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = load("claims.json")["claims"]
    data = {"schema": 1, "package_version": "1.0.0", "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims]}
    data.update(project(load("results/runs/eval-1/analysis.json"), load("results/eval-1-validation.json"), load("results/rerun.json")))
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
