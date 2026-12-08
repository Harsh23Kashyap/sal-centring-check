"""Check a bench note exported from the page against the site data and claims.json. Exit 0 only if every field matches.

Usage, from the package folder: python3 website/tools/check_export.py <note.json>
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.abspath(os.path.join(HERE, "..", ".."))


def main(path):
    note = json.load(open(path))
    data_path = os.path.join(HERE, "..", "dist", "data.json")
    if not os.path.exists(data_path):
        data_path = os.path.join(HERE, "..", "public", "data.json")
    data = json.load(open(data_path))
    claim_ids = {c["id"] for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("site data does not match its own hash")
    if note.get("kind") != "sal-centring-bench-note" or note.get("schema") != 1:
        problems.append("not a bench note")
    if note.get("data_sha256") != data["data_sha256"]:
        problems.append("data_sha256 differs from the site data")
    if note.get("package_version") != data["package_version"]:
        problems.append("package_version differs")
    ids = note.get("claim_ids") or []
    if not ids or any(i not in claim_ids for i in ids):
        problems.append(f"claim ids {ids} are not all in claims.json")
    row = next((r for r in data["ratios"] if r["ratio"] == note.get("ratio")), None)
    if row is None:
        problems.append(f"ratio {note.get('ratio')} is not in the data")
    else:
        want = {k: row["primary"][k] for k in ("mean", "lo", "hi", "half", "verdict")}
        if note.get("primary") != want:
            problems.append("primary values differ from the data")
        if note.get("gaps") != row["gaps"]:
            problems.append("mean gaps differ from the data")
        band = float(data["band"])
        inside = -band < float(want["lo"]) and float(want["hi"]) < band
        if (want["verdict"] == "equivalent") != inside:
            problems.append("verdict does not follow from the interval and the band")
    if note.get("band") != data["band"]:
        problems.append("band differs")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else f"PASS (ratio {note.get('ratio')}, claims {', '.join(ids)})")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
