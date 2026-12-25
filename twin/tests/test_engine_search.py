"""The campaign engine's acquisition search (simulation/campaign/engine.py ``pick_batch``, issue 72, 2026-12-25).

    python -m pytest twin/tests/test_engine_search.py -q        # under a minute on the runner

What they check, on a small sparse GP fitted to a smooth function (not the stand-in truth):
  - ``search="list"`` is the old greedy batch over the fixed list, the same runs in the same order;
  - ``search="optimize"`` (the default) never picks a run that scores below the list's best on the same model, for
    qNIPV and log EI, keeps every pick inside the unit box, leaves pinned inputs where the box pins them, and never
    picks the same run twice;
  - an unknown search name fails loudly, and the decision log stays off unless ``CAMPAIGN_DECISION_LOG`` names a folder.
"""
from __future__ import annotations

import sys
import warnings
from pathlib import Path

import numpy as np
import pytest
import torch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "simulation" / "campaign"))
warnings.filterwarnings("ignore")

import engine as E  # noqa: E402


def _gp(seed=0, n=40, m=24):
    """A small SparseGP on the engine's ten unit inputs, fitted to a smooth function of the stripes' inputs."""
    rng = np.random.default_rng(seed)
    D = E.V.D
    Z = rng.random((m, D))
    gp = E.SparseGP(ls=np.full(D, 0.6), os_=1.0, noise=0.05, mean=0.0, Z=Z)
    X = rng.random((n, D))
    y = np.sin(3.0 * X[:, 0]) + 0.5 * np.cos(2.0 * X[:, 1]) - 0.3 * X[:, 2]
    gp.add(torch.as_tensor(X), torch.as_tensor(y))
    return gp, X, y


def _list(seed=1, C=96):
    return np.random.default_rng(seed).random((C, E.V.D))


def test_list_search_is_the_old_greedy_batch():
    gp, X, y = _gp()
    Uc = _list()
    Uref = np.random.default_rng(2).random((200, E.V.D))
    for kind, kw in (("qnipv", dict(Uref=Uref)), ("ei", dict(best=float(np.max(y))))):
        idx = E.greedy_batch(gp, Uc, 4, kind, **kw)
        gp._SR = None
        U, recs = E.pick_batch(gp, Uc, 4, kind, search="list", **kw)
        assert recs is None
        np.testing.assert_array_equal(U, Uc[idx])


@pytest.mark.parametrize("kind", ["qnipv", "ei"])
def test_optimized_picks_never_score_below_the_list(kind):
    gp, X, y = _gp()
    Uc = _list()
    kw = dict(Uref=np.random.default_rng(2).random((200, E.V.D))) if kind == "qnipv" else dict(best=float(np.max(y)))
    lo, hi = np.zeros(E.V.D), np.ones(E.V.D)
    lo[4] = hi[4] = 0.25                                   # one input pinned by the box
    U, recs = E.pick_batch(gp, Uc, 3, kind, search="optimize", box=(lo, hi), **kw)
    assert U.shape == (3, E.V.D) and len(recs) == 3
    assert np.all(U >= -1e-12) and np.all(U <= 1 + 1e-12)
    assert np.allclose(U[:, 4], 0.25)
    for r in recs:
        tol = 1e-9 * max(1.0, abs(r["raw_best"]))
        assert r["value"] >= r["raw_best"] - tol
    assert len({tuple(np.round(u, 12)) for u in U}) == 3


def test_unknown_search_and_log_off(monkeypatch):
    gp, X, y = _gp()
    with pytest.raises(ValueError):
        E.pick_batch(gp, _list(), 2, "ei", search="sobol", best=float(np.max(y)))
    monkeypatch.delenv("CAMPAIGN_DECISION_LOG", raising=False)
    assert not E.DecisionLog("test").on()
