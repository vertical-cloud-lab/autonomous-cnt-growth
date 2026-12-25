"""Tests for the twin's policies and surrogates (child 4, issue 72).

    python -m pytest twin/tests/test_policies.py -q          # about 5 minutes on a 4-core runner

What they check:
  - every arm runs 20 decisions on the stub lab in under a minute;
  - a GP row replays bit-identically (same proposals, same seed log), even when torch's global generator has been
    moved in between (every fit and acquisition runs inside fork_rng);
  - the hidden truth: no policy calls the truth's functions while deciding (they raise if it tries);
  - the fast exact qNIPV picks the runs BoTorch's qNegIntegratedPosteriorVariance picks;
  - INTERFACES.md v0.1: Result/Observation history, budget dict, Request fields, fidelities, approved box;
  - the conventional lab: one factor at a time, waits for a sweep's results, adopts the best level;
  - runs in flight are pending points (no repeated proposals while results are out);
  - a SeedRecord supplies the policy's streams and its torch seeds in order;
  - INTERFACES.md v0.2: policies learn from the nominal recipe with the measured film and never read recipe_actual;
    on the cleanroom route requests snap to the lots in the hotel, and the catalyst_lots hook names new films;
  - the loop on child 2's truth (skipped until twin/truth.py is importable);
  - no refit when nothing new has landed; the decision window serves a plan; the conventional lab fills an idle
    furnace only when it has a clock;
  - above TABULATE_ABOVE tested stripes, qLogNEI and UCB on one joint posterior per decision pick what the direct
    BoTorch path picks.
"""
from __future__ import annotations

import math
import sys
import time
import warnings
from pathlib import Path

import numpy as np
import pytest
import torch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
warnings.filterwarnings("ignore")

from twin import policies as P  # noqa: E402
from twin import policy_loop as L  # noqa: E402
from twin import surrogates as S  # noqa: E402

torch.set_num_threads(1)
ALL_ARMS = list(P.POLICIES)


def _campaign(arm, seed=0, decisions=20, batch=2, lab="stub", **kw):
    pol = P.make(arm, seed, fast=True, **kw)
    lab_ = L.LABS[lab](seed)
    hist, props_all = [], []
    for _ in range(decisions):
        props = pol.propose(hist, dict(n=batch, fidelities=["insitu", "indent"]))
        if not props:          # the conventional lab waits for its sweep: let the week's runs land
            continue
        recs = lab_.run(np.array([p["recipe"] for p in props]), indent=np.array([p["indent"] for p in props]))
        for p, r in zip(props, recs):
            hist.append(dict(u=p["u"], rec=r))
        props_all.append(props)
    return pol, hist, props_all


@pytest.mark.parametrize("arm", ALL_ARMS)
def test_every_arm_runs_20_decisions_within_its_cpu_budget(arm):
    # CPU seconds, not wall time, so a busy machine does not fail it. Budget 180 CPU-s: since every BO arm optimizes
    # its acquisition (twin/acqopt.py, issue 72) the slowest arm, pigp_qlognei (finite-difference gradients through
    # the kinetic mean), takes 112 CPU-s here on an AMD EPYC 7763 (34 with the old candidate list); the others 17 to
    # 103. The old test allowed 60 s of wall time, which a busy runner exceeded even before the fix. The campaign runs
    # on one thread (BLAS too): idle BLAS threads spinning on a busy machine would count as CPU time (hybrid_ucb
    # measured 468 CPU-s that way, against 57 on one thread).
    try:
        from threadpoolctl import threadpool_limits
    except ImportError:                                   # scikit-learn brings it; without it, numpy keeps its pools
        from contextlib import nullcontext as threadpool_limits
    with threadpool_limits(1):
        t0 = time.process_time()
        pol, hist, props = _campaign(arm)
        dt = time.process_time() - t0
    assert dt < 180.0, f"{arm} took {dt:.1f} CPU-s"
    assert len(props) >= 10 and len(hist) >= 20
    for batch in props:
        for p in batch:
            assert len(p["recipe"]) == S.D and p["fidelity"] in ("insitu", "indent")
            assert np.all((p["u"] >= 0) & (p["u"] <= 1))
            assert p["policy"] == arm


@pytest.mark.parametrize("arm", ["qlognei", "pigp_qlognei", "qnipv", "mf_qnipv", "nipv_then_lognei"])
def test_gp_row_replays_bit_identically(arm):
    _, _, a = _campaign(arm, seed=3, decisions=8, batch=3)
    torch.manual_seed(12345)                       # move torch's global generator between the two rows
    torch.rand(1000)
    np.random.seed(999)
    pol_b, _, b = _campaign(arm, seed=3, decisions=8, batch=3)
    pol_a, _, a2 = _campaign(arm, seed=3, decisions=8, batch=3)
    ua = np.concatenate([[p["u"] for p in d] for d in a])
    ub = np.concatenate([[p["u"] for p in d] for d in b])
    assert ua.shape == ub.shape and np.array_equal(ua, ub), f"{arm} proposals differ between replays"
    assert pol_a.seed_log == pol_b.seed_log
    assert len(pol_b.seed_log) > 0


def test_different_seeds_differ():
    _, _, a = _campaign("qlognei", seed=1, decisions=6, batch=3)
    _, _, b = _campaign("qlognei", seed=2, decisions=6, batch=3)
    assert not np.array_equal(np.array([p["u"] for p in a[-1]]), np.array([p["u"] for p in b[-1]]))


@pytest.mark.parametrize("arm", ["heuristic", "tiered", "qlognei", "pigp_ucb", "hybrid_ucb", "mf_qnipv",
                                 "conventional", "sparse_ei"])
def test_policies_never_call_the_truth(arm, monkeypatch):
    """The hidden-truth check: while a policy decides, every truth function raises."""
    VL = S.VL
    pol = P.make(arm, 0, fast=True)
    lab = L.VirtualLab(0)
    hist = []

    def boom(*a, **k):
        raise AssertionError("a policy called the truth")

    real = {n: getattr(VL.Truth, n) for n in ("state", "height", "props", "targets")}
    for _ in range(8):
        for n in real:
            monkeypatch.setattr(VL.Truth, n, boom)
        props = pol.propose(hist, 3)
        _ = pol.recommend(hist)
        for n, f in real.items():
            monkeypatch.setattr(VL.Truth, n, f)
        if not props:
            continue
        recs = lab.run(np.array([p["recipe"] for p in props]), indent=np.array([p["indent"] for p in props]))
        hist += [dict(u=p["u"], rec=r) for p, r in zip(props, recs)]
    assert len(hist) > 0
    # and the policy modules do not name the truth's internals
    for mod in ("policies.py", "surrogates.py"):
        src = (ROOT / "twin" / mod).read_text()
        for bad in ("Truth(", "TRUTH[", "TRUTH.", ".targets(", "truth_max"):
            assert bad not in src, f"{mod} mentions {bad}"


def test_fast_qnipv_matches_botorch():
    """The exact greedy IPV reduction picks the same runs as BoTorch's qNegIntegratedPosteriorVariance."""
    pol, hist, _ = _campaign("qnipv", seed=5, decisions=6, batch=3)
    pol.data.sync(hist)
    pol.fit()
    rng = np.random.default_rng(0)
    Uc = rng.random((40, S.D))
    Xs = torch.as_tensor(S.stripes_unit(Uc))
    idx_fast, _ = pol._ipv_cost(Uc, Xs, 4, unit=True)
    acqf = pol._acqf("qnipv_botorch", pol.sur.model)
    idx_bt, _ = P.greedy_runs(acqf, Xs, 4)
    assert idx_fast[0] == idx_bt[0]
    assert len(set(idx_fast) & set(idx_bt)) >= 3


def test_interfaces_v01_result_format():
    """History as INTERFACES.md Results with Observation dicts; budget dict; Request fields."""
    lab = L.StubLab(0)
    pol = P.make("qlognei", 0, fast=True)
    hist = []
    for k in range(5):
        reqs = pol.propose(hist, dict(n=3, t_now_h=24.0 * k, fidelities=["insitu", "indent"], approved_box=None),
                           np.random.default_rng([0, 5]))
        for i, q in enumerate(reqs):
            assert set(("recipe", "fidelity", "tag", "priority")) <= set(q)
            rec = lab.run(np.array([q["recipe"]]), indent=np.array([q["indent"]]))[0]
            obs = dict(ok=rec is not None)
            if rec is not None:
                obs.update(t_read_min=rec["t_read"], H_um=rec["H_obs"], rho_g_cm3=rec["rho_obs"],
                           E_MPa=rec["E_obs"], R_recovery=rec["R_obs"])
            hist.append(dict(run_id=len(hist), request=q, obs=obs, t_start_h=1.0, t_result_h=2.0))
    pol.data.sync(hist)
    assert pol.data.n_runs == 15 and len(pol.data.get("yend")) > 0
    # a facility without the indenter: every request is in-situ only
    reqs = P.make("mf_qnipv", 0, fast=True).propose([], dict(n=4, fidelities=["insitu"]))
    assert all(q["fidelity"] == "insitu" for q in reqs)
    # the approved box: every request inside it
    lo, hi = S.lows_highs() if hasattr(S, "lows_highs") else S.VL.lows_highs()
    box_lo = S.from_unit(np.full((1, S.D), 0.3))[0]
    box_hi = S.from_unit(np.full((1, S.D), 0.6))[0]
    pol = P.make("sobol", 0)
    for q in pol.propose([], dict(n=6, approved_box=(box_lo, box_hi))):
        assert np.all(q["u"] >= 0.3 - 1e-9) and np.all(q["u"] <= 0.6 + 1e-9)


def test_conventional_one_factor_at_a_time_and_waits():
    pol = P.make("conventional", 0)
    lab = L.StubLab(0)
    hist = []
    first = pol.propose(hist, 25)
    n_sweep = pol.LEVELS * pol.REPS
    assert len(first) == n_sweep                    # one factor's sweep, then it waits for the results
    U = np.array([p["u"] for p in first])
    varied = np.where(U.std(0) > 1e-9)[0]
    assert list(varied) == [S.NAMES.index(pol.FACTORS[0])]
    assert pol.propose(hist, 25) == []              # nothing new until the sweep's results land
    recs = lab.run(np.array([p["recipe"] for p in first]), indent=np.array([p["indent"] for p in first]))
    hist += [dict(u=p["u"], rec=r) for p, r in zip(first, recs)]
    second = pol.propose(hist, 25)
    U2 = np.array([p["u"] for p in second])
    varied2 = np.where(U2.std(0) > 1e-9)[0]
    assert list(varied2) == [S.NAMES.index(pol.FACTORS[1])]
    j = S.NAMES.index(pol.FACTORS[0])
    # the adopted level of factor 1 is the tallest measured mean
    ok = [r is not None for r in recs]
    lv = np.array([p["u"][j] for p, o in zip(first, ok) if o])
    y = np.array([np.mean(np.log(r["H_obs"][:, -1] + 1)) for r in recs if r is not None])
    means = {round(v, 9): y[np.isclose(lv, v)].mean() for v in np.unique(lv)}
    assert math.isclose(U2[0, j], max(means, key=means.get), abs_tol=1e-9)
    assert sum(p["fidelity"] == "indent" for p in first) == pol.LEVELS   # one indented forest per level
    assert pol.human_decisions and pol.cadence == "weekly"


def test_inflight_runs_are_pending():
    """Asked twice before any new result lands, a GP arm does not propose the same runs again."""
    pol, hist, _ = _campaign("qlognei", seed=2, decisions=5, batch=3)
    a = pol.propose(hist, 3)
    b = pol.propose(hist, 3)
    ua, ub = np.array([p["u"] for p in a]), np.array([p["u"] for p in b])
    assert len(pol.inflight()) == 6
    d = np.min(np.linalg.norm(ua[:, None] - ub[None], axis=2))
    assert d > 1e-6


class _FakeSeedRecord:
    """The part of child 5's twin.seeding.SeedRecord the policies use."""

    def __init__(self, master):
        self.master = master
        self._rngs = {}
        self.fits = []

    def rng(self, name):
        ids = dict(policy=5, design=8, torch=7)
        if name not in self._rngs:
            self._rngs[name] = np.random.default_rng([self.master, ids[name]])
        return self._rngs[name]

    def fit_seed(self, label=""):
        s = int(self.rng("torch").integers(2 ** 31))
        self.fits.append((label, s))
        return s


def test_seed_record_streams_and_fit_seeds():
    sr = _FakeSeedRecord(7)
    pol = P.make("qlognei", 7, fast=True, seed_record=sr)
    lab = L.StubLab(7)
    hist = []
    for _ in range(4):
        props = pol.propose(hist, 3)
        recs = lab.run(np.array([p["recipe"] for p in props]))
        hist += [dict(u=p["u"], rec=r) for p, r in zip(props, recs)]
    assert len(sr.fits) > 0
    assert [s for _, s in sr.fits] == [s for _, _, s in pol.seed_log]
    assert pol.rng is sr.rng("policy") and pol.drng is sr.rng("design")


def test_v02_learns_from_nominal_and_measured_film_never_actual():
    """INTERFACES v0.2: recipe_nominal with film_measured; recipe_actual (the truth's input) is never read."""
    lab = L.StubLab(0)
    x = S.from_unit(np.full((1, S.D), 0.5))[0]
    rec = lab.run(x[None])[0]
    obs = dict(ok=True, t_read_min=rec["t_read"], H_um=rec["H_obs"], rho_g_cm3=rec["rho_obs"], E_MPa=rec["E_obs"],
               R_recovery=rec["R_obs"])
    res = dict(run_id=0, request=dict(recipe=list(x), fidelity="indent"), recipe_nominal=list(x),
               recipe_actual=[float("nan")] * S.D, snapped=True, film_measured=dict(Fe_nm=2.0, AlOx_nm=20.0, sigma=0.01),
               obs=obs, t_start_h=0.0, t_result_h=1.2, cell=0, fidelity="indent", gas_sL={})
    d = S.Data().sync([res])
    u = d.get("runs")[0]
    assert np.all(np.isfinite(u))
    xr = S.from_unit(u[None])[0]
    assert math.isclose(xr[S.I_FE], 2.0, rel_tol=1e-9) and math.isclose(xr[S.I_AL], 20.0, rel_tol=1e-9)
    for mod in ("policies.py", "surrogates.py"):
        src = (ROOT / "twin" / mod).read_text()
        assert '["recipe_actual"]' not in src and "get(\"recipe_actual\")" not in src


def test_cleanroom_lots_snap_and_catalyst_lots_hook():
    lots = [dict(lot=1, Fe=1.0, AlOx=10.0, n_hotel=20, n_cabinet=0), dict(lot=2, Fe=3.0, AlOx=30.0, n_hotel=5,
                                                                          n_cabinet=10)]
    films = {(1.0, 10.0), (3.0, 30.0)}
    budget = dict(n=4, coupon_route="cleanroom", catalyst_lots=lots, fidelities=["insitu", "indent"])
    for arm in ("random", "heuristic", "qlognei", "conventional"):
        pol = P.make(arm, 0, fast=True)
        lab = L.StubLab(0)
        hist = []
        for _ in range(4):
            reqs = pol.propose(hist, budget)
            for q in reqs:
                f = (round(q["recipe"][S.I_FE], 6), round(q["recipe"][S.I_AL], 6))
                assert f in films, (arm, f)
            recs = lab.run(np.array([q["recipe"] for q in reqs])) if reqs else []
            hist += [dict(u=q["u"], rec=r) for q, r in zip(reqs, recs)]
    new = pol_lots = P.make("qlognei", 0, fast=True)
    hist = []
    lab = L.StubLab(1)
    for _ in range(4):
        reqs = new.propose(hist, budget)
        recs = lab.run(np.array([q["recipe"] for q in reqs]))
        hist += [dict(u=q["u"], rec=r) for q, r in zip(reqs, recs)]
    want = pol_lots.catalyst_lots(hist, budget)
    assert want and len(want) <= 2
    lo, hi = S.VL.lows_highs()
    for fe, al in want:
        assert lo[S.I_FE] <= fe <= hi[S.I_FE] and lo[S.I_AL] <= al <= hi[S.I_AL]
        assert (round(fe, 6), round(al, 6)) not in films


def test_truth2_lab_runs_child2_truth_hidden():
    """Child 2's truth behind the loop (skipped until twin/truth.py is importable): a GP arm runs a few decisions
    while every public method of child 2's Truth raises during propose, and the loop finds the oracle maximum."""
    T = pytest.importorskip("twin.truth")
    lab = L.TwinTruthLab(3)
    assert lab.truth_seed == 3 and 5000 < lab.true_max() < 20000
    pol = P.make("ucb", 3, fast=True)
    hist = []
    for k in range(3):
        saved = {}
        for name in ("sample", "expected_batch"):
            saved[name] = getattr(T.Truth, name)
            setattr(T.Truth, name, lambda *a, **kw: (_ for _ in ()).throw(AssertionError("policy touched the truth")))
        try:
            props = pol.propose(hist, dict(n=3, fidelities=["insitu", "indent"]))
        finally:
            for name, f in saved.items():
                setattr(T.Truth, name, f)
        recs = lab.run(np.array([p["recipe"] for p in props]), indent=np.array([p["indent"] for p in props]))
        hist += [dict(u=p["u"], rec=r) for p, r in zip(props, recs)]
    assert len(hist) == 9 and sum(r["rec"] is not None for r in hist) >= 7


@pytest.mark.parametrize("arm", ["qlognei", "mf_qnipv", "hybrid_ucb"])
def test_no_refit_when_nothing_new_landed(arm):
    """Child 1's facility asks again before the next result lands: the second call keeps the fitted model (no new
    fit seed drawn) and still proposes new runs (the first call's runs are pending)."""
    pol, hist, _ = _campaign(arm, decisions=8, batch=3)
    fits = lambda: sum(1 for k, purpose, s in pol.seed_log if purpose in ("fit", "nn"))
    budget = dict(n=2, fidelities=["insitu", "indent"])
    a = pol.propose(hist, budget)
    n1 = fits()
    b = pol.propose(hist, budget)
    assert fits() == n1, "refit without new data"
    ua, ub = np.array([r["u"] for r in a]), np.array([r["u"] for r in b])
    assert len(b) == 2 and not any(np.allclose(x, y) for x in ub for y in ua)


def test_decision_window_serves_a_plan():
    """window_h (child 5's sizing): the first ask plans plan_runs runs and serves n; later asks inside the window are
    served from that plan with no new fit or acquisition; after the window, or when the approved box changes, the
    policy decides again. Without t_now_h (the policy loop) nothing changes."""
    pol, hist, _ = _campaign("qlognei", decisions=6, batch=3, window_h=24.0, plan_runs=8)
    budget = lambda t, **kw: dict(n=2, fidelities=["insitu", "indent"], t_now_h=t, **kw)
    a = pol.propose(hist, budget(100.0))
    k, n_seeds = pol.k, len(pol.seed_log)
    b = pol.propose(hist, budget(101.0))
    c = pol.propose(hist, budget(110.0))
    assert pol.k == k and len(pol.seed_log) == n_seeds, "decided again inside the window"
    U = np.array([r["u"] for r in a + b + c])
    assert len(U) == 6 and len(np.unique(np.round(U, 9), axis=0)) == 6
    assert all("planned at 100.0 h" in r["why"] for r in b + c)
    d = pol.propose(hist, budget(125.0))                        # the window has closed
    assert pol.k == k + 1 and len(d) == 2
    lo, hi = S.VL.lows_highs()
    e = pol.propose(hist, budget(126.0, approved_box=(lo, (np.asarray(lo) + np.asarray(hi)) / 2)))
    assert pol.k == k + 2                                        # a new approved box: decide again
    assert all(np.all(np.asarray(r["recipe"]) <= (np.asarray(lo) + np.asarray(hi)) / 2 + 1e-9) for r in e)


def test_conventional_fills_idle_furnace_only_with_a_clock():
    """With a clock (child 1's facility) the conventional lab grows baseline replicates while a sweep's results are
    out, grow-only and at most a day's runs outstanding; the next sweep starts after the sweep's runs and the fill
    runs before it (one furnace, first in, first out). Without a clock (the policy loop) it waits, as before."""
    lab = L.LABS["stub"](0)
    for clock in (False, True):
        pol = P.make("conventional", 0)
        hist = []
        b = lambda: dict(n=4, fidelities=["final", "indent"], **({"t_now_h": 1.0} if clock else {}))
        asks = [pol.propose(hist, b()) for _ in range(4)]     # the sweep's 10 runs, asked 4 at a time, then more
        runs = [r for a in asks for r in a]
        sweep1 = [r for r in runs if "one factor at a time" in r["why"]]
        fill = [r for r in runs if "baseline replicate" in r["why"]]
        assert len(sweep1) == 10
        if not clock:
            assert fill == [] and asks[3] == []
            continue
        assert len(fill) == 3 and not any(any(r["indent"]) for r in fill)   # a day's runs, grow-only
        recs = lab.run(np.array([r["recipe"] for r in sweep1]), indent=np.array([r["indent"] for r in sweep1]))
        hist += [dict(u=r["u"], rec=x) for r, x in zip(sweep1, recs)]
        more = pol.propose(hist, b())                        # the sweep's results are in: the next sweep starts
        assert len(more) == 4 and all("x_C2H4" in r["why"] for r in more)
        assert pol.sweep["start"] == 13                      # after the 10 sweep runs and the 3 fill runs


@pytest.mark.parametrize("arm", ["qlognei", "ucb", "pigp_qlognei"])
def test_tabulated_decision_matches_direct(arm):
    """Above TABULATE_ABOVE tested stripes qLogNEI and UCB score candidates on one joint posterior per decision
    (S.tabulate; child 5 found the direct path takes tens of CPU-minutes a decision at 850 stripes). With the
    baseline cap wide open the table must pick the runs the direct BoTorch path picks, draw the same seeds and give
    the same acquisition values to round-off; with the cap at 4 stripes it still proposes a full batch."""
    _, hist, _ = _campaign(arm, decisions=10, batch=3)
    infl = hist[-2:]                                  # two runs still in flight: pending points
    out = {}
    for mode, (above, cap) in dict(direct=(10 ** 9, 10 ** 9), table=(0, 10 ** 9), capped=(0, 4)).items():
        pol = P.make(arm, 0, fast=True)
        pol.TABULATE_ABOVE, pol.BASELINE_MAX = above, cap
        pol.data.sync(hist[:-2])
        pol.inflight = lambda: np.array([h["u"] for h in infl])
        U, info = pol._propose(4)
        out[mode] = (U, np.array([i["acq"] for i in info]), list(pol.seed_log))
    (Ud, ad, sd), (Ut, at, st), (Uc, ac, sc) = out["direct"], out["table"], out["capped"]
    assert np.array_equal(Ud, Ut), f"{arm}: the table picked other runs"
    assert sd == st == sc, "the table path drew other seeds"
    assert np.allclose(ad, at, rtol=0, atol=1e-9)
    assert len(Uc) == 4 and np.all(np.isfinite(ac))
