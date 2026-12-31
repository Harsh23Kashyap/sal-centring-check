# Centring check for spectral attribute removal (SAL)

[Open the interactive study](https://harsh23kashyap.github.io/sal-centring-check/)

An independent study of Shao, Ziser and Cohen, "Gold Doesn't Always Glitter: Spectral Removal of Linear and Nonlinear Guarded Attribute Information" (EACL 2023, arXiv 2203.07893). Not affiliated with or endorsed by its authors. Built by Harsh Kashyap.

## Question

The released notebook for the paper's Table 2 (fair sentiment on DeepMoji encodings of TwitterAAE) builds the SAL matrix without centring the data. Does centred SAL with k = 1, which removes exactly the group mean difference, give the same TPR-gap as the released SAL with k = 2?

## Finding

Yes, on this cohort. At 4 of 4 protected-attribute ratios (0.5, 0.6, 0.7, 0.8) the 90 percent interval of TPR-gap(centred k = 1) minus TPR-gap(released k = 2) lies inside the pre-registered plus or minus 0.03 band. Each ratio has 5 encoder seeds and 8,000 test rows. Half-widths run from 0.0005 to 0.0031.

The control is released SAL with k = 2, the paper's best SAL setting, on the same hidden states, rows and classifier. At ratio 0.8 the mean TPR-gap is 0.413 with no removal, 0.277 for released k = 1, 0.141 for the control and 0.140 for centred k = 1. Sentiment accuracy of centred k = 1 and the control differs by at most 0.0014 at any ratio.

Main limit: one dataset, one binary attribute, a scikit-learn reimplementation of the encoder and 20,000 training rows rather than the notebook's 100,000. Our levels differ from Table 2 for that reason (paper at ratio 0.8: 0.40, 0.36, 0.18). Released k = 1 is unstable across seeds at ratios 0.7 and 0.8, and this study does not explain why. FINDINGS.md and CLAIMS.md have the full numbers.

## What was done

- Reproduced (approximately, setup differs): the Table 2 comparison of original, SAL k = 1 and SAL k = 2 at 4 ratios. See BASELINE_FIDELITY.md.
- Extended and measured: the centred k = 1 condition, under a sealed protocol (PROTOCOL.md, results/freeze.json).
- Checked: an independent validator (validate/validate_eval.py) passes 81 of 81 checks and rejects 7 of 7 planted corruptions; a clean rerun matched 160 of 160 values with a maximum absolute difference of 0.
- Built: a small website where a reader picks a ratio, reads the four conditions and the verdict against the band, and exports a note that a checker verifies.

## Evidence labels

- Evaluation eval-1 and both reruns: actual local execution, clean rerun.
- Validator: separately implemented local validation.
- Protocol and code: locally frozen.
- Website: locally QA checked (39 of 39 checks), awaiting deployment.
- Literature search for prior reports of the centring effect, the 100,000-row setup and the allennlp encoder: unrun.

## Install and run

Requires uv and Python 3.12.

```
cd environment && uv sync --frozen && cd ..
environment/.venv/bin/python -m pytest -q tests
```

The data is fetched as byte-range row slices of the released DeepMoji arrays into a shared `cache/` folder two levels above this package (see environment/README.md). The evaluation, analysis, validator and rerun comparison:

```
environment/.venv/bin/python scripts/run_eval.py <run_name>
environment/.venv/bin/python scripts/analyse.py results/runs/<run_name>
python3 validate/validate_eval.py <run_name> <out_json>
python3 validate/compare_rerun.py eval-1 <run_name> <out_json> <command text>
```

Site:

```
cd website
npm ci
npm run build
npm run check
npm run preview
```

`SITE_BASE` sets the base path (default `./`).

## Licenses and credits

Our code is MIT (LICENSE). Data and upstream code sources are in DATA_AND_LICENSES.md and THIRD_PARTY_NOTICES.md.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
