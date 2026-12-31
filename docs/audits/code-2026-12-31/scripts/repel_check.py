"""The repulsion (``repel``) of twin/acqopt.py SparseRun against its own docstring, on a small problem.

Checks: (1) the penalty added to log EI equals sum_j log(1 - exp(-d_j^2 / 2 r^2)) over the batch's earlier picks;
(2) its autograd gradient equals central differences; (3) a greedy batch of 4 log-EI picks with repel=0.1 keeps its picks
apart, without it they coincide (the issue-72 symptom the docstring cites); (4) the penalizer is a fixed-radius
Gaussian hole, not Gonzalez et al. (2016)'s Lipschitz-based one (Phi((L |x - x_j| - M + mu_j) / sd_j)), so its reach
doesn't shrink where the model already knows a pick is poor. About 20 s, one thread; nothing is written.

    python repel_check.py
"""
from common import *
import math
A = E.acqopt()
torch.manual_seed(0); rng = np.random.default_rng(0)
D = V.D

# a small sparse GP whose leftover variance dominates away from the data, as at the cell's log-EI picks
n_tr = 12
Utr = rng.uniform(0.2, 0.8, (n_tr, D))
Xtr = E.stripes_t(Utr).reshape(-1, D)
ytr = torch.as_tensor(np.sin(3 * Xtr.numpy().sum(1)) + 0.1 * rng.normal(size=len(Xtr)) + 2.0)
Z = torch.cat([Xtr, torch.as_tensor(rng.uniform(0, 1, (24, D)))])
gp = E.SparseGP(np.full(D, 0.6), 1.0, 0.01, 2.0, Z.numpy(), jitters=(1e-10,))
gp.add(Xtr.numpy(), ytr.numpy())
with torch.no_grad():
    best = float(gp.predict(Xtr.numpy())[0].max())

r = 0.1
U = torch.as_tensor(rng.uniform(0, 1, (64, D)))
plain = A.SparseRun(gp, "ei", best=best, stripes=E.stripes_t)
rep = A.SparseRun(gp, "ei", best=best, stripes=E.stripes_t, repel=r)
picks = [rng.uniform(0, 1, D), rng.uniform(0, 1, D)]
for p in picks:
    plain.add(p); rep.add(p)
U[0] = torch.as_tensor(picks[0]) + 0.03          # one run close to a pick
U[1] = torch.as_tensor(picks[1]) + 1e-4          # one run almost on a pick
with torch.no_grad():
    got = rep.score(U) - plain.score(U)
    Pk = torch.as_tensor(np.array(picks))
    d2 = ((U[:, None, :] - Pk[None]) ** 2).sum(-1)
    want = torch.log((1 - torch.exp(-d2 / (2 * r * r))).clamp(min=1e-12)).sum(-1)
print("(1) penalty vs sum_j log(1 - exp(-d^2/2r^2)): max|diff| = %.2e; at d = 0.095 from a pick %.3f, at d = 3e-4 %.2f, "
      "far runs %.1e" % (float((got - want).abs().max()), float(got[0]), float(got[1]), float(got[2:].abs().max())))

# (2) gradient of the penalized score against central differences at a run near a pick
u0 = (torch.as_tensor(picks[0]) + 0.05).reshape(1, -1).clone().requires_grad_(True)
rep.score(u0).sum().backward()
g = u0.grad.reshape(-1).numpy()
h = 1e-6; fd = np.zeros(D)
for k in range(D):
    e = torch.zeros(1, D, dtype=torch.float64); e[0, k] = h
    with torch.no_grad():
        fd[k] = float((rep.score(u0.detach() + e) - rep.score(u0.detach() - e)).sum()) / (2 * h)
print("(2) gradient near a pick: max|autograd - central diff| = %.2e (|grad| %.2f)" % (np.abs(g - fd).max(), np.abs(g).max()))

# (3) greedy batches of 4 picks from one list of 2,048 Sobol runs, with and without repel
Ul = torch.as_tensor(qmc.Sobol(D, scramble=True, seed=3).random(2048))
for rr in (None, 0.1):
    sc = A.SparseRun(gp, "ei", best=best, stripes=E.stripes_t, repel=rr)
    out = []
    for _ in range(4):
        with torch.no_grad():
            j = int(sc.score(Ul).argmax())
        out.append(Ul[j].numpy()); sc.add(Ul[j].numpy())
    P = np.array(out)
    dmin = min(np.linalg.norm(P[a] - P[b]) for a in range(4) for b in range(a + 1, 4))
    print("(3) repel=%s: 4 greedy log-EI picks from one list, distinct %d, smallest pairwise distance %.3f"
          % (rr, len({tuple(np.round(p, 9)) for p in P}), dmin))

# (4) reach: the penalty at distance d is the same whatever the model predicts at the pick
for d in (0.05, 0.1, 0.2, 0.3, 0.5):
    print("(4) d = %.2f: EI multiplied by %.3f (fixed radius r = 0.1, independent of the pick's mean or sd)"
          % (d, 1 - math.exp(-d * d / (2 * r * r))))
