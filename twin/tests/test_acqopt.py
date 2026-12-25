"""The acquisition search of the twin's BO arms (twin/acqopt.py, issue 72, 2026-12-25).

    python -m pytest twin/tests/test_acqopt.py -q        # about 3 minutes on the runner

What they check:
  - the torch stripes and cycle time match the numpy ones the old path used;
  - L-BFGS-B with autograd gradients and with batched forward differences reach the same optimum of a smooth
    function, inside the bounds, with pinned inputs left where they are;
  - on the stub lab, every pick of every searched arm scores at least the best of the old candidate list on the same
    fitted model (the search starts from that list and keeps the list's best when it cannot beat it), and the picks
    on the cleanroom route keep a film of a lot in the hotel;
  - a searched arm replays bit for bit (same picks, same seed log);
  - the film choice in ``catalyst_lots`` (a genetic algorithm, because of its exclusion zones) never names a film
    within 0.05 of a lot in stock or of another film it names;
  - mode tags: ``~old`` is the two old paths, ``~list`` and ``~recipe`` one each, on the arm's own seed streams.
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
warnings.filterwarnings("ignore")

from twin import acqopt as A  # noqa: E402
from twin import policies as P  # noqa: E402
from twin import policy_loop as PL  # noqa: E402
from twin import surrogates as S  # noqa: E402

D = S.D
SEARCHED = ("qnipv", "qnipv_cost", "qlognei", "ucb", "pigp_qlognei", "cost_aware", "hybrid_ucb", "mf_qnipv",
            "sparse_qnipv", "sparse_ei")


def test_torch_stripes_and_cycle_match_numpy():
    U = np.random.default_rng(0).uniform(size=(9, D))
    U[0, S.I_FE], U[1, S.I_FE] = 0.0, 1.0                 # the wedge clipped at both ends
    assert np.allclose(A.stripes_t(torch.as_tensor(U)).numpy(), S.stripes_unit(U), atol=1e-12)
    assert np.allclose(A.cycle_min_t(torch.as_tensor(U)).numpy(), S.cycle_min(U), rtol=1e-9)


def test_lbfgsb_autograd_and_forward_differences_agree():
    c = torch.linspace(0.2, 0.8, D, dtype=torch.float64)

    def f(X):
        return -((X - c) ** 2).sum(-1) + 0.1 * torch.sin(5 * X).sum(-1)

    X0 = torch.as_tensor(np.random.default_rng(1).uniform(size=(4, D)))
    lo, hi = np.zeros((4, D)), np.ones((4, D))
    lo[:, 0] = hi[:, 0] = 0.9                              # one input pinned (as the film is, per lot)
    Xa, va, _ = A.lbfgsb(f, X0, lo, hi, maxiter=200, grad="autograd")
    Xf, vf, _ = A.lbfgsb(f, X0, lo, hi, maxiter=200, grad="fd", fd_h=1e-6)
    assert torch.all(Xa[:, 0] == 0.9) and torch.all(Xf[:, 0] == 0.9)
    assert torch.all((Xa >= 0) & (Xa <= 1))
    assert np.allclose(va.numpy(), vf.numpy(), atol=1e-6)
    assert np.all(va.numpy() >= f(torch.as_tensor(X0).clamp(torch.as_tensor(lo), torch.as_tensor(hi))).numpy() - 1e-12)


@pytest.fixture(scope="module")
def stub_runs():
    """Four decisions of every searched arm on the stub lab (both fixes), with the policies kept."""
    out = {}
    orig = P.make

    def keep(name, *a, **k):
        pol = orig(name, *a, **k)
        out[name] = pol
        return pol
    P.make = keep
    try:
        rows = {arm: PL.run(arm, 0, 28, batch=7, lab="stub") for arm in SEARCHED}
    finally:
        P.make = orig
    return rows, out


def test_every_pick_scores_at_least_the_old_list(stub_runs):
    _, pols = stub_runs
    for arm in SEARCHED:
        st = pols[arm].search_stats
        assert st, f"{arm}: no searched decision in four"
        for k, kind, value, raw_best, optimized, nit, status, cpu in st:
            assert value >= raw_best - 1e-9 * max(1.0, abs(raw_best)), (arm, k, value, raw_best)
        assert any(s[4] for s in st), f"{arm}: the search never beat the list"


def test_a_searched_arm_replays_bit_for_bit(stub_runs):
    rows, _ = stub_runs
    for arm in ("qnipv", "ucb", "sparse_qnipv"):
        r = PL.run(arm, 0, 28, batch=7, lab="stub")
        assert r["curve"] == rows[arm]["curve"]
        assert r["decisions"] == rows[arm]["decisions"]
        assert r["seeds"]["seed_log_head"] == rows[arm]["seeds"]["seed_log_head"]


LOTS = [dict(lot="L1", Fe=1.0, AlOx=10.0, n_hotel=5), dict(lot="L2", Fe=3.0, AlOx=30.0, n_hotel=5)]


def _hist_with_film(pol, n=21, seed=3):
    """n landed runs on the cleanroom route (films of the two lots), as the facility reports them."""
    rng = np.random.default_rng(seed)
    U = rng.uniform(size=(n, D))
    X = S.from_unit(U)
    hist = []
    for i, x in enumerate(X):
        lot = LOTS[i % 2]
        x = x.copy()
        x[S.I_FE], x[S.I_AL] = lot["Fe"], lot["AlOx"]
        H = 100.0 + 50.0 * np.sin(3 * U[i]).sum()
        hist.append(dict(run_id=i, request=dict(recipe=x, fidelity="insitu"), recipe_nominal=x, recipe_actual=x,
                         snapped=True, film_measured=dict(Fe_nm=float(x[S.I_FE]), AlOx_nm=float(x[S.I_AL])),
                         obs=dict(ok=True, t_read_min=[x[S.I_TG]], H_um=[[H], [H * 1.1], [H * 0.9]])))
    return hist


@pytest.mark.parametrize("arm", ["qnipv", "ucb"])
def test_cleanroom_picks_keep_a_lot_film_and_catalyst_lots_respects_exclusion(arm):
    pol = P.make(arm, seed=0)
    pol.seed_queue = []                                    # past the common initial design: the model decides
    b = dict(n=6, t_now_h=200.0, coupon_route="cleanroom", catalyst_lots=LOTS, fidelities=["insitu", "indent"])
    hist = _hist_with_film(pol)
    reqs = pol.propose(hist, b)
    lot_films = {(l["Fe"], l["AlOx"]) for l in LOTS}
    searched = [r for r in reqs if "optimized" in r["why"]]
    assert searched, "the model-based picks should be searched"
    for r in reqs:
        assert (round(float(r["recipe"][S.I_FE]), 9), round(float(r["recipe"][S.I_AL]), 9)) in \
            {(round(a, 9), round(c, 9)) for a, c in lot_films}, r["recipe"][[S.I_FE, S.I_AL]]
    films = pol.catalyst_lots(hist, b, k=2)
    assert films and len(films) == 2
    unit = []
    for fe, al in list(lot_films) + [tuple(f) for f in films]:
        x = S.from_unit(np.full((1, D), 0.5))[0]
        x[S.I_FE], x[S.I_AL] = fe, al
        u = S.to_unit(x[None])[0]
        unit.append((u[S.I_FE], u[S.I_AL]))
    unit = np.array(unit)
    for j in range(len(lot_films), len(unit)):             # each new film against every lot and earlier new film
        d = np.abs(unit[:j] - unit[j]).max(1)
        assert d.min() >= 0.05 - 1e-9, (j, d.min())


def test_mode_tags_select_the_old_paths_on_the_same_streams():
    assert P.split_tag("qnipv") == ("qnipv", {})
    assert P.split_tag("qnipv~old") == ("qnipv", dict(acq_search="list", pending_match="recipe"))
    assert P.split_tag("ucb~list") == ("ucb", dict(acq_search="list"))
    assert P.split_tag("ucb~recipe") == ("ucb", dict(pending_match="recipe"))
    with pytest.raises(KeyError):
        P.split_tag("qnipv~nope")
    a, b = P.make("qnipv~old", seed=3), P.make("qnipv", seed=3)
    assert a.name == b.name == "qnipv" and a.sid == b.sid
    assert (a.acq_search, a.pending_match) == ("list", "recipe")
    assert (b.acq_search, b.pending_match) == ("optimize", "id")
    assert a.rng.integers(1 << 30) == b.rng.integers(1 << 30)
