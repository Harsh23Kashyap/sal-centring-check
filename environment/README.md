# Environment

Fresh machine setup (macOS or Linux, uv installed):

```
cd environment
uv sync --frozen
.venv/bin/python -m pytest -q ../tests
```

`uv sync --frozen` installs exactly the versions in uv.lock (Python 3.12, numpy 2.2.6, scipy 1.15.3, scikit-learn 1.6.1, pytest 8.3.5).

Data: the scripts fetch row slices of the four released DeepMoji arrays from https://storage.googleapis.com/ai2i/nullspace/deepmoji/ by HTTP byte range into `../../../cache/datasets/deepmoji-twitteraae-inlp/` (relative to the package). Each slice directory gets a MANIFEST.json with the source shape, row range and sha256 of the raw bytes and of the saved npy. Development slice hashes are listed in FEASIBILITY.md.

Run order: `python scripts/dev_baseline.py` (before the seal, already run), then the sealed `python scripts/run_eval.py <run_name>` and `python scripts/analyse.py results/runs/<run_name>`. Heavy runs go through the toolkit's `prt heavy` queue.
