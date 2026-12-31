"""Finding Q's root: engine.fit_hypers passes a bare ScaleKernel(MaternKernel), with no lengthscale prior, where
BoTorch 0.18's default SingleTaskGP covariance carries a dimension-scaled LogNormal prior (loc sqrt(2) + ln(d)/2,
scale sqrt(3); Hvarfner et al. 2024). Refits seed 1's readings (data/twin_s1_sparse_fits.npz, as q_collapse.py) with
the engine's code and with the same Matern kernel plus that prior, warm-started as the engine does, and prints the
smallest lengthscales and the share of the prior variance the inducing features hold at 256 Sobol runs. About 1 min,
one thread; nothing is written.

    python q_prior.py
"""
import math, os, sys, warnings
from pathlib import Path
os.environ.setdefault("OMP_NUM_THREADS", "1")
warnings.filterwarnings("ignore")
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(REPO)); sys.path.insert(0, str(REPO / "simulation" / "campaign"))
import numpy as np, torch
from scipy.stats import qmc
import engine as E

d = np.load(HERE.parent / "data" / "twin_s1_sparse_fits.npz")
U0, y0, U1, y1 = d["U"], d["y"], d["U_last"], d["y_last"]
ref = torch.as_tensor(qmc.Sobol(10, scramble=True, seed=5).random(256))
code_fit = E.fit_hypers


def fit_with_prior(X, y, seed, warm=None, floor=None):
    """engine.fit_hypers with BoTorch's dimension-scaled LogNormal prior on the Matern lengthscales; nothing else changed."""
    from botorch.fit import fit_gpytorch_mll
    from botorch.models import SingleTaskGP
    from gpytorch.kernels import MaternKernel, ScaleKernel
    from gpytorch.mlls import ExactMarginalLogLikelihood
    from gpytorch.priors import LogNormalPrior
    torch.manual_seed(seed)
    Xt = torch.as_tensor(X); yt = torch.as_tensor(y)[:, None]
    mu, sd = yt.mean(), yt.std().clamp(min=1e-6)
    ys = (yt - mu) / sd
    dim = Xt.shape[1]
    prior = LogNormalPrior(loc=math.sqrt(2) + math.log(dim) * 0.5, scale=math.sqrt(3))
    kern = MaternKernel(nu=2.5, ard_num_dims=dim, lengthscale_prior=prior)
    model = SingleTaskGP(Xt, ys, covar_module=ScaleKernel(kern), outcome_transform=None)
    if warm is not None:
        model.covar_module.base_kernel.lengthscale = torch.as_tensor(warm[0])
        model.covar_module.outputscale = torch.as_tensor(warm[1] / sd.item() ** 2)
        model.likelihood.noise = torch.as_tensor([max(warm[2] / sd.item() ** 2, 1.1e-4)])
    mll = ExactMarginalLogLikelihood(model.likelihood, model)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        fit_gpytorch_mll(mll, optimizer_kwargs={"options": {"maxiter": 100}})
    ls = model.covar_module.base_kernel.lengthscale.detach().reshape(-1).clone()
    return (ls.numpy(), model.covar_module.outputscale.detach().item() * sd.item() ** 2,
            model.likelihood.noise.detach().item() * sd.item() ** 2,
            model.mean_module.constant.detach().item() * sd.item() + mu.item())


def share(gp):
    with torch.no_grad():
        F = gp.feat(ref)
    return float(torch.median((F * F).sum(-1)) / gp.os)


for name, fn in (("the engine's fit (no prior)", code_fit), ("with the LogNormal lengthscale prior", fit_with_prior)):
    E.fit_hypers = fn
    m = E.Model(1, m=128)
    m.update(U0, y0)
    line = [f"{len(y0)}: {share(m.gp):.3g} (smallest ls {np.round(np.sort(m.hyp[0])[:3], 4).tolist()})"]
    for n in (36, 72, 288, 1200):
        m.update(U1[:n], y1[:n])
        line.append(f"{n}: {share(m.gp):.3g}")
    print(f"{name}, warm-started refits; readings: share of the prior variance the features hold")
    print("   " + "; ".join(line))
E.fit_hypers = code_fit
