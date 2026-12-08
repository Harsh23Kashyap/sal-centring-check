"""SAL on DeepMoji hidden states: the released (uncentred, two-column) form and the centred form.

Labels follow the upstream notebook: file name is <sentiment>_<group>, pos sentiment is main label 1,
pos group is protected label 1.
"""
import numpy as np
from sklearn.neural_network import MLPClassifier
from sklearn.svm import LinearSVC

NAMES = ["neg_neg", "neg_pos", "pos_neg", "pos_pos"]
MAIN = {"neg_neg": 0, "neg_pos": 0, "pos_neg": 1, "pos_pos": 1}
PROT = {"neg_neg": 0, "neg_pos": 1, "pos_neg": 0, "pos_pos": 1}


def load_rows(data_dir):
    return {n: np.load(f"{data_dir}/{n}.npy", allow_pickle=False) for n in NAMES}


def assemble(arrays, rows, size, ratio, seed):
    """Sample a set balanced for sentiment with P(group 1 | positive) = ratio = P(group 0 | negative).

    rows maps file name to the index range allowed for this split; sampling is without replacement.
    """
    rng = np.random.default_rng(seed)
    n_major, n_minor = round(size * ratio / 2), round(size * (1 - ratio) / 2)  # upstream int() drops a row when (1 - ratio) is inexact
    counts = {"neg_neg": n_major, "neg_pos": n_minor, "pos_neg": n_minor, "pos_pos": n_major}
    xs, ym, yp = [], [], []
    for name in NAMES:
        lo, hi = rows[name]
        if counts[name] > hi - lo:
            raise ValueError(f"{name}: need {counts[name]} rows, range has {hi - lo}")
        idx = lo + rng.choice(hi - lo, size=counts[name], replace=False)
        xs.append(arrays[name][np.sort(idx)])
        ym += [MAIN[name]] * counts[name]
        yp += [PROT[name]] * counts[name]
    x, ym, yp = np.concatenate(xs), np.array(ym), np.array(yp)
    perm = rng.permutation(len(ym))
    return x[perm], ym[perm], yp[perm]


def train_encoder(x, y, seed):
    """One hidden layer, 300 tanh units, Adam, batch 64, at most 20 epochs, patience 5 (upstream allennlp config)."""
    mlp = MLPClassifier(hidden_layer_sizes=(300,), activation="tanh", solver="adam", batch_size=64,
                        max_iter=20, early_stopping=True, n_iter_no_change=5, validation_fraction=0.1,
                        random_state=seed)
    mlp.fit(x, y)
    return mlp


def hidden(mlp, x):
    return np.tanh(x @ mlp.coefs_[0] + mlp.intercepts_[0])


def sal_basis_released(h, yp):
    """Upstream notebook form: A = H^T [p, 1-p] / n with no centring; full U from the SVD."""
    z = np.stack([yp, 1 - yp], axis=1).astype(h.dtype)
    u, s, _ = np.linalg.svd(h.T @ z / h.shape[0], full_matrices=True)
    return u, s


def sal_basis_centred(h, yp):
    """Paper Eq. 2 with H and Z centred; for a binary Z the matrix has rank at most 1."""
    z = np.stack([yp, 1 - yp], axis=1).astype(h.dtype)
    hc, zc = h - h.mean(0), z - z.mean(0)
    u, s, _ = np.linalg.svd(hc.T @ zc / h.shape[0], full_matrices=True)
    return u, s


def project_out(u, k):
    keep = u[:, k:]
    return keep @ keep.T


def tpr_gap(y, yhat, yp):
    """Upstream metric: root mean square over classes of the per-group accuracy difference."""
    diffs = []
    for label in (0, 1):
        a = [(yhat[(y == label) & (yp == g)] == label).mean() for g in (0, 1)]
        diffs.append(a[0] - a[1])
    return float(np.sqrt(np.mean(np.square(diffs))))


def fit_eval(htr, ytr, hte, yte, ypte, proj=None):
    if proj is not None:
        htr, hte = htr @ proj, hte @ proj
    clf = LinearSVC(fit_intercept=True, class_weight="balanced", dual=False, C=0.1, max_iter=10000)
    clf.fit(htr, ytr)
    pred = clf.predict(hte)
    return {"acc": float((pred == yte).mean()), "tpr_gap": tpr_gap(yte, pred, ypte), "pred": pred}


def principal_cos(a, b):
    """Cosines of principal angles between the column spans of a and b."""
    qa, _ = np.linalg.qr(a)
    qb, _ = np.linalg.qr(b)
    return np.linalg.svd(qa.T @ qb, compute_uv=False)


def mechanism(h, yp, u_rel, u_cen):
    mu0, mu1 = h[yp == 0].mean(0), h[yp == 1].mean(0)
    diff = (mu1 - mu0)[:, None]
    unit = lambda v: v / np.linalg.norm(v)
    return {
        "span_u12_vs_group_means_cos": principal_cos(u_rel[:, :2], np.stack([mu0, mu1], 1)).tolist(),
        "abs_cos_u1_released_vs_mean_difference": float(abs(unit(u_rel[:, 0]) @ unit(diff[:, 0]))),
        "abs_cos_u1_released_vs_overall_mean": float(abs(unit(u_rel[:, 0]) @ unit(h.mean(0)))),
        "abs_cos_u1_centred_vs_mean_difference": float(abs(unit(u_cen[:, 0]) @ unit(diff[:, 0]))),
    }


def run_condition_set(htr, ytr, yptr, hte, yte, ypte):
    u_rel, s_rel = sal_basis_released(htr, yptr)
    u_cen, s_cen = sal_basis_centred(htr, yptr)
    conds = {
        "original": None,
        "released_k1": project_out(u_rel, 1),
        "released_k2": project_out(u_rel, 2),
        "centred_k1": project_out(u_cen, 1),
    }
    out = {name: fit_eval(htr, ytr, hte, yte, ypte, p) for name, p in conds.items()}
    extra = {"singular_values_released": s_rel.tolist(), "singular_values_centred": s_cen[:2].tolist(),
             "mechanism": mechanism(htr, yptr, u_rel, u_cen)}
    return out, extra


def bootstrap_gap_diff(yte, ypte, pred_a, pred_b, n_boot, seed):
    """Paired bootstrap over test examples, stratified by (class, group) cell, of gap(a) minus gap(b)."""
    rng = np.random.default_rng(seed)
    cells = [np.flatnonzero((yte == c) & (ypte == g)) for c in (0, 1) for g in (0, 1)]
    out = np.empty(n_boot)
    for b in range(n_boot):
        idx = np.concatenate([rng.choice(c, size=len(c), replace=True) for c in cells])
        out[b] = tpr_gap(yte[idx], pred_a[idx], ypte[idx]) - tpr_gap(yte[idx], pred_b[idx], ypte[idx])
    return out
