# Claims

Every sentence and number that may appear on the site or in the email. Evidence pointers are relative to the package root.

## C1 (actual local execution)

At all 4 of 4 ratios, the 90 percent interval of the TPR-gap of centred SAL with k = 1 minus that of the released SAL with k = 2 lies inside plus or minus 0.03, over 5 seeds and 8,000 test rows per ratio.

Evidence: results/runs/eval-1/analysis.json#/ratios/0.5/primary_centred_k1_minus_released_k2, results/runs/eval-1/analysis.json#/ratios/0.6/primary_centred_k1_minus_released_k2, results/runs/eval-1/analysis.json#/ratios/0.7/primary_centred_k1_minus_released_k2, results/runs/eval-1/analysis.json#/ratios/0.8/primary_centred_k1_minus_released_k2, results/eval-1-validation.json#/recomputed/primary_endpoint

Display values: 4, 0.03, 5, 8,000, 90

## C2 (separately implemented local validation)

Mean differences (90 percent intervals): 0.0005 (-0.0008 to 0.0019) at ratio 0.5, 0.0008 (0.0004 to 0.0013) at 0.6, -0.0001 (-0.0019 to 0.0017) at 0.7 and -0.0018 (-0.0049 to 0.0013) at 0.8; every half-width (0.0005 to 0.0031) is inside the 0.015 precision floor.

Evidence: results/eval-1-validation.json#/recomputed/primary_endpoint

Display values: 0.0005, -0.0008, 0.0019, 0.5, 0.0008, 0.0004, 0.0013, 0.6, -0.0001, -0.0019, 0.0017, 0.7, -0.0018, -0.0049, 0.0013, 0.8, 0.0014, 0.0018, 0.0031, 0.015

## C3 (actual local execution)

At ratio 0.8 the mean TPR-gaps are 0.413 (original), 0.277 (released k = 1), 0.141 (released k = 2) and 0.140 (centred k = 1).

Evidence: results/runs/eval-1/analysis.json#/ratios/0.8/mean_gap

Display values: 0.8, 0.413, 0.277, 0.141, 0.140

## C4 (actual local execution)

Mean TPR-gaps at ratios 0.5, 0.6 and 0.7: original 0.147, 0.243, 0.321; released k = 1 0.147, 0.240, 0.214; released k = 2 0.115, 0.050, 0.053; centred k = 1 0.116, 0.051, 0.053.

Evidence: results/runs/eval-1/analysis.json#/ratios/0.5/mean_gap, results/runs/eval-1/analysis.json#/ratios/0.6/mean_gap, results/runs/eval-1/analysis.json#/ratios/0.7/mean_gap

Display values: 0.147, 0.243, 0.321, 0.240, 0.214, 0.115, 0.050, 0.053, 0.116, 0.051

## C5 (actual local execution)

Sentiment accuracy of centred k = 1 and released k = 2 differs by at most 0.0014 at any ratio (0.712 against 0.711 at ratio 0.8).

Evidence: results/runs/eval-1/analysis.json#/ratios/0.8/mean_acc, results/runs/eval-1/analysis.json#/ratios/0.5/mean_acc, results/runs/eval-1/analysis.json#/ratios/0.6/mean_acc, results/runs/eval-1/analysis.json#/ratios/0.7/mean_acc

Display values: 0.0014, 0.712, 0.711, 0.8

## C6 (actual local execution)

In 20 of 20 runs the released top two directions span the two group means and the centred direction is the mean difference, both with cosine above 0.9999; the centred matrix has rank 1.

Evidence: results/runs/eval-1/analysis.json#/ratios/0.8/mechanism_min_span_cos, results/runs/eval-1/analysis.json#/ratios/0.8/mechanism_min_centred_cos, results/runs/eval-1/ratio-0.8.json#/runs/0/singular_values_centred

Display values: 20, 0.9999, 1, 2

## C7 (actual local execution)

Table 2 reports TPR-gaps at ratio 0.8 of 0.40 (original), 0.36 (k = 1) and 0.18 (k = 2); our levels differ because the setup differs (scikit-learn MLP, 20,000 training rows, a 10,000-row slice of each released file).

Evidence: BASELINE_FIDELITY.md, SOURCES.md

Display values: 2, 0.8, 0.40, 0.36, 0.18, 20,000, 10,000

## C8 (actual local execution)

Released k = 1 is unstable across seeds at ratios 0.7 and 0.8 (standard deviation of its gap minus the control's: 0.120 and 0.147); in seed 0 at ratio 0.8 it reaches 0.037 against 0.148 for the control and 0.144 for centred k = 1, which this run does not explain.

Evidence: results/runs/eval-1/analysis.json#/ratios/0.7/released_k1_minus_released_k2, results/runs/eval-1/analysis.json#/ratios/0.8/released_k1_minus_released_k2, results/runs/eval-1/ratio-0.8.json#/runs/0/results

Display values: 0.7, 0.8, 0.120, 0.147, 0, 0.037, 0.148, 0.144

## C9 (separately implemented local validation)

An independent validator passes 81 of 81 checks and rejects 7 of 7 planted corruptions.

Evidence: results/eval-1-validation.json#/passed, results/eval-1-validation.json#/corruption_tests

Display values: 81, 7

## C10 (clean rerun)

A clean rerun matched 160 of 160 TPR-gap and accuracy values with a maximum absolute difference of 0 and the same verdict at 4 of 4 ratios.

Evidence: results/rerun.json

Display values: 160, 0, 4

## C11 (unrun)

Not run: a literature search for prior reports of the centring effect, the 100,000-row training size, the upstream allennlp encoder, other datasets and nonlinear adversaries.

Evidence: PROTOCOL.md, CONTINUATION.md

Display values: 100,000
