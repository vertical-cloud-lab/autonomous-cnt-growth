#!/usr/bin/env python3
"""A minimal closed loop for the policies, with no facility in the way (twin child 4, issue 72).

    python twin/policy_loop.py --policy qlognei --seed 0 --runs 140 --batch 7 --lab virtual
    python twin/policy_loop.py --arms random,qlognei --seeds 0-11 --runs 140 --workers 4 --out twin/out/policies

It asks a policy for a batch, grows it on a lab, appends the records to the history and scores the policy's
recommendation against the truth. Child 1's discrete-event facility (``twin/facility.py``, ``twin/campaign.py``)
is the real loop: there a decision waits for free slots, staffing and decision windows. This loop is for the
policies' own tests, the preliminary regret figure and child 5's quick benchmarks until that lands.

Labs: ``virtual`` is the campaign run's virtual lab (simulation/campaign/virtual_lab.py: the growth truth with
heteroscedastic input, run-to-run, stripe and measurement noise, 1.3 % faults); ``stub`` is a cheap analytic truth
in the same record format, for tests. Child 2's truth (``twin/truth_growth.py``) plugs in through the same
``run(X, indent) -> records`` call.

Scoring (the evaluator sees the truth; the policies never do): after each decision a common recommender (an exact
GP on the final heights, the same for every arm, seeded per seed and decision) names the tested stripe with the
highest posterior mean; its true height over the true maximum is the simple-regret curve. The best single observed
stripe is scored too. The same GP's error on 512 held-out recipes (RMSE of ln(H + 1), all and forests over 50 um,
and 90 % coverage) scores the dataset each arm has built.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import platform
import sys
import time
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import numpy as np
import torch

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from twin import policies as P  # noqa: E402
from twin import surrogates as S  # noqa: E402

torch.set_num_threads(1)


# ------------------------------------------------------------------ labs
class StubLab:
    """A cheap analytic stand-in with the virtual lab's record format: a smooth single-peaked height surface in the
    unit cube, growth that saturates in time, modulus rising with a second smooth field, heteroscedastic noise
    (larger away from the peak) and 1.3 % faults."""

    U_STAR = np.array([0.6, 0.55, 0.8, 0.5, 0.6, 0.5, 0.65, 0.6, 0.3, 0.9])
    H_MAX = 1500.0

    def __init__(self, seed):
        self.rng = np.random.default_rng(seed)

    def truth_height(self, U):
        U = np.atleast_2d(U)
        d2 = (((U - self.U_STAR) / 0.35) ** 2).sum(1)
        t = S.from_unit(U)[:, S.I_TG]
        return self.H_MAX * np.exp(-0.5 * d2) * (1 - np.exp(-t / 12.0)) / (1 - np.exp(-45.0 / 12.0))

    def truth_logE(self, U):
        U = np.atleast_2d(U)
        return 1.0 + 1.5 * np.sin(2.0 * U[:, 0]) * np.cos(1.5 * U[:, 1]) + 0.8 * U[:, 2]

    def true_max(self):
        return float(self.truth_height(self.U_STAR[None])[0])

    def run(self, X, indent=None):
        X = np.atleast_2d(X)
        out = []
        for i, x in enumerate(X):
            if self.rng.random() < 0.013:
                out.append(None)
                continue
            u = S.to_unit(x[None])[0]
            Us = S.stripes_unit(u[None])[0]
            tg = x[S.I_TG]
            t_read = np.array([0.25, 0.5, 0.75, 1.0]) * tg
            H = np.zeros((S.N_STRIPES, 4))
            cv = 0.08 + 0.25 * (1 - np.exp(-(((Us - self.U_STAR) / 0.5) ** 2).sum(1)))
            run_f = math.exp(self.rng.normal(0, 0.07))
            for j, t in enumerate(t_read):
                Ut = Us.copy()
                Ut[:, S.I_TG] = S.ENG.u_time(np.full(S.N_STRIPES, max(t, 1e-3)))
                H[:, j] = self.truth_height(Ut) * (t / max(t, 1e-9))
            H = np.clip(H * run_f * np.exp(self.rng.normal(0, cv)[:, None]) + self.rng.normal(0, 0.9, H.shape), 0, None)
            ind = np.ones(S.N_STRIPES, bool) if indent is None else np.asarray(indent[i], bool)
            ind = ind & (H[:, -1] > 20.0)
            E = np.exp(self.truth_logE(Us) + self.rng.normal(0, 0.14, S.N_STRIPES))
            R = np.clip(0.5 + 0.1 * self.rng.normal(size=S.N_STRIPES), 0.01, 0.99)
            out.append(dict(x_run=x.copy(), x_stripes=S.from_unit(Us), t_read=t_read, H_obs=H,
                            rho_obs=0.03 * math.exp(self.rng.normal(0, 0.05)),
                            E_obs=np.where(ind, E, np.nan), R_obs=np.where(ind, R, np.nan), indented=ind))
        return out


class VirtualLab:
    """The campaign run's virtual lab (truth plus noise), as the loop's lab."""

    def __init__(self, seed):
        self.lab = S.VL.Lab(seed=10_000 + seed)
        self.truth = S.VL.Truth()
        self._max = None

    def truth_height(self, U):
        return self.truth.targets(S.from_unit(np.atleast_2d(U)))["H"]

    def truth_logE(self, U):
        return self.truth.targets(S.from_unit(np.atleast_2d(U)))["logE"]

    def true_max(self):
        if self._max is None:
            p = S.CAMPAIGN / "out" / "truth_max.json"
            self._max = float(json.loads(p.read_text())["H_max_um"])
        return self._max

    def run(self, X, indent=None):
        return self.lab.run(np.atleast_2d(X), indent=None if indent is None else np.asarray(indent, bool))

    def files(self):
        return sha256_files([S.CAMPAIGN / "virtual_lab.py", S.CAMPAIGN / "out" / "truth_max.json"])


class TwinTruthLab:
    """Child 2's truth (``twin/truth.py``, INTERFACES v0.2) behind this loop. The loop plays the facility's part: it
    draws the deposited film (Fe 4 %, Al2O3 5 % log scatter, one draw per coupon, the evaporator route) and the 1.3 %
    of runs lost to faults from its own facility stream, and passes the truth its own truth stream. Campaign seed s
    plays on hidden landscape s mod 16 (child 2's truth seed: the random field, the coupon map and the seasoning), so
    12 seeds are 12 landscapes as well as 12 noise draws; the true maximum of each is child 2's oracle
    (twin/out/truth/oracle.json, one entry per truth seed)."""

    def __init__(self, seed, truth_seed=None):
        try:
            from twin import truth as T
        except ImportError as e:  # child 2's files live on claude/twin-truth until the twin branches merge
            raise ImportError("twin/truth.py (child 2) is not importable: put a checkout of claude/twin-truth on "
                              "PYTHONPATH") from e
        self.truth_seed = int(seed) % 16 if truth_seed is None else int(truth_seed)
        self.T = T.Truth(seed=self.truth_seed)
        here, there = ROOT / "twin" / "out", Path(T.__file__).resolve().parent / "out"
        self._oracle_dirs = [here / "truth", here, there / "truth", there]   # child 2 moved it to out/truth/
        self.rng = np.random.default_rng([seed, 4])
        self.frng = np.random.default_rng([seed, 1])
        self._max = None

    def files(self):
        d = Path(self._oracle_dirs[3]).parent
        return dict(truth_seed=self.truth_seed, **sha256_files(
            [d / f for f in ("truth.py", "truth_growth.py", "truth_mech.py", "noise.py", "physics.py")]
            + [q / "oracle.json" for q in self._oracle_dirs]))

    def truth_height(self, U):
        return np.asarray(self.T.expected_batch(S.from_unit(np.atleast_2d(U)))["H"], float)

    def true_max(self):
        """Child 2's oracle maximum of H for this landscape (twin/out/truth/oracle.json, one entry per truth seed);
        a single ``oracle.search`` result in ``TRUTH2_ORACLE`` is accepted for truth seed 0."""
        if self._max is None:
            for p in [q / "oracle.json" for q in self._oracle_dirs]:
                if p.exists():
                    d = json.loads(p.read_text()).get("seeds", {})
                    if str(self.truth_seed) in d:
                        self._max = float(d[str(self.truth_seed)]["H"]["max"])
                        break
            else:
                alt = os.environ.get("TRUTH2_ORACLE")
                if alt and self.truth_seed == 0:
                    self._max = float(json.loads(Path(alt).read_text())["max"])
                else:
                    raise FileNotFoundError(f"no oracle maximum for truth seed {self.truth_seed}")
        return self._max

    def run(self, X, indent=None):
        out = []
        for i, x in enumerate(np.atleast_2d(X)):
            if self.frng.random() < 0.013:
                out.append(None)
                continue
            xa = np.array(x, float).copy()
            xa[S.I_FE] *= math.exp(self.frng.normal(0.0, 0.04))
            xa[S.I_AL] *= math.exp(self.frng.normal(0.0, 0.05))
            lo, hi = S.VL.lows_highs()
            xa = np.clip(xa, lo, hi)
            fid = "indent" if indent is None or np.any(indent[i]) else "insitu"
            obs = self.T.sample(xa, self.rng, fidelity=fid)
            E = np.asarray(obs["E_MPa"], float)
            out.append(dict(x_run=np.array(x, float), x_stripes=S.VL.stripes(np.array(x, float)[None])[0],
                            t_read=np.asarray(obs["t_read_min"], float), H_obs=np.asarray(obs["H_um"], float),
                            rho_obs=float(obs["rho_g_cm3"]), E_obs=E, R_obs=np.asarray(obs["R_recovery"], float),
                            indented=np.isfinite(E) & (E > 0)))
        return out


LABS = {"stub": StubLab, "virtual": VirtualLab, "truth2": TwinTruthLab}


# ------------------------------------------------------------------ the common recommender
def recommend_common(data, seed, k):
    """The tested stripe with the highest posterior mean of an exact GP on the final heights (seeded per decision),
    and that GP (None before two runs of data)."""
    Ue, ye = data.get("Uend"), data.get("yend")
    if len(ye) < 2 * S.N_STRIPES:
        return data.best_observed()[0], None
    gp = S.ExactGP(n_fit_max=600, n_cond_max=3000).fit(Ue, ye, S.derive_seed(seed, 777, k))
    mu, _ = gp.predict(Ue)
    return Ue[int(np.argmax(mu))], gp


def test_set(L, n=512, seed=777):
    """Held-out recipes (scrambled Sobol, as the campaign run's test_set) and their true ln(H + 1)."""
    from scipy.stats import qmc
    U = qmc.Sobol(S.D, scramble=True, seed=seed).random(n)
    H = L.truth_height(U)
    return U, np.log(H + 1.0), H > 50.0


def model_error(gp, Ut, yt, forest):
    """RMSE of ln(H + 1) of the common GP on the held-out recipes (all, and forests over 50 um), and its 90 %
    interval coverage: how good a dataset the arm has built, scored the same way for every arm."""
    if gp is None:
        return dict(rmse=None, rmse_forest=None, cover90=None)
    mu, sd = gp.predict(Ut, noise=False)
    err = mu - yt
    z = err / np.maximum(sd, 1e-9)
    return dict(rmse=float(np.sqrt(np.mean(err ** 2))), rmse_forest=float(np.sqrt(np.mean(err[forest] ** 2))),
                cover90=float(np.mean(np.abs(z) < 1.645)))


# ------------------------------------------------------------------ one campaign
def run(policy, seed, n_runs, batch=7, lab="virtual", fast=False, recommend_every=1, budget_fn=None,
        policy_kw=None, log=None):
    """One closed-loop campaign. Returns a dict with the regret curve, the decisions and every seed used."""
    t0 = time.time()
    np.random.seed(seed)
    torch.manual_seed(seed)
    L = LABS[lab](seed)
    Hmax = L.true_max()
    pol = P.make(policy, seed, fast=fast, **(policy_kw or {}))
    if budget_fn is None:
        b = pol.weekly_budget() if pol.cadence == "weekly" else batch
        budget_fn = lambda n_done: b  # noqa: E731
    hist = []
    ev = S.Data(insitu=False)
    Ut, yt, forest = test_set(L)
    curve, decisions = [], []
    t_pol = 0.0
    k = 0
    while len(hist) < n_runs:
        B = min(budget_fn(len(hist)), n_runs - len(hist))
        ta = time.time()
        props = pol.propose(hist, B)
        t_pol += time.time() - ta
        if not props:
            break
        X = np.array([S.from_unit(p["u"][None])[0] for p in props])
        recs = L.run(X, indent=np.array([p["indent"] for p in props]))
        for p, r in zip(props, recs):
            hist.append(dict(u=p["u"], rec=r, decision=p["decision"], policy=p["policy"],
                             **({"req_id": p["req_id"]} if "req_id" in p else {})))
        ev.sync(hist)
        decisions.append(dict(k=k, n=len(props), fidelity=[p["fidelity"] for p in props],
                              why=props[0]["why"][:120]))
        if k % recommend_every == 0 or len(hist) >= n_runs:
            u_rec, gp = recommend_common(ev, seed, k)
            u_obs, _ = ev.best_observed()
            h_rec = float(L.truth_height(u_rec[None])[0]) if u_rec is not None else 0.0
            h_obs = float(L.truth_height(u_obs[None])[0]) if u_obs is not None else 0.0
            curve.append(dict(n_runs=len(hist), n_indent=ev.n_indent, cell_min=round(ev.cell_min, 1),
                              rec_frac=h_rec / Hmax, obs_frac=h_obs / Hmax, **model_error(gp, Ut, yt, forest)))
            if log:
                print(f"{policy} s{seed} k{k} runs {len(hist)} rec {h_rec / Hmax:.3f} obs {h_obs / Hmax:.3f} "
                      f"{time.time() - t0:.0f}s", file=log, flush=True)
        k += 1
    import botorch
    return dict(
        policy=policy, seed=seed, lab=lab, n_runs=len(hist), batch=batch, fast=fast, H_max_um=Hmax,
        curve=curve, decisions=decisions, describe=pol.describe(),
        seeds=dict(policy=f"np default_rng([seed, crc32(name)]); torch per fit/acq: derive_seed(seed, crc32(name), "
                          f"decision, purpose) under fork_rng", lab_noise=(10_000 + seed) if lab == "virtual" else seed,
                   recommender="derive_seed(seed, 777, decision)", global_numpy=seed, global_torch=seed,
                   seed_log_head=pol.seed_log[:12], seed_log_len=len(pol.seed_log)),
        timing=dict(total_s=time.time() - t0, policy_s=t_pol),
        versions=dict(python=platform.python_version(), numpy=np.__version__, torch=torch.__version__,
                      botorch=botorch.__version__, threads=torch.get_num_threads()),
        code=code_version(),
        truth_files=getattr(L, "files", lambda: {})(),
        cost_source=P.COST_SOURCE,
    )


def code_version():
    """The commit this loop ran from, and whether twin/ or simulation/campaign/ had uncommitted changes."""
    import subprocess
    try:
        head = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--short=12", "HEAD"], capture_output=True,
                              text=True, timeout=20).stdout.strip()
        dirty = subprocess.run(["git", "-C", str(ROOT), "status", "--porcelain", "--", "twin", "simulation/campaign"],
                               capture_output=True, text=True, timeout=20).stdout.strip()
        return dict(commit=head or None, dirty=bool(dirty))
    except Exception:
        return dict(commit=None, dirty=None)


def sha256_files(paths):
    import hashlib
    return {str(Path(q).name): hashlib.sha256(Path(q).read_bytes()).hexdigest()[:16] for q in paths if Path(q).exists()}


def parse_range(s):
    out = []
    for part in str(s).split(","):
        if "-" in part:
            a, b = part.split("-")
            out += list(range(int(a), int(b) + 1))
        elif part:
            out.append(int(part))
    return out


def _one(args):
    pol, seed, n, batch, lab, outdir = args
    out = Path(outdir) / f"{pol}_s{seed}_{lab}_{n}.json"
    if out.exists():
        return str(out), 0.0, "skipped"
    t0 = time.time()
    import warnings
    warnings.filterwarnings("ignore")
    r = run(pol, seed, n, batch=batch, lab=lab)
    out.write_text(json.dumps(r, default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o)))
    return str(out), time.time() - t0, "done"


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--policy", default=None)
    ap.add_argument("--arms", default=None, help="comma list of arms (grid mode)")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--seeds", default=None)
    ap.add_argument("--runs", type=int, default=140)
    ap.add_argument("--batch", type=int, default=7)
    ap.add_argument("--lab", default="virtual", choices=list(LABS))
    ap.add_argument("--fast", action="store_true")
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    if a.arms:
        from concurrent.futures import ProcessPoolExecutor, as_completed
        outdir = Path(a.out or "/tmp/policy_runs")
        outdir.mkdir(parents=True, exist_ok=True)
        seeds = parse_range(a.seeds or "0-11")
        # seeds outermost, arms inside (the twin-slices order: cheap and costly arms mixed in every slice)
        tasks = [(p, s, a.runs, a.batch, a.lab, str(outdir)) for s in seeds for p in a.arms.split(",")]
        with ProcessPoolExecutor(a.workers) as ex:
            futs = {ex.submit(_one, t): t for t in tasks}
            for f in as_completed(futs):
                try:
                    path, dt, st = f.result()
                    print(f"{time.strftime('%H:%M:%S')} {st} {path} {dt:.0f}s", flush=True)
                except Exception as e:
                    print(f"{time.strftime('%H:%M:%S')} FAILED {futs[f]} {e!r}", flush=True)
    else:
        r = run(a.policy, a.seed, a.runs, batch=a.batch, lab=a.lab, fast=a.fast, log=sys.stdout)
        print(json.dumps(dict(final=r["curve"][-1], timing=r["timing"]), indent=1))
        if a.out:
            Path(a.out).write_text(json.dumps(r, default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o)))
