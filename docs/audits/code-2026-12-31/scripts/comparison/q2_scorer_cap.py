#!/usr/bin/env python3
"""The twin's common scorer (twin/bench.py _score_twin -> twin/surrogates.py ExactGP(n_fit_max=600,
n_cond_max=3000)) conditions on at most 3,000 stripes: "the newest half, a seeded sample of the rest". A cell arm
lands about 10,300 stripes in its first year (twin/report/out/twin/rows: model_n_stripes), the hand-run lab about
1,100, so only the cell arms are cut, and the cut is weighted to the newest 1,500 stripes (the last 500 runs).

This script measures what that rule does to the "model error over all inputs" on a SYNTHETIC cell year on child 2's
truth (not an arm's own history, which the rows do not keep): 3,448 runs x 3 stripes, either
  map_then_exploit: 2,000 scrambled-Sobol runs, then 1,448 runs drawn around the ten tallest stripes seen so far
                    (decisions of 112 runs), the shape of the cell's qNIPV-then-EI year, or
  sobol:            3,448 scrambled-Sobol runs (the shape of the Sobol reference arm).
Each dataset is scored with the repo's ExactGP class three ways:
  as_coded     ExactGP(600, 3000) on the stripes in landing order (what _score_twin does);
  uniform      the same call on the stripes in a seeded random order, so its 3,000 are a uniform sample;
  uniform_6000 ExactGP(600, 6000) on the shuffled stripes (twice the data).
Usage: q2_scorer_cap.py <truth seed> <dataset> [scorer seed ids, e.g. 1,2] [variants, e.g. as_coded,uniform] ;
one thread; nothing is written into the repository (the synthetic stripes are cached beside this script)."""
import os
import sys
import time

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
sys.dont_write_bytecode = True
REPO = str(next(p for p in __import__("pathlib").Path(__file__).resolve().parents if (p / "twin").is_dir() and (p / "simulation").is_dir()))
sys.path.insert(0, REPO)
import warnings  # noqa: E402

warnings.filterwarnings("ignore")
import numpy as np  # noqa: E402
import torch  # noqa: E402
from scipy.stats import qmc  # noqa: E402

torch.set_num_threads(1)
from twin import surrogates as S  # noqa: E402
from twin.truth import Truth  # noqa: E402

t00 = time.time()
tseed = int(sys.argv[1]) if len(sys.argv) > 1 else 0
kind = sys.argv[2] if len(sys.argv) > 2 else "map_then_exploit"
N_RUNS, N_MAP, DEC = 3448, 2000, 112
truth = Truth(seed=tseed)
rng = np.random.default_rng([tseed, 4])                    # the facility's truth stream id
prng = np.random.default_rng([tseed, 5])                   # the policy stream id
Ut = qmc.Sobol(S.D, scramble=True, seed=777).random(512)   # bench._test_set
Ht = np.asarray(truth.expected_batch(S.from_unit(Ut))["H"], float)
yt, forest = np.log(Ht + 1.0), Ht > 50.0

cache = os.path.join(os.environ.get("AUDIT_SCRATCH", "/tmp"), f"q2_data_s{tseed}_{kind}.npz")
if os.path.exists(cache):
    z = np.load(cache)
    Ue, ye = z["Ue"], z["ye"]
else:
    hist = []

    def run(U):
        for u in U:
            x = S.from_unit(u[None])[0]
            obs = truth.sample(x, rng, fidelity="indent")
            hist.append(dict(request=dict(recipe=x), recipe_nominal=x, recipe_actual=x, film_measured=None, obs=obs,
                             t_result_h=float(len(hist))))

    sob = qmc.Sobol(S.D, scramble=True, seed=99_000 + tseed)
    if kind == "sobol":
        run(sob.random(N_RUNS))
    else:
        run(sob.random(N_MAP))
        while len(hist) < N_RUNS:
            D = S.Data().sync(hist)
            U, y = D.get("Uend"), D.get("yend")
            top = U[np.argsort(-y)[:10]]                    # the ten tallest stripes seen so far (noisy readings)
            n = min(DEC, N_RUNS - len(hist))
            run(np.clip(top[prng.integers(0, 10, n)] + prng.normal(0, 0.08, (n, S.D)), 0.0, 1.0))
    D = S.Data().sync(hist)
    Ue, ye = D.get("Uend"), D.get("yend")
    np.savez_compressed(cache, Ue=Ue, ye=ye)
print(f"truth seed {tseed}, dataset {kind}: {len(ye)} stripes; tallest reading {np.expm1(ye.max()):.0f} um "
      f"[{time.time() - t00:.0f} s]", flush=True)


def score(U, y, n_cond, seed):
    with torch.random.fork_rng(devices=[]):
        gp = S.ExactGP(n_fit_max=600, n_cond_max=n_cond).fit(U, y, seed)
        mu, sd = gp.predict(Ut, noise=False)
    err = mu - yt
    return (float(np.sqrt(np.mean(err ** 2))), float(np.sqrt(np.mean(err[forest] ** 2))),
            float(np.mean(np.abs(err / np.maximum(sd, 1e-9)) < 1.645)), len(gp.ys))


pct = lambda r: 100.0 * (np.exp(r) - 1.0)
res = {}
KS = [int(v) for v in sys.argv[3].split(",")] if len(sys.argv) > 3 else [1, 2]
WANT = sys.argv[4].split(",") if len(sys.argv) > 4 else ["as_coded", "uniform", "uniform_6000"]
for k in KS:
    seed = int(S.derive_seed(tseed, 777, k))               # bench: derive_seed(seed, 777, year)
    perm = np.random.default_rng([tseed, 777, k]).permutation(len(ye))
    for name, (U, y, n_cond) in dict(as_coded=(Ue, ye, 3000), uniform=(Ue[perm], ye[perm], 3000),
                                     uniform_6000=(Ue[perm], ye[perm], 6000)).items():
        if name not in WANT:
            continue
        if time.time() - t00 > 150:
            print("   (time limit: stopping)")
            break
        r = score(U, y, n_cond, seed)
        res.setdefault(name, []).append(r)
        print(f"   scorer seed {k} {name:13s} conditioned {r[3]:5d}: error over all inputs {pct(r[0]):6.1f} % "
              f"(RMSE ln H {r[0]:.3f}), forests {pct(r[1]):6.1f} %, inside 90 % {100 * r[2]:.0f} % "
              f"[{time.time() - t00:.0f} s]", flush=True)
print("mean over scorer seeds:")
for name, v in res.items():
    a = np.array(v)
    print(f"   {name:13s} all inputs {pct(a[:, 0].mean()):6.1f} %  forests {pct(a[:, 1].mean()):6.1f} %  "
          f"inside 90 % {100 * a[:, 2].mean():.0f} %  (n = {len(v)})")
