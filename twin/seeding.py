"""Seeds for the CNT twin: the random streams of a replicate, the per-fit torch seeds, and the common seed designs.

Two meanings of "seeding", both ported from byu-vcl's twin (vertical-lab/twin/, branch claude/twin-round6):

1. **Random seeds** (byu-vcl's ``repro.seed_globals`` and the round-6 rows' seed records; INTERFACES.md section 6).
   One master seed per replicate. Every stream is a ``numpy.random.Generator`` built once, at the start, as
   ``np.random.default_rng([master, STREAM[name]])``, and never re-seeded during a run: no seed switches mid-replay.
   Arms that are compared share master seeds (common random numbers): the facility, failure and truth streams then
   give every policy the same breakdowns and the same scatter. Torch fits draw their seeds in order from the
   ``torch`` stream and run inside ``torch.random.fork_rng()``, so a fit never moves torch's global generator and
   never depends on how many fits came before in the same process (``SeedRecord.fit``).

2. **Seed designs** (byu-vcl's ``twin/seeding.py``: DAL issue 275, "Initialization trials (seeding data) for
   BOFN"). Every policy in a benchmark starts from the same designs, so that a policy's lead is not only a warm
   start: known baselines, agent picks from the literature, and space-filling picks (greedy IMSE). ``designs(name)``
   returns them as physical recipes in ``twin.recipe.NAMES`` order.

    python -m twin.seeding                 # the streams of master seed 0, and the seed design set "cnt7"
    python -m twin.seeding imse            # recompute the space-filling picks (they are fixed below)

Nothing here imports numpy or torch at module level: ``twin.repro.apply()`` must run before they load.
"""
from __future__ import annotations

import contextlib
import hashlib
import json
import sys

# INTERFACES.md section 6: fixed stream ids. New streams get new ids; an id is never reused for another purpose.
STREAM = {
    "facility": 1,    # cycle-time spread, robot times, people's response times
    "failures": 2,    # failure-mode draws and repair times
    "readiness": 3,   # the day the facility is ready
    "truth": 4,       # every measurement and run-to-run scatter
    "policy": 5,      # the policy's own choices
    "supply": 6,      # lead times, prices (child 3)
    "torch": 7,       # the base for per-fit torch seeds, drawn in order
    "design": 8,      # Sobol scrambles and candidate sets a policy draws (child 5: kept apart from "policy" so a
                      # policy that draws more or fewer candidates does not shift its other choices)
}
TORCH_SEED_MAX = 2 ** 31


def derive(*keys) -> int:
    """A 63-bit seed from any keys (strings, ints): sha256 of their JSON, so it is the same in every process and on
    every machine (Python's ``hash()`` is salted per process unless PYTHONHASHSEED is set)."""
    h = hashlib.sha256(json.dumps([str(k) for k in keys], separators=(",", ":")).encode()).digest()
    return int.from_bytes(h[:8], "big") >> 1


def master_seed(seed: int) -> int:
    """The master seed of replicate ``seed``. The identity: rows name their seed, and seed k of every arm is the
    same replicate (common random numbers)."""
    return int(seed)


class SeedRecord:
    """A replicate's seeds: one generator per stream, built on first use and never rebuilt, and the torch seeds of
    every fit in the order they were drawn. ``to_dict()`` goes into every result file."""

    def __init__(self, master: int, arm: str | None = None):
        self.master = int(master)
        self.arm = arm
        self._rngs = {}
        self._fit_seeds = []          # (label, seed) in draw order
        self._torch_global_moved = None

    # ---- streams
    def rng(self, name: str):
        """The stream's generator. Built once; later calls return the same object (its state carries on)."""
        if name not in STREAM:
            raise KeyError(f"unknown stream {name!r}; add it to twin.seeding.STREAM with a new id")
        g = self._rngs.get(name)
        if g is None:
            import numpy as np
            g = np.random.default_rng([self.master, STREAM[name]])
            self._rngs[name] = g
        return g

    def reseed(self, *_a, **_k):
        raise RuntimeError("no seed switches mid-replay: a replicate's streams are built once from its master seed")

    # ---- per-fit torch seeds
    def fit_seed(self, label: str = "") -> int:
        """The next fit's torch seed, drawn in order from the torch stream (INTERFACES.md section 6)."""
        s = int(self.rng("torch").integers(TORCH_SEED_MAX))
        self._fit_seeds.append((label, s))
        return s

    @contextlib.contextmanager
    def fit(self, label: str = ""):
        """``with seeds.fit("height GP"):`` around a BoTorch or GPyTorch fit: torch's global generator is forked
        (restored on exit) and seeded with the next fit seed, so the fit's random restarts repeat exactly and
        nothing outside the fit sees a moved generator."""
        import torch
        s = self.fit_seed(label)
        with torch.random.fork_rng(devices=[]):
            torch.manual_seed(s)
            yield s

    @property
    def n_fits(self) -> int:
        return len(self._fit_seeds)

    def fit_seeds_sha256(self) -> str:
        return hashlib.sha256(json.dumps(self._fit_seeds).encode()).hexdigest()

    # ---- the record
    def to_dict(self, interfaces: str | None = None, extra: dict | None = None) -> dict:
        out = dict(master=self.master, arm=self.arm, streams=dict(STREAM), streams_used=sorted(self._rngs),
                   n_fits=self.n_fits, fit_seeds_first=[s for _, s in self._fit_seeds[:5]],
                   fit_seeds_sha256=self.fit_seeds_sha256(), interfaces=interfaces or _interfaces())
        out.update(_versions())
        if extra:
            out.update(extra)
        return out


def _interfaces() -> str | None:
    try:
        import twin
        return getattr(twin, "INTERFACES_VERSION", None)
    except Exception:
        return None


def _versions() -> dict:
    import platform
    out = dict(python=platform.python_version())
    for mod in ("numpy", "torch", "botorch"):
        m = sys.modules.get(mod)
        out[mod] = getattr(m, "__version__", None) if m is not None else None
    return out


def seed_globals(seed: int) -> None:
    """Seed Python's, numpy's legacy and torch's global generators at the start of a run (byu-vcl's
    ``repro.seed_globals``). The twin's own draws use the SeedRecord streams; this catches library code that
    draws from the globals (BoTorch's fit retries resample from torch's global generator)."""
    import random

    import numpy as np
    random.seed(seed)
    np.random.seed(seed % (2 ** 32))
    try:
        import torch
        torch.manual_seed(seed)
    except ImportError:
        pass


# ------------------------------------------------------------------------------------------- the common seed designs
# The CNT version of DAL 275's three-way mix: baselines (the recipes to beat), agent picks from the literature, and
# space-filling picks (greedy IMSE over the unit cube, given the others). Seven designs, as DAL 275 recommends (about
# 6 to 7, not 3 + 3 + 3). Every policy's first batch is these seven, in this order; one coupon each (the facility's
# first evaporator batch is 7 coupons, simulation/campaign/engine.py schedule()). Literature picks are mapped onto
# this cell's ten inputs; where a paper does not give an input, the note says what was assumed. They are starting
# points, not claims about the papers' optima.
CNT7 = [
    ("D1 baseline: BYU's hot-wall recipe (Song 2011, Moulton 2010): 750 C, Fe 3 nm on 30 nm Al2O3, H2/C2H4 "
     "400/700 sccm, 5 min, water 10 ppm assumed, preheat off",
     dict(T_s=750.0, Fe=3.0, AlOx=30.0, x_C2H4=700 / 1100, s_H2=(400 / 1100) / min(0.6, 1 - 700 / 1100), f_He=0.0,
          water=10.0, Q=1100.0, T_p=25.0, t_g=5.0)),
    ("D2 baseline: Oliver et al. 2013 standard recipe (RSI 84, 115105): 775 C, He/H2/C2H4 400/100/100 sccm, 10 min, "
     "12 ppm water; 1 nm Fe on 10 nm Al2O3 assumed",
     dict(T_s=775.0, Fe=1.0, AlOx=10.0, x_C2H4=100 / 600, s_H2=(100 / 600) / min(0.6, 1 - 100 / 600), f_He=1.0,
          water=12.0, Q=600.0, T_p=25.0, t_g=10.0)),
    ("S1 agent pick: water-assisted 'super-growth' (Hata et al. 2004, Science 306, 1362): 750 C, C2H4 about 10 % in "
     "He/H2, water 150 ppm, 1 nm Fe on 10 nm Al2O3, 10 min; the carrier's He/H2 split (60/40) assumed, so H2 is "
     "0.36 of the feed",
     dict(T_s=750.0, Fe=1.0, AlOx=10.0, x_C2H4=0.10, s_H2=0.36 / 0.6, f_He=1.0, water=150.0, Q=1000.0, T_p=25.0,
          t_g=10.0)),
    ("S2 agent pick: more water at a hotter coupon (Li et al. 2016: rate 52 to 78 um/min from 14 to 450 ppm; "
     "simulation/validation-data li2016_fig8c.csv): 775 C, 450 ppm, BYU's gas and catalyst, 10 min",
     dict(T_s=775.0, Fe=3.0, AlOx=30.0, x_C2H4=700 / 1100, s_H2=(400 / 1100) / min(0.6, 1 - 700 / 1100), f_He=0.0,
          water=450.0, Q=1100.0, T_p=25.0, t_g=10.0)),
    ("S3 agent pick: a preheated feed (Plata et al. 2009, Nanotechnology: rate up about 5x, lifetime down; "
     "plata2009_preheat_summary.csv): Oliver's recipe with the preheater at 860 C, 5 min",
     dict(T_s=775.0, Fe=1.0, AlOx=10.0, x_C2H4=100 / 600, s_H2=(100 / 600) / min(0.6, 1 - 100 / 600), f_He=1.0,
          water=12.0, Q=600.0, T_p=860.0, t_g=5.0)),
    # S4 and S5: greedy IMSE picks over the unit cube given D1 to S3 (imse_picks below, lengthscale 0.35, a 4,096-point
    # scrambled Sobol pool with seed 0, a squared-exponential kernel). Fixed here so the set does not move with code
    # changes; `python -m twin.seeding imse` recomputes them and the test checks they still agree.
    ("S4 space-filling: IMSE pick 1 on the unit cube after D1 to S3", None),
    ("S5 space-filling: IMSE pick 2 on the unit cube after D1 to S4", None),
]
# unit-cube coordinates of S4 and S5, from imse_picks(); filled in by `python -m twin.seeding imse` and checked by
# twin/tests/test_seeding.py
IMSE_FIXED = [
    [0.267389, 0.563143, 0.549658, 0.469125, 0.726103, 0.603251, 0.48956, 0.444002, 0.495426, 0.465361],
    [0.449234, 0.478122, 0.276175, 0.541852, 0.492794, 0.497224, 0.476127, 0.80573, 0.32767, 0.437554],
]
SETS = {"cnt7": CNT7}


def _recipe_mod():
    from twin import recipe
    return recipe


def designs(name: str = "cnt7"):
    """[(label, physical recipe as a numpy array in NAMES order)] for the set's designs, IMSE picks included."""
    import numpy as np
    R = _recipe_mod()
    lo, hi = R.lows_highs()
    out, k = [], 0
    for label, d in SETS[name]:
        if d is None:
            x = R.from_unit(np.array(IMSE_FIXED[k])[None])[0]
            k += 1
        else:
            x = np.clip(R.as_array(d), lo, hi)
        out.append((label, x))
    return out


def designs_unit(name: str = "cnt7"):
    """The set's designs in the unit cube, (n, 10)."""
    import numpy as np
    R = _recipe_mod()
    return np.vstack([R.to_unit(x[None]) for _, x in designs(name)])


def imse_picks(existing_unit, n_new: int = 2, n_pool: int = 4096, lengthscale: float = 0.35, seed: int = 0):
    """Greedy IMSE (DAL 275's ``seed_design.py --method imse``): the pool point that most lowers the mean posterior
    variance of a unit-variance squared-exponential GP over the pool, given the designs already chosen; repeated
    ``n_new`` times. Returns (picks (n_new, 10), mean variance after each pick)."""
    import numpy as np
    from scipy.stats import qmc
    S = np.asarray(existing_unit, float)
    P = qmc.Sobol(S.shape[1], scramble=True, seed=seed).random(n_pool)

    def k(A, B):
        d2 = ((A[:, None, :] - B[None, :, :]) ** 2).sum(-1)
        return np.exp(-0.5 * d2 / lengthscale ** 2)

    picks, trace = [], []
    for _ in range(n_new):
        K = k(S, S) + 1e-6 * np.eye(len(S))
        Kinv = np.linalg.inv(K)
        kp = k(P, S)                                          # (n_pool, n)
        var = 1.0 - np.einsum("ij,ij->i", kp @ Kinv, kp)      # current posterior variance over the pool
        # adding candidate c lowers the variance at p by cov(p, c | S)^2 / var(c | S)
        kc = k(P, P) if n_pool <= 4096 else None
        cov = kc - kp @ Kinv @ kp.T                           # (n_pool, n_pool)
        gain = (cov ** 2).sum(0) / np.maximum(var, 1e-12)
        j = int(np.argmax(gain))
        picks.append(P[j].copy())
        S = np.vstack([S, P[j:j + 1]])
        trace.append(float(np.mean(var) - gain[j] / n_pool))
    return np.array(picks), trace


def main(argv) -> int:
    from twin import repro
    repro.apply()
    import numpy as np
    if argv and argv[0] == "imse":
        base = designs_unit("cnt7")[:5]
        picks, trace = imse_picks(base)
        print(json.dumps(dict(picks=[[round(float(v), 6) for v in p] for p in picks], mean_var_after=trace)))
        return 0
    rec = SeedRecord(0, arm="demo")
    print("streams of master seed 0 (first draw of each):")
    for name in STREAM:
        print(f"  {name:10s} id {STREAM[name]}: {rec.rng(name).random():.12f}")
    R = _recipe_mod()
    print("seed design set cnt7:")
    for label, x in designs("cnt7"):
        print("  " + label.split(":")[0] + ": " + ", ".join(f"{n}={v:.4g}" for n, v in zip(R.NAMES, x)))
    np.set_printoptions(precision=4)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
