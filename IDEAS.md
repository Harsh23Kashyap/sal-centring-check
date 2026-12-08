# Ideas

## Candidates

1. Centring as the source of the k = 1 versus k = 2 contrast. Compare released SAL (uncentred, two-column attribute) at k = 1 and k = 2 with centred SAL at k = 1 on the same hidden states, plus a direct check of what each removed direction aligns with (overall mean, group mean difference).
2. Seed spread of Table 2. Retrain the encoder with several seeds and resample the training set, and report how much the TPR-gap of each condition moves; Table 2 has one run per ratio.
3. Training-size dependence. The text gives 10K and 100K training examples; run the ratio 0.8 setting at both and see whether the SAL k = 2 gain changes.
4. Rule for choosing k. Apply the paper's singular-value ratio rule (Sigma_11 / Sigma_k+1,k+1 > alpha) on the uncentred matrix and check whether it would select k = 2 for the reasons the paper gives or because Sigma_11 reflects the mean of the activations.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is LEACE (Belrose et al., NeurIPS 2023, https://arxiv.org/abs/2306.03819), which uses centred statistics and equal class means as the erasure condition. It does not, to our reading so far, test SAL's released uncentred form on Table 2, but that has not been checked against the full LEACE paper or later citing work.

## Chosen hypothesis

Candidate 1, with candidate 2 folded in as the seed replication. Mechanism: in the released code, the top left singular vector of H^T [p, 1 - p] / n follows the overall mean of the tanh activations, and the top two together span the two group means, so k = 2 is the first setting that removes the group mean difference. Prediction: centred SAL at k = 1, which removes exactly the mean-difference direction, matches released SAL at k = 2 on TPR-gap within 0.03, and both sit well below released k = 1. Outcomes that can be told apart: (a) match within 0.03 supports the mechanism; (b) centred k = 1 above released k = 2 by more than 0.03 with the confidence interval excluding 0.03 means the overall-mean direction also matters; (c) centred k = 1 near the original gap refutes it.

Revision after the development slice (before the seal): the released first direction follows the overall mean at ratio 0.5 (absolute cosine 0.99999) but the group mean difference at ratio 0.8 (0.9989), and released k = 1 still leaves a gap of 0.394 there. So the sealed mechanism is stated without the overall-mean claim: the released top two directions span both group means and so contain the mean difference exactly, while released k = 1 removes it only approximately. The prediction (centred k = 1 matches released k = 2 within 0.03) is unchanged.
