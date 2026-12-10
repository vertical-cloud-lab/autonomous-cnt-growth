"""The closed loop: propose with a hypothesis, check, run, interpret, iterate (REQ-104).

A proposer is anything with `propose(view) -> Proposal` (the same shape as byu-vcl's twin
policies, `propose(view, n_free)`); the view holds only what was measured, never the simulator's
truth. Every proposal goes through the envelope check before it can run, and the supervisor checks
it again. Every iteration writes one line to the campaign's decisions.jsonl: the proposal, its
hypothesis and expected interval, the run, what was measured, and the verdict.

`GPProposer` is a small Gaussian-process optimizer in pure Python, a stand-in for the agent. In
operation, Claude proposes through the same interface (design/autonomy.md, section 4): it reads the
records, writes a recipe with its hypothesis, and calls `cntctl check` and `cntctl submit`.
"""
from __future__ import annotations

import copy
import json
import math
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Protocol

from .envelope import Envelope
from .recipe import load_recipe


@dataclass
class Proposal:
    params: dict[str, float]
    hypothesis: str
    expected: dict[str, list[float]]
    reason: str
    actor: str


@dataclass
class CampaignView:
    objective: str
    space: dict[str, tuple[float, float]]
    history: list[dict] = field(default_factory=list)   # params, expected, measured, verdict, run_id, exit_code


class Proposer(Protocol):
    def propose(self, view: CampaignView) -> Proposal: ...


# ------------------------------------------------------------------------------------------------
# a Gaussian process in pure Python (n <= a few dozen points)
# ------------------------------------------------------------------------------------------------
def _chol(A: list[list[float]]) -> list[list[float]]:
    n = len(A)
    L = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1):
            s = A[i][j] - sum(L[i][k] * L[j][k] for k in range(j))
            L[i][j] = math.sqrt(max(s, 1e-12)) if i == j else s / L[j][j]
    return L


def _solve_l(L, b):
    y = []
    for i in range(len(b)):
        y.append((b[i] - sum(L[i][k] * y[k] for k in range(i))) / L[i][i])
    return y


def _solve_lt(L, y):
    n = len(y)
    x = [0.0] * n
    for i in reversed(range(n)):
        x[i] = (y[i] - sum(L[k][i] * x[k] for k in range(i + 1, n))) / L[i][i]
    return x


class GP:
    def __init__(self, X: list[list[float]], y: list[float], length: float = 0.3, noise: float = 1e-2):
        self.X, self.length = X, length
        self.mu = sum(y) / len(y)
        self.sd = (math.sqrt(sum((v - self.mu) ** 2 for v in y) / max(len(y) - 1, 1)) or 1.0)
        self.yn = [(v - self.mu) / self.sd for v in y]
        K = [[self.k(a, b) + (noise if i == j else 0.0) for j, b in enumerate(X)] for i, a in enumerate(X)]
        self.L = _chol(K)
        self.alpha = _solve_lt(self.L, _solve_l(self.L, self.yn))

    def k(self, a, b) -> float:
        return math.exp(-sum((p - q) ** 2 for p, q in zip(a, b)) / (2 * self.length ** 2))

    def predict(self, x) -> tuple[float, float]:
        ks = [self.k(x, b) for b in self.X]
        m = sum(a * b for a, b in zip(ks, self.alpha))
        v = _solve_l(self.L, ks)
        var = max(1.0 - sum(t * t for t in v), 1e-9)
        return self.mu + self.sd * m, self.sd * math.sqrt(var)


def _norm_cdf(z):
    return 0.5 * (1 + math.erf(z / math.sqrt(2)))


def _norm_pdf(z):
    return math.exp(-0.5 * z * z) / math.sqrt(2 * math.pi)


class GPProposer:
    """Maximize the objective with expected improvement on a grid; the first `n_init` proposals
    come from a fixed space-filling design. The hypothesis is the GP's own prediction, so each run
    tests the model: a measurement outside mean +/- 2 sd refutes it there."""

    def __init__(self, n_init: int = 3, grid: int = 21, actor: str = "agent:gp-proposer"):
        self.n_init, self.grid, self.actor = n_init, grid, actor
        self.design = [(0.25, 0.25), (0.75, 0.6), (0.45, 0.9), (0.9, 0.15), (0.1, 0.7)]

    def propose(self, view: CampaignView) -> Proposal:
        keys = list(view.space)
        lo = [view.space[k][0] for k in keys]
        hi = [view.space[k][1] for k in keys]
        to_x = lambda p: [(p[k] - lo[i]) / (hi[i] - lo[i]) for i, k in enumerate(keys)]
        from_x = lambda x: {k: round(lo[i] + x[i] * (hi[i] - lo[i]), 1) for i, k in enumerate(keys)}
        done = [h for h in view.history if h.get("measured") is not None]
        if len(done) < self.n_init:
            x = list(self.design[len(view.history) % len(self.design)])
            p = from_x(x)
            return Proposal(p, f"Initial design point {len(view.history) + 1}: no model yet; this run maps "
                               f"{view.objective} at {p}.", {}, "space-filling start", self.actor)
        X = [to_x(h["params"]) for h in done]
        y = [h["measured"] for h in done]
        gp = GP(X, y)
        best = max(y)
        cands = [[i / (self.grid - 1), j / (self.grid - 1)] for i in range(self.grid) for j in range(self.grid)]
        tried = {tuple(round(v, 3) for v in x) for x in X}

        def ei(x):
            m, s = gp.predict(x)
            z = (m - best) / s
            return (m - best) * _norm_cdf(z) + s * _norm_pdf(z)

        x_best = max((c for c in cands if tuple(round(v, 3) for v in c) not in tried), key=ei)
        m, s = gp.predict(x_best)
        p = from_x(x_best)
        lo_e, hi_e = round(m - 2 * s, 1), round(m + 2 * s, 1)
        return Proposal(p, f"The model predicts {view.objective} = {m:.0f} +/- {2 * s:.0f} (2 sd) at {p}; "
                           f"a result outside {lo_e} to {hi_e} refutes the model there. Best so far {best:.0f}.",
                        {view.objective: [lo_e, hi_e]}, f"expected improvement {ei(x_best):.2f} over {best:.0f}",
                        self.actor)


# ------------------------------------------------------------------------------------------------
# the loop
# ------------------------------------------------------------------------------------------------
def recipe_for(base: dict, params: dict, campaign_id: str, iteration: int, actor: str, hypothesis: str,
               expected: dict) -> dict:
    r = copy.deepcopy(base)
    r["name"] = f"{campaign_id}-it{iteration:02d}"
    r["author"] = actor
    r["hypothesis"] = hypothesis
    r["expected"] = expected
    r["campaign"] = {"id": campaign_id, "iteration": iteration}
    r["sample"]["substrate_id"] = f"SUB-{1000 + iteration:04d}"
    for st in r["steps"]:
        if st["kind"] == "heat" and "furnace_C" in params:
            st["setpoint_C"] = float(params["furnace_C"])
        if st["kind"] == "grow" and "c2h4_sccm" in params:
            c = float(params["c2h4_sccm"])
            st["gases"]["c2h4_sccm"] = c
            st["adjustable"] = {"end_step_early": True}
    return r


def interpret(expected: dict, objective: str, measured: float | None, exit_code: int) -> str:
    if measured is None:
        return f"no result (exit code {exit_code}); the hypothesis is untested"
    if objective not in expected:
        return "mapped (no prediction to test)"
    lo, hi = expected[objective]
    if measured < lo:
        return f"refuted: {measured:.0f} is below the predicted {lo} to {hi}"
    if measured > hi:
        return f"refuted: {measured:.0f} is above the predicted {lo} to {hi}"
    return f"consistent: {measured:.0f} is inside the predicted {lo} to {hi}"


def run_campaign(supervisor, proposer: Proposer, base_recipe: dict | str | Path, n: int, campaign_id: str,
                 space: dict[str, tuple[float, float]], objective: str = "final_height_um",
                 attended_by: str | None = None, out_dir: Path | None = None) -> list[dict]:
    env: Envelope = supervisor.env
    base = load_recipe(base_recipe)
    view = CampaignView(objective=objective, space=space)
    out_dir = Path(out_dir or supervisor.runs_dir / f"campaign-{campaign_id}")
    out_dir.mkdir(parents=True, exist_ok=True)
    log = (out_dir / "decisions.jsonl").open("a")
    for it in range(n):
        prop = proposer.propose(view)
        recipe = recipe_for(base, prop.params, campaign_id, it, prop.actor, prop.hypothesis, prop.expected)
        violations = env.check_recipe(recipe, attended_by=attended_by)
        entry = {"iteration": it, "actor": prop.actor, "params": prop.params, "hypothesis": prop.hypothesis,
                 "expected": prop.expected, "reason": prop.reason, "envelope_violations": [str(v) for v in violations]}
        if violations:
            entry.update(run_id=None, exit_code=2, measured=None, verdict="rejected by the envelope check; not run")
        else:
            w = getattr(supervisor.inst, "world", None)
            if w is not None:
                w.new_substrate(recipe["sample"]["substrate_id"])
            res = supervisor.submit(recipe, attended_by=attended_by)
            measured = res.results.get(objective) if res.exit_code == 0 else None
            entry.update(run_id=res.run_id, exit_code=res.exit_code, measured=measured,
                         verdict=interpret(prop.expected, objective, measured, res.exit_code),
                         results=res.results, fault=res.fault)
            if res.exit_code == 1 and w is not None:
                break                                  # a fault waits for a person
        view.history.append(entry)
        log.write(json.dumps(entry) + "\n")
        log.flush()
    log.close()
    return view.history
