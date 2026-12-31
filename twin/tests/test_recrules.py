"""The recommendation study's rules and confirmation runs (issue 72, 2026-12-31; twin/report/recrules.py).

    python -m pytest twin/tests/test_recrules.py -q          # about a minute

What they check:
  - the corrected posterior: a recipe the model covers (no leftover variance) keeps the model's mean; one it can't
    represent is read from its own repeats, more so the more repeats; the variance follows the Gaussian update;
  - exact repeats are grouped, near ones are not;
  - confirmation picks repeat only the leading recipes, the "even" allocation cycles through them, and a given
    generator gives the same picks;
  - a capped full log (STANDIN_FULL_LOG_TOP) keeps every stripe a rule could pick, and replay.py reads it back
    with the others never picked;
  - the twin's sparse arm with the rule and the confirmation runs: repeats are matched to their leaders by request
    id, the recommendation is a tested recipe, and with both options off the arm proposes exactly what it did.
"""
from __future__ import annotations

import sys
import warnings
from pathlib import Path

import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "twin" / "report"))
sys.path.insert(0, str(ROOT / "twin" / "report" / "rec"))
sys.path.insert(0, str(ROOT / "simulation" / "campaign"))
warnings.filterwarnings("ignore")

import recrules as RR  # noqa: E402

torch.set_num_threads(1)


def test_corrected_posterior_limits():
    Ue = np.array([[0.1] * 3, [0.1] * 3, [0.1] * 3, [0.5] * 3, [0.9] * 3])
    yend = np.array([2.0, 2.2, 2.4, 1.0, 3.0])
    inv, counts, first = RR.groups(Ue)
    assert list(counts) == [3, 1, 1] and list(first) == [0, 3, 4]
    mu = np.full(5, 1.5)
    vw = np.full(5, 0.01)
    sig2 = 0.04
    # no leftover: the model's mean and variance stand
    mean, var, ybar = RR.corrected(mu, vw, np.zeros(5), yend, inv, counts, first, sig2)
    assert np.allclose(mean, 1.5) and np.allclose(var, 0.01) and np.allclose(ybar, [2.2, 1.0, 3.0])
    # a large leftover: the recipe's own readings, shrunk by sig2 / (sig2 + n lam)
    lam = np.full(5, 1.0)
    mean, var, _ = RR.corrected(mu, vw, lam, yend, inv, counts, first, sig2)
    c3, c1 = 3 / (sig2 + 3), 1 / (sig2 + 1)
    assert np.allclose(mean, [1.5 + c3 * 0.7, 1.5 + c1 * -0.5, 1.5 + c1 * 1.5])
    assert np.allclose(var, [0.01 + sig2 / (sig2 + 3), 0.01 + sig2 / (sig2 + 1), 0.01 + sig2 / (sig2 + 1)])
    # more repeats pull harder toward the readings
    assert mean[0] - 1.5 > c1 * 0.7 - 1e-12


def test_groups_exact_only():
    Ue = np.array([[0.2, 0.3], [0.2, 0.3], [0.2, 0.3 + 1e-6], [0.7, 0.1]])
    inv, counts, first = RR.groups(Ue)
    assert inv[0] == inv[1] and inv[2] != inv[0] and len(counts) == 3


class _GP:
    def __init__(self, n_feat, rng):
        self.mean, self.os, self.noise = 0.0, 1.0, 0.02
        self.P = torch.eye(n_feat, dtype=torch.float64) * 0.01
        self.b = torch.as_tensor(rng.normal(0, 10, n_feat))
        self.Z = torch.zeros(4, 3, dtype=torch.float64)


class _Model:
    """Just what stripe_posterior and FullLog.decision read."""

    def __init__(self, n, n_feat=6, seed=0):
        rng = np.random.default_rng(seed)
        self.gp = _GP(n_feat, rng)
        self.F_end = torch.as_tensor(rng.normal(0, 0.3, (n, n_feat)), dtype=torch.float32)
        self.n_fit, self.hyp = 1, (np.ones(3), 1.0, 0.02, 0.0)


def test_confirm_picks_lead_and_repeat():
    rng = np.random.default_rng(0)
    n = 40
    Ue = rng.random((n, 3))
    Ue[5] = Ue[2]                                   # one recipe read twice
    model = _Model(n)
    yend = rng.normal(0, 1, n)
    U, leads, info = RR.confirm_picks(model, Ue, yend, 12, np.random.default_rng(1), k=4, alloc="even")
    assert len(U) == 12 and len(leads) == 12
    assert set(leads) <= set(info["leaders"]) and len(set(leads)) == 4      # "even": each of the 4 leaders in turn
    for u, j in zip(U, leads):
        assert np.array_equal(u, Ue[j])
    a = RR.confirm_picks(model, Ue, yend, 9, np.random.default_rng(7), k=6, alloc="top2")
    b = RR.confirm_picks(model, Ue, yend, 9, np.random.default_rng(7), k=6, alloc="top2")
    assert a[1] == b[1] and set(a[1]) <= set(a[2]["leaders"])
    kg = RR.confirm_picks(model, Ue, yend, 5, np.random.default_rng(0), k=6, alloc="kg")
    assert set(kg[1]) <= set(kg[2]["leaders"])


class _DS:
    def __init__(self, n_obs):
        self.yH = np.zeros(n_obs)

    def get(self, key):
        return self.yH


def test_capped_full_log_round_trip(tmp_path, monkeypatch):
    import replay as REP
    monkeypatch.setenv("STANDIN_FULL_LOG", str(tmp_path))
    monkeypatch.setenv("STANDIN_FULL_LOG_TOP", "8")
    n = 50
    model = _Model(n, seed=3)
    log = RR.FullLog("cap_test")
    mu, vw, lam = RR.stripe_posterior(model)
    j_def = int(np.argmax(mu))
    log.decision(model, _DS(10), 1.0, "ei", 4, 1, 1, j_def, 7, 0.5, 0.4)

    class _Book:
        run, dec, role, day = [0] * n, [0] * n, [2] * n, [1.0] * n

        def arrays(self):
            return np.zeros(n), np.zeros(n)

    class _D2:
        def get(self, key):
            return np.zeros((n, 3)) if key in ("Uend", "UH") else np.zeros(n)

    path = log.save(_D2(), _Book(), dict(seed=0, Hmax=1.0))
    d = REP.load(path)
    assert int(d["d_n_end"][0]) == n and 8 <= int(d["d_n_log"][0]) < n
    M, V, L = REP.post_at(d, 0)
    assert len(M) == n and int(np.argmax(M)) == j_def
    keep = d["post_idx"]
    assert 7 in keep and j_def in keep
    ucb = mu + 2 * np.sqrt(vw + lam)
    assert set(np.argsort(-ucb, kind="stable")[:8]) <= set(keep.tolist())
    assert np.allclose(M[keep], mu[keep], atol=1e-5) and np.all(M[np.setdiff1d(np.arange(n), keep)] == -1e9)


def _twin_campaign(film_sd=0.0, **kw):
    """The stub loop; with ``film_sd`` each entry carries the run's film as if measured (unit-cube noise on Fe and
    Al2O3, as surrogates.entry reads the metrology station's film in the twin) beside the request it answers."""
    from twin import policies as P
    from twin import policy_loop as L
    from twin import surrogates as S
    pol = P.make("sparse_hybrid", 0, fast=True, switch_runs=12, **kw)
    lab = L.LABS["stub"](0)
    rng = np.random.default_rng(5)
    hist, props_all = [], []
    for _ in range(12):
        props = pol.propose(hist, dict(n=4, fidelities=["insitu", "indent"]))
        recs = lab.run(np.array([p["recipe"] for p in props]), indent=np.array([p["indent"] for p in props]))
        for p, r in zip(props, recs):
            if film_sd:
                u = p["u"].copy()
                u[[S.I_FE, S.I_AL]] = np.clip(u[[S.I_FE, S.I_AL]] + film_sd * rng.standard_normal(2), 0.0, 1.0)
                hist.append(dict(u=u, rec=r, req_id=p.get("req_id"), request=dict(req_id=p.get("req_id"), u=p["u"])))
            else:
                hist.append(dict(u=p["u"], rec=r, req_id=p.get("req_id")))
        props_all.append(props)
    return pol, hist, props_all


def test_twin_sparse_arm_confirmation_runs():
    sweep = dict(share=0.25, levels=5, span=0.25, shrink=0.6, center="leader", first="full")
    pol, hist, props = _twin_campaign(sweep=sweep, rec="corr_lcb", rec_opts=dict(kappa=1.0, sig2="model"),
                                      confirm=dict(share=0.5, k=3, alloc="top2", sig2="model"))
    conf = [p for b in props for p in b if p["why"].startswith(pol.CONF_WHY)]
    assert pol.n_confirm == len(conf) > 0
    u = pol.recommend(hist)                         # the arm reads the last batch's results here
    assert any(np.array_equal(u, v) for v in pol.data.get("Uend"))
    landed = sum(1 for e in hist if e["req_id"] in {p["req_id"] for p in conf} and e["rec"] is not None)
    assert pol.n_confirm_matched == landed and len(pol._cf_grp) == landed and not pol._cf_req
    inv, counts, first = pol._groups()
    assert counts.max() >= 2
    for j, lead in pol._cf_grp.items():
        assert inv[j] == inv[lead] and lead < j


def test_twin_confirmation_matched_when_the_film_is_measured():
    """In the twin each run's film is the measured one, so two runs of the same request differ in Fe and Al2O3; the
    repeats must still join their leader (they did not before the request carried its leader: 0 of 364 matched)."""
    sweep = dict(share=0.25, levels=5, span=0.25, shrink=0.6, center="leader", first="full")
    pol, hist, props = _twin_campaign(film_sd=0.01, sweep=sweep, rec="corr_lcb", rec_opts=dict(kappa=1.0, sig2="pool"),
                                      confirm=dict(share=0.5, k=3, alloc="top2", sig2="pool"))
    conf = [p for b in props for p in b if p["why"].startswith(pol.CONF_WHY)]
    pol.recommend(hist)
    landed = sum(1 for e in hist if e["req_id"] in {p["req_id"] for p in conf} and e["rec"] is not None)
    assert landed > 0 and pol.n_confirm_matched == landed
    inv, counts, _ = pol._groups()
    assert counts.max() >= 2
    for p in conf:                                  # each repeats its leader run's requested design exactly
        j, _pos = p["cf"]
        assert np.allclose(p["u"], pol._stripe_req[j])
    fp = pol.final_picks(hist)                      # what twin/bench.py scores on the truth (policy_extra["final"])
    U = pol.data.get("Uend")
    assert np.allclose(fp["rec_u"], U[fp["j_rec"]]) and np.allclose(fp["def_u"], U[fp["j_def"]])
    assert fp["rule"] == "corr_lcb" and fp["rec_reads"] >= 1 and fp["def_reads"] >= 1 and fp["n_stripes"] == len(U)


def test_twin_sparse_arm_unchanged_when_off():
    sweep = dict(share=0.25, levels=5, span=0.25, shrink=0.6, center="leader", first="full")
    pa, _, a = _twin_campaign(sweep=sweep)
    _, _, b = _twin_campaign(sweep=sweep, rec=None, confirm=None)
    assert pa.row_extra() is None                   # so twin/bench.py adds no policy_extra and asks no final picks
    ua = np.concatenate([[p["u"] for p in d] for d in a])
    ub = np.concatenate([[p["u"] for p in d] for d in b])
    assert np.array_equal(ua, ub)


def test_twin_watch_takes_the_tallest_recent_sweep_stripes():
    sweep = dict(share=0.5, levels=5, span=0.25, shrink=0.6, center="leader", first="full")
    pol, hist, props = _twin_campaign(sweep=sweep, rec="corr_lcb", rec_opts=dict(kappa=1.0, sig2="model"),
                                      confirm=dict(share=0.25, k=3, alloc="top2", sig2="model", watch=2,
                                                   watch_last=22))
    pol.recommend(hist)
    sw = [p for b in props for p in b if p["why"].startswith(pol.SWEEP_WHY)]
    assert sw and pol._sw_stripes and not pol._sw_req.intersection(e["req_id"] for e in hist)
    w = pol._watch()
    y = pol.data.get("yend")
    last = np.array(pol._sw_stripes[-66:])
    assert set(w) <= set(last.tolist()) and len(w) == 2
    assert min(y[w]) >= np.sort(y[last])[-2] - 1e-12
