"""The sparse GP's Cholesky failure in four tier-2 twin rows (issue 72, 2026-12-31).

ORC's session of 2026-12-29 found ``twin_proposed+sparse_hybrid`` seeds 1 and 15 and ``twin_conventional+sparse_hybrid``
seeds 4 and 13 failing at a fit of the campaign engine's sparse GP: the hyperparameter fit on a campaign's first few
recipes sent some lengthscales to 1e-7 to 1e-4 alongside very long ones, and the Cholesky of K(Z, Z) failed despite its
jitter. The fixtures in ``data/sparse_cholesky/`` hold the data each row's model was handed at the failing fit (captured
by ``twin/report/stall/dump_cholesky.py``); each test replays that fit through ``engine.Model.update`` as the row did
(the previous fit first, for seed 15, whose failure is at its second, warm-started fit). On main's engine (72e24a1)
under the portable pin, proposed s1 and conventional s4 and s13 raise "not positive-definite"; proposed s15 does not
(its failing warm start depends on fits the fixture doesn't hold), so it only checks that the fit completes. With
``engine.build_sparse`` the failing fits are redone with ``engine.LS_FLOOR`` and complete; a model whose K(Z, Z)
factorizes, collapsed lengthscales or not, is left exactly as the old code made it.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import twin.repro as R  # noqa: E402

R.apply()      # the rows ran under the portable pin (as test_checkpoint.py does: before numpy and torch load)
import numpy as np  # noqa: E402
import pytest  # noqa: E402

sys.path.insert(0, str(ROOT / "simulation" / "campaign"))
DATA = Path(__file__).resolve().parent / "data" / "sparse_cholesky"
CASES = ["proposed_s1", "proposed_s15", "conventional_s4", "conventional_s13"]


FAILED_ON_MAIN = {"proposed_s1", "conventional_s4", "conventional_s13"}


@pytest.mark.parametrize("case", CASES)
def test_failing_fit_completes(case):
    import engine as E
    z = np.load(DATA / f"{case}.npz", allow_pickle=False)
    U, y = z["U"], z["y"]
    m = E.Model(int(z["seed"]), m=int(z["m"]))
    if not bool(z["first"]):
        n0 = int(z["n_added"])
        m.update(U[:n0], y[:n0])              # the fit before the failing one, as in the row
    fix_log = getattr(E, "FIX_LOG", [])       # (main's engine has none: it raises at the next line)
    n_log = len(fix_log)
    m.update(U, y)                            # raised "not positive-definite" before the fix
    acted = [x for x in fix_log[n_log:] if x[0] == "floor"]
    ls = np.asarray(m.hyp[0], float)
    assert np.all(np.isfinite(ls))
    if case in FAILED_ON_MAIN:
        assert acted, "the fit that failed on main should have been redone with the floor"
        assert ls.min() >= E.LS_FLOOR * (1 - 1e-9)
    mu, var = m.gp.predict(m.gp.Z[:5])
    assert np.all(np.isfinite(mu.numpy())) and np.all(var.numpy() >= 0)


def test_model_that_factorizes_is_left_alone(monkeypatch):
    """A fit with a collapsed lengthscale whose K(Z, Z) still factorizes takes neither branch: the model keeps the fitted
    hyperparameters and the old jitter, so rows that never failed are unchanged bit for bit (a floor applied to every
    collapsed fit, this fix's first version, changed ``twin_conventional+sparse_hybrid`` seed 15's one-year row)."""
    import engine as E
    rng = np.random.default_rng(0)
    U = rng.random((60, 10))
    y = np.sin(3 * U[:, 0]) + 0.5 * U[:, 1] + 0.05 * rng.standard_normal(60)
    ls = np.full(10, 0.5)
    ls[3] = 1e-5                              # collapsed, but each point then only correlates with itself: K = os I
    hyp = (ls, 1.3, 0.01, 0.2)
    monkeypatch.setattr(E, "fit_hypers", lambda *a, **k: hyp)
    fix_log = getattr(E, "FIX_LOG", [])
    n_log = len(fix_log)
    m = E.Model(3, m=32)
    m.update(U, y)
    assert m.hyp is hyp and getattr(m.gp, "jitter", 1e-6) == 1e-6
    assert len(fix_log) == n_log
    old = E.SparseGP(*hyp, Z=m.gp.Z)          # the old construction, one jitter
    assert np.array_equal(old.L.numpy(), m.gp.L.numpy())
