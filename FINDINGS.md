# Findings

Paper: Shao, Ziser and Cohen, "Gold Doesn't Always Glitter: Spectral Removal of Linear and Nonlinear Guarded Attribute Information" (EACL 2023), Table 2 (fair sentiment on DeepMoji encodings of TwitterAAE). Code: github.com/jasonshaoshun/SAL at commit 91f5a5c (MIT).

Question: the released notebook builds the SAL matrix without centring. Does centred SAL with k = 1, which removes exactly the group mean difference, give the same TPR-gap as the released SAL with k = 2?

## Primary result

Yes, on this cohort. At all 4 of 4 ratios the 90 percent interval of TPR-gap(centred k = 1) minus TPR-gap(released k = 2) lies inside the pre-registered plus or minus 0.03 band. Each ratio has 5 encoder seeds and a test set of 8,000 rows.

| Ratio | Mean difference | 90 percent interval | Half-width | Verdict |
|---|---|---|---|---|
| 0.5 | 0.0005 | -0.0008 to 0.0019 | 0.0014 | equivalent |
| 0.6 | 0.0008 | 0.0004 to 0.0013 | 0.0005 | equivalent |
| 0.7 | -0.0001 | -0.0019 to 0.0017 | 0.0018 | equivalent |
| 0.8 | -0.0018 | -0.0049 to 0.0013 | 0.0031 | equivalent |

Every half-width is inside the 0.015 precision floor, so no ratio falls to inconclusive. Sentiment accuracy of centred k = 1 and released k = 2 differs by at most 0.0014 at any ratio (largest at 0.8: 0.712 against 0.711).

## Control beside it

The control is released SAL with k = 2, the paper's best SAL setting, run on the same hidden states, training rows and classifier. Mean TPR-gap over 5 seeds:

| Ratio | Original | Released k = 1 | Released k = 2 (control) | Centred k = 1 |
|---|---|---|---|---|
| 0.5 | 0.147 | 0.147 | 0.115 | 0.116 |
| 0.6 | 0.243 | 0.240 | 0.050 | 0.051 |
| 0.7 | 0.321 | 0.214 | 0.053 | 0.053 |
| 0.8 | 0.413 | 0.277 | 0.141 | 0.140 |

At ratio 0.8 both centred k = 1 and released k = 2 sit below released k = 1, as predicted. The mechanism check passed in 20 of 20 runs: the released top two directions span the two group means (smallest cosine above 0.9999) and the centred direction is the mean difference (cosine above 0.9999). The centred matrix has rank 1: its second singular value is at numerical zero (4.1e-16 in seed 0 at ratio 0.8).

Our levels differ from Table 2 because the setup differs (scikit-learn MLP, 20,000 training rows, a 10,000-row slice of each released file). At ratio 0.8 the paper reports gaps of 0.40 (original), 0.36 (k = 1) and 0.18 (k = 2); we get 0.413, 0.277 and 0.141.

## What failed or did not fit

- Released k = 1 is unstable across seeds at ratios 0.7 and 0.8 (standard deviation of its gap minus the control's: 0.120 and 0.147). In seed 0 at ratio 0.8 it reaches a gap of 0.037, well below both the control (0.148) and centred k = 1 (0.144), although its direction has cosine 0.99997 with the mean difference. This run does not explain that seed. One untested guess is that the small overall-mean component in that direction interacts with the classifier's regularised intercept.
- The original minus released k = 2 contrast at ratio 0.5 is inconclusive against the 0.03 band (0.032, interval 0.026 to 0.038). That is a secondary, descriptive measure.

## Checks

- Independent validator (validate/validate_eval.py, which imports none of the run code): 81 of 81 checks pass. It rejects 7 of 7 planted corruptions.
- Clean rerun: eval-rerun-2 matched eval-1 on 160 of 160 TPR-gap and accuracy values, with a maximum absolute difference of 0, and gave the same verdict at 4 of 4 ratios.

## Limits

- One dataset (DeepMoji TwitterAAE), one binary attribute, a linear probe only. Biasbios, GloVe, INLP and the nonlinear adversaries were not run.
- The encoder is a scikit-learn reimplementation, not the upstream allennlp model, and training uses 20,000 rows, not the notebook's 100,000.
- The runs keep no per-example predictions and no train/test row indices, so the validator checks summary values and count identities, not individual predictions.
- With 5 seeds per ratio, the seed is the unit.

## Unrun

- A literature search for prior reports that SAL's k = 2 gain comes from not centring. Closest known related method: LEACE. Novelty is not established.
- The 100,000-row training size and the upstream allennlp encoder.
- A probe of the seed 0, ratio 0.8 released k = 1 result, for example refitting LinearSVC with the intercept left unpenalised.
