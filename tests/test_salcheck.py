import os
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import salcheck as sc  # noqa: E402
import analyse  # noqa: E402


def toy(n=4000, d=20, seed=0):
    rng = np.random.default_rng(seed)
    yp = rng.integers(0, 2, n)
    h = rng.standard_normal((n, d)) + 2.0
    h[:, 3] += 1.5 * yp
    return h, yp


def test_centred_rank_one_and_direction():
    h, yp = toy()
    u, s = sc.sal_basis_centred(h, yp)
    assert s[1] < 1e-10 * s[0]
    diff = h[yp == 1].mean(0) - h[yp == 0].mean(0)
    assert abs(u[:, 0] @ diff / np.linalg.norm(diff)) > 0.999999


def test_released_top_two_span_group_means():
    h, yp = toy()
    u, _ = sc.sal_basis_released(h, yp)
    cos = sc.principal_cos(u[:, :2], np.stack([h[yp == 0].mean(0), h[yp == 1].mean(0)], 1))
    assert cos.min() > 0.999999


def test_projection_removes_direction():
    h, yp = toy()
    u, _ = sc.sal_basis_centred(h, yp)
    p = sc.project_out(u, 1)
    assert np.allclose(p @ u[:, 0], 0, atol=1e-10)
    assert np.allclose(p @ p, p, atol=1e-10)


def test_tpr_gap_matches_hand_value():
    y = np.array([0, 0, 0, 0, 1, 1, 1, 1])
    yp = np.array([0, 0, 1, 1, 0, 0, 1, 1])
    yhat = np.array([0, 0, 0, 1, 1, 1, 0, 0])
    # class 0: 1.0 - 0.5 = 0.5; class 1: 1.0 - 0.0 = 1.0
    assert sc.tpr_gap(y, yhat, yp) == pytest.approx(np.sqrt((0.25 + 1.0) / 2))


def test_assemble_ratio_counts_and_ranges():
    arrays = {n: np.arange(100 * 2, dtype=np.float32).reshape(100, 2) + i * 1000 for i, n in enumerate(sc.NAMES)}
    x, ym, yp = sc.assemble(arrays, {n: (10, 60) for n in sc.NAMES}, 100, 0.8, seed=0)
    assert (ym == 1).sum() == 50 and ((ym == 1) & (yp == 1)).sum() == 40 and ((ym == 0) & (yp == 0)).sum() == 40
    rows = (x[:, 0] % 1000) // 2
    assert rows.min() >= 10 and rows.max() < 60
    with pytest.raises(ValueError):
        sc.assemble(arrays, {n: (0, 30) for n in sc.NAMES}, 100, 0.8, seed=0)


def test_equivalence_rule():
    assert analyse.summarise([0.001, -0.002, 0.0, 0.003, 0.001])["verdict"] == "equivalent"
    assert analyse.summarise([0.10, 0.11, 0.09, 0.12, 0.10])["verdict"] == "different"
    assert analyse.summarise([0.05, -0.05, 0.08, -0.07, 0.0])["verdict"] == "inconclusive"


def test_runner_refuses_without_seal_match(tmp_path, monkeypatch):
    import run_eval
    monkeypatch.setattr(run_eval.integrity, "check_seal", lambda pkg: ["changed: PROTOCOL.md"])
    with pytest.raises(SystemExit):
        run_eval.main()
