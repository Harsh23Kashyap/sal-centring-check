# Baseline fidelity

Written on 2026-12-05 before the baseline ran. The Verdict section was added after the run.

## Reported

Table 2 of Shao, Ziser and Cohen (EACL 2023, page 6): fair sentiment classification on DeepMoji encodings of TwitterAAE, last hidden layer (300 units) of an MLP, LinearSVC after removal. Values are sentiment accuracy and TPR-gap.

| Ratio | Orig. acc | SAL k=1 acc | SAL k=2 acc | Orig. gap | SAL k=1 gap | SAL k=2 gap |
|---|---|---|---|---|---|---|
| 0.5 | 0.76 | 0.76 | 0.76 | 0.14 | 0.14 | 0.11 |
| 0.8 | 0.72 | 0.72 | 0.72 | 0.40 | 0.36 | 0.18 |

The authors release code but no trained models, hidden states or result logs, so there is no released output to replay. This baseline is a fresh small run on a development slice. Single runs are reported, with no seed variance.

## Ours

- Data: rows 0 to 9,999 of each of the four released npy files, fetched by HTTP byte range (scripts/fetch_slice.py). Rows 0 to 7,999 of each file form the training pool and rows 8,000 to 9,999 the development test set (2,000 per file, 8,000 total, balanced for sentiment and group). Rows 10,000 and above are never read before the seal.
- Training size 20,000 per ratio (the paper states both 10K and 100K; the notebook uses 100,000). At ratio 0.8 this takes 8,000 rows from each majority file, the full pool.
- Encoder: scikit-learn MLPClassifier, 2,304 to 300 tanh to 2, Adam, batch 64, at most 20 epochs, early stopping with patience 5 on a 10 percent internal split, seed 0. Upstream uses allennlp with the same shape; optimiser defaults differ.
- SAL as in the released notebook: A = H^T [p, 1 - p] / n with no centring, full U from numpy SVD, project with U~ U~^T. LinearSVC(C=0.1, class_weight balanced, dual False). TPR-gap as in the notebook: root mean square over the two classes of the per-group accuracy difference.
- Ratios 0.5 and 0.8 only, to fit the time box. Upstream shuffles without a seed; we seed every draw.

## Tolerance

Set before running. The baseline passes if all of these hold at both ratios:

1. Original accuracy within 0.03 of the reported value.
2. Original TPR-gap within 0.08 of the reported value.
3. SAL k=2 accuracy at most 0.02 below original accuracy.
4. At ratio 0.8 the reported ordering holds: original gap at least SAL k=1 gap, and SAL k=2 gap at most 0.6 times the original gap (reported ratio 0.18 / 0.40 = 0.45).

If 1 or 2 fails but 3 and 4 hold, the ordering is reproduced and the levels are not; the extension may still run, with the level gap stated next to every result.

## Verdict

Run on 2026-12-05 (actual local execution, development slice only, seed 0): results/dev-baseline.json, log results/dev-baseline.log. Each ratio took under 8 seconds of wall time, encoder training 5 seconds.

| Ratio | Orig. acc | SAL k=1 acc | SAL k=2 acc | Orig. gap | SAL k=1 gap | SAL k=2 gap |
|---|---|---|---|---|---|---|
| 0.5 | 0.756 | 0.756 | 0.753 | 0.190 | 0.190 | 0.176 |
| 0.8 | 0.714 | 0.713 | 0.713 | 0.433 | 0.394 | 0.257 |

Against the tolerance: (1) original accuracy is 0.004 and 0.007 below the reported values, pass; (2) original TPR-gap is 0.050 above at ratio 0.5 and 0.033 above at ratio 0.8, pass; (3) SAL k=2 accuracy is 0.003 and 0.000 below original, pass; (4) at ratio 0.8 the original gap 0.433 is at least the SAL k=1 gap 0.394, and the SAL k=2 gap 0.257 is 0.595 times the original, under the 0.6 bound, pass. Verdict: within tolerance. The ordering is reproduced; SAL k=2 removes less of the gap here (40 percent at ratio 0.8) than in Table 2 (55 percent).

Deviations found during the run: the sample counts used upstream's int(), which drops one row per minority file at ratio 0.8 (19,998 training rows, not 20,000); the sealed code uses round(). numpy on this machine prints matmul overflow warnings even for clean random float32 data (checked), so they are a BLAS flag artefact; the sealed worker checks that every hidden state is finite.
