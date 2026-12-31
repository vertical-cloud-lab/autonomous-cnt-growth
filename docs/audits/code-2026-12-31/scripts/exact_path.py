"""The twin's exact-GP path (twin/acqopt.py ExactPost, Table, cached_gp, ExactIPV; twin/surrogates.py ExactGP,
greedy_ipv, tabulate) against BoTorch 0.18.1 on a small problem: values and gradients."""
import os, sys, warnings
os.environ.setdefault("OMP_NUM_THREADS", "1")
REPO = os.environ.get("AUDIT_REPO") or str(__import__("pathlib").Path(__file__).resolve().parents[4])
sys.path[:0] = [os.path.join(REPO, "twin"), os.path.join(REPO, "simulation", "campaign")]
warnings.filterwarnings("ignore")
import numpy as np, torch
torch.set_default_dtype(torch.float64)
import surrogates as S, acqopt as A
from botorch.acquisition.active_learning import qNegIntegratedPosteriorVariance
from botorch.acquisition.logei import qLogNoisyExpectedImprovement
from botorch.acquisition.monte_carlo import qUpperConfidenceBound
from botorch.sampling.normal import SobolQMCNormalSampler
D = S.D
rng = np.random.default_rng(0)
Utr = rng.uniform(0.05, 0.95, (14, D)); Xtr = S.stripes_unit(Utr).reshape(-1, D)
y = np.sin(3 * Xtr.sum(1)) + 0.5 * Xtr[:, 0] + 0.2 * rng.normal(size=len(Xtr))
gp = S.ExactGP().fit(Xtr, y, seed=1)
m = gp.model
print("model: %s, covar %s, noise %.4f, fit_failed %s" % (type(m).__name__, type(m.covar_module).__name__, gp.noise(), getattr(gp, "fit_failed", 0)))
try:
    gp.lengthscales(); print("ExactGP.lengthscales() works")
except Exception as e:
    print("ExactGP.lengthscales() raises", type(e).__name__, "-", e)
ref = rng.uniform(0, 1, (40, D)); Uc = rng.uniform(0.05, 0.95, (5, D)); Xc = torch.as_tensor(S.stripes_unit(Uc))   # (5, 3, D)

# (1) ExactPost / Table against model.posterior
post = A.ExactPost(m); Xall = Xc.reshape(-1, D); tab = A.Table(post, Xall)
with torch.no_grad():
    p = m.posterior(Xall); cov = p.distribution.covariance_matrix
print("(1) Table mean max|diff| %.1e, covariance max|diff| %.1e" % (float((tab.mean - p.mean[:, 0]).abs().max()), float((tab.cov - cov).abs().max())))
rows = tab.extend(torch.as_tensor(ref[:4]))
with torch.no_grad():
    p2 = m.posterior(torch.cat([Xall, torch.as_tensor(ref[:4])])); cov2 = p2.distribution.covariance_matrix
print("    after extend: mean %.1e, covariance %.1e, rows %s" % (float((tab.mean - p2.mean[:, 0]).abs().max()), float((tab.cov - cov2).abs().max()), rows.reshape(-1).tolist()))

# (2) cached_gp posterior (with fixed rows registered) against model.posterior, batched
cg = A.cached_gp(post); Xfix = torch.as_tensor(ref[:6]); cg.fix(Xfix)
Xb = torch.cat([Xc, Xfix[None, :3].expand(5, 3, D)], 1)                      # each candidate batch with 3 fixed rows appended
with torch.no_grad():
    pc, pm = cg.posterior(Xb), m.posterior(Xb)
print("(2) cached_gp mean %.1e, covariance %.1e" % (float((pc.mean - pm.mean).abs().max()),
      float((pc.distribution.covariance_matrix - pm.distribution.covariance_matrix).abs().max())))

# (3) qLogNEI and qUCB on the cached model and the table against the real model (same sampler, baseline, pending)
Xbase = torch.as_tensor(Xtr[:12]); pend = torch.as_tensor(ref[6:9])
mk = lambda mod, xb: qLogNoisyExpectedImprovement(mod, X_baseline=xb, sampler=SobolQMCNormalSampler(torch.Size([128]), seed=5), prune_baseline=False, cache_root=False)
a_m, a_c = mk(m, Xbase), mk(cg, Xbase)
cg.fix(torch.cat([Xbase, pend])); a_m.set_X_pending(pend); a_c.set_X_pending(pend)
with torch.no_grad():
    vm, vc = a_m(Xc), a_c(Xc)
tab2 = A.Table(post, torch.cat([Xall, pend, Xbase])); n3 = len(Xall)
a_t = mk(tab2.model(), torch.arange(n3 + 3, n3 + 3 + 12, dtype=torch.float64).unsqueeze(-1)); a_t.set_X_pending(torch.arange(n3, n3 + 3, dtype=torch.float64).unsqueeze(-1))
with torch.no_grad():
    vt = a_t(torch.arange(n3, dtype=torch.float64).reshape(5, 3, 1))
print("(3) qLogNEI model:", vm.numpy().round(6), "\n    cached   :", vc.numpy().round(6), "\n    table    :", vt.numpy().round(6))
u_m, u_c = [qUpperConfidenceBound(mod, beta=4.0, sampler=SobolQMCNormalSampler(torch.Size([128]), seed=5)) for mod in (m, cg)]
with torch.no_grad():
    print("    qUCB model:", u_m(Xc).numpy().round(6), " cached:", u_c(Xc).numpy().round(6))
# gradient of the cached qLogNEI against the real model's autograd and central differences
u0 = torch.as_tensor(Uc[1:2]).clone().requires_grad_(True)
g_c, = torch.autograd.grad(a_c(A.stripes_t(u0)).sum(), u0)
u1 = torch.as_tensor(Uc[1:2]).clone().requires_grad_(True)
g_m, = torch.autograd.grad(a_m(A.stripes_t(u1)).sum(), u1)
fd = np.zeros(D)
for j in range(D):
    up, dn = Uc[1].copy(), Uc[1].copy(); up[j] += 1e-6; dn[j] -= 1e-6
    with torch.no_grad():
        fd[j] = (float(a_m(A.stripes_t(torch.as_tensor(up[None])))) - float(a_m(A.stripes_t(torch.as_tensor(dn[None]))))) / 2e-6
print("    gradient: max|cached - model| %.1e, max|cached - central diff| %.1e (|grad| max %.2e)" % (float((g_c - g_m).abs().max()), float(np.abs(g_c.numpy()[0] - fd).max()), float(np.abs(fd).max())))

# (4) ExactIPV against BoTorch's qNegIntegratedPosteriorVariance (mean variance before + qNIPV), with pending and a pick
ipv = A.ExactIPV(m, ref)
with torch.no_grad():
    v0 = m.posterior(torch.as_tensor(ref)).variance.mean()
    q = qNegIntegratedPosteriorVariance(m, mc_points=torch.as_tensor(ref))
    theirs = torch.stack([q(Xc[i:i + 1]) for i in range(5)]).reshape(-1) + v0
    ours = ipv.score(Xc)
print("(4) qNIPV ours:", ours.numpy().round(8), "\n    BoTorch  :", theirs.numpy().round(8), " max rel diff %.1e" % float(((ours - theirs).abs() / theirs.abs()).max()))
ipv.add(pend); ipv.add(Xc[0])
with torch.no_grad():
    cond = ipv.score(Xc[2:3])
    joint = q(torch.cat([Xc[2:3], Xc[0:1], pend[None]], 1)) + v0
    first = q(torch.cat([Xc[0:1], pend[None]], 1)) + v0
print("    greedy conditioning with 3 pending stripes and one pick: ours(run2 | pending, run0) %.8f, BoTorch joint - (pending, run0) %.8f" % (float(cond), float(joint - first)))
blk = ipv.block(Xc)
with torch.no_grad():
    print("    block path equals direct path: %.1e" % float((ipv.score(None, blk) - ipv.score(Xc)).abs().max()))
ut = torch.as_tensor(Uc[3:4]).clone().requires_grad_(True)
g_a, = torch.autograd.grad(ipv.score(A.stripes_t(ut)).sum(), ut)
fd = np.zeros(D)
for j in range(D):
    up, dn = Uc[3].copy(), Uc[3].copy(); up[j] += 1e-6; dn[j] -= 1e-6
    with torch.no_grad():
        fd[j] = (float(ipv.score(A.stripes_t(torch.as_tensor(up[None])))) - float(ipv.score(A.stripes_t(torch.as_tensor(dn[None]))))) / 2e-6
print("    gradient: max|autograd - central diff| %.1e (|grad| max %.2e)" % (float(np.abs(g_a.numpy()[0] - fd).max()), float(np.abs(fd).max())))

# (5) surrogates.greedy_ipv (the list path) against ExactIPV, first pick and second pick
P = torch.cat([torch.as_tensor(ref), Xc.reshape(-1, D)])
with torch.no_grad():
    Sig = m.posterior(P).distribution.covariance_matrix
noise = torch.full((15,), gp.noise())
groups = [np.arange(3) + 3 * c for c in range(5)]
idx, vals = S.greedy_ipv(Sig, noise, len(ref), groups, np.ones(5), 2)
ipv2 = A.ExactIPV(m, ref)
with torch.no_grad():
    s1 = ipv2.score(Xc); i1 = int(s1.argmax()); ipv2.add(Xc[i1]); s2 = ipv2.score(Xc); s2[i1] = -1; i2 = int(s2.argmax())
print("(5) greedy_ipv picks", list(map(int, idx)), "values", np.round(vals, 8), "| ExactIPV picks", [i1, i2], "values", [round(float(s1[i1]), 8), round(float(s2[i2]), 8)])

# (6) surrogates.tabulate
tb, rws = S.tabulate(m, Xall)
with torch.no_grad():
    pt = tb.posterior(rws[:6].reshape(2, 3, 1)); pr = m.posterior(Xall[:6].reshape(2, 3, D))
print("(6) tabulate: mean %.1e, covariance %.1e" % (float((pt.mean - pr.mean).abs().max()), float((pt.distribution.covariance_matrix - pr.distribution.covariance_matrix).abs().max())))
