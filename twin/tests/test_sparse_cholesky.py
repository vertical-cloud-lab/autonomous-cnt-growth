"""The sparse GP's Cholesky failure in four tier-2 twin rows (issue 72, 2026-12-31).

ORC's session of 2026-12-29 found ``twin_proposed+sparse_hybrid`` seeds 1 and 15 and ``twin_conventional+sparse_hybrid``
seeds 4 and 13 failing at a fit of the campaign engine's sparse GP: the hyperparameter fit on a campaign's first few
recipes sent some lengthscales to 1e-7 to 1e-4, and the Cholesky of K(Z, Z) failed despite its jitter. The fixtures in
``data/sparse_cholesky/`` hold the data each row's model was handed at the failing fit (captured by
``twin/report/stall/dump_cholesky.py``); each test replays that fit through ``engine.Model.update`` as the row did (the
previous fit first, for seed 15, whose failure is at its second, warm-started fit). Before the fix every one raised
"not positive-definite"; with ``engine.LS_FLOOR`` and ``engine.JITTER_RETRY`` the fit completes with no lengthscale
below the floor, and a fit that never collapses is unchanged.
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


@pytest.mark.parametrize("case", CASES)
def test_failing_fit_completes(case):
    import engine as E
    z = np.load(DATA / f"{case}.npz", allow_pickle=False)
    U, y = z["U"], z["y"]
    m = E.Model(int(z["seed"]), m=int(z["m"]))
    if not bool(z["first"]):
        n0 = int(z["n_added"])
        m.update(U[:n0], y[:n0])              # the fit before the failing one, as in the row
    m.update(U, y)                            # raised "not positive-definite" before the fix
    ls = np.asarray(m.hyp[0], float)
    assert np.all(np.isfinite(ls))
    assert ls.min() >= getattr(E, "LS_FLOOR", 1e-2) * (1 - 1e-9)
    mu, var = m.gp.predict(m.gp.Z[:5])
    assert np.all(np.isfinite(mu.numpy())) and np.all(var.numpy() >= 0)


def test_fit_that_never_collapses_is_unchanged():
    """A healthy fit takes neither branch: same lengthscales whether or not the floor exists (the code path is the old
    one, so rows that never hit it are unchanged bit for bit)."""
    import engine as E
    rng = np.random.default_rng(0)
    X = rng.random((60, 10))
    y = np.sin(3 * X[:, 0]) + 0.5 * X[:, 1] + 0.05 * rng.standard_normal(60)
    a = E.fit_hypers(X, y, 7)
    floor = E.LS_FLOOR
    try:
        E.LS_FLOOR = 0.0                      # the floor can't trigger: the old path
        b = E.fit_hypers(X, y, 7)
    finally:
        E.LS_FLOOR = floor
    assert np.asarray(a[0]).min() >= floor
    assert np.array_equal(a[0], b[0]) and a[1:] == b[1:]
