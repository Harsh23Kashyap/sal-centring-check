# Protocol: is SAL's k = 2 gain the exact removal of the group mean difference?

## Status at registration

UNRUN; locally frozen on 2026-12-05 by `prt seal`. Before the seal only the development slice (rows 0 to 9,999 of each released file) was read; see results/exposure-ledger.md.

## Question

On the Table 2 setting of Shao, Ziser and Cohen (EACL 2023), does centred SAL with k = 1, which projects out exactly the group mean difference of the hidden states, give the same TPR-gap as the released uncentred SAL with k = 2?

## Hypothesis

The released code builds A = H^T [p, 1 - p] / n without centring. Its top two left singular vectors span the two group means, so k = 2 removes the mean difference exactly; k = 1 removes it only approximately. Centred SAL has rank 1 for a binary attribute and its single direction is the mean difference. Prediction: at every ratio, the TPR-gap of centred k = 1 minus that of released k = 2 lies within plus or minus 0.03, and both are below released k = 1 at ratio 0.8.

## Data

Released DeepMoji encodings of TwitterAAE (https://storage.googleapis.com/ai2i/nullspace/deepmoji/), four float32 arrays of 2,304 columns. The evaluation reads rows 10,000 to 19,999 of each file, fetched by byte range (scripts/fetch_slice.py) and hashed into the slice MANIFEST.json and a receipt. Labels follow the released notebook: the first name token is sentiment, the second is group.

## Evaluation cohort

Fixed now. Training pool: rows 10,000 to 17,999 of each file. Test set: rows 18,000 to 19,999 of each file, 2,000 per file, 8,000 in total, balanced for sentiment and group. Training size 20,000 per ratio, balanced for sentiment, with the group share set by the ratio (at ratio 0.8 the full 8,000-row pool of each majority file). Ratios 0.5, 0.6, 0.7, 0.8. Encoder seeds 0 to 4; the seed also draws the training sample. The development slice (rows 0 to 9,999) is not reused.

Smallest cohort that clears the precision floor: on the development slice, with 8,000 test rows, the paired bootstrap standard deviation of the primary difference was 0.0007 at ratio 0.5 and 0.0031 at ratio 0.8, far inside the 0.015 half-width floor below, so the test set is kept at the development size rather than enlarged.

## Methods

Per ratio and seed: train the encoder (scikit-learn MLPClassifier, 2,304 to 300 tanh to 2, Adam, batch 64, at most 20 epochs, patience 5); take the tanh hidden states of training and test rows; compute the released SAL basis and the centred SAL basis on the training hidden states; for each condition project both sets with U~ U~^T, fit LinearSVC(C=0.1, class_weight balanced, dual False) on the training set and score the test set. Conditions: original (no projection), released k = 1, released k = 2, centred k = 1. Code: src/salcheck.py, scripts/eval_worker.py, scripts/run_eval.py, scripts/analyse.py.

Mechanism check (one, per run): the smallest cosine of the principal angles between the released top two directions and the span of the two group means, and the absolute cosine between the centred direction and the mean difference. Both must exceed 0.999 for the mechanism to be read as present.

## Control

Released SAL with k = 2, the setting the paper reports as its best SAL result, run on the same hidden states, training rows and classifier as the centred condition. The original representation and released k = 1 are reference conditions.

## Primary endpoint

Per ratio, the mean over 5 seeds of TPR-gap(centred k = 1) minus TPR-gap(released k = 2). Numerical target: the 90 percent confidence interval lies inside plus or minus 0.03.

## Analysis plan

- Independent unit: the encoder seed (with its training sample); 5 units per ratio. Conditions are paired within a seed (same hidden states, same test rows).
- Method: two one-sided tests via the 90 percent t interval over the 5 paired differences (4 degrees of freedom). Equivalent if the interval lies inside plus or minus 0.03; different if it lies wholly outside that band; inconclusive otherwise. Ratios are reported separately; the hypothesis holds if all 4 ratios are equivalent.
- Minimum detectable effect and sample size: the equivalence margin 0.03 is the smallest difference that matters (Table 2 reports gaps to two decimals; 0.03 is the reported k = 2 gain at ratio 0.5). Precision floor: 90 percent half-width at most 0.015. On the development slice the per-run test-sampling spread was at most 0.0031; seed spread is not known yet. With 5 seeds the half-width is 2.13 times the seed standard deviation over the square root of 5, so the floor holds if that standard deviation is at most 0.016.
- Discriminating power (development slice, seed 0): the design shows the paper's ordering at ratio 0.8 (original 0.433, released k = 1 0.394, released k = 2 0.257) and the original minus released k = 2 difference of 0.174 has a bootstrap standard deviation of 0.013, so the ordering is resolved at this cohort size. At ratio 0.5 that difference is 0.014 with standard deviation 0.0036.
- Discordant-pair floor: not applicable (the endpoint is a difference of rates on a shared test set, not a paired binary outcome per example).
- Secondary tests are descriptive only.

## Secondary measures

- Sentiment accuracy of every condition, and the accuracy change of centred k = 1 versus released k = 2.
- Released k = 1 minus released k = 2 TPR-gap per ratio (does the paper's contrast replicate across seeds).
- Original minus released k = 2 TPR-gap per ratio.
- First two singular values of each SAL matrix and the mechanism cosines.
- Per-run bootstrap standard deviation of the primary difference.

## Costs

Estimated from the development run: about 8 seconds per ratio and seed, 20 runs, plus a 352 MB fetch (85 seconds for the development slice). Under 5 minutes in total, CPU only. Extra cache use: 352 MB.

## Rerun tolerance

A clean rerun with the same seeds on the same machine must reproduce every TPR-gap and accuracy within 0.005 and the same verdict per ratio. scikit-learn and BLAS threading may change the last digits; a larger difference is reported as a rerun discrepancy.

## Failure handling

- Seal mismatch, an existing run directory, a wrong slice manifest or non-finite hidden states stop the runner before any result is written.
- A failed ratio keeps its receipt and stops the run; the fix goes in AMENDMENT-1.md and a new run directory, and the failed directory is kept.
- If the byte-range fetch fails, the run is reported as unrun with the exact command, never replaced by development rows.
- If the precision floor is missed (half-width over 0.015), the verdict for that ratio is inconclusive, not equivalent.

## Validation scope

Validated by unit tests on synthetic data (rank and direction of both SAL forms, projection, the TPR-gap formula, sampling counts and ranges, the equivalence rule, and the runner's seal refusal). Not validated: agreement with the allennlp encoder upstream, the 100,000-row training size, the INLP comparison, other datasets, and any stronger (nonlinear) adversary.

## Unrun

- The evaluation: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_eval.py eval-1`
- The analysis: `./environment/.venv/bin/python ./scripts/analyse.py ./results/runs/eval-1`
- The clean rerun (same commands with run name eval-rerun-1).
- A literature search for prior reports of the centring effect.
