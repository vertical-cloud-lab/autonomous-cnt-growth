"""Does the stand-in's model (simulation/campaign/engine.py Model, as twin/report/standin.py run_arm uses it) start
on a degenerate fit too? For each seed: the cell's virtual lab (seed 10000 + s, the cell's wedge), the common initial
design (Sobol seed 99000 + s, 7 runs), then Sobol runs added a decision at a time (7 to 560 runs, 16 a decision after,
as engine.schedule) with the model brought up to date after each, as run_arm does. Records the smallest lengthscales
and the share of the prior variance the inducing features hold on a Sobol list at each refit.

    python standin_first_fit.py <n_runs> <seed> [<seed> ...]
"""
from common import E, V, np, torch, qmc
import sys, time

n_runs = int(sys.argv[1])
A = E.acqopt()
for s in [int(x) for x in sys.argv[2:]]:
    t0 = time.time()
    lab = V.Lab(seed=10_000 + s, wedge=V.WEDGE)
    ds = E.Dataset()
    model = E.Model(s)
    U = qmc.Sobol(V.D, scramble=True, seed=99_000 + s).random(8)[:7]
    extra = qmc.Sobol(V.D, scramble=True, seed=777 + s).random(4096)
    Ulist = qmc.Sobol(V.D, scramble=True, seed=4242 + s).random(512)
    k, fits = 0, []
    while True:
        ds.add(U, lab.run(V.from_unit(U)))
        model.update(*ds.arrays("H"), Uend=ds.get("Uend"))
        key = tuple(np.round(np.asarray(model.hyp[0], float), 6))
        if not fits or fits[-1]["key"] != key:
            sc = A.SparseRun(model.gp, "ucb", stripes=E.stripes_t)
            with torch.no_grad():
                F = sc.feat(sc.stripes(torch.as_tensor(Ulist)).reshape(-1, V.D))
                expl = float(torch.median((F * F).sum(-1)) / sc.os)
            fits.append(dict(key=key, n_runs=ds.n_runs, n_obs=len(ds.get("yH")), ls=np.sort(np.asarray(model.hyp[0]))[:3], expl=expl))
        if ds.n_runs >= n_runs:
            break
        B = 7 if ds.n_runs < 560 else 16
        U, k = extra[k:k + B], k + B
    flat = [f for f in fits if f["expl"] < 1e-6]
    f0 = fits[0]
    print(f"seed {s:2d}: first fit on {f0['n_obs']} readings: smallest lengthscales {np.round(f0['ls'], 4).tolist()}, "
          f"features hold {f0['expl']:.3g} of the prior variance; {len(fits)} fits to {ds.n_runs} runs, flat {len(flat)}"
          + (f" (last at {flat[-1]['n_runs']} runs)" if flat else "") + f"; last fit holds {fits[-1]['expl']:.3g}"
          f"  ({time.time() - t0:.0f} s)", flush=True)
