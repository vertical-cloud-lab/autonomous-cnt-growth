#!/usr/bin/env python3
"""Policies for the CNT twin: what to grow, and whether to indent it, next (twin child 4, issue 72).

The CNT counterpart of byu-vcl's ``vertical-lab/twin/policies.py`` (branch claude/twin-round6) and of its round-2
and round-3 policies (``twin/opt/policies2.py``, ``policies3.py``). Every policy is a named arm: ``make(name, seed)``.

The call, as ``twin/INTERFACES.md`` v0.2 section 3 fixes it (child 1; ``surrogates.entry`` is the one adapter):

    pol = make("qlognei", seed=3, seed_record=sr)     # sr: twin.seeding.SeedRecord (child 5), optional
    batch = pol.propose(history, budget, rng)         # history: list[Result]; budget: dict(n=..., ...) or an int
    pol.observe(result)                               # optional; a no-op here (propose reads the history)
    pol.catalyst_lots(history, budget, rng)           # optional (GP arms): the films worth a new cleanroom lot
    u_best = pol.recommend(history)                   # the recipe the policy would report as its best (unit cube)

``batch`` is a list of ``Request`` dicts: ``recipe`` (ten physical values in NAMES order), ``fidelity`` ("insitu"
or "indent"; the multi-fidelity arm picks, the others indent every run unless the facility cannot), ``tag`` (why,
in a few words) and ``priority`` (the acquisition value), plus fields the facility may ignore: ``u`` (unit design),
``x`` (named recipe), ``indent`` (per stripe), ``why``, ``policy``, ``decision``. ``budget["fidelities"]`` limits
the fidelities, and ``budget["approved_box"]`` (physical lo, hi) the recipes: candidates are drawn inside it. On the
cleanroom coupon route (``budget["coupon_route"]``), Fe and Al2O3 come from the lots in the hotel
(``budget["catalyst_lots"]``): candidates take a lot's film and every request is snapped to the nearest lot (log
distance), as the facility would, so a policy scores what will actually grow. The model learns from
``recipe_nominal`` with the measured film (``film_measured``), never from ``recipe_actual``.

Seeds. With a SeedRecord, a policy draws its choices from the record's ``policy`` stream, its candidate sets and
Sobol scrambles from the ``design`` stream, and every torch seed from ``fit_seed`` (in order); without one, from
streams derived from (seed, crc32(name)) and per-fit seeds derived from (seed, name, decision, purpose). An ``rng``
passed to ``propose`` (the facility's policy stream) is adopted on the first call and kept: no stream switches
mid-replay. Every seed used is in ``seed_log``.

Ported from byu-vcl (what fits CNT growth):

  random       a random recipe each time; the pre-registered random baseline
  sobol        a scrambled Sobol design in order (policies2.Sobol)
  grid         a 3-level full factorial over the ten inputs in random order (the campaign run's grid)
  heuristic    a grower without a model (policies2.Heuristic): reference recipes first (BYU's hot-wall recipe,
               Oliver et al. 2013's standard, a water-assisted recipe), then one or two inputs up or down from one
               of the two best measured stripes
  tiered       the funnel (policies.Tiered): screen 256 Sobol recipes with the cheap physics node (the kinetic
               model at an expert's starting parameters), keep those it calls forests, rank them by a grower's rule
               of thumb, grow the 24 best in order; screen the next 256 when the list runs out (no stopping rule)
  tiered_mis   the funnel with a mis-specified rule of thumb (each weight off by a lognormal factor, sigma 0.4,
               drawn per seed from its own stream; policies.TieredMis)
  cost_aware   expected improvement per instrument-minute from one GP (policies.CostAware's EI per dollar; cost
               per fidelity a placeholder until child 3's econ API), batches spread by policies2.GPBO's distance
               penalty

Added for CNT growth:

  qnipv, qnipv_cost        dataset building: the integrated posterior variance over a fixed Sobol reference set of
                           256 recipes (per seed), reduced greedily and exactly from the joint posterior covariance
                           (surrogates.greedy_ipv); the cost-aware form divides by the run's cell minutes.
                           ``qnipv_botorch`` is the same criterion through BoTorch's qNegIntegratedPosteriorVariance
                           (fantasy models; slower), kept to validate the fast form
  qlognei, ucb             optimization: qLogNoisyExpectedImprovement and qUpperConfidenceBound (beta = 4, i.e. 2 sd,
                           as the campaign run's BETA_SQRT). Above 512 tested stripes both score candidates on one
                           joint posterior per decision (surrogates.tabulate), and qLogNEI's noisy baseline is the
                           64 tested stripes with the highest posterior mean (GPArm._greedy_table)
  pigp_*                   the same acquisitions on the physics-informed GP (kinetic-model mean, surrogates.PIGP)
  hybrid_ucb               the hybrid mechanistic plus residual-ML model (kinetic model + MLP ensemble), UCB
  mf_qnipv                 multi-fidelity, cost-aware dataset building: each candidate run is either grown only
                           (cheap: in-situ height) or grown and indented (dear: plus the modulus), scored by the
                           exact reduction of the height and modulus models' integrated variance per minute, on a
                           two-output (multi-task) GP
  nipv_then_lognei         qNIPV first, then qLogNEI (switch rule in NIPVThenOpt; no stopping rule)
  conventional             the manual lab as Rob's group runs a hot-wall furnace today: one factor at a time
                           around the group's recipe, a week planned at a time by a person (Conventional)
  sparse_*                 the campaign run's long-horizon arms (simulation/campaign/engine.py: inducing-point GP,
                           exact greedy batches) behind this interface, for the 1-, 2-, 5- and 10-year grids

Every GP arm starts from the same seven-recipe Sobol design (the campaign run's common first batch; DAL #275's
lesson that a policy's lead must not be only a warm start). Every BoTorch fit and every acquisition runs inside
``torch.random.fork_rng`` with a seed derived from (policy seed, decision, purpose) and logged in ``seed_log``.
"""
from __future__ import annotations

import math
import warnings
import zlib

import numpy as np
import torch
from scipy.stats import norm, qmc

try:
    from twin import acqopt as A
    from twin import surrogates as S
except ImportError:   # run from inside twin/
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from twin import acqopt as A
    from twin import surrogates as S

warnings.filterwarnings("ignore", message=".*balance properties of Sobol.*")
D, NAMES, I_TG, I_FE = S.D, S.NAMES, S.I_TG, S.I_FE
PURPOSE = dict(fit=1, acq=2, sampler=3, cand=4, kin=5, nn=6, ref=7, init=8, fit_E=9, ga=10)
INTERFACES = "0.2"           # twin/INTERFACES.md version this module implements
# What counts as "in flight" (issue 72, 2026-12-25). "id": each request carries a ``req_id``; a run leaves the pending
# set when a result with its id lands (a fault included), when the facility's ``budget["open_requests"]`` no longer
# lists it (dropped before it started), or, where the facility gives no such list, after PENDING_TTL_H hours (or
# PENDING_TTL_DECISIONS decisions with no clock) with no word. "recipe": the old matching of proposals to the
# history's recipes, which never cleared a run whose measured film differed from the proposal (96 % of runs); kept
# only so the old rows can be rerun and compared (make(..., pending_match="recipe")).
PENDING_MATCH = ("id", "recipe")
# How a BO arm searches its acquisition function (issue 72, 2026-12-25). "optimize": every pick of a greedy batch is
# optimized over the continuous recipe space, multi-start L-BFGS-B from the best of the old candidate list
# (twin/acqopt.py); "list": the old way, the best of the fixed candidate list (512 Sobol + 256 local, 192 for
# mf_qnipv, 512 or 1,024 for the sparse arms), kept only to rerun and compare the old rows
# (make(..., acq_search="list")).
ACQ_SEARCH = ("optimize", "list")
PENDING_TTL_H = 14 * 24.0
PENDING_TTL_DECISIONS = 200


def _check_interfaces():
    """Soft check against the package's INTERFACES_VERSION (child 1's twin/__init__.py) when it is present."""
    try:
        import twin
        v = getattr(twin, "INTERFACES_VERSION", None)
    except Exception:
        v = None
    if v is not None and v.split(".")[:2] != INTERFACES.split(".")[:2]:
        warnings.warn(f"twin.policies implements INTERFACES {INTERFACES}, the package is at {v}")
    return v


def common_designs(name):
    """Child 5's common seed designs (twin/seeding.py, e.g. "cnt7"), unit cube, or None if not available."""
    try:
        from twin import seeding
        return np.asarray(seeding.designs_unit(name), float)
    except Exception:
        return None

# ------------------------------------------------------------------ cost per fidelity
INDENT_MIN_PER_STRIPE = 15.0   # min of indenter time per indentation with its recovery hold (operations model: 10-15)
# Child 3's marginal consumables (claude/twin-econ at 839fc36, twin/econ_out/lines.csv, read 2026-12-12 23:30 UTC):
# the autonomous lab's consumables, cleanroom-coupon route, $50,185 a year (mid; $33,779 to $77,016) over 5,736 runs;
# indenter punches $67.74 a year for 5,645 tests. Running costs (electricity, cooling, service) are per hour of cell
# time and are carried by the minutes cost.
ECON_SNAPSHOT = dict(grow_usd=(50185.4 - 67.74) / 5736.34, indent_usd=67.74 / 5645.11,
                     source="child 3 twin/econ_out/lines.csv at 839fc36 (autonomous, cleanroom route, mid prices)")
COST_SOURCE = ("minutes (default): cell minutes of a run (55.3 min + growth time, operations model) plus 15 indenter "
               "minutes per indented stripe; dollars: child 3's marginal consumables, $8.74 a run and $0.012 a test "
               "(twin/econ_out/lines.csv when present, else ECON_SNAPSHOT)")


def econ_costs():
    """Marginal consumable cost of a grown run and of an indentation test, from child 3's twin/econ_out/lines.csv and
    summary.json when they are present, else the dated snapshot above."""
    import csv
    import json
    from pathlib import Path
    d = Path(__file__).resolve().parent / "econ_out"
    try:
        rows = list(csv.DictReader(open(d / "lines.csv")))
        act = json.loads((d / "summary.json").read_text())["arms"]["autonomous"]["activity"]
        seen, tot, tips = set(), 0.0, 0.0
        for r in rows:
            if r["arm"] != "autonomous" or r["category"] != "consumables" or (r["sub"], r["item"]) in seen:
                continue
            seen.add((r["sub"], r["item"]))
            tot += float(r["mid"])
            tips += float(r["mid"]) if r["sub"] == "indenter_tips" else 0.0
        return dict(grow_usd=(tot - tips) / act["runs"], indent_usd=tips / act["tested"], source=str(d / "lines.csv"))
    except Exception:
        return dict(ECON_SNAPSHOT)


def run_cost(U_runs, n_indent=0, unit="minutes"):
    """Cost of each run at a fidelity: instrument minutes (cell plus indenter) or marginal consumable dollars."""
    n_indent = np.asarray(n_indent, float)
    if unit == "dollars":
        c = econ_costs()
        return np.full(len(U_runs), c["grow_usd"]) + c["indent_usd"] * (n_indent > 0)
    return S.cycle_min(U_runs) + INDENT_MIN_PER_STRIPE * n_indent


# ------------------------------------------------------------------ reference recipes (what growers start from)
def _unit(rec):
    return S.to_unit(np.array([[rec[n] for n in NAMES]]))[0]


def _h2_share(x_c2h4, x_h2):
    return x_h2 / min(0.6, 1.0 - x_c2h4)


REF_RECIPES = [
    ("BYU hot-wall recipe: 750 C, H2/C2H4 400/700 sccm, 3 nm Fe on 30 nm Al2O3, 5 min (Song 2011, Moulton 2010)",
     dict(T_s=750.0, Fe=3.0, AlOx=30.0, x_C2H4=700 / 1100, s_H2=_h2_share(700 / 1100, 400 / 1100), f_He=0.0,
          water=10.0, Q=1100.0, T_p=25.0, t_g=5.0)),
    ("Oliver et al. 2013 standard: 775 C, He/H2/C2H4 400/100/100 sccm, 10 min, about 12 ppm water",
     dict(T_s=775.0, Fe=1.0, AlOx=10.0, x_C2H4=100 / 600, s_H2=_h2_share(100 / 600, 100 / 600), f_He=1.0,
          water=12.0, Q=600.0, T_p=25.0, t_g=10.0)),
    ("water-assisted recipe: 750 C, 10 % C2H4 in He/H2, 1 nm Fe on 10 nm Al2O3, water at 1:1000 of C2H4, 10 min "
     "(the Hata 2004 / Futaba 2005 ratio; flows assumed)",
     dict(T_s=750.0, Fe=1.0, AlOx=10.0, x_C2H4=0.10, s_H2=0.4, f_He=1.0, water=100.0, Q=1000.0, T_p=25.0,
          t_g=10.0)),
]


# ------------------------------------------------------------------ base
class Policy:
    name = "base"
    family = "heuristic"        # heuristic | gp | conventional | sparse
    human_decisions = False     # True: a person decides, inside the facility's decision window (review)
    cadence = "batch"           # "batch": whenever slots free up; "weekly": a week's runs at a time
    insitu = True               # learns from in-situ readings as well as final heights

    def __init__(self, seed=0, name=None, fast=False, seed_record=None, seeding=None, **kw):
        self.name = name or self.name
        self.seed = int(seed)
        self.sid = zlib.crc32(self.name.encode())
        self.sr = seed_record
        if seed_record is not None:
            self.rng = seed_record.rng("policy")
            try:
                self.drng = seed_record.rng("design")
            except KeyError:              # a SeedRecord without child 5's design stream
                self.drng = self.rng
        else:
            self.rng = np.random.default_rng([self.seed, 5, self.sid])
            self.drng = np.random.default_rng([self.seed, 8, self.sid])
        self._rng_adopted = seed_record is not None
        self.data = S.Data(insitu=self.insitu)
        self.k = 0
        self.seed_log = []
        self.fast = fast
        self.kw = kw
        self.seeding = seeding
        self.seed_queue = None
        if seeding:
            U = common_designs(seeding)
            if U is None:
                raise ValueError(f"seed design set {seeding!r} needs twin/seeding.py (child 5)")
            self.seed_queue = [(u, f"common seed design {seeding} #{i + 1}") for i, u in enumerate(U)]
        self.box = None
        self.lots = None            # (Fe, AlOx) of the cleanroom lots in the hotel, when the route has lots
        self.fidelities = ("insitu", "indent")
        self.interfaces_pkg = _check_interfaces()
        self.proposed = []          # unit designs of every run this policy asked for, in order
        self.pending_match = kw.get("pending_match", "id")
        if self.pending_match not in PENDING_MATCH:
            raise ValueError(f"pending_match must be one of {PENDING_MATCH}, not {self.pending_match!r}")
        self._req_n = 0             # requests issued (the counter in each req_id)
        self._req_open = {}         # req_id -> dict(u, t, k) of requests issued and not yet heard back
        self._hist_seen = 0         # history entries already scanned for request ids
        self.pending_log = dict(issued=0, landed=0, faulted=0, dropped=0, expired=0, by_recipe=0)
        self.acq_search = kw.get("acq_search", "optimize")
        if self.acq_search not in ACQ_SEARCH:
            raise ValueError(f"acq_search must be one of {ACQ_SEARCH}, not {self.acq_search!r}")
        self.search_cfg = dict(A.SEARCH_DEFAULTS, **(kw.get("search_cfg") or {}))
        self.search_stats = []      # per pick: (decision, kind, value, raw best, optimized?, iterations, status, CPU s)
        self.dlog = None            # twin.acqopt.DecisionLog, opened at the first search when TWIN_DECISION_LOG is set
        # an optional decision window (child 5's sizing, issue 72): plan about a day's runs at once and serve the
        # facility's asks from that plan until the window closes, instead of deciding at every ask
        self.window_h = kw.get("window_h")
        self.plan_runs = int(kw.get("plan_runs", 16))
        self._plan, self._plan_t, self._plan_ctx = [], None, None

    # seeds
    def tseed(self, purpose):
        """The torch seed of this decision's ``purpose`` (a fit, an acquisition, a sampler), logged."""
        if self.sr is not None:
            s = int(self.sr.fit_seed(f"{self.name}:{purpose}:{self.k}"))
        else:
            s = S.derive_seed(self.seed, self.sid, self.k, PURPOSE[purpose])
        self.seed_log.append((self.k, purpose, s))
        return s

    def describe(self):
        return dict(name=self.name, family=self.family, seed=self.seed, human_decisions=self.human_decisions,
                    cadence=self.cadence, insitu=self.insitu, decisions=self.k, seeding=self.seeding,
                    interfaces=INTERFACES, interfaces_pkg=self.interfaces_pkg,
                    streams="SeedRecord policy/design/torch" if self.sr is not None else
                    f"default_rng([seed, 5 | 8, crc32(name)={self.sid}]); torch derive_seed(seed, crc32(name), "
                    "decision, purpose) under fork_rng",
                    pending_match=self.pending_match, acq_search=self.acq_search)

    # the call
    def propose(self, history, budget, rng=None):
        if isinstance(budget, dict):
            n = int(budget.get("n", budget.get("runs", 0)))
            if budget.get("fidelities"):
                self.fidelities = tuple(budget["fidelities"])
            box = budget.get("approved_box")
            self.box = None if box is None else (S.to_unit(np.asarray(box[0], float)[None])[0],
                                                 S.to_unit(np.asarray(box[1], float)[None])[0])
            lots = budget.get("catalyst_lots")
            if budget.get("coupon_route", "cleanroom") == "cleanroom" and lots:
                lots = [(float(l["Fe"]), float(l["AlOx"])) for l in lots if l.get("n_hotel", 1) > 0]
                self.lots = lots or None
            else:
                self.lots = None
        else:
            n = int(budget)
        if rng is not None and not self._rng_adopted:
            self.rng, self._rng_adopted = rng, True
        self.data.sync(history)
        self._note_history(history, budget)
        if n <= 0:
            return []
        t_now = budget.get("t_now_h") if isinstance(budget, dict) else None
        windowed = bool(self.window_h) and t_now is not None
        if windowed:
            ctx = (None if self.box is None else (tuple(np.round(self.box[0], 9)), tuple(np.round(self.box[1], 9))),
                   None if self.lots is None else tuple(self.lots), self.fidelities)
            if (self._plan and len(self._plan) >= n and ctx == self._plan_ctx
                    and float(t_now) < self._plan_t + float(self.window_h)):
                out, self._plan = self._plan[:n], self._plan[n:]
                return self._issue([dict(r, why=r["why"] + f" (planned at {self._plan_t:.1f} h)") for r in out], t_now)
            n_ask, n = n, max(n, self.plan_runs)
        U, info = [], []
        while self.seed_queue and len(U) < n:
            u, why = self.seed_queue.pop(0)
            U.append(u)
            info.append(dict(why=why))
        if len(U) < n:
            self._n_pre = len(U)          # rows of this call taken before _propose (common seed designs)
            U2, info2 = self._propose(n - len(U))
            if len(U2):
                U = list(U) + list(np.atleast_2d(U2))
                info += list(info2)
        if not len(U):
            return []
        U = self.snap(self.in_box(np.clip(np.atleast_2d(np.array(U)), 0.0, 1.0)))[:n]
        out = []
        can_indent = "indent" in self.fidelities
        for u, inf in zip(U, info):
            ind = [bool(b) and can_indent for b in inf.get("indent", [True] * S.N_STRIPES)]
            x = S.from_unit(u[None])[0]
            why = inf.get("why", "")
            out.append(dict(recipe=[float(v) for v in x], fidelity="indent" if any(ind) else "insitu",
                            tag=why[:60], priority=inf.get("acq"), u=u, x=S.as_recipe(u), indent=ind, why=why,
                            policy=self.name, decision=self.k, **({"cf": inf["cf"]} if "cf" in inf else {})))
        self.k += 1
        if windowed:
            out, self._plan = out[:n_ask], out[n_ask:]
            self._plan_t, self._plan_ctx = float(t_now), ctx
        return self._issue(out, t_now)

    # what is in flight
    def _issue(self, out, t_now=None):
        """Hand requests to the facility: each gets a ``req_id`` and joins the pending set (``pending_match="id"``);
        the old path only records the unit designs."""
        self.proposed += [r["u"].copy() for r in out]
        if self.pending_match != "id":
            return out
        res = []
        for r in out:
            self._req_n += 1
            rid = f"{self.name}:{self.seed}:{self._req_n}"
            self._req_open[rid] = dict(u=r["u"].copy(), t=None if t_now is None else float(t_now), k=self.k)
            res.append(dict(r, req_id=rid))
        self.pending_log["issued"] += len(res)
        return res

    def _note_history(self, history, budget=None):
        """Clear the pending set (``pending_match="id"``): a landed result with a request's id (a fault included)
        clears it; an entry with no id (a loop that does not carry them) clears the first open request with the same
        unit design to 1e-6, as before; a request the facility no longer lists in ``budget["open_requests"]`` was
        dropped before it started; with no such list, a request with no word for ``PENDING_TTL_H`` hours (or
        ``PENDING_TTL_DECISIONS`` decisions with no clock) is dropped as lost."""
        if self.pending_match != "id":
            return
        for e in history[self._hist_seen:]:
            rid = None
            if isinstance(e, dict):
                rid = e.get("req_id")
                if rid is None and isinstance(e.get("request"), dict):
                    rid = e["request"].get("req_id")
            if rid is not None:
                if self._req_open.pop(rid, None) is not None:
                    obs = e.get("obs") if "obs" in e else e.get("rec", True)
                    ok = obs is not None and (not isinstance(obs, dict) or bool(obs.get("ok", True)))
                    self.pending_log["landed" if ok else "faulted"] += 1
                continue
            u, _ = S.entry(e)
            if u is None:
                continue
            key = tuple(np.round(u, 6))
            for r_, p_ in self._req_open.items():
                if tuple(np.round(S.to_unit(S.from_unit(p_["u"][None]))[0], 6)) == key:
                    del self._req_open[r_]
                    self.pending_log["by_recipe"] += 1
                    break
        self._hist_seen = len(history)
        if not self._req_open:
            return
        b = budget if isinstance(budget, dict) else {}
        open_ = b.get("open_requests")
        if open_ is not None:
            open_ = set(open_)
            for r_ in [r_ for r_ in self._req_open if r_ not in open_]:
                del self._req_open[r_]
                self.pending_log["dropped"] += 1
            return
        t_now = b.get("t_now_h")
        for r_, p_ in list(self._req_open.items()):
            old = (t_now is not None and p_["t"] is not None and float(t_now) - p_["t"] > PENDING_TTL_H) or \
                  (self.k - p_["k"] > PENDING_TTL_DECISIONS)
            if old:
                del self._req_open[r_]
                self.pending_log["expired"] += 1

    def inflight(self):
        """Unit designs of the runs this policy asked for whose results have not landed: the pending points of
        asynchronous BO (byu-vcl round 3's kriging believer). ``pending_match="id"`` (default): the open requests,
        cleared by request id (``_note_history``). ``"recipe"``: the old matching to the history's recipes to 1e-6
        of the range, which kept every run whose measured film differed from the proposal."""
        if self.pending_match == "id":
            if not self._req_open:
                return np.empty((0, D))
            return np.array([p_["u"] for p_ in self._req_open.values()]).reshape(-1, D)
        landed = {}
        for u in self.data.get("Uall"):
            key = tuple(np.round(u, 6))
            landed[key] = landed.get(key, 0) + 1
        out = []
        for u in self.proposed:
            key = tuple(np.round(S.to_unit(S.from_unit(u[None]))[0], 6))
            if landed.get(key, 0) > 0:
                landed[key] -= 1
            else:
                out.append(u)
        return np.array(out).reshape(-1, D)

    def observe(self, result):
        """INTERFACES.md's optional hook. The policies read everything from the history at the next propose."""
        return None

    def in_box(self, U):
        if self.box is None:
            return U
        return np.clip(U, self.box[0], self.box[1])

    def _lot_units(self):
        x = S.from_unit(np.full((1, D), 0.5))[0]
        out = []
        for fe, al in self.lots:
            x2 = x.copy()
            x2[I_FE], x2[S.I_AL] = fe, al
            u = S.to_unit(np.clip(x2, *S.VL.lows_highs())[None])[0]
            out.append((u[I_FE], u[S.I_AL]))
        return np.array(out)

    def snap(self, U):
        """Fe and Al2O3 of each row to the nearest cleanroom lot in the hotel (log distance = unit-cube distance,
        both inputs being log-scaled), as the facility does when the run starts. No lots: unchanged."""
        if not self.lots:
            return U
        L_ = self._lot_units()
        U = np.array(U, float).copy()
        d = (U[:, None, I_FE] - L_[None, :, 0]) ** 2 + (U[:, None, S.I_AL] - L_[None, :, 1]) ** 2
        j = np.argmin(d, axis=1)
        U[:, I_FE], U[:, S.I_AL] = L_[j, 0], L_[j, 1]
        return U

    def sobol(self, n, lots=True):
        """n scrambled Sobol points from the design stream, inside the approved box if there is one, each given the
        film of a lot in the hotel when the route has lots (``lots=False``: any film)."""
        U = qmc.Sobol(D, scramble=True, seed=int(self.drng.integers(1 << 30))).random(n)
        if self.box is not None:
            U = self.box[0] + U * (self.box[1] - self.box[0])
        if lots and self.lots:
            L_ = self._lot_units()
            j = self.drng.integers(len(L_), size=n)
            U[:, I_FE], U[:, S.I_AL] = L_[j, 0], L_[j, 1]
        return U

    def recommend(self, history):
        self.data.sync(history)
        u, _ = self.data.best_observed()
        return u

    def _propose(self, n):
        raise NotImplementedError

    # the acquisition search's record (twin/acqopt.py)
    def _record_search(self, kind, Uc, v_raws, recs, U_picks, model=None, extra=None):
        """Keep a compact line per pick (``search_stats``) and, when ``TWIN_DECISION_LOG`` is set, the decision's raw
        data: the raw candidates and their values at each pick, every start and where it ended, the optimizer's
        evaluations, the picks, this decision's seeds and, every so often, the fitted model."""
        for r in recs:
            self.search_stats.append((self.k, kind, r["value"], r["raw_best"], r["src"] == "optimized", r["nit"],
                                      r["status"], r["cpu_s"]))
        if self.dlog is None:
            self.dlog = A.DecisionLog(f"{self.name}_s{self.seed}")
        if not self.dlog.on():
            return
        seeds = [x for x in self.seed_log if x[0] == self.k]
        meta = dict(policy=self.name, kind=kind, seed=self.seed, n_data=int(len(self.data.get("yend"))),
                    n_runs=int(self.data.n_runs), n_pending=int(len(self.inflight())), seeds=seeds,
                    picks=[dict({k: v for k, v in r.items() if k not in ("trace", "U_end")},
                                trace_len=len(r["trace"])) for r in recs], **(extra or {}))
        arrays = dict(U_raw=np.asarray(Uc), v_raw=np.array([np.asarray(v, float) for v in v_raws]),
                      U_picks=np.asarray(U_picks), U_end=np.array([r["U_end"] for r in recs], dtype=object)
                      if len({np.shape(r["U_end"]) for r in recs}) > 1 else np.array([r["U_end"] for r in recs]),
                      traces=np.array([np.array(r["trace"], float).reshape(-1, 3) for r in recs], dtype=object))
        self.dlog.write(self.k, meta, arrays, model=model)


def _info(n, why, acq=None, indent=None):
    return [dict(why=why, acq=None if acq is None else float(acq[i]) if np.ndim(acq) else float(acq),
                 indent=indent[i] if indent is not None else [True] * S.N_STRIPES) for i in range(n)]


# ------------------------------------------------------------------ ported baselines
class Random(Policy):
    name = "random"

    def _propose(self, n):
        return self.rng.random((n, D)), _info(n, "random recipe")


class Sobol(Policy):
    name = "sobol"

    def _propose(self, n):
        if not hasattr(self, "sob"):
            self.sob = qmc.Sobol(D, scramble=True, seed=int(self.drng.integers(1 << 30)))
        U = self.sob.random(n)
        if self.box is not None:
            U = self.box[0] + U * (self.box[1] - self.box[0])
        return U, _info(n, "next point of a scrambled Sobol design")


class Grid(Policy):
    name = "grid"

    def _propose(self, n):
        if not hasattr(self, "it"):
            self.it = S.ENG.grid_order(np.random.default_rng(int(self.drng.integers(1 << 30))))
        return np.array([next(self.it) for _ in range(n)]), _info(n, "next recipe of a 3-level factorial (random order)")


class Heuristic(Policy):
    """A grower without a model: the reference recipes first, then one or two inputs moved up or down (0.1 to 0.3 of
    their range) from one of the two best measured stripes."""
    name = "heuristic"

    def _propose(self, n):
        if not hasattr(self, "queue"):
            self.queue = [(_unit(r), f"reference recipe: {lab}") for lab, r in REF_RECIPES]
        U, info = [], []
        while len(U) < n and self.queue:
            u, why = self.queue.pop(0)
            U.append(u)
            info.append(dict(why=why))
        Ue, ye = self.data.get("Uend"), self.data.get("yend")
        order = np.argsort(-ye) if len(ye) else []
        while len(U) < n:
            if len(order):
                parent = Ue[order[min(int(self.rng.integers(0, 2)), len(order) - 1)]]
            else:
                parent = _unit(REF_RECIPES[int(self.rng.integers(len(REF_RECIPES)))][1])
            child = parent.copy()
            for j in self.rng.choice(D, size=int(self.rng.integers(1, 3)), replace=False):
                child[j] = float(np.clip(child[j] + self.rng.choice([-1, 1]) * self.rng.uniform(0.1, 0.3), 0, 1))
            U.append(child)
            info.append(dict(why="one or two inputs moved from a best measured stripe"))
        return np.array(U), info


class Tiered(Policy):
    """Screen with the cheap physics node, rank by a grower's rule of thumb, grow the shortlist in order."""
    name = "tiered"
    N_SCREEN = 256
    KEEP = 24
    H_PASS = 50.0     # um: the screen calls a recipe a forest if the kinetic model predicts at least this

    def screen(self, U):
        return np.exp(S.CS.mech_predict(S.CS.MECH_X0, U)) - 1.0

    def weights(self):
        return dict(T=1.0, Fe=1.0, water=1.0, h2=1.0, t=1.0)

    def proxy(self, U):
        """A grower's rule of thumb (higher is better): near 750 C, Fe near 1.5 nm, water near 1:1000 of the
        C2H4, some H2, the longest growth time. Gaussian penalties in the inputs' natural scales."""
        X = S.from_unit(U)
        w = self.weights()
        xc = X[:, 3]
        ratio = X[:, 6] / (xc * 1e6) * 1e3
        return -(w["T"] * ((X[:, 0] - 750.0) / 50.0) ** 2 + w["Fe"] * (np.log(X[:, 1] / 1.5) / 0.7) ** 2
                 + w["water"] * (np.log(ratio / 1.0) / 1.2) ** 2 + w["h2"] * ((X[:, 4] - 0.4) / 0.3) ** 2
                 - w["t"] * np.log(X[:, I_TG]))

    def _shortlist(self):
        k = getattr(self, "n_screens", 0)
        U = self.sobol(self.N_SCREEN)
        self.n_screens = k + 1
        ok = self.screen(U) >= self.H_PASS
        cand = U[ok] if ok.sum() >= self.KEEP else U
        order = np.argsort(-self.proxy(cand))
        return list(cand[order[:self.KEEP]])

    def _propose(self, n):
        if not hasattr(self, "short"):
            self.short = []
        U = []
        while len(U) < n:
            if not self.short:
                self.short = self._shortlist()
            U.append(self.short.pop(0))
        return np.array(U), _info(n, f"shortlist of screen {self.n_screens}: passes the physics screen, ranked by "
                                     "the rule of thumb")


class TieredMis(Tiered):
    name = "tiered_mis"
    SIGMA = 0.4

    def weights(self):
        if not hasattr(self, "_w"):
            r = np.random.default_rng(91_000 + self.seed)
            self._w = {k: float(np.exp(r.normal(0.0, self.SIGMA))) for k in ("T", "Fe", "water", "h2", "t")}
        return self._w


# ------------------------------------------------------------------ GP arms
def _sampler(n, seed):
    from botorch.sampling.normal import SobolQMCNormalSampler
    return SobolQMCNormalSampler(sample_shape=torch.Size([n]), seed=seed)


def A_sampler(n, seed):
    """The MC sampler of the searched acquisitions: the same Sobol base samples (same seed) for the table that
scores the raw list and for the cached posterior the search evaluates, so both give one function."""
    return _sampler(n, seed)


def data_key(*arrays):
    """A cheap fingerprint of append-only data (length and last rows of each array): equal keys mean nothing new
    has landed, so a policy can keep its fitted model instead of refitting (child 1's facility often asks again
    before the next result lands)."""
    out = []
    for A in arrays:
        A = np.asarray(A)
        out += [A.shape, A[-8:].tobytes()]
    return tuple(out)


def greedy_runs(acqf, Xs, B, chunk=128, pending=None):
    """Pick B candidate runs one at a time; each run is the q-batch of its three stripes, and the picked runs'
    stripes (and the stripes of runs still in flight, ``pending``) are pending points for the next pick
    (sequential greedy, as BoTorch's optimize_acqf_discrete)."""
    C = Xs.shape[0]
    avail = torch.ones(C, dtype=torch.bool)
    picked, vals = [], []
    for _ in range(min(B, C)):
        acqf.set_X_pending(pending)
        with torch.no_grad():
            v = torch.cat([acqf(Xs[i:i + chunk]) for i in range(0, C, chunk)])
        v = torch.where(avail, v, torch.full_like(v, -float("inf")))
        j = int(torch.argmax(v))
        picked.append(j)
        vals.append(float(v[j]))
        avail[j] = False
        pending = Xs[j] if pending is None else torch.cat([pending, Xs[j]])
    acqf.set_X_pending(None)
    return picked, vals


class GPArm(Policy):
    """One GP (or PI-GP) of ln(H + 1) over recipe and time; a BoTorch acquisition over discrete candidate runs."""
    family = "gp"
    N_INIT = 7
    REFIT_GROW = 1.2      # refit hyperparameters when the readings have grown by 20 % (else condition only)
    TABULATE_ABOVE = 512  # tested stripes; above this, qLogNEI and UCB score on one joint posterior per decision
    BASELINE_MAX = 64     # ... and qLogNEI's noisy baseline is the tested stripes with the highest posterior means

    def __init__(self, seed=0, name=None, acq="qlognei", surrogate="gp", fast=False, **kw):
        super().__init__(seed, name, fast, **kw)
        self.acq = acq
        self.surrogate = surrogate
        self.n_cand, self.n_local, self.n_ref, self.n_mc = (128, 64, 128, 32) if fast else (512, 256, 256, 128)
        gp_kw = dict(n_fit_max=300 if fast else 600, n_cond_max=1500 if fast else 4000)
        self.sur = S.PIGP(**gp_kw) if surrogate == "pigp" else S.ExactGP(**gp_kw)
        self._fit_n = 0
        self.ref = qmc.Sobol(D, scramble=True, seed=S.derive_seed(self.seed, 4242)).random(self.n_ref)
        self.init = qmc.Sobol(D, scramble=True, seed=99_000 + self.seed).random(8)[:self.N_INIT]

    # the model
    def fit(self):
        U, y = self.data.height()
        key = data_key(U, y)
        if key == getattr(self, "_fit_key", None):
            return self.sur                       # nothing new since the last fit: same data, same model
        refit = len(y) >= self.REFIT_GROW * self._fit_n or self._fit_n == 0
        if refit:
            self._fit_n = len(y)
        self.sur.fit(U, y, self.tseed("fit"), refit=refit)
        self._fit_key = key
        return self.sur

    def predict(self, U, mean_only=False):
        return self.sur.predict(U, mean_only=mean_only)

    def recommend(self, history):
        self.data.sync(history)
        Ue = self.data.get("Uend")
        if len(Ue) < 2 * S.N_STRIPES:
            return super().recommend(history)
        self.fit()
        mu, _ = self.predict(Ue, mean_only=True)
        return Ue[int(np.argmax(mu))]

    def candidates(self, local=True):
        Uc = self.sobol(self.n_cand)
        if local and self.n_local:
            Ue = self.data.get("Uend")
            mu, _ = self.predict(Ue, mean_only=True)
            top = Ue[np.argsort(-mu)[:10]]
            Uc = np.vstack([Uc, self.snap(self.in_box(S.ENG.local_candidates(top, self.n_local, self.drng)))])
        return Uc

    def catalyst_lots(self, history, budget, rng=None, k=2):
        """INTERFACES v0.2's optional hook: the k films (Fe, Al2O3) most worth a new cleanroom lot, from the current
        model over candidates with any film: the highest UCB (mean + 2 sd) for the optimizing arms, the highest
        posterior sd for the dataset-building arms. Films within 0.05 of the range of a lot in the hotel are
        skipped. None before the model exists (the facility then picks)."""
        if isinstance(budget, dict) and budget.get("catalyst_lots") is not None:
            lots = [(float(l["Fe"]), float(l["AlOx"])) for l in budget["catalyst_lots"] if l.get("n_hotel", 1) > 0]
            self.lots = lots or None
        Uc = self.sobol(256, lots=False)
        Xs = S.stripes_unit(Uc).reshape(-1, D)
        try:
            mu, sd = self.predict(Xs)
        except Exception:          # no model yet: the facility picks
            return None
        mu, sd = mu.reshape(-1, S.N_STRIPES), sd.reshape(-1, S.N_STRIPES)
        score = sd.max(1) if self.acq.startswith("qnipv") else (mu + 2.0 * sd).max(1)
        if self.acq_search == "optimize":
            return self._lots_ga(Uc, score, k)
        have = self._lot_units() if self.lots else np.empty((0, 2))
        out, taken = [], []
        for i in np.argsort(-score):
            f = np.array([Uc[i, I_FE], Uc[i, S.I_AL]])
            if len(have) and np.min(np.abs(have - f).max(1)) < 0.05:
                continue
            if any(np.abs(f - t).max() < 0.05 for t in taken):
                continue
            taken.append(f)
            x = S.from_unit(Uc[i][None])[0]
            out.append((float(x[I_FE]), float(x[S.I_AL])))
            if len(out) == k:
                break
        return out

    def _lots_ga(self, Uc, score_raw, k):
        """The k films most worth a new lot, searched over the full design (any film, every other setting free):
        differential evolution (twin/acqopt.py ``ga_films``), because a film within 0.05 of a lot in stock or of a
        film already chosen is excluded, a non-convex constraint gradients can't handle. Seeded with the best
        feasible raw designs; the best feasible raw design stands in if the search finds nothing feasible."""
        dataset = self.acq.startswith("qnipv")

        def score_np(U):
            mu, sd = self.predict(S.stripes_unit(np.atleast_2d(U)).reshape(-1, D))
            mu, sd = mu.reshape(-1, S.N_STRIPES), sd.reshape(-1, S.N_STRIPES)
            return sd.max(1) if dataset else (mu + 2.0 * sd).max(1)
        excl = [tuple(h) for h in (self._lot_units() if self.lots else np.empty((0, 2)))]
        out, recs = [], []
        cfg = self.search_cfg
        for _ in range(k):
            ex = np.array(excl, float).reshape(-1, 2)
            fu = Uc[:, [I_FE, S.I_AL]]
            ok = np.ones(len(Uc), bool) if not len(ex) else np.abs(fu[:, None] - ex[None]).max(2).min(1) >= 0.05
            order = [j for j in np.argsort(-score_raw, kind="stable") if ok[j]]
            if not order:
                break
            res = A.ga_films(score_np, Uc[order[:24]], ex, sep=0.05, box=self.box, seed=self.tseed("ga"),
                             popsize=cfg["ga_popsize"], maxiter=cfg["ga_maxiter"])
            if res is not None and res[1] >= score_raw[order[0]]:
                u, val, src = res[0], res[1], "ga"
            else:
                u, val, src = Uc[order[0]], float(score_raw[order[0]]), "raw"
            recs.append(dict(src=src, value=float(val), raw_best=float(score_raw[order[0]]),
                             ga=None if res is None else res[2]))
            excl.append((u[I_FE], u[S.I_AL]))
            x = S.from_unit(u[None])[0]
            out.append((float(x[I_FE]), float(x[S.I_AL])))
        self.lot_search_log = getattr(self, "lot_search_log", []) + [(self.k, recs)]
        return out

    def _first(self, n):
        """Before the model has two runs of data: the common initial design (the campaign run's seven Sobol
        recipes, the same for every GP arm; or child 5's seed designs via make(..., seeding=...)), then
        space-filling while the first results come back."""
        if len(self.data.get("yend")) >= 2 * S.N_STRIPES:
            return None
        given = getattr(self, "_init_given", 0)
        if self.seeding:
            given = self.N_INIT
        U = list(self.init[given:given + n]) if given < self.N_INIT else []
        self._init_given = given + len(U)
        why = ["common initial design (seven Sobol recipes, the same for every GP arm)"] * len(U)
        if len(U) < n:
            U += list(self.sobol(n - len(U)))
            why += ["space-filling while the first results come back"] * (n - len(why))
        return np.array(U), [dict(why=w) for w in why]

    def _acqf(self, kind, model, objective="auto", X_baseline=None):
        """The BoTorch acquisition on ``model`` (the GP, or its table from ``_greedy_table`` with the table's
        objective and baseline rows)."""
        from botorch.acquisition.active_learning import qNegIntegratedPosteriorVariance
        from botorch.acquisition.logei import qLogNoisyExpectedImprovement
        from botorch.acquisition.monte_carlo import qUpperConfidenceBound
        obj = (self.sur.objective() if self.surrogate == "pigp" and kind != "qnipv" else None) \
            if objective == "auto" else objective
        if kind in ("qnipv", "qnipv_botorch"):
            return qNegIntegratedPosteriorVariance(model, mc_points=torch.as_tensor(self.ref))
        if kind == "ucb":
            return qUpperConfidenceBound(model, beta=4.0, sampler=_sampler(self.n_mc, self.tseed("sampler")),
                                         objective=obj)
        Xb = torch.as_tensor(self.data.get("Uend")) if X_baseline is None else X_baseline
        return qLogNoisyExpectedImprovement(model, X_baseline=Xb, sampler=_sampler(self.n_mc, self.tseed("sampler")),
                                            objective=obj, prune_baseline=True, cache_root=False)

    def _greedy_table(self, kind, Xs, n, Xp=None):
        """``greedy_runs`` on one joint posterior per decision (``S.tabulate``) over the candidate stripes, the
        pending stripes and, for qLogNEI, the noisy baseline capped to the ``BASELINE_MAX`` tested stripes with the
        highest posterior mean (BoTorch then prunes it as before). Used above ``TABULATE_ABOVE`` tested stripes,
        where scoring every batch of candidates against the whole conditioning set made one decision take tens of
        CPU-minutes (child 5, issue 72). The table gives the same posterior up to round-off; the cap drops tested
        stripes whose mean is below the top 64, which almost never win the incumbent draw. Same seeds drawn, in the
        same order, as the direct path."""
        C, q = Xs.shape[0], Xs.shape[1]
        parts = [Xs.reshape(-1, D)] + ([Xp] if Xp is not None and len(Xp) else [])
        nb = 0
        if kind == "qlognei":
            Ue = self.data.get("Uend")
            mu, _ = self.predict(Ue, mean_only=True)
            top = np.argsort(-mu, kind="stable")[:self.BASELINE_MAX]
            parts.append(torch.as_tensor(Ue[np.sort(top)]))
            nb = len(top)
        table, rows = S.tabulate(self.sur.model, torch.cat(parts))
        obj = None
        if self.surrogate == "pigp":
            obj = S.tabulated_objective(self.sur.objective(), torch.cat(parts))
        npend = len(rows) - C * q - nb
        acqf = self._acqf(kind, table, objective=obj, X_baseline=rows[len(rows) - nb:] if nb else None)
        return greedy_runs(acqf, rows[:C * q].reshape(C, q, 1), n,
                           pending=rows[C * q:C * q + npend] if npend else None)

    def _propose(self, n, kind=None, extra_pending=None):
        first = self._first(n)
        if first is not None:
            return first
        kind = kind or self.acq
        self.fit()
        Uc = self.candidates(local=kind in ("qlognei", "ucb"))
        Xs = torch.as_tensor(S.stripes_unit(Uc))
        Up = self.inflight() if extra_pending is None else np.vstack([self.inflight(), extra_pending])
        Xp = torch.as_tensor(S.stripes_unit(Up).reshape(-1, D)) if len(Up) else None
        with torch.random.fork_rng():
            torch.manual_seed(self.tseed("acq"))
            if self.acq_search == "optimize":
                U_new, vals = self._search(kind, Uc, n, Up)
                return U_new, _info(len(U_new), self._why(kind) + " (optimized)", np.array(vals))
            if kind in ("qnipv", "qnipv_cost"):
                idx, vals = self._ipv_cost(Uc, Xs, n, unit=kind == "qnipv", Xp=Xp)
            elif kind in ("qlognei", "ucb") and len(self.data.get("Uend")) > self.TABULATE_ABOVE:
                idx, vals = self._greedy_table(kind, Xs, n, Xp)
            else:
                acqf = self._acqf(kind, self.sur.model)
                idx, vals = greedy_runs(acqf, Xs, n, pending=Xp)
        return Uc[idx], _info(len(idx), self._why(kind), np.array(vals))

    def _why(self, kind):
        why = {"qnipv": "qNIPV: most integrated variance removed", "qnipv_cost": "qNIPV per cell minute",
               "qnipv_botorch": "qNIPV (BoTorch qNegIntegratedPosteriorVariance)",
               "qlognei": "qLogNEI: highest log expected improvement", "ucb": "UCB, 2 sd"}[kind]
        if self.surrogate == "pigp":
            why += " (physics-informed GP)"
        return why

    def _search(self, kind, Uc, n, Up):
        """Greedy picks, each optimized over the continuous recipe space (twin/acqopt.py): qNIPV (and qNIPV per cell
        minute) on the exact GP's posterior variance, differentiable; qLogNEI and UCB as BoTorch computes them, on the
        exact posterior with cached solves (the raw list scored on a table that grows with each pick, the search on
        the same posterior at any point). The film is pinned to the start's lot; the box bounds the rest. The PI-GP's
        kinetic mean is numpy, so its gradients are finite differences. Returns the picks (n, D) and their values."""
        from botorch.acquisition.logei import qLogNoisyExpectedImprovement
        from botorch.acquisition.monte_carlo import qUpperConfidenceBound
        cfg = self.search_cfg
        lotu = self._lot_units() if self.lots else None
        model = self.sur.model
        Xs_raw = A.stripes_t(torch.as_tensor(Uc))
        Xp = A.stripes_t(torch.as_tensor(Up)).reshape(-1, D) if len(Up) else torch.empty((0, D))
        picks, vals, recs, v_raws = [], [], [], []
        taken = set()
        if kind in ("qnipv", "qnipv_cost", "qnipv_botorch"):
            unit = kind != "qnipv_cost"
            ipv = A.ExactIPV(model, self.ref)
            ipv.add(Xp)
            blk = ipv.block(Xs_raw)
            cost_raw = None if unit else A.cycle_min_t(torch.as_tensor(Uc))

            def fun(U):
                v = ipv.score(A.stripes_t(U))
                return v if unit else v / A.cycle_min_t(U)
            for _ in range(n):
                with torch.no_grad():
                    v_raw = ipv.score(None, blk)
                    v_raw = (v_raw if unit else v_raw / cost_raw).numpy()
                u, val, rec = A.optimize_pick(fun, Uc, v_raw, self.box, lotu, cfg, "autograd", taken)
                if rec["src"] == "raw":
                    taken.add(rec["raw_best_row"])
                ipv.add(A.stripes_t(torch.as_tensor(u)[None]).reshape(-1, D))
                picks.append(u), vals.append(val), recs.append(rec), v_raws.append(v_raw)
        else:
            post = A.ExactPost(model)
            Xb = None
            if kind == "qlognei":
                Ue = self.data.get("Uend")
                if len(Ue) > self.TABULATE_ABOVE:              # the old table path's cap on the noisy baseline
                    mu, _ = self.predict(Ue, mean_only=True)
                    Ue = Ue[np.sort(np.argsort(-mu, kind="stable")[:self.BASELINE_MAX])]
                Xb = torch.as_tensor(Ue)
            C3, npd = Xs_raw.shape[0] * Xs_raw.shape[1], len(Xp)
            tab = A.Table(post, torch.cat([Xs_raw.reshape(-1, D), Xp] + ([Xb] if Xb is not None else [])))
            raw_rows = torch.arange(C3, dtype=torch.float64).reshape(-1, Xs_raw.shape[1], 1)
            pend_rows = torch.arange(C3, C3 + npd, dtype=torch.float64).unsqueeze(-1)
            seed_s = self.tseed("sampler")
            pigp = self.surrogate == "pigp"
            obj_d = self.sur.objective() if pigp else None
            cgp = A.cached_gp(post)
            Xb_d = None
            if kind == "qlognei":
                base_rows = torch.arange(C3 + npd, C3 + npd + len(Xb), dtype=torch.float64).unsqueeze(-1)
                obj_t = S.tabulated_objective(obj_d, tab.X) if pigp else None
                a0 = qLogNoisyExpectedImprovement(tab.model(), X_baseline=base_rows,
                                                  sampler=A_sampler(self.n_mc, seed_s), objective=obj_t,
                                                  prune_baseline=True, cache_root=False)
                base_rows = a0.X_baseline.detach().clone()                # pruned once, then kept for every pick
                Xb_d = tab.X[base_rows[:, 0].round().long()].clone()

            def make(model_, Xbase, obj):
                if kind == "ucb":
                    return qUpperConfidenceBound(model_, beta=4.0, sampler=A_sampler(self.n_mc, seed_s), objective=obj)
                return qLogNoisyExpectedImprovement(model_, X_baseline=Xbase, sampler=A_sampler(self.n_mc, seed_s),
                                                    objective=obj, prune_baseline=False, cache_root=False)
            acq_d = make(cgp, Xb_d, obj_d)
            pick_rows, Xpk = [], torch.empty((0, D))

            def fun(U):
                return acq_d(A.stripes_t(U))
            for _ in range(n):
                obj_t = S.tabulated_objective(obj_d, tab.X) if pigp else None
                acq_t = make(tab.model(), base_rows if kind == "qlognei" else None, obj_t)
                pr = torch.cat([pend_rows] + pick_rows) if (npd or pick_rows) else None
                acq_t.set_X_pending(pr)
                with torch.no_grad():
                    v_raw = torch.cat([acq_t(raw_rows[i:i + 128]) for i in range(0, len(raw_rows), 128)]).numpy()
                pend_d = torch.cat([Xp, Xpk]) if (npd or len(Xpk)) else None
                cgp.fix(torch.cat(([Xb_d] if Xb_d is not None else []) + ([pend_d] if pend_d is not None else [])
                                  or [torch.empty((0, D))]))
                acq_d.set_X_pending(pend_d)
                u, val, rec = A.optimize_pick(fun, Uc, v_raw, self.box, lotu, cfg, "fd" if pigp else "autograd", taken)
                if rec["src"] == "raw":
                    taken.add(rec["raw_best_row"])
                Xu = A.stripes_t(torch.as_tensor(u)[None]).reshape(-1, D)
                pick_rows.append(tab.extend(Xu))
                Xpk = torch.cat([Xpk, Xu])
                picks.append(u), vals.append(val), recs.append(rec), v_raws.append(v_raw)
            acq_d.set_X_pending(None)
        self._record_search(kind, Uc, v_raws, recs, picks, model=model)
        return np.array(picks), vals

    def _ipv_cost(self, Uc, Xs, n, unit=False, Xp=None):
        """qNIPV as the exact greedy reduction of the mean posterior variance over the reference set (what BoTorch's
        qNegIntegratedPosteriorVariance estimates by fantasies; the tests check that both pick the same runs), per
        cell minute unless ``unit``."""
        model = self.sur.model
        C = len(Uc)
        npend = 0 if Xp is None else len(Xp)
        P = torch.cat([torch.as_tensor(self.ref), Xs.reshape(-1, D)] + ([Xp] if npend else []))
        with torch.no_grad():
            Sig = model.posterior(P).distribution.covariance_matrix
        noise = torch.full((C * S.N_STRIPES + npend,), float(model.likelihood.noise.reshape(-1)[0]))
        groups = [np.arange(S.N_STRIPES) + S.N_STRIPES * c for c in range(C)]
        cost = np.ones(C) if unit else run_cost(Uc)
        pre = np.arange(C * S.N_STRIPES, C * S.N_STRIPES + npend) if npend else None
        return S.greedy_ipv(Sig, noise, len(self.ref), groups, cost, n, pre=pre)


class NIPVThenOpt(GPArm):
    """qNIPV first, then qLogNEI. Switch rule (no truth used): at the first decision where the model's mean
    posterior variance over the reference set has fallen to ``SWITCH_FRAC`` of its prior variance (the GP explains
    that share of the variance over the recipe space), or at ``SWITCH_MAX_RUNS`` runs at the latest (the campaign
    run's HYBRID_SWITCH_RUNS). It never switches back. After the switch one run in ``KEEP_NIPV_EVERY`` stays on
    qNIPV so the dataset keeps improving; there is no stopping rule."""
    SWITCH_FRAC = 0.10
    SWITCH_MAX_RUNS = 2000
    KEEP_NIPV_EVERY = 8

    def __init__(self, seed=0, name=None, surrogate="gp", fast=False, **kw):
        super().__init__(seed, name, acq="qnipv", surrogate=surrogate, fast=fast, **kw)
        self.switched_at = None
        self.ipv_trace = []

    def rel_ipv(self):
        model = self.sur.model
        with torch.no_grad():
            v = model.posterior(torch.as_tensor(self.ref)).variance.mean().item()
        prior = float(model.covar_module.outputscale.detach()) if hasattr(model.covar_module, "outputscale") else 1.0
        return v / prior

    def _propose(self, n, kind=None, extra_pending=None):
        first = self._first(n)
        if first is not None:
            return first
        self.fit()
        r = self.rel_ipv()
        self.ipv_trace.append((self.data.n_runs, r))
        if self.switched_at is None and (r <= self.SWITCH_FRAC or self.data.n_runs >= self.SWITCH_MAX_RUNS):
            self.switched_at = self.data.n_runs
        if self.switched_at is None:
            return super()._propose(n, "qnipv")
        n_keep = n // self.KEEP_NIPV_EVERY
        Ua, ia = super()._propose(n - n_keep, "qlognei")
        if n_keep:
            Ub, ib = super()._propose(n_keep, "qnipv", extra_pending=Ua)
            return np.vstack([Ua, Ub]), ia + ib
        return Ua, ia

    def describe(self):
        d = super().describe()
        d.update(switch_rule=f"posterior variance over the reference set <= {self.SWITCH_FRAC} of the prior, or "
                             f"{self.SWITCH_MAX_RUNS} runs", switched_at_runs=self.switched_at)
        return d


class CostAware(GPArm):
    """EI per instrument minute from one GP (byu-vcl CostAware / policies2.GPBO), distance-penalized batches."""
    name = "cost_aware"

    def _propose(self, n, kind=None, extra_pending=None):
        first = self._first(n)
        if first is not None:
            return first
        self.fit()
        Uc = self.candidates(local=True)
        if self.acq_search == "optimize":
            return self._search_cost_aware(Uc, n)
        Xs = S.stripes_unit(Uc)
        mu, sd = self.predict(Xs.reshape(-1, D))
        mu, sd = mu.reshape(-1, S.N_STRIPES), sd.reshape(-1, S.N_STRIPES)
        best = float(np.max(self.predict(self.data.get("Uend"), mean_only=True)[0]))
        z = (mu - best) / np.maximum(sd, 1e-9)
        ei = np.maximum((mu - best) * norm.cdf(z) + sd * norm.pdf(z), 1e-12).max(1)
        score = ei / run_cost(Uc, S.N_STRIPES)
        idx, vals = _spread_greedy(Uc, score, n)
        return Uc[idx], _info(len(idx), "EI per instrument minute (placeholder cost)", np.array(vals))

    def _search_cost_aware(self, Uc, n, ls=0.15):
        """EI per instrument minute with the distance penalty of ``_spread_greedy``, as a differentiable function of
        the run (the exact posterior, twin/acqopt.py), each pick optimized from the best raw runs."""
        post = A.ExactPost(self.sur.model)
        my, sy = self.sur.mu, self.sur.sd
        best = float(np.max(self.predict(self.data.get("Uend"), mean_only=True)[0]))
        lotu = self._lot_units() if self.lots else None
        P_ = []

        def fun(U):
            U = torch.as_tensor(U, dtype=torch.float64)
            Xs = A.stripes_t(U).reshape(-1, D)
            Ax = post.A(Xs)
            mu = (post.mu0 + Ax.T @ post.beta) * sy + my
            var = (post.kern(Xs, Xs, diag=True) - (Ax * Ax).sum(0)).clamp(min=1e-18) * sy ** 2
            sd = var.sqrt()
            z = (mu - best) / sd.clamp(min=1e-9)
            ei = ((mu - best) * torch.special.ndtr(z) + sd * torch.exp(-0.5 * z ** 2) / math.sqrt(2 * math.pi))
            ei = ei.clamp(min=1e-12).reshape(-1, S.N_STRIPES).max(1).values
            sc = ei / (A.cycle_min_t(U) + INDENT_MIN_PER_STRIPE * S.N_STRIPES)
            if P_:
                dmin = torch.cdist(U, torch.as_tensor(np.array(P_))).min(1).values
                sc = sc * (1 - torch.exp(-(dmin / ls) ** 2))
            return sc
        picks, vals, recs, v_raws, taken = [], [], [], [], set()
        for _ in range(min(n, len(Uc))):
            with torch.no_grad():
                v_raw = fun(Uc).numpy()
            u, val, rec = A.optimize_pick(fun, Uc, v_raw, self.box, lotu, self.search_cfg, "autograd", taken)
            if rec["src"] == "raw":
                taken.add(rec["raw_best_row"])
            P_.append(u)
            picks.append(u), vals.append(val), recs.append(rec), v_raws.append(v_raw)
        self._record_search("cost_aware", Uc, v_raws, recs, picks, model=self.sur.model)
        return np.array(picks), _info(len(picks), "EI per instrument minute (placeholder cost, optimized)", np.array(vals))


def _spread_greedy(Uc, score, n, ls=0.15):
    """byu-vcl policies2.GPBO's batch rule: each pick damps the scores of candidates within ``ls`` of it."""
    score = np.array(score, float)
    picked, vals = [], []
    for _ in range(min(n, len(Uc))):
        if picked:
            dmin = np.min(np.linalg.norm(Uc[:, None, :] - Uc[picked][None, :, :], axis=2), axis=1)
            s2 = score * (1 - np.exp(-(dmin / ls) ** 2))
        else:
            s2 = score.copy()
        s2[picked] = -np.inf
        j = int(np.argmax(s2))
        picked.append(j)
        vals.append(float(s2[j]))
    return picked, vals


class HybridArm(GPArm):
    """Kinetic model plus a residual MLP ensemble; UCB (mean + 2 sd, a run's value its best stripe), batches spread
    by the distance penalty."""
    name = "hybrid_ucb"

    def __init__(self, seed=0, name=None, fast=False, **kw):
        super().__init__(seed, name, acq="ucb", surrogate="gp", fast=fast, **kw)
        self.sur = S.HybridNN(n_members=3 if fast else 5, n_max=1500 if fast else 6000)

    def fit(self):
        U, y = self.data.height()
        key = data_key(U, y)
        if key == getattr(self, "_fit_key", None):
            return self.sur
        self.sur.fit(U, y, self.tseed("nn"))
        self._fit_key = key
        return self.sur

    def _propose(self, n, kind=None, extra_pending=None):
        first = self._first(n)
        if first is not None:
            return first
        self.fit()
        Uc = self.candidates(local=True)
        Xs = S.stripes_unit(Uc)
        mu, sd = self.predict(Xs.reshape(-1, D))
        ucb = (mu + 2.0 * sd).reshape(-1, S.N_STRIPES).max(1)
        if self.acq_search == "optimize":
            return self._search_hybrid(Uc, n, float(ucb.min()))
        idx, vals = _spread_greedy(Uc, ucb - ucb.min() + 1e-9, n)
        return Uc[idx], _info(len(idx), "UCB on kinetic model + residual MLP ensemble", np.array(vals))

    def _search_hybrid(self, Uc, n, floor, ls=0.15):
        """The hybrid's UCB with the distance penalty, each pick optimized from the best raw runs; the kinetic model
        and the MLP ensemble are numpy, so the gradients are batched finite differences."""
        lotu = self._lot_units() if self.lots else None
        P_ = []

        def fun(U):
            Un = np.asarray(torch.as_tensor(U).detach(), float)
            mu, sd = self.predict(S.stripes_unit(Un).reshape(-1, D))
            sc = (mu + 2.0 * sd).reshape(-1, S.N_STRIPES).max(1) - floor + 1e-9
            if P_:
                dmin = np.min(np.linalg.norm(Un[:, None, :] - np.array(P_)[None], axis=2), axis=1)
                sc = sc * (1 - np.exp(-(dmin / ls) ** 2))
            return torch.as_tensor(sc, dtype=torch.float64)
        picks, vals, recs, v_raws, taken = [], [], [], [], set()
        for _ in range(min(n, len(Uc))):
            v_raw = fun(Uc).numpy()
            u, val, rec = A.optimize_pick(fun, Uc, v_raw, self.box, lotu, self.search_cfg, "fd", taken)
            if rec["src"] == "raw":
                taken.add(rec["raw_best_row"])
            P_.append(u)
            picks.append(u), vals.append(val), recs.append(rec), v_raws.append(v_raw)
        self._record_search("hybrid_ucb", Uc, v_raws, recs, picks)
        return np.array(picks), _info(len(picks), "UCB on kinetic model + residual MLP ensemble (optimized)",
                                      np.array(vals))


class MFQNIPV(GPArm):
    """Multi-fidelity, cost-aware dataset building on a two-output GP (height of every stripe; modulus of indented
    stripes). Options: each candidate run grown only (three height readings, cost = cell minutes) or grown and
    indented (plus three modulus readings, cost + 3 x 15 indenter minutes). Score: exact reduction of the
    integrated variance of both outputs (equal weight, each standardized) over the reference set, per minute."""
    name = "mf_qnipv"
    insitu = False

    def __init__(self, seed=0, name=None, fast=False, w_mod=1.0, cost_unit="minutes", **kw):
        super().__init__(seed, name, acq="qnipv", surrogate="gp", fast=fast, **kw)
        self.two = S.TwoOutput(n_fit_max=400 if fast else 700)
        self.w_mod = w_mod
        self.cost_unit = cost_unit
        self.n_cand = 64 if fast else 192

    def fit(self):
        Ue, ye = self.data.get("Uend"), self.data.get("yend")
        UE, yE = self.data.get("UE"), self.data.get("yE")
        key = data_key(Ue, ye, UE, yE)
        if key == getattr(self, "_fit_key", None):
            return self.two
        self.two.fit(Ue, ye, UE, yE, self.tseed("fit"))
        self._fit_key = key
        return self.two

    def predict(self, U, mean_only=False):
        return self.two.predict(U, 0)

    def recommend(self, history):
        self.data.sync(history)
        Ue = self.data.get("Uend")
        if len(Ue) < 2 * S.N_STRIPES or len(self.data.get("yE")) < 2:
            return Policy.recommend(self, history)
        self.fit()
        mu, _ = self.predict(Ue)
        return Ue[int(np.argmax(mu))]

    def _propose(self, n, kind=None, extra_pending=None):
        first = self._first(n)
        if first is not None:
            return first
        if len(self.data.get("yE")) < 2:     # nothing indented yet: grow and indent the next runs
            Uc = self.sobol(n)
            return Uc, _info(n, "space-filling until the modulus model has data")
        self.fit()
        Uc = self.sobol(self.n_cand)
        if self.acq_search == "optimize":
            with torch.random.fork_rng():
                torch.manual_seed(self.tseed("acq"))
                return self._search_mf(Uc, n)
        C, k = len(Uc), S.N_STRIPES
        Xs = S.stripes_unit(Uc).reshape(-1, D)
        nr = len(self.ref) // 2
        ref = self.ref[:nr]
        pts = np.vstack([np.column_stack([ref, np.zeros(nr)]), np.column_stack([ref, np.ones(nr)]),
                         np.column_stack([Xs, np.zeros(len(Xs))]), np.column_stack([Xs, np.ones(len(Xs))])])
        with torch.random.fork_rng():
            torch.manual_seed(self.tseed("acq"))
            Sig, nv = self.two.joint_cov(pts)
        n_ref = 2 * nr
        noise = nv[n_ref:]
        w = np.concatenate([np.full(nr, 1.0), np.full(nr, self.w_mod)])
        groups, cost, run_of, indent = [], [], [], []
        base_cost = run_cost(Uc, 0, self.cost_unit)
        ind_cost = run_cost(Uc, k, self.cost_unit) - base_cost
        can_indent = "indent" in self.fidelities
        for c in range(C):
            h = np.arange(k) + k * c                     # height readings of run c
            e = h + C * k                                # its modulus readings
            groups.append(h)
            cost.append(base_cost[c])
            run_of.append(c)
            indent.append([False] * k)
            if can_indent:
                groups.append(np.concatenate([h, e]))
                cost.append(base_cost[c] + ind_cost[c])
                run_of.append(c)
                indent.append([True] * k)
        idx, gains = S.greedy_ipv(Sig, noise, n_ref, groups, np.array(cost), n, weights=w, run_of=np.array(run_of))
        runs = [run_of[i] for i in idx]
        info = [dict(why="multi-fidelity qNIPV per minute: " + ("grow and indent" if indent[i][0] else "grow only"),
                     acq=g / cost[i], indent=indent[i]) for i, g in zip(idx, gains)]
        return Uc[runs], info

    SEARCH_MF = dict(n_starts=4, maxiter=40)

    def _search_mf(self, Uc, n):
        """Each pick optimized (twin/acqopt.py): for each option (grow only; grow and indent), the run that removes
        the most integrated variance of both outputs per minute, given the picks so far, by multi-start L-BFGS-B
        from the best raw runs. The two-output GP's joint covariance comes from GPyTorch per batch, so the gradients
        are batched finite differences."""
        k = S.N_STRIPES
        nr = len(self.ref) // 2
        ref = self.ref[:nr]
        REF = np.vstack([np.column_stack([ref, np.zeros(nr)]), np.column_stack([ref, np.ones(nr)])])
        w = torch.as_tensor(np.concatenate([np.full(nr, 1.0), np.full(nr, self.w_mod)]))
        w = w / w.sum()
        lotu = self._lot_units() if self.lots else None
        cfg = dict(self.search_cfg, **self.SEARCH_MF)
        state = dict(P=np.empty((0, D + 1)))

        def gains(Un, ind):
            Un = np.atleast_2d(np.asarray(Un, float))
            b = len(Un)
            Xs = S.stripes_unit(Un).reshape(-1, D)
            new = [np.column_stack([Xs, np.zeros(len(Xs))])] + ([np.column_stack([Xs, np.ones(len(Xs))])] if ind else [])
            pts = np.vstack([REF, state["P"]] + new)
            Sig, nv = self.two.joint_cov(pts)
            n_ref, p_ = len(REF), len(state["P"])
            if p_:
                g = torch.arange(n_ref, n_ref + p_)
                Sg = Sig[:, g]
                Sig = Sig - Sg @ torch.linalg.solve(Sig[g][:, g] + torch.diag(nv[g]), Sg.T)
            ih = n_ref + p_ + torch.arange(b * k).reshape(b, k)
            G = torch.cat([ih, ih + b * k], 1) if ind else ih
            Soo = Sig[G[:, :, None], G[:, None, :]] + torch.diag_embed(nv[G])
            Sro = Sig[:n_ref][:, G].permute(1, 0, 2)
            Z = torch.cholesky_solve(Sro.transpose(1, 2), torch.linalg.cholesky(Soo))
            red = ((Sro * Z.transpose(1, 2)).sum(2) * w[None, :]).sum(1).numpy()
            base = run_cost(Un, 0, self.cost_unit)
            return red / (run_cost(Un, k, self.cost_unit) if ind else base)
        opts = [False] + (["indent" in self.fidelities] if "indent" in self.fidelities else [])
        picks, vals, recs, v_raws, info, taken = [], [], [], [], [], set()
        for _ in range(min(n, len(Uc))):
            best = None
            for ind in opts:
                v_raw = gains(Uc, ind)
                u, val, rec = A.optimize_pick(lambda U, ind=ind: torch.as_tensor(gains(np.asarray(U.detach()), ind)),
                                              Uc, v_raw, self.box, lotu, cfg, "fd", taken)
                rec["indent"] = bool(ind)
                if best is None or val > best[1]:
                    best = (u, val, rec, ind, v_raw)
            u, val, rec, ind, v_raw = best
            if rec["src"] == "raw":
                taken.add(rec["raw_best_row"])
            Xs = S.stripes_unit(u[None]).reshape(-1, D)
            state["P"] = np.vstack([state["P"], np.column_stack([Xs, np.zeros(k)])] +
                                   ([np.column_stack([Xs, np.ones(k)])] if ind else []))
            info.append(dict(why="multi-fidelity qNIPV per minute: " + ("grow and indent" if ind else "grow only") +
                             " (optimized)", acq=val, indent=[bool(ind)] * k))
            picks.append(u), vals.append(val), recs.append(rec), v_raws.append(v_raw)
        self._record_search("mf_qnipv", Uc, v_raws, recs, picks, model=self.two.model)
        return np.array(picks), info


# ------------------------------------------------------------------ the conventional manual lab
class Conventional(Policy):
    """How a CNT growth group runs a hot-wall tube furnace today, as a policy.

    One factor at a time around the group's recipe (BYU's hot-wall recipe), in the order a grower would sweep them:
    temperature, C2H4 fraction, H2 share, Fe thickness, growth time, water, total flow. A person plans one factor's
    sweep at a time, in the weekly decision window, from the results already back: LEVELS settings across the
    current span, REPS runs each, the middle replicate of each level sent for indentation (the tested forests are
    cooled, removed and mounted by hand). When a sweep's results are in, the level with the tallest mean final
    height becomes the new baseline. After all factors, the spans halve and the order repeats (no stopping rule).
    Held fixed, as a hot-wall furnace and a wafer stock fix them: Al2O3 (30 nm), the He share (no He line) and the
    preheat (no separate preheater). The lab has no in-situ camera: final heights only.

    In child 1's facility (a budget with a clock, ``t_now_h``) the furnace does not sit idle while a sweep's results
    are out: free slots grow replicates of the current baseline, as a grower makes forests at the best-known recipe
    for other uses. They are grow-only, so they never hold up the sweep's indentations in the shared weekly session,
    and at most a day's fill runs (RUNS_PER_DAY) are out at once, so the next sweep is not held up behind them.
    The pace is the facility's (child 3's CONV: 3 runs a staffed day). The policy loop has no clock and compares
    policies at equal runs, so it never fills.

    The numbers marked *assumption* need Rob's group to confirm (docs/overview.md open question 12 asks for the
    runs-per-year number). Hajilounezhad et al. 2021 quote five runs a day for a manual furnace
    (science/questions.md, "almost a 100 years at five runs a day"); child 3 and child 1 use three."""
    name = "conventional"
    family = "conventional"
    human_decisions = True
    cadence = "weekly"
    insitu = False
    RUNS_PER_DAY = 3           # child 3's CONV (twin/econ.py), as child 1's facility; Hajilounezhad et al. 2021 quote 5
    DAYS_PER_WEEK = 5
    LEVELS = 5                 # assumption
    REPS = 2                   # assumption: duplicate runs per level (Oliver 2013: 15 % height scatter at one recipe)
    INDENT_PER_LEVEL = 1       # assumption: one forest per level goes to the nanoindenter
    FACTORS = ["T_s", "x_C2H4", "s_H2", "Fe", "t_g", "water", "Q"]
    SPAN0 = 0.5                # first sweep spans half the range (unit cube), centered on the baseline

    def __init__(self, seed=0, name=None, fast=False, **kw):
        super().__init__(seed, name, fast, **kw)
        self.base = _unit(REF_RECIPES[0][1])
        self.factor_i = 0
        self.round = 0
        self.pending = []          # (unit design, indent flags, why) not yet proposed
        self.sweep = None          # dict(factor, levels, runs (indices into history))
        self.history_runs = 0
        self.fill_idle = kw.get("fill_idle", "auto")   # "auto": fill free slots only when the budget has a clock
        self._fill = False
        self.n_fill = 0
        self._fill_landed = 0

    def weekly_budget(self):
        return self.RUNS_PER_DAY * self.DAYS_PER_WEEK

    def _close_sweep(self):
        """Adopt the best level of the finished sweep (mean final height over replicates and stripes)."""
        sw = self.sweep
        j = NAMES.index(sw["factor"])
        runs = self.data.get("runs")
        yrun = self.data.get("yrun")
        best, best_v = None, -np.inf
        for lv in sw["levels"]:
            m = np.isclose(runs[:, j], lv) & np.all(np.isclose(np.delete(runs, j, 1), np.delete(sw["base"], j)), 1)
            m &= np.isfinite(yrun)
            if m.any():
                v = float(yrun[m].mean())
                if v > best_v:
                    best, best_v = lv, v
        if best is not None:
            self.base = sw["base"].copy()
            self.base[j] = best
        self.sweep = None
        self.factor_i += 1
        if self.factor_i == len(self.FACTORS):
            self.factor_i, self.round = 0, self.round + 1

    def _plan_sweep(self, offset=0):
        f = self.FACTORS[self.factor_i]
        j = NAMES.index(f)
        span = self.SPAN0 / 2 ** self.round
        c = float(np.clip(self.base[j], span / 2, 1 - span / 2))
        levels = np.linspace(c - span / 2, c + span / 2, self.LEVELS)
        self.sweep = dict(factor=f, levels=levels, base=self.base.copy(), planned=0)
        for lv in levels:
            for r in range(self.REPS):
                u = self.base.copy()
                u[j] = lv
                ind = [r == self.REPS // 2 and self.INDENT_PER_LEVEL > 0] * S.N_STRIPES
                self.pending.append((u, ind, f"one factor at a time: {f} at level {lv:.2f} of the unit range, "
                                             f"round {self.round + 1}, replicate {r + 1}"))
        self.sweep["n_runs"] = len(levels) * self.REPS
        # the sweep's runs land after every run proposed before them (one furnace, first in, first out), fill runs
        # still out included; without fill this equals the runs landed so far
        self.sweep["start"] = len(self.proposed) + offset

    def _propose(self, n):
        U, info = [], []
        while len(U) < n:
            if not self.pending:
                if self.sweep is not None:
                    done = self.data.n_runs >= self.sweep["start"] + self.sweep["n_runs"]
                    if not done:          # the next sweep waits for this one's results (the person decides weekly)
                        out_fill = self.n_fill - self._fill_landed                  # fill runs not yet back
                        cap = len(U) + max(0, self.RUNS_PER_DAY - out_fill)          # at most a day's runs out
                        while self._fill and len(U) < min(n, cap):
                            self.n_fill += 1
                            U.append(self.base.copy())
                            info.append(dict(why="baseline replicate while the sweep's results are out",
                                             indent=[False] * S.N_STRIPES))
                        break
                    self._close_sweep()
                self._plan_sweep(offset=getattr(self, "_n_pre", 0) + len(U))
            u, ind, why = self.pending.pop(0)
            U.append(u)
            info.append(dict(why=why, indent=ind))
        if not U:
            return np.empty((0, D)), []
        return np.array(U), info

    def propose(self, history, budget, rng=None):
        # a sweep closes only on results: sync first so that a finished sweep is adopted before planning the next
        self.data.sync(history)
        has_clock = isinstance(budget, dict) and budget.get("t_now_h") is not None
        self._fill = has_clock if self.fill_idle == "auto" else bool(self.fill_idle)
        if self._fill:                     # fill runs back, from the requests the facility returns with results
            self._fill_landed = sum(1 for h in history if isinstance(h, dict) and
                                    str((h.get("request") or {}).get("why", "")).startswith("baseline replicate"))
        if self.sweep is not None and not self.pending and self.data.n_runs >= self.sweep["start"] + self.sweep["n_runs"]:
            self._close_sweep()
        return super().propose(history, budget, rng)


# ------------------------------------------------------------------ the campaign run's long-horizon arms
class SparseArm(Policy):
    """simulation/campaign/engine.py's policies (inducing-point GP refitted on a doubling schedule, exact greedy
    batches: qnipv, qnipv_cost, ucb, ei, hybrid) behind this interface, for multi-year campaigns. Each hyperparameter
    fit runs inside fork_rng (the engine seeds torch globally; the wrapper keeps that from leaking)."""
    family = "sparse"

    def __init__(self, seed=0, name=None, kind="qnipv", fast=False, switch_runs=None, sweep=None, repel=None,
                 rec=None, rec_opts=None, confirm=None, **kw):
        super().__init__(seed, name, fast, **kw)
        self.kind = kind
        self.model = S.ENG.Model(self.seed, m=128 if fast else S.ENG.M_IND)
        self.ref = qmc.Sobol(D, scramble=True, seed=4242 + self.seed).random(1024)
        self.init = qmc.Sobol(D, scramble=True, seed=99_000 + self.seed).random(8)[:7]
        # issue 72, 2026-12-31 (the stall study, twin/report/out_stall): "hybrid" switches to EI after
        # ``switch_runs`` runs (default the engine's HYBRID_SWITCH_RUNS), and ``sweep`` (a dict: ``share`` of the EI
        # runs, plus simulation/campaign/engine.py LeaderSweep's options) runs one factor at a time around the leader
        # beside EI, in the cell's sweep order; ``repel`` (a radius in the unit cube) penalizes each pick of a greedy
        # batch by the batch's earlier picks (twin/acqopt.py SparseRun). All off by default: the arm is unchanged.
        self.repel = None if repel is None else float(repel)
        self.switch_runs = None if switch_runs is None else int(switch_runs)   # None: the engine's switch, read when used
        self.sweep_cfg = dict(sweep) if sweep else None
        self._sweep, self._sw_credit, self._sw_out = None, 0.0, []
        # issue 72, 2026-12-31 (the recommendation study, twin/report/out_rec): ``rec`` ("corr_lcb" or "corr", with
        # ``rec_opts`` kappa and sig2) recommends from each recipe's own repeats (twin/report/recrules.py: the
        # leftover variance conditioned on the recipe's readings), and the sweep follows that recommendation;
        # ``confirm`` (a dict: ``share`` of each EI decision's runs, plus recrules.confirm_picks' options) repeats the
        # runs of the leading recipes. A repeat is matched to its leader by request id: the request carries its
        # leader (``cf``), and the run repeats the leader run's requested design. Recipes can't be matched by value,
        # because the policy learns each run's film as the metrology station measured it (surrogates.entry), which
        # differs between two runs of the same lot. Both off by default.
        self.rec_rule = rec
        self.rec_opts = dict(rec_opts or {})
        self.conf_cfg = dict(confirm) if confirm else None
        self._cf_credit = 0.0
        self._cf_req = {}          # req_id -> (leader stripe, position) of a confirmation run in flight
        self._cf_grp = {}          # stripe index -> leader stripe (a confirmation run's repeat)
        self._scan_n, self._stripe_run = 0, []     # history entries scanned; per stripe (run design, position)
        self._stripe_req = []                      # per stripe, its run's requested design (None if unknown)
        self._sw_req, self._sw_stripes = set(), []   # sweep requests in flight; stripes of sweep runs (``watch``)
        self.n_confirm, self.n_confirm_matched = 0, 0
        self._cf_rng = np.random.default_rng(90_000 + self.seed)

    def _update(self):
        with torch.random.fork_rng():
            torch.manual_seed(self.tseed("fit"))
            self.model.update(*self.data.height(), Uend=self.data.get("Uend"))

    def recommend(self, history):
        self.data.sync(history)
        self._scan_repeats(history)
        if len(self.data.get("Uend")) < 2 * S.N_STRIPES:
            return super().recommend(history)
        self._update()
        if self.rec_rule:
            return self.data.get("Uend")[self._rec_index()]
        mu = self.model.mean_end()
        return self.data.get("Uend")[int(torch.argmax(mu))]

    # the recommendation study's rule and confirmation runs (off unless ``rec`` or ``confirm`` is set)
    CONF_WHY = "confirmation: a repeat of a leading recipe's run"

    def _note_history(self, history, budget=None):
        self._scan_repeats(history)
        super()._note_history(history, budget)

    def row_extra(self):
        """What the bench keeps in the row (twin/bench.py ``policy_extra``): the confirmation runs asked for and
        matched to their leaders, and the recommendation rule; None when neither option is on."""
        if not (self.rec_rule or self.conf_cfg):
            return None
        return dict(rec=self.rec_rule, rec_opts=self.rec_opts, confirm=self.conf_cfg, n_confirm=int(self.n_confirm),
                    n_confirm_matched=int(self.n_confirm_matched), n_repeat_groups=int(len(set(self._cf_grp.values()))))

    def final_picks(self, history):
        """The rule's pick and the highest-mean pick from the whole history, for the bench to score on the truth
        (twin/bench.py ``policy_extra["final"]``; asked only when ``rec`` or ``confirm`` is set). The model is updated
        on the last results as ``recommend`` does; the run is over, so nothing proposed changes."""
        self.data.sync(history)
        self._scan_repeats(history)
        U = self.data.get("Uend")
        if len(U) < 2 * S.N_STRIPES:
            return None
        self._update()
        j_def = int(torch.argmax(self.model.mean_end()))
        j_rec = self._rec_index() if self.rec_rule else j_def
        inv, counts, _ = self._groups()
        return dict(rule=self.rec_rule or "highest mean", n_stripes=int(len(U)), j_rec=int(j_rec), j_def=int(j_def),
                    rec_reads=int(counts[inv[j_rec]]), def_reads=int(counts[inv[j_def]]),
                    rec_u=[float(v) for v in U[j_rec]], def_u=[float(v) for v in U[j_def]])

    def _scan_repeats(self, history):
        """Follow surrogates.Data.sync's stripes (same entries, same order) to know each stripe's run and position,
        and mark the stripe of each confirmation run that repeats its leader."""
        if not (self.rec_rule or self.conf_cfg):
            return
        for e in history[self._scan_n:]:
            u, rec = S.entry(e)
            rid, u_req = None, None
            if isinstance(e, dict):
                rid = e.get("req_id")
                if isinstance(e.get("request"), dict):
                    rid = e["request"].get("req_id") if rid is None else rid
                    u_req = e["request"].get("u")
                elif e.get("u") is not None:
                    u_req = e["u"]
            lead = self._cf_req.pop(rid, None) if rid is not None else None
            is_sw = rid is not None and rid in self._sw_req
            self._sw_req.discard(rid)
            if rec is None:
                continue
            H = np.asarray(rec["H_obs"], float)
            last = len(np.asarray(rec["t_read"], float)) - 1
            for s_ in range(S.N_STRIPES):
                if np.isfinite(H[s_, last]):
                    if lead is not None and s_ == lead[1]:
                        self._cf_grp[len(self._stripe_run)] = lead[0]
                        self.n_confirm_matched += 1
                    if is_sw:
                        self._sw_stripes.append(len(self._stripe_run))
                    self._stripe_run.append((None if u is None else np.asarray(u, float), s_))
                    self._stripe_req.append(None if u_req is None else np.asarray(u_req, float))
        self._scan_n = len(history)
        if len(self._stripe_run) != len(self.data.get("Uend")):
            raise RuntimeError(f"repeat tracking out of step: {len(self._stripe_run)} stripes, "
                               f"{len(self.data.get('Uend'))} in the data")

    def _groups(self):
        """Repeat groups for recrules: identical recipes (to 1e-6), joined with each confirmation run's repeat."""
        RR = _recrules()
        Ue = self.data.get("Uend")
        inv, _, _ = RR.groups(Ue, decimals=6)
        lab = inv.copy()
        for j, lead in self._cf_grp.items():
            lab[j] = lab[lead]
        _, inv = np.unique(lab, return_inverse=True)
        inv = inv.reshape(-1)
        counts = np.bincount(inv)
        first = np.full(len(counts), len(inv), int)
        np.minimum.at(first, inv, np.arange(len(inv)))
        return inv, counts, first

    def _rec_index(self):
        RR = _recrules()
        j, _ = RR.recommend(self.rec_rule, self.model, self.data.get("Uend"), self.data.get("yend"), self.rec_opts,
                            grp=self._groups())
        return int(j)

    def _watch(self):
        """The ``watch`` tallest stripes of the last ``watch_last`` sweep runs (as the stand-in's confirmation runs)."""
        w = int(self.conf_cfg.get("watch", 0))
        if not w or not self._sw_stripes:
            return None
        idx = np.array(self._sw_stripes[-3 * int(self.conf_cfg.get("watch_last", 22)):], int)
        y = self.data.get("yend")[idx]
        return idx[np.argsort(-y, kind="stable")[:w]].tolist()

    def _confirm_runs(self, n_cf):
        RR = _recrules()
        cfg = {k: v for k, v in self.conf_cfg.items() if k not in ("share", "watch", "watch_last")}
        _, leads, _ = RR.confirm_picks(self.model, self.data.get("Uend"), self.data.get("yend"), n_cf, self._cf_rng,
                                       grp=self._groups(), extra=self._watch(), **cfg)
        U, cf = [], []
        for j in leads:
            u, pos = self._stripe_run[j]
            if self._stripe_req[j] is not None:   # the design the leader's run was asked for (its lot's film)
                u = self._stripe_req[j]
            U.append(u)
            cf.append((int(j), int(pos)))
        self.n_confirm += len(U)
        return np.array(U, float).reshape(-1, D), cf

    SWEEP_WHY = "one factor at a time around the leader (sweep beside EI)"

    def _issue(self, out, t_now=None):
        res = super()._issue(out, t_now)
        if self.conf_cfg:
            for r in res:
                why = str(r.get("why", ""))
                if why.startswith(self.CONF_WHY) and "req_id" in r and r.get("cf") is not None:
                    self._cf_req[r["req_id"]] = tuple(r["cf"])
                elif why.startswith(self.SWEEP_WHY) and "req_id" in r and self.conf_cfg.get("watch"):
                    self._sw_req.add(r["req_id"])
        return res

    def _propose(self, n):
        if self.data.n_runs < 7 and len(self.data.get("yend")) < 2 * S.N_STRIPES:
            return self.init[self.data.n_runs:self.data.n_runs + n], _info(min(n, 7 - self.data.n_runs),
                                                                             "common initial design")
        self._update()
        kind = self.kind
        if kind == "hybrid":
            sw = S.ENG.HYBRID_SWITCH_RUNS if self.switch_runs is None else self.switch_runs
            kind = "qnipv" if self.data.n_runs < sw else "ei"
        if self.sweep_cfg and kind == "ei":
            return self._propose_with_sweep(n)
        return self._propose_kind(kind, n)

    def _propose_kind(self, kind, n):
        Uc = self.sobol(S.ENG.n_candidates(n))
        best = None
        if kind in ("ucb", "ei"):
            mu = self.model.mean_end()
            order = torch.argsort(mu, descending=True)[:10].numpy()
            best = float(mu[order[0]])
            top = self.data.get("Uend")[order]
            Uc = np.vstack([Uc, self.in_box(S.ENG.local_candidates(top, S.ENG.N_LOCAL, self.drng))])
        cost = S.cycle_min(Uc) if kind == "qnipv_cost" else None
        with torch.random.fork_rng():
            torch.manual_seed(self.tseed("acq"))
            if self.acq_search == "optimize":
                return self._search_sparse(kind, self.snap(Uc), n, best)
            idx = S.ENG.greedy_batch(self.model.gp, Uc, n, kind, Uref=self.ref, cost=cost, best=best)
        return Uc[idx], _info(len(idx), f"campaign engine {kind} (sparse GP)")

    SWEEP_ORDER = ("T_s", "Fe", "x_C2H4", "s_H2", "t_g", "Q", "AlOx", "water", "f_He", "T_p")   # the cell's sweeps

    def _sweep_feedback(self):
        """The sweep's runs that have come back: their middle stripe's final ln(H + 1) (nan when lost)."""
        if not self._sw_out:
            return
        U, y = self.data.get("Uend"), self.data.get("yend")
        if U is None or not len(U):
            return
        U, y = U[-5000:], y[-5000:]
        back, keep = [], []
        for u in self._sw_out:
            # the run as grown (films snapped to a lot, set points as measured): the latest stripe within 0.05 of
            # the request on every unit input
            d = np.abs(U - u[None]).max(1)
            j = np.flatnonzero(d < 0.05)
            (back if len(j) else keep).append((u, float(y[j[np.argmin(d[j])]]) if len(j) else np.nan))
        self._sw_out = [u for u, _ in keep][-4 * self._sweep.levels:]
        if back:
            self._sweep.update(np.array([u for u, _ in back]), np.array([v for _, v in back]))

    def _propose_with_sweep(self, n):
        cfg = dict(self.sweep_cfg)
        share = float(cfg.pop("share", 0.25))
        if self._sweep is None:
            self._sweep = S.ENG.LeaderSweep([NAMES.index(k) for k in self.SWEEP_ORDER], **cfg)
        self._sweep_feedback()
        self._sw_credit += share * n
        n_sw = min(n, int(self._sw_credit))
        self._sw_credit -= n_sw
        n_cf = 0
        if self.conf_cfg:
            self._cf_credit += float(self.conf_cfg.get("share", 0.125)) * n
            n_cf = min(n - n_sw, int(self._cf_credit))
            self._cf_credit -= n_cf
        parts, info = [], []
        if n - n_sw - n_cf > 0:
            U, inf = self._propose_kind("ei", n - n_sw - n_cf)
            parts.append(np.asarray(U, float)), info.extend(inf)
        if n_cf:
            Uc, cf = self._confirm_runs(n_cf)
            parts.append(Uc), info.extend(dict(i_, cf=c_) for i_, c_ in zip(_info(len(Uc), self.CONF_WHY), cf))
        if n_sw:
            if self.rec_rule:            # the sweep follows the rule's leader
                leader = self.data.get("Uend")[self._rec_index()]
            else:
                mu = self.model.mean_end()
                leader = self.data.get("Uend")[int(torch.argmax(mu))]
            Us = self.snap(self.in_box(self._sweep.take(n_sw, leader)))
            self._sw_out.extend(list(Us))
            parts.append(Us), info.extend(_info(n_sw, self.SWEEP_WHY))
        return np.vstack(parts), info

    def _search_sparse(self, kind, Uc, n, best):
        """The engine's greedy batch with every pick optimized (twin/acqopt.py, SparseRun): the raw list (snapped to
        the lots in stock, so every start carries a film that can grow) starts multi-start L-BFGS-B with autograd
        gradients through the inducing-point features."""
        sc = A.SparseRun(self.model.gp, kind, Uref=self.ref, best=best,
                         **({} if self.repel is None or kind not in ("ei", "nei") else dict(repel=self.repel)))
        lotu = self._lot_units() if self.lots else None
        picks, vals, recs, v_raws, taken = [], [], [], [], set()
        for _ in range(min(n, len(Uc))):
            with torch.no_grad():
                v_raw = sc.score(torch.as_tensor(Uc)).numpy()
            u, val, rec = A.optimize_pick(sc.score, Uc, v_raw, self.box, lotu, self.search_cfg, "autograd", taken)
            if rec["src"] == "raw":
                taken.add(rec["raw_best_row"])
            sc.add(u)
            picks.append(u), vals.append(val), recs.append(rec), v_raws.append(v_raw)
        self._record_search(kind, Uc, v_raws, recs, picks)
        return np.array(picks), _info(len(picks), f"campaign engine {kind} (sparse GP, optimized)", np.array(vals))


def _recrules():
    """twin/report/recrules.py (the recommendation study's rules), loaded once by path (twin/report is not a
    package)."""
    import importlib.util
    import sys
    from pathlib import Path
    m = sys.modules.get("recrules")
    if m is None:
        path = Path(__file__).resolve().parent / "report" / "recrules.py"
        spec = importlib.util.spec_from_file_location("recrules", path)
        m = importlib.util.module_from_spec(spec)
        sys.modules["recrules"] = m
        spec.loader.exec_module(m)
    return m


# ------------------------------------------------------------------ the arms
POLICIES = {
    "random": (Random, {}),
    "sobol": (Sobol, {}),
    "grid": (Grid, {}),
    "heuristic": (Heuristic, {}),
    "tiered": (Tiered, {}),
    "tiered_mis": (TieredMis, {}),
    "cost_aware": (CostAware, {}),
    "qnipv": (GPArm, dict(acq="qnipv")),
    "qnipv_cost": (GPArm, dict(acq="qnipv_cost")),
    "qnipv_botorch": (GPArm, dict(acq="qnipv_botorch")),
    "qlognei": (GPArm, dict(acq="qlognei")),
    "ucb": (GPArm, dict(acq="ucb")),
    "pigp_qnipv": (GPArm, dict(acq="qnipv", surrogate="pigp")),
    "pigp_qlognei": (GPArm, dict(acq="qlognei", surrogate="pigp")),
    "pigp_ucb": (GPArm, dict(acq="ucb", surrogate="pigp")),
    "hybrid_ucb": (HybridArm, {}),
    "mf_qnipv": (MFQNIPV, {}),
    "mf_qnipv_usd": (MFQNIPV, dict(cost_unit="dollars")),
    "nipv_then_lognei": (NIPVThenOpt, {}),
    "pigp_nipv_then_lognei": (NIPVThenOpt, dict(surrogate="pigp")),
    "conventional": (Conventional, {}),
    "sparse_qnipv": (SparseArm, dict(kind="qnipv")),
    "sparse_qnipv_cost": (SparseArm, dict(kind="qnipv_cost")),
    "sparse_ucb": (SparseArm, dict(kind="ucb")),
    "sparse_ei": (SparseArm, dict(kind="ei")),
    "sparse_hybrid": (SparseArm, dict(kind="hybrid")),
}


# Mode tags (issue 72, 2026-12-25): "<arm>~<tag>" runs the arm with one or both of the old code paths, on the same
# seeds as the arm itself (the tag is not part of the policy's name, from which its streams derive). No tag: both
# fixes. "~list": the old candidate list (pending runs cleared by id). "~recipe": the old pending matching (the
# acquisition optimized). "~old": both old paths, the code as it was on main at ade0b72.
MODE_TAGS = {"": {}, "list": dict(acq_search="list"), "recipe": dict(pending_match="recipe"),
             "old": dict(acq_search="list", pending_match="recipe")}
# The stall study's fixes on the sparse arm (issue 72, 2026-12-31; twin/report/out_stall): "rp" penalizes each pick of
# a greedy batch by the batch's earlier picks (radius 0.1), "s30" switches to EI after 440 runs (the stand-in cell's
# runs by day 30 of operation) instead of HYBRID_SWITCH_RUNS, "s30rp" does both, and "s30sweeprp" adds the sweep beside
# EI (one factor at a time around the leader, a quarter of the EI runs). Same seeds and streams as the arm.
STALL_TAGS = {"rp": dict(repel=0.1), "s30": dict(switch_runs=440), "s30rp": dict(switch_runs=440, repel=0.1),
              "s30sweeprp": dict(switch_runs=440, repel=0.1, sweep=dict(share=0.25, levels=11, span=0.25, shrink=0.6,
                                                                         center="leader", first="full"))}
MODE_TAGS.update(STALL_TAGS)
# The recommendation study's rule and confirmation runs on top of "s30sweeprp" (issue 72, 2026-12-31;
# twin/report/out_rec): "c8m" recommends the corrected posterior's mean minus 1 sd with the model's noise and spends
# 12.5 % of each EI decision's runs repeating the 6 leading recipes (top-two Thompson sampling); "c8m16" picks among
# 16 leaders; "c8" uses the pooled within-recipe variance; "c8mw" adds the two tallest stripes of the last 22 sweep
# runs to the leaders. Same seeds and streams as the arm.
_REC_TAG = dict(rec="corr_lcb", rec_opts=dict(kappa=1.0, sig2="model"))
_CONF_TAG = dict(share=0.125, k=6, alloc="top2", sig2="model", pool_by="ucb", kappa=1.0)
REC_TAGS = {"s30sweeprpc8m": dict(STALL_TAGS["s30sweeprp"], **_REC_TAG, confirm=dict(_CONF_TAG)),
            "s30sweeprpc8m16": dict(STALL_TAGS["s30sweeprp"], **_REC_TAG, confirm=dict(_CONF_TAG, k=16)),
            "s30sweeprpc8": dict(STALL_TAGS["s30sweeprp"], rec="corr_lcb", rec_opts=dict(kappa=1.0, sig2="pool"),
                                 confirm=dict(_CONF_TAG, sig2="pool")),
            "s30sweeprpc8mw": dict(STALL_TAGS["s30sweeprp"], **_REC_TAG, confirm=dict(_CONF_TAG, watch=2, watch_last=22))}
MODE_TAGS.update(REC_TAGS)


def split_tag(name):
    """"qnipv~list" -> ("qnipv", {"acq_search": "list"}); an untagged name -> (name, {})."""
    base, _, tag = str(name).partition("~")
    if tag not in MODE_TAGS:
        raise KeyError(f"unknown mode tag {tag!r} in {name!r}; one of {sorted(t for t in MODE_TAGS if t)}")
    return base, dict(MODE_TAGS[tag])


def make(name, seed=0, seed_record=None, seeding=None, **kw):
    """A policy by name (the arms above), optionally with a mode tag (``MODE_TAGS``). ``seed_record``: child 5's
    twin.seeding.SeedRecord (streams and fit seeds); ``seeding``: a common seed-design set (e.g. "cnt7",
    twin/seeding.py) every arm starts from, as byu-vcl's policies2.make(..., seeding=...) does (DAL #275); None keeps
    each arm's own start."""
    name, modes = split_tag(name)
    cls, base = POLICIES[name]
    return cls(seed=seed, name=name, seed_record=seed_record, seeding=seeding, **{**base, **modes, **kw})


if __name__ == "__main__":
    for k, (c, b) in POLICIES.items():
        print(f"{k:24s} {c.__name__:14s} {b}")
