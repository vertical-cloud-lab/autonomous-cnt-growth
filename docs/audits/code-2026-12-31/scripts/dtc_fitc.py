"""Which sparse approximation is engine.SparseGP?  Textbook DTC and FITC predictives by brute force (numpy, same
K(Z,Z) jitter), against engine.SparseGP.predict and GPyTorch's InducingPointKernel model in eval mode."""
from common import *
import math, gpytorch
ds, U = make_dataset(120, 3)
UH, yH = ds.arrays("H")
rng = np.random.default_rng(0)
hyp = E.fit_hypers(UH[:400], yH[:400], 5)
ls, os_, noise, mean = hyp
for M in (96, 384):
    Z = E.choose_inducing(UH, M, np.random.default_rng(0))
    gp = E.SparseGP(*hyp, Z=Z); gp.add(UH, yH)
    Zt, X, y = torch.as_tensor(Z), torch.as_tensor(UH), torch.as_tensor(yH) - mean
    Xs = torch.as_tensor(qmc.Sobol(V.D, scramble=True, seed=9).random(256))
    lst = torch.as_tensor(ls)
    Kuu = E.matern52(Zt, Zt, lst, os_) + 1e-6 * os_ * torch.eye(M)
    Kuf, Kus = E.matern52(Zt, X, lst, os_), E.matern52(Zt, Xs, lst, os_)
    Luu = torch.linalg.cholesky(Kuu)
    qss = (torch.linalg.solve_triangular(Luu, Kus, upper=False) ** 2).sum(0)
    qff = (torch.linalg.solve_triangular(Luu, Kuf, upper=False) ** 2).sum(0)
    out = {}
    for name, lam in (("DTC", torch.full((len(X),), noise)), ("FITC", noise + (os_ - qff).clamp(min=0))):
        Sig = torch.linalg.inv(Kuu + (Kuf / lam) @ Kuf.T)
        mu = Kus.T @ Sig @ (Kuf @ (y / lam))
        var = os_ - qss + ((Kus.T @ Sig) * Kus.T).sum(1)
        out[name] = (mu + mean, var)
    mu_e, var_e = gp.predict(Xs)
    class SGPR(gpytorch.models.ExactGP):
        def __init__(s, X, y, lik):
            super().__init__(X, y, lik)
            s.mean_module = gpytorch.means.ConstantMean()
            base = gpytorch.kernels.ScaleKernel(gpytorch.kernels.MaternKernel(nu=2.5, ard_num_dims=V.D))
            s.covar_module = gpytorch.kernels.InducingPointKernel(base, inducing_points=Zt.clone(), likelihood=lik)
        def forward(s, x):
            return gpytorch.distributions.MultivariateNormal(s.mean_module(x), s.covar_module(x))
    lik = gpytorch.likelihoods.GaussianLikelihood()
    m = SGPR(X, torch.as_tensor(yH), lik)
    m.covar_module.base_kernel.base_kernel.lengthscale = lst; m.covar_module.base_kernel.outputscale = torch.tensor(os_)
    lik.noise = torch.tensor([noise]); m.mean_module.constant = torch.tensor(mean); m.eval(); lik.eval()
    with torch.no_grad():
        p = m(Xs)
    d = lambda a, b: float((a - b).abs().max())
    print(f"M = {M}: leftover at the readings, median {float((os_ - qff).clamp(min=0).median()):.3f} (noise variance {noise:.3f}); at Sobol recipes {float((os_ - qss).clamp(min=0).median()):.3f}")
    print(f"   engine.SparseGP vs textbook DTC : max|mean diff| {d(mu_e, out['DTC'][0]):.1e}, max|var diff| {d(var_e, out['DTC'][1]):.1e}")
    print(f"   engine.SparseGP vs textbook FITC: max|mean diff| {d(mu_e, out['FITC'][0]):.2f}, median {float((mu_e - out['FITC'][0]).abs().median()):.2f} ln units")
    print(f"   GPyTorch (eval)  vs textbook FITC: max|mean diff| {d(p.mean, out['FITC'][0]):.1e};  vs textbook DTC: {d(p.mean, out['DTC'][0]):.2f}")
    # exact GP, same hyperparameters, all readings
    K = E.matern52(X, X, lst, os_) + noise * torch.eye(len(X)); L = torch.linalg.cholesky(K)
    A_ = torch.linalg.solve_triangular(L, E.matern52(X, Xs, lst, os_), upper=False)
    mu_x = mean + A_.T @ torch.linalg.solve_triangular(L, y[:, None], upper=False)[:, 0]
    sd_x = torch.sqrt((os_ - (A_ ** 2).sum(0)).clamp(min=0))
    for name, (mu, var) in (("engine (DTC)", (mu_e, var_e)), ("FITC", out["FITC"])):
        print(f"   {name:13s} against the exact GP (same hyperparameters, all {len(X)} readings) at 256 Sobol recipes: RMS mean diff {float(((mu - mu_x) ** 2).mean().sqrt()):.3f} ln units, sd ratio median {float((var.sqrt() / sd_x).median()):.2f}")
