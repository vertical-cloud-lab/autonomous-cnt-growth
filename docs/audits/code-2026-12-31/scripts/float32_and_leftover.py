"""(A) engine.greedy_batch scores in float32; the same greedy list in float64 (acqopt.SparseRun). Do the picks agree?
(B) how much of the sparse GP's predictive variance is the inducing-point leftover, at candidates and at tested stripes,
and what an exact GP with the same hyperparameters says there."""
from common import *
import math, time
A = E.acqopt()
seed = 0
for n_runs in (300, 2500):
    ds, U = make_dataset(n_runs, seed)
    model = E.Model(seed)
    UH, yH = ds.arrays("H")
    # feed the data the way a campaign does (a refit on the doubling schedule)
    step = max(7, n_runs // 40)
    lab_order = np.cumsum([len(b) for b in ds.blocks["UH"]])
    model.update(UH, yH, Uend=ds.get("Uend"))
    gp = model.gp
    print(f"\n=== {n_runs} runs, {len(yH)} readings; ls {np.round(gp.ls.numpy(), 2)}, os {gp.os:.3g}, noise {gp.noise:.3g}")
    rng = np.random.default_rng(1)
    Ucand = qmc.Sobol(V.D, scramble=True, seed=11).random(1024)
    Uref = qmc.Sobol(V.D, scramble=True, seed=4242).random(1024)
    mu_end = model.mean_end(); order = torch.argsort(mu_end, descending=True)[:10].numpy(); best = float(mu_end[order[0]])
    runs_of_best = np.repeat(ds.get("runs"), V.N_STRIPES, axis=0)[order]
    Uc_ei = np.vstack([Ucand, E.local_candidates(runs_of_best, E.N_LOCAL, rng)])
    for kind, Uc in (("qnipv", Ucand), ("ucb", Uc_ei), ("ei", Uc_ei)):
        B = 16
        gp._SR = None
        p32 = E.greedy_batch(gp, Uc, B, kind, Uref=Uref, best=best)
        sc = A.SparseRun(gp, kind, Uref=Uref, best=best, stripes=E.stripes_t)
        avail = np.ones(len(Uc), bool); p64 = []; first = None
        for _ in range(B):
            with torch.no_grad():
                v = sc.score(torch.as_tensor(Uc)).numpy()
            if first is None: first = v.copy()
            v = np.where(avail, v, -np.inf); j = int(np.argmax(v)); p64.append(j); avail[j] = False; sc.add(Uc[j])
        same = sum(int(a == b) for a, b in zip(p32, p64))
        # float32 first-pick scores, recomputed as greedy_batch does
        F, _ = E.stripe_feats(gp, Uc); F = [f.float() for f in F]; P = gp.P.clone().float(); V_ = [f @ P for f in F]
        if kind == "qnipv":
            SR = gp._SR.float(); W_ = [v @ SR for v in V_]; S_ = len(F); eye = torch.eye(S_, dtype=torch.float32)
            G = torch.stack([torch.stack([(V_[s] * F[t]).sum(1) for t in range(S_)], 1) for s in range(S_)], 1)
            H = torch.stack([torch.stack([(W_[s] * V_[t]).sum(1) for t in range(S_)], 1) for s in range(S_)], 1)
            s32 = torch.diagonal(torch.linalg.solve(G + gp.noise * eye, H), dim1=1, dim2=2).sum(1).numpy()
            rel = np.abs(s32 - first) / np.abs(first)
            top = np.argsort(-first)[:20]
            print(f"  {kind:6s} picks equal in order: {same}/{B}; set overlap {len(set(p32) & set(p64))}/{B}; float32 score rel. error: median {np.median(rel):.1e}, max {rel.max():.1e}; "
                  f"gap between the two best float64 scores {abs(first[top[0]] - first[top[1]]) / abs(first[top[0]]):.1e}")
        else:
            print(f"  {kind:6s} picks equal in order: {same}/{B}; set overlap {len(set(p32) & set(p64))}/{B}")
    # ---- (B) leftover share
    Fc = gp.feat(torch.as_tensor(Ucand)); left_c = (gp.os - (Fc * Fc).sum(1)).clamp(min=0); red_c = (Fc @ gp.P * Fc).sum(1)
    Ue = ds.get("Uend"); Fe = gp.feat(torch.as_tensor(Ue[-3000:])); left_e = (gp.os - (Fe * Fe).sum(1)).clamp(min=0); red_e = (Fe @ gp.P * Fe).sum(1)
    q = lambda x: np.round(np.quantile(x.numpy(), [0.1, 0.5, 0.9]), 4)
    print(f"  leftover / prior variance at 1,024 Sobol recipes (10 %, median, 90 %): {q(left_c / gp.os)}; at tested stripes: {q(left_e / gp.os)}")
    print(f"  leftover share of the predictive variance at Sobol recipes: {q(left_c / (left_c + red_c))}; at tested stripes: {q(left_e / (left_e + red_e))}")
    print(f"  predictive sd (ln units) at tested stripes: sparse {q(torch.sqrt(left_e + red_e))}; noise sd {math.sqrt(gp.noise):.3f}")
    # exact GP with the same hyperparameters on the newest 3,000 readings: sd at the newest 300 tested stripes
    nX = min(len(yH), 3000); Xn = torch.as_tensor(UH[-nX:]); yn = torch.as_tensor(yH[-nX:])
    K = E.matern52(Xn, Xn, gp.ls, gp.os) + gp.noise * torch.eye(nX); L = torch.linalg.cholesky(K)
    Xt = torch.as_tensor(Ue[-300:]); Ks = E.matern52(Xn, Xt, gp.ls, gp.os); Aq = torch.linalg.solve_triangular(L, Ks, upper=False)
    var_ex = (gp.os - (Aq * Aq).sum(0)).clamp(min=0); mu_ex = gp.mean + Aq.T @ torch.linalg.solve_triangular(L, (yn - gp.mean)[:, None], upper=False)[:, 0]
    mu_sp, var_sp = gp.predict(Xt)
    print(f"  at the newest 300 tested stripes: exact-GP sd (same hyperparameters, newest {nX} readings) {q(torch.sqrt(var_ex))}; sparse sd {q(torch.sqrt(var_sp))}; "
          f"ratio sparse/exact median {float((torch.sqrt(var_sp) / torch.sqrt(var_ex)).median()):.1f}; |mean diff| median {float((mu_sp - mu_ex).abs().median()):.3f} ln units")
