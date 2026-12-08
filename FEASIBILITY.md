# Feasibility

Checked 2026-12-05.

## Tools

- Python 3.12.13 (uv managed), uv 0.11.31.
- numpy 2.2.6, scipy 1.15.3, scikit-learn 1.6.1, pytest 8.3.5, pinned in environment/pyproject.toml and locked in environment/uv.lock.
- Install commands used: `cd environment && UV_CACHE_DIR=<repo>/cache/uv uv lock && UV_CACHE_DIR=<repo>/cache/uv uv sync --frozen`.
- No allennlp, no PyTorch, no GPU. No pickle is loaded anywhere: the npy slices are parsed from their header and saved with allow_pickle=False.

## Inputs

Released DeepMoji arrays (https://storage.googleapis.com/ai2i/nullspace/deepmoji/), float32, 2,304 columns; neg_neg and pos_neg have 44,000 rows, neg_pos and pos_pos 43,999. Only row slices are fetched, by HTTP byte range (scripts/fetch_slice.py), into the shared cache.

Development slice, rows 0 to 9,999 of each file (cache/datasets/deepmoji-twitteraae-inlp/rows-0-10000, 352 MB, fetched in 85 seconds), npy sha256:

| File | sha256 |
|---|---|
| neg_neg | fdf195d97653d97d2e38a085877de08f97be8187763338f3d0c73af1e05aec46 |
| neg_pos | f6aa235812422db10918c4a46012f501b5e33b517b73697dc79d53995e3a75d0 |
| pos_neg | 8b7b1f60a99cb40612edf6631d36df01644a5b10e8c534cb10c322fc42e22782 |
| pos_pos | 387e06a4b7f576df1e6a20ca375de9027f758076fa074712b72451246c1edda3 |

Evaluation slice, rows 10,000 to 19,999 of each file: not fetched yet. The sealed runner fetches it first and records the hashes in its MANIFEST.json and a receipt.

## Preflight

- 7 of 7 unit tests pass (tests/test_salcheck.py).
- Development baseline: 2 ratios, under 8 seconds each (BASELINE_FIDELITY.md).
- Estimated evaluation cost from that timing: 4 ratios times 5 seeds at about 8 seconds, plus a 352 MB fetch, under 5 minutes total. This is an estimate, not a measurement.
- Disk: the shared cache was 19 GB before this stage, above its 18 GB cap; this stage added 352 MB and the evaluation adds another 352 MB. The full 1.62 GB arrays are not downloaded.
