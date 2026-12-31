"""Values and gradients of the engine's sparse-GP scores against BoTorch / GPyTorch on a small problem where the
inducing set contains every point used (so the inducing-point model IS the exact GP and the leftover is zero)."""
from common import *
import math
from botorch.models import SingleTaskGP
from botorch.acquisition.analytic import LogExpectedImprovement, UpperConfidenceBound
from botorch.acquisition.active_learning import qNegIntegratedPosteriorVariance
from botorch.acquisition.logei import qLogNoisyExpectedImprovement
from botorch.sampling.normal import SobolQMCNormalSampler
from gpytorch.kernels import MaternKernel, ScaleKernel
A = E.acqopt()
torch.manual_seed(0); rng = np.random.default_rng(0)
D = V.D
ls = torch.tensor(rng.uniform(0.5, 1.5, D)); os_, noise, mean = 1.7, 0.03, 0.4

# ---- (g) the torch stripe map against the numpy one, including the clip
U = rng.uniform(0, 1, (2000, D)); U[:50, V.I_FE] = rng.uniform(0, 0.02, 50); U[50:100, V.I_FE] = rng.uniform(0.98, 1, 50)
U[100, V.I_FE] = 0.0; U[101, V.I_FE] = 1.0
ref = np.stack([V.to_unit(V.stripes(V.from_unit(U))[:, s]) for s in range(V.N_STRIPES)], 1)
print("(g) stripes_t engine vs numpy  max|diff| =", float(np.abs(E.stripes_t(U).numpy() - ref).max()),
      "| acqopt.stripes_t:", float(np.abs(A.stripes_t(torch.as_tensor(U)).numpy() - ref).max()))

# ---- the small problem
n_tr_runs, n_ref, n_inc = 10, 24, 5
Utr = rng.uniform(0.1, 0.9, (n_tr_runs, D))
Xtr = E.stripes_t(Utr).reshape(-1, D)                       # 30 training stripes
ytr = torch.as_tensor(np.sin(3 * Xtr.numpy().sum(1)) + 0.3 * rng.normal(size=len(Xtr)) + 0.4)
Uref = rng.uniform(0, 1, (n_ref, D))
Ucand = rng.uniform(0.1, 0.9, (3, D))                       # three candidate runs
Xcand = E.stripes_t(Ucand).reshape(-1, D)
Xinc = Xtr[torch.argsort(ytr, descending=True)[:n_inc]]
Z_all = torch.cat([Xtr, torch.as_tensor(Uref), Xcand])
gp = E.SparseGP(ls.numpy(), os_, noise, mean, Z_all.numpy(), jitters=(1e-12,))
gp.add(Xtr.numpy(), ytr.numpy())

bt = SingleTaskGP(Xtr, ytr[:, None], covar_module=ScaleKernel(MaternKernel(nu=2.5, ard_num_dims=D)), outcome_transform=None)
bt.covar_module.base_kernel.lengthscale = ls; bt.covar_module.outputscale = torch.tensor(os_)
bt.likelihood.noise = torch.tensor([noise]); bt.mean_module.constant = torch.tensor(mean); bt.eval()

# ---- (a) posterior mean and variance
mu_s, var_s = gp.predict(Xcand.numpy())
with torch.no_grad():
    p = bt.posterior(Xcand)
print("(a) posterior at 9 stripes: max|mean diff| = %.2e, max|var diff| = %.2e (var ~ %.3f)" % (
    float((mu_s - p.mean[:, 0]).abs().max()), float((var_s - p.variance[:, 0]).abs().max()), float(var_s.mean())))

# ---- (b) qNIPV: ours = (mean variance over ref before) + BoTorch's qNIPV (which is minus the mean variance after)
sc = A.SparseRun(gp, "qnipv", Uref=Uref, stripes=E.stripes_t)
ours = sc.score(torch.as_tensor(Ucand))
with torch.no_grad():
    v_before = bt.posterior(torch.as_tensor(Uref)).variance.mean()
    q = qNegIntegratedPosteriorVariance(bt, mc_points=torch.as_tensor(Uref))
    theirs = torch.stack([q(E.stripes_t(Ucand[i:i + 1])) for i in range(3)]).reshape(-1) + v_before
print("(b) qNIPV of 3 runs  ours:", ours.numpy().round(8), " BoTorch:", theirs.numpy().round(8),
      " max rel diff = %.2e" % float(((ours - theirs).abs() / theirs.abs()).max()))
# the list version (float32, engine.greedy_batch's first-pick scores) picks the same run?
print("    greedy_batch (float32 list) first pick:", E.greedy_batch(gp, Ucand, 1, "qnipv", Uref=Uref), " argmax ours:", int(ours.argmax()))
# greedy conditioning: score(run 2 | run 0 picked) + score(run 0) = joint reduction of the six stripes (BoTorch X_pending)
sc.add(Ucand[0]); cond = sc.score(torch.as_tensor(Ucand[2:3]))
with torch.no_grad():
    joint = q(torch.cat([E.stripes_t(Ucand[2:3]), E.stripes_t(Ucand[0:1])], 1)) + v_before
print("    greedy conditioning: ours(run2 | run0) + ours(run0) = %.8f, BoTorch joint of both runs = %.8f" % (
    float(cond + ours[0]), float(joint)))

# ---- (c) log EI and (e) UCB, per stripe, the run's value the best stripe
best = float(gp.predict(Xinc.numpy())[0].max())
sc_ei = A.SparseRun(gp, "ei", best=best, stripes=E.stripes_t); sc_u = A.SparseRun(gp, "ucb", stripes=E.stripes_t)
with torch.no_grad():
    lei = LogExpectedImprovement(bt, best_f=best)(Xcand[:, None, :]).reshape(3, 3).max(1).values
    ucb = UpperConfidenceBound(bt, beta=E.BETA_SQRT ** 2)(Xcand[:, None, :]).reshape(3, 3).max(1).values
print("(c) log EI   ours:", sc_ei.score(torch.as_tensor(Ucand)).numpy().round(8), " BoTorch:", lei.numpy().round(8))
print("(e) UCB      ours:", sc_u.score(torch.as_tensor(Ucand)).numpy().round(8), " BoTorch:", ucb.numpy().round(8))

# ---- (d) noisy log EI against brute force (1e6 draws) and BoTorch's qLogNEI
Zn = torch.cat([Z_all])     # incumbents are training stripes, already in Z
sc_n = A.SparseRun(gp, "nei", incumbents=Xinc.numpy(), stripes=E.stripes_t)
ours_n = sc_n.score(torch.as_tensor(Ucand))
with torch.no_grad():
    brute = []
    for i in range(3):
        Xj = torch.cat([E.stripes_t(Ucand[i:i + 1])[0], Xinc])
        pj = bt.posterior(Xj); L = torch.linalg.cholesky(pj.mvn.covariance_matrix + 1e-10 * torch.eye(len(Xj)))
        g = torch.Generator().manual_seed(1); f = pj.mean[:, 0] + torch.randn(1_000_000, len(Xj), generator=g) @ L.T
        imp = (f[:, :3].max(1).values - f[:, 3:].max(1).values).clamp(min=0)
        brute.append((math.log(float(imp.mean())), float(imp.std() / imp.mean() / 1000)))
    ql = qLogNoisyExpectedImprovement(bt, X_baseline=Xinc, sampler=SobolQMCNormalSampler(torch.Size([4096]), seed=3),
                                      prune_baseline=False, cache_root=False)
    theirs_n = torch.stack([ql(E.stripes_t(Ucand[i:i + 1])) for i in range(3)]).reshape(-1)
print("(d) noisy log EI  ours (128 draws):", ours_n.detach().numpy().round(4), " brute force:", [round(b[0], 4) for b in brute],
      "(rel. MC error", [round(b[1], 4) for b in brute], ") BoTorch qLogNEI (4096):", theirs_n.numpy().round(4))

# ---- (f) gradients: autograd against central differences, every kind
def fd(fun, u, h=1e-6):
    g = np.zeros(D)
    for j in range(D):
        up, dn = u.copy(), u.copy(); up[j] += h; dn[j] -= h
        g[j] = (float(fun(torch.as_tensor(up[None]))) - float(fun(torch.as_tensor(dn[None])))) / (2 * h)
    return g
for kind, s in (("qnipv", A.SparseRun(gp, "qnipv", Uref=Uref, stripes=E.stripes_t)), ("qnipv_cost", A.SparseRun(gp, "qnipv_cost", Uref=Uref, stripes=E.stripes_t)),
                ("ucb", sc_u), ("ei", sc_ei), ("nei", sc_n)):
    u = Ucand[1].copy(); ut = torch.as_tensor(u[None]).clone().requires_grad_(True)
    g_auto, = torch.autograd.grad(s.score(ut).sum(), ut)
    g_fd = fd(s.score, u)
    print("(f) gradient %-10s max|autograd - central diff| = %.2e  (|grad| max %.3e)" % (kind, np.abs(g_auto.numpy()[0] - g_fd).max(), np.abs(g_fd).max()))
