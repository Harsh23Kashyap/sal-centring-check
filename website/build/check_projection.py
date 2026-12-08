"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from project_data import PKG, load, project  # noqa: E402

DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def strings(node):
    if isinstance(node, dict):
        for k, v in node.items():
            if not k.endswith("_num") and k != "verdict":
                yield from strings(v)
    elif isinstance(node, list):
        for v in node:
            yield from strings(v)
    elif isinstance(node, str):
        yield node


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in load("claims.json")["claims"]}
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    expected = project(load("results/runs/eval-1/analysis.json"), load("results/eval-1-validation.json"), load("results/rerun.json"))
    for key, value in expected.items():
        if data.get(key) != value:
            problems.append(f"field {key} differs from results/")
    shown = {v for c in claims.values() for v in c["display_values"]}
    for s in strings(expected):
        if s not in shown:
            problems.append(f"value {s} is not a display value in claims.json")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the data")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
