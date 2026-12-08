# Data and licenses

## Data

- DeepMoji encodings of TwitterAAE, released with INLP (Ravfogel et al., 2020) at https://storage.googleapis.com/ai2i/nullspace/deepmoji/ (files neg_neg, neg_pos, pos_neg, pos_pos, about 1.62 GB in total). Only row slices were fetched by HTTP byte range: rows 0 to 9,999 (development) and 10,000 to 19,999 (evaluation), 352 MB each. They live in the shared cache outside this package; each slice has a MANIFEST.json with source shape, row range and sha256 values, and FEASIBILITY.md lists the development hashes. No licence was found for the vectors themselves; the INLP repository is MIT. The data is not redistributed here.
- The paper's Table 2 values are quoted from the arXiv version (2203.07893 v4) for comparison only.

## Code

- Our code (src/, scripts/, validate/, tests/, website/): MIT, see LICENSE.
- SAL, https://github.com/jasonshaoshun/SAL at 91f5a5c, MIT. Used as the method reference; no upstream file is copied into public files.
- Python dependencies pinned in environment/uv.lock (numpy, scipy, scikit-learn, pytest) and npm development dependencies (Vite, TypeScript) keep their own licences and are installed, not shipped.

## Results

results/ holds our run outputs, receipts and validation records. They may be shared under the same MIT licence.
