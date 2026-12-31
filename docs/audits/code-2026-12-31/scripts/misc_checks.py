"""Small checks of the campaign engine's details (each prints one or two lines)."""
from common import *
import math, gpytorch
A = E.acqopt()

# (1) SparseGP.predict against GPyTorch's SGPR (InducingPointKernel with the diagonal correction): same model?
ds, U = make_dataset(120, 3)
UH, yH = ds.arrays("H")
rng = np.random.default_rng(0)
hyp = E.fit_hypers(UH[:400], yH[:400], 5)
Z = E.choose_inducing(UH, 96, rng)
gp = E.SparseGP(*hyp, Z=Z); gp.add(UH, yH)
class SGPR(gpytorch.models.ExactGP):
    def __init__(s, X, y, lik):
        super().__init__(X, y, lik)
        s.mean_module = gpytorch.means.ConstantMean()
        base = gpytorch.kernels.ScaleKernel(gpytorch.kernels.MaternKernel(nu=2.5, ard_num_dims=V.D))
        s.covar_module = gpytorch.kernels.InducingPointKernel(base, inducing_points=torch.as_tensor(Z), likelihood=lik)
    def forward(s, x):
        return gpytorch.distributions.MultivariateNormal(s.mean_module(x), s.covar_module(x))
lik = gpytorch.likelihoods.GaussianLikelihood()
m = SGPR(torch.as_tensor(UH), torch.as_tensor(yH), lik)
m.covar_module.base_kernel.base_kernel.lengthscale = torch.as_tensor(hyp[0]); m.covar_module.base_kernel.outputscale = torch.tensor(hyp[1])
lik.noise = torch.tensor([hyp[2]]); m.mean_module.constant = torch.tensor(hyp[3]); m.eval(); lik.eval()
Xt = torch.as_tensor(qmc.Sobol(V.D, scramble=True, seed=9).random(64))
with torch.no_grad(), gpytorch.settings.cholesky_jitter(double_value=1e-10):
    p = m(Xt)
mu, var = gp.predict(Xt)
print("(1) SparseGP.predict vs GPyTorch SGPR with the diagonal correction: max|mean diff| %.1e, max|var diff| %.1e (var median %.3f, leftover median %.3f)" % (
    float((mu - p.mean).abs().max()), float((var - p.variance).abs().max()), float(var.median()),
    float((gp.os - (gp.feat(Xt) ** 2).sum(1)).median())))

# (2) the log EI formula in the tail, against BoTorch's helper
from botorch.acquisition.analytic import _log_ei_helper
print("(2) log EI at sd = 1:   z      ours (float64)   BoTorch _log_ei_helper   ours in float32 (engine.greedy_batch)")
for z in (-1.0, -5.0, -10.0, -14.0, -20.0, -30.0, -37.0, -39.0, -50.0, -200.0):
    zt = torch.tensor([z], requires_grad=True)
    ei = zt * torch.special.ndtr(zt) + torch.exp(-0.5 * zt ** 2) / math.sqrt(2 * math.pi)
    ours = torch.log(ei.clamp(min=1e-300)); g, = torch.autograd.grad(ours.sum(), zt)
    z32 = torch.tensor([z], dtype=torch.float32)
    ei32 = z32 * torch.special.ndtr(z32) + torch.exp(-0.5 * z32 ** 2) / math.sqrt(2 * math.pi)
    print("                     %7.1f   %12.4f (grad %9.3g)   %12.4f   %s" % (z, float(ours), float(g), float(_log_ei_helper(torch.tensor([z]))),
          float(torch.log(ei32.clamp(min=1e-300)))))

# (6) campaign.py line 188: share of runs that grew a forest, as computed (every 4th reading from the 4th) and as meant
ds, U = make_dataset(400, 1)
yH = ds.get("yH")
as_coded = float(np.mean(np.exp(yH[3::4]) - 1 > 50))
lab = V.Lab(seed=10_001); recs = lab.run(V.from_unit(U))
per_stripe = np.concatenate([r["H_obs"][:, -1] for r in recs if r is not None])
n_drop = sum(int((r["t_read"] < V.DIMS[V.I_TG][3] - 1e-9).sum()) for r in recs if r is not None)
print("(6) share_runs_forest as coded %.3f; share of stripes whose final reading is over 50 um %.3f; runs with any reading under 1 min (dropped, which shifts the 3::4 stride): %d of %d" % (
    as_coded, float(np.mean(per_stripe > 50)), sum(1 for r in recs if r is not None and (r["t_read"] < 1 - 1e-9).any()), sum(r is not None for r in recs)))

# (7) noisy EI on a one-stripe lab (the stand-in furnace): the fixed draws are sized for three stripes
sys.path.insert(0, REPO + "/twin/report"); import standin as S
ds, U = make_dataset(60, 2); model = E.Model(2); model.update(*ds.arrays("H"), Uend=ds.get("Uend"))
inc = ds.get("Uend")[:8]
try:
    with S.OneStripe():
        sc = A.SparseRun(model.gp, "nei", incumbents=inc, stripes=E.stripes_t)
        sc.score(torch.as_tensor(U[:4]))
    print("(7) noisy EI with one stripe: ran")
except Exception as e:
    print("(7) noisy EI with one stripe raises:", type(e).__name__, str(e)[:110])

# (12) the recommendation's means from float32 features against float64 predictions
ds, U = make_dataset(1500, 4); model = E.Model(4); model.update(*ds.arrays("H"), Uend=ds.get("Uend"))
m32 = model.mean_end(); m64, _ = model.gp.predict(torch.as_tensor(ds.get("Uend")))
top = torch.argsort(m64, descending=True)
print("(12) mean_end (float32 features) vs float64: max|diff| %.1e ln units; same argmax: %s; gap between the two highest means %.1e" % (
    float((m32 - m64).abs().max()), bool(int(m32.argmax()) == int(m64.argmax())), float(m64[top[0]] - m64[top[1]])))
