"""The GP determinism check: a machine shows it computes what the reference machine computed before it makes rows.
Ported from byu-vcl's ``vertical-lab/twin/gpcheck6.py`` (round 6, branch claude/twin-round6).

    python -m twin.gpcheck                  # run under the portable pin and compare with the committed reference
                                            # (twin/out/checks/gpcheck.json): one JSON line; exit 0 if identical,
                                            # 1 if anything differs, 2 if the pin is not in force on this machine
    python -m twin.gpcheck --out FILE       # the same, and the full record written to FILE (a slice keeps it)
    python -m twin.gpcheck write            # run it and write the reference (the probe; the runs' reference is the
                                            # committed rows of the ``gpcheck`` experiment, twin/out/bench/runs/)
    python -m twin.gpcheck probe            # the kernel probe only (seconds), compared with the reference
    python -m twin.gpcheck accept FILE      # after exit 1: exit 0 if only torch's BLAS or math probe groups differ
                                            # and every run matches (byu-vcl's rule for its slices)
    python -m twin.gpcheck accept FILE --cross-cpu   # also a node of another CPU model where only torch's
                                            # arithmetic differs (its runs may differ: rows replay on its own model)

Two parts, each in a fresh interpreter started with the pin's environment and nothing else that could steer the
libraries (``MKL_*``, ``OPENBLAS_*``, ``NPY_*``, ``ATEN_*``, ``ONEDNN_*``, ``OMP_*`` dropped first):

* **The kernel probe**: every numerical building block the campaigns use, on fixed inputs, hashed bit for bit in
  groups: numpy's float64 math, numpy's BLAS and LAPACK, scipy (special functions, L-BFGS-B, Sobol), torch's math
  (MKL's vector math and ATen), torch's BLAS and LAPACK in float64 and float32 at the sizes the sparse GP uses (384
  inducing points; the greedy batch's float32 solves), a whole BoTorch fit (``SingleTaskGP``, Matern-5/2 ARD: the
  fitted hyperparameters and the posterior), and the virtual lab's truth and noise. A group that differs names the
  library that still follows the CPU.
* **Short GP runs**: the ``gpcheck`` experiment's committed rows (400-run qNIPV, UCB and EI campaigns, seed 0, with
  their 11 BoTorch fits each) rerun, each compared whole and by its **GP state** (every fit's hyperparameters as
  exact floats, ``gp_state.fits_sha256``). byu-vcl measured that a last-bit difference in a fit changes the GP state
  at once and a decision only later, so the GP state is the sensitive part.
"""
from __future__ import annotations

import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from twin import repro as R  # noqa: E402

R.apply()

import hashlib  # noqa: E402
import json  # noqa: E402
import subprocess  # noqa: E402
import time  # noqa: E402
from concurrent.futures import ThreadPoolExecutor  # noqa: E402
from pathlib import Path  # noqa: E402

HERE = Path(__file__).resolve().parent
REF = HERE / "out" / "checks" / "gpcheck.json"
STEER = ("MKL_", "OPENBLAS_", "NPY_", "ATEN_", "ONEDNN_", "OMP_", "KMP_", "GOTO", "VECLIB", "TORCH_", "PYTORCH_")
VERSION_KEYS = ("python", "numpy", "scipy", "torch", "botorch", "gpytorch")


def _sha(obj) -> str:
    import numpy as np
    h = hashlib.sha256()
    for a in obj if isinstance(obj, (list, tuple)) else [obj]:
        if hasattr(a, "detach"):
            a = a.detach().cpu().numpy()
        a = np.ascontiguousarray(np.asarray(a))
        h.update(str(a.dtype).encode() + str(a.shape).encode())
        h.update(a.tobytes())
    return h.hexdigest()


def probe() -> dict:
    """Each group's sha256 on fixed inputs."""
    import warnings

    import numpy as np
    import scipy
    import torch
    from scipy import special
    from scipy.optimize import minimize
    from scipy.stats import qmc
    warnings.filterwarnings("ignore")
    torch.set_default_dtype(torch.float64)
    g = np.random.default_rng(20261212)
    x = g.normal(size=4096)
    u = g.random(4096)
    A = g.normal(size=(384, 384))
    S = A @ A.T / 384 + np.eye(384)
    out = {}
    out["numpy_math"] = _sha([np.exp(x), np.log(u + 1e-3), np.power(u, 2.4), np.expm1(x / 3), np.log1p(u),
                              np.tanh(x), np.sin(x), np.sqrt(u), np.exp(-(x / 2) ** 2)])
    out["numpy_blas"] = _sha([A[:64, :64] @ A[:64, :64], A[:300, :300] @ A[:300, :300], A @ A.T,
                              np.linalg.cholesky(S), np.linalg.solve(S, x[:384]), np.linalg.inv(S[:64, :64]),
                              np.einsum("ij,ij->i", A, A)])
    r = minimize(lambda z: float(np.sum(100.0 * (z[1:] - z[:-1] ** 2) ** 2 + (1 - z[:-1]) ** 2)), np.full(6, -1.2),
                 method="L-BFGS-B")
    out["scipy"] = _sha([special.gamma(1.0 / (u[:512] + 0.4)), special.gammainc(1.5, 3 * u[:512]),
                         r.x, np.array([r.fun]), qmc.Sobol(10, scramble=True, seed=1).random(256),
                         scipy.linalg.cho_solve(scipy.linalg.cho_factor(S[:128, :128]), x[:128])])
    tx = torch.as_tensor(x)
    out["torch_math"] = _sha([torch.exp(tx), torch.erf(tx), torch.tanh(tx), torch.special.ndtr(tx),
                              torch.log(torch.as_tensor(u) + 1e-3), torch.exp(tx.float()),
                              torch.cdist(torch.as_tensor(A[:256, :10]), torch.as_tensor(A[256:, :10]))])
    tA, tS = torch.as_tensor(A), torch.as_tensor(S)
    L = torch.linalg.cholesky(tS)
    B3 = torch.as_tensor(S[:3, :3]).expand(384, 3, 3).contiguous() + torch.eye(3)
    out["torch_blas"] = _sha([tA @ tA.T, tA.float() @ tA.float().T, L,
                              torch.linalg.solve_triangular(L, tA[:, :64], upper=False), torch.cholesky_inverse(L),
                              torch.linalg.solve(B3.float(), torch.as_tensor(A[:, :3]).float()[..., None])])
    out["gp_fit"] = _gp_probe()
    out["virtual_lab"] = _lab_probe()
    return out


def _gp_probe() -> str:
    import numpy as np
    import torch
    from botorch.fit import fit_gpytorch_mll
    from botorch.models import SingleTaskGP
    from gpytorch.kernels import MaternKernel, ScaleKernel
    from gpytorch.mlls import ExactMarginalLogLikelihood
    g = np.random.default_rng(7)
    X = torch.as_tensor(g.random((60, 10)))
    y = torch.as_tensor(np.sin(6 * X[:, :1].numpy()) + 0.3 * X[:, 1:2].numpy() ** 2 + 0.05 * g.normal(size=(60, 1)))
    with torch.random.fork_rng(devices=[]):
        torch.manual_seed(123)
        m = SingleTaskGP(X, y, covar_module=ScaleKernel(MaternKernel(nu=2.5, ard_num_dims=10)))
        mll = ExactMarginalLogLikelihood(m.likelihood, m)
        fit_gpytorch_mll(mll, optimizer_kwargs={"options": {"maxiter": 100}})
        with torch.no_grad():
            Xt = torch.as_tensor(g.random((20, 10)))
            post = m.posterior(Xt)
            ll = mll(m(X), y.squeeze(-1))
    return _sha([m.covar_module.base_kernel.lengthscale, m.covar_module.outputscale, m.likelihood.noise,
                 post.mean, post.variance, ll])


def _lab_probe() -> str:
    from twin import bench as B
    _, _, V = B._campaign_modules()
    import numpy as np
    from scipy.stats import qmc
    U = qmc.Sobol(V.D, scramble=True, seed=3).random(256)
    t = V.Truth().targets(V.from_unit(U))
    recs = V.Lab(seed=0).run(V.from_unit(U[:8]))
    obs = [np.concatenate([r["H_obs"].ravel(), np.nan_to_num(r["E_obs"]), [r["rho_obs"]]]) for r in recs if r]
    return _sha([t["logH"], t["logE"], t["logrho"], t["R"], np.concatenate(obs)])


# ------------------------------------------------------------------------------------------------- fresh interpreters
def _env() -> dict:
    env = {k: v for k, v in os.environ.items() if not k.startswith(STEER)}
    env.update(R.pin_env("portable"))
    for k in R.UNSET.get("portable", ()):
        env.pop(k, None)
    env["TWIN_PIN"] = "portable"
    env["PYTHONPATH"] = str(HERE.parent)
    return env


def _child(args: list) -> dict:
    p = subprocess.run([sys.executable, "-m", *args], capture_output=True, text=True, env=_env(), cwd=HERE.parent)
    lines = [l for l in p.stdout.splitlines() if l.startswith("{")]
    if not lines:
        return dict(error=(p.stderr or p.stdout)[-1500:], exit=p.returncode)
    out = json.loads(lines[-1])
    out["exit"] = p.returncode
    return out


def run_refs() -> dict:
    """The committed gpcheck rows: run id -> (row hash, GP state hash)."""
    from twin import bench as B
    out = {}
    for rid, r in sorted(B.rows("gpcheck").items()):
        out[rid] = dict(row_sha256=R.row_hash(r), gp_fits_sha256=(r.get("gp_state") or {}).get("fits_sha256"),
                        cpu=(r.get("env") or {}).get("cpu"))
    return out


def measure(runs: bool = True, workers: int | None = None) -> dict:
    t0 = time.time()
    got = dict(pin=R.STATE["pin"], problems=R.problems(), env={k: v for k, v in R.fingerprint().items()
                                                                 if k in VERSION_KEYS + ("cpu", "cpu_vendor",
                                                                                         "torch_cpu", "glibc")})
    pr = _child(["twin.gpcheck", "_probe"])
    got["probe"] = pr.get("probe") or {}
    if pr.get("error"):
        got["probe_error"] = pr["error"][-600:]
    got["runs"] = {}
    if runs:
        refs = run_refs()
        workers = workers or int(os.environ.get("TWIN_WORKERS", "3"))
        with ThreadPoolExecutor(max(1, workers)) as ex:
            res = dict(zip(refs, ex.map(lambda rid: _child(["twin.repro", "row", rid]), refs)))
        got["runs"] = res
    got["secs"] = round(time.time() - t0, 1)
    return got


def compare(got: dict, ref: dict) -> dict:
    probe = {k: got.get("probe", {}).get(k) == v for k, v in (ref.get("probe") or {}).items()}
    runs = {}
    for rid, r in (got.get("runs") or {}).items():
        runs[rid] = bool(r.get("identical")) if "error" not in r else None
    vd = {k: [ref.get("env", {}).get(k), got.get("env", {}).get(k)] for k in VERSION_KEYS
          if ref.get("env", {}).get(k) != got.get("env", {}).get(k)}
    return dict(match=all(probe.values()) and all(v is True for v in runs.values()) and not vd,
                probe=probe, runs=runs, versions_differ=vd)


# torch's arithmetic: MKL's BLAS and vector math inside torch, and the BoTorch fit built on them. On a CPU of another
# vendor these differ in the last bits under the portable pin (twin/out/checks/cross_cpu/README.md: an Intel Xeon
# 6975P-C against AMD EPYC 9V45 and 7763), and a GP campaign's fits, then its decisions, follow.
TORCH_GROUPS = {"torch_blas", "torch_math", "gp_fit"}


def accept(d: dict, cross_cpu: bool = False) -> tuple:
    """byu-vcl's rule: a check that differs only in torch's BLAS or math probe groups, with every run identical, is
    accepted (the runs, which are what rows are made of, agree bit for bit).

    With ``cross_cpu`` (``accept FILE --cross-cpu``; twin/orc/twin_slices.sbatch passes it when TWIN_CROSS_CPU=1),
    also a node whose CPU model is not the reference's and where nothing but torch's arithmetic differs (numpy, scipy,
    OpenBLAS and the virtual lab all match): its runs may differ, so its rows replay bit for bit on its own CPU model
    and not on the reference's. The verdict says so, and the job's gpcheck.json keeps it."""
    c = d.get("comparison") or {}
    if c.get("match"):
        return True, "match"
    bad_probe = sorted(k for k, v in (c.get("probe") or {}).items() if v is not True)
    bad_runs = sorted(k for k, v in (c.get("runs") or {}).items() if v is not True)
    base = (d.get("pin") == "portable" and not d.get("problems") and not c.get("versions_differ")
            and len(c.get("runs") or {}) >= 3 and not d.get("probe_error"))
    ok = base and not bad_runs and bad_probe and set(bad_probe) <= {"torch_blas", "torch_math"}
    msg = f"probe groups that differ: {', '.join(bad_probe) or 'none'}; runs that differ: {', '.join(bad_runs) or 'none'}"
    cpu, ref_cpu = (d.get("env") or {}).get("cpu"), d.get("reference_cpu")
    if not ok and cross_cpu and base and cpu and ref_cpu and cpu != ref_cpu and set(bad_probe) <= TORCH_GROUPS \
            and all(v is not None for v in (c.get("runs") or {}).values()):
        return True, (f"cross-CPU ({cpu}; the reference is {ref_cpu}): only torch's arithmetic differs ({msg}). "
                      "Rows made here replay bit for bit on this CPU model, not on the reference's")
    return bool(ok), msg


def main(argv) -> int:
    R.reexec_pinned("twin.gpcheck")
    if argv and argv[0] == "_probe":
        print(json.dumps(dict(probe=probe())))
        return 0
    if argv and argv[0] == "accept":
        ok, msg = accept(json.loads(Path(argv[1]).read_text()), cross_cpu="--cross-cpu" in argv)
        print(("Accepted: " if ok else "Stopped: ") + msg)
        return 0 if ok else 1
    if R.problems():
        print(json.dumps(dict(pin=R.STATE["pin"], problems=R.problems(), match=None)))
        return 2
    if argv and argv[0] == "write":
        got = measure(runs=True)
        bad = [k for k, v in got["runs"].items() if not v.get("identical")]
        if bad:
            print(json.dumps(dict(error="the committed gpcheck rows do not rerun identically here", runs=bad)))
            return 1
        ref = dict(probe=got["probe"], env=got["env"], runs=run_refs(), pin=got["pin"],
                   made_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), code=R.code())
        REF.parent.mkdir(parents=True, exist_ok=True)
        REF.write_text(json.dumps(ref, indent=1) + "\n")
        print(json.dumps(dict(written=str(REF.relative_to(HERE.parent)), probe=len(ref["probe"]), runs=len(ref["runs"]))))
        return 0
    if not REF.exists():
        print(json.dumps(dict(error=f"no reference {REF.relative_to(HERE.parent)}: run python -m twin.gpcheck write")))
        return 1
    ref = json.loads(REF.read_text())
    runs = not (argv and argv[0] == "probe")
    got = measure(runs=runs)
    cmp_ = compare(got, ref)
    got["comparison"] = cmp_
    got["reference_cpu"] = ref.get("env", {}).get("cpu")
    if "--out" in argv:
        p = Path(argv[argv.index("--out") + 1])
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(got, indent=1) + "\n")
    line = dict(match=cmp_["match"], cpu=got["env"].get("cpu"), reference_cpu=got["reference_cpu"],
                probe_differs=[k for k, v in cmp_["probe"].items() if not v],
                runs_differ=[k for k, v in cmp_["runs"].items() if v is not True], versions_differ=cmp_["versions_differ"],
                secs=got["secs"])
    print(json.dumps(line))
    return 0 if cmp_["match"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
