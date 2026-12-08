# Gap

## Demonstrated

Shao, Ziser and Cohen (EACL 2023) remove a guarded attribute from a representation by projecting out the top k left singular vectors of the cross-covariance between the representation and the attribute (SAL). On DeepMoji encodings of TwitterAAE tweets, with the 300-unit last hidden layer of a sentiment MLP as the representation and author group (AAE versus SAE proxy) as the attribute, Table 2 (page 6) reports that SAL with k = 2 lowers the TPR-gap from 0.40 to 0.18 at ratio 0.8 and from 0.22 to 0.09 at ratio 0.6, with sentiment accuracy unchanged (0.72 and 0.75). SAL with k = 1 barely moves the gap (0.40 to 0.36 at ratio 0.8; 0.14 to 0.14 at ratio 0.5). Assumptions: one MLP run per ratio, no seed variance, a training set the text gives as both 10K and 100K, and the INLP data split.

## Reproducible here

The released npy vectors are plain float32 arrays and can be read by byte range without pickle. The encoder (one hidden layer, 300 tanh units) and LinearSVC fit on a laptop CPU. The SAL step and the TPR-gap metric are a few lines each; we reimplement them from the MIT notebook rather than install allennlp. The INLP comparison, kSAL and the biasbios experiment are out of scope.

## Weakness

The paper's Section 2 defines SAL on centred X and Z. The released notebook (notebooks/notebook_fair-sentiment_SAL.ipynb at commit 91f5a5c) builds A = H^T [p, 1 - p] / n from uncentred tanh activations and a two-column one-hot attribute. For a binary attribute the centred matrix has rank 1, so k = 2 would remove nothing beyond k = 1 through the attribute; the uncentred matrix has rank 2, and its top two left singular vectors span the two group means. If the top singular vector of the uncentred matrix mostly follows the overall mean of the activations, then k = 1 removes a direction that carries little group information, and k = 2 is what first removes the mean-difference direction. The paper reads k = 2 as removing a second attribute direction; it does not discuss centring as the cause of the k = 1 versus k = 2 contrast. Table 2 also reports single runs, so it is not known whether the 0.36 versus 0.18 contrast is larger than run-to-run spread.

## Prior work

Not searched at quick depth. The closest later work met during the reading is LEACE (Belrose et al., "LEACE: Perfect linear concept erasure in closed form", NeurIPS 2023, arXiv 2306.03819), which erases on centred data and ties linear guardedness to equal class-conditional means. Whether LEACE or a later paper already reports the centring effect on SAL's Table 2 setting is unknown here.

## Outcomes

- Useful: centred SAL with k = 1 gives a TPR-gap within the equivalence margin of released SAL with k = 2, and the mechanism check shows the released top two directions span the group means while the released first direction aligns with the overall mean. That would say the k = 2 gain comes from removing the group mean difference, which a rank-1 centred projection already does.
- Tie or mixed: centred k = 1 lowers the gap but leaves a residual clearly above released k = 2, so the overall-mean direction also carries group information for the linear classifier.
- Failure of the idea: centred k = 1 gap stays near the original gap, or the mechanism check shows the released first direction already aligns with the mean difference.
