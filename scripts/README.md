# scripts

- `fetch_slice.py <out_dir> <start> <stop>`: fetches rows of the four released DeepMoji arrays by HTTP byte range and writes a MANIFEST.json with sha256 values.
- `dev_baseline.py`: the development-slice baseline, run before the seal.
- `run_eval.py <run_name>`: the sealed evaluation (4 ratios, 5 seeds); calls `eval_worker.py` per ratio and fetches rows 10,000 to 19,999 if missing.
- `analyse.py results/runs/<run_name>`: the pre-registered analysis.

Run them with `../environment/.venv/bin/python`. The eval-1 run took about 4.5 minutes here, including a 74-second fetch; on the shared laptop it goes through the toolkit's heavy queue.
