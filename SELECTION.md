# Paper selection


## Candidate 1: Gold Doesn't Always Glitter: Spectral Removal of Linear and Nonlinear Guarded Attribute Information

- Venue and year: EACL 2023 (arXiv 2203.07893, latest version v4).
- Authors: Shun Shao, Yftah Ziser, Shay B. Cohen. Cohen is last (senior) author. All three are listed under the Institute for Language, Cognition and Computation, School of Informatics, University of Edinburgh, in the PDF author block, and Cohen's contact address there matches his homepage.
- Open-access PDF: https://homepages.inf.ed.ac.uk/scohen/eacl23gold.pdf (sha256 542d688e10998dd6b334d685e9f2b6f20861a1fc7e65171c4830ce1d0f026777); also https://arxiv.org/abs/2203.07893.
- Code: https://github.com/jasonshaoshun/SAL at commit 91f5a5c6e8cd6c27f8339df63f635bb21de5359d. LICENSE.md read: MIT, "Copyright (c) 2023 jasonshaoshun".
- Data for the reproduced result: DeepMoji encodings of TwitterAAE tweets released with INLP (Ravfogel et al. 2020) at https://storage.googleapis.com/ai2i/nullspace/deepmoji/ as four files (pos_pos, pos_neg, neg_pos, neg_neg). The npy headers were read with a byte-range request: plain float32 arrays, shapes (43999, 2304) or (44000, 2304), about 405 MB each and 1.62 GB in total, loadable with allow_pickle=False. The INLP code repository (https://github.com/shauli-ravfogel/nullspace_projection) is MIT licensed. No separate license for the encoded vectors was found, and the underlying TwitterAAE corpus (Blodgett et al. 2016) has its own terms. The vectors are used locally only and never redistributed.

### Feasibility gate

- Authorship: pass (Cohen is an author, Edinburgh affiliation in the paper).
- Access: pass (open PDF from his own homepage and arXiv).
- Artifact: pass (MIT code; the SAL step and the TPR-gap metric are a few dozen lines of numpy and scikit-learn in notebooks/notebook_fair-sentiment_SAL.ipynb). The upstream main-task model is trained with allennlp on CUDA device 0 under Python 3.7 (run_deepmoji_debiasing.sh). We will reimplement that one-hidden-layer MLP (2304 to 300, tanh, 2 classes) in plain PyTorch or scikit-learn rather than install allennlp.
- Data: pass with a caveat (public, plain float arrays, no pickle; licence of the vectors not stated). The four files go in the shared cache because each is over 100 MB. The biasbios data for Table 3 is released only as Python pickles, so Table 3 is excluded.
- Compute fit: pass, estimated and not yet measured. One ratio means training the MLP on 100,000 vectors of 2304 dimensions, extracting 300-dimensional hidden states, an SVD of a 300 x 1 cross-covariance, and LinearSVC fits on 100,000 x 300. Our conservative estimate is 2 to 4 minutes of CPU per ratio, about 15 minutes for all 4 ratios, so the run plus its clean rerun fits in 30 minutes. If it runs long, cut to ratios 0.5 and 0.8, where the effect is largest. No LLM generation, no compile-from-source step, no timing study.
- Scale: the effect in Table 2 (TPR-gap from 0.40 to 0.18 at ratio 0.8 with main-task accuracy held at 0.72) should still show at the paper's full scale, which already fits here, so no downscaling is needed.

### Substance scores

- Scientific value (30): 21. A simple closed-form erasure method against the INLP baseline, with a claimed better accuracy and fairness trade-off.
- Headroom (20): 14. Open points include the 10K versus 100K training-size inconsistency in the text, sensitivity to the MLP seed (Table 2 reports single runs), and how SAL compares with later erasure methods such as LEACE.
- Scale invariance (15): 13. The full-size experiment fits on a laptop.
- Application and fit (10): 7. Fairness auditing of text representations; fits Harsh's applied ML background.
- Total: 78 of 100.

## Candidate 2: Erasure of Unaligned Attributes from Neural Representations (TACL 2023)

- Not assessed. Candidate 1 passed the gate first (speed-first rule), so no authorship, licence or feasibility check was done for this paper.

## Chosen paper

