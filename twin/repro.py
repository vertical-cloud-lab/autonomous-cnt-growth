"""The numerical set-up a rerun needs to give a committed row bit for bit, a record of it, and the rerun itself.
Ported from byu-vcl's ``vertical-lab/twin/repro.py`` (rounds 3b and 6, branch claude/twin-round6).

    python -m twin.repro env                   # what this process runs on: versions, BLAS kernels, threads, pins,
                                               # and why it is not under the pin (``problems``)
    python -m twin.repro row RUN_ID [ROWS]     # rerun one committed row (twin/out/bench/runs/*.jsonl, or ROWS) and
                                               # compare it bit for bit; exit 0 if identical, 1 if not, 2 if this
                                               # machine is not under the pin
    python -m twin.repro lock [FILE]           # the environment lock (pip freeze, Python, CPU), and its sha256

**Why a pin.** numpy, scipy and torch pick their floating-point kernels for the CPU they find, and the kernels sum
in different orders, so results differ in the last bits and a near-tie in a policy's ranking can go either way.
byu-vcl measured all of it (notes/twin_round3b.md, out/twin6/checks/pin_search/README.md on its twin branch):

* OpenBLAS (numpy's and scipy's BLAS) chooses SkylakeX, Haswell or Zen kernels by the CPU, and its blocking by the
  L2 cache it finds (at exactly 1,024 KB, the EPYC 9V45 and 9V74 of GitHub's runners, it blocks differently);
* numpy dispatches its own float64 ``exp``, ``log``, ``power`` and others to AVX-512 kernels where the CPU has them;
* torch dispatches ATen's kernels by CPU capability, and MKL inside torch takes a different code branch on a
  non-Intel CPU unless conditional numerical reproducibility is set (``MKL_CBWR=COMPATIBLE``);
* multithreaded reductions change the summation order; Python's string hashing is salted per process.

This repo's grid runs on three kinds of machine: this runner (an AMD EPYC with AVX-512), GitHub's hosted runners
(AMD EPYC 7763, 9V45 or 9V74, or Intel Xeon), and ORC's nodes (Intel Xeons on m8, AMD Zen 3 on m12). So the default
here is byu-vcl's round-6 **portable** pin, the one it found to rerun bit for bit across those CPUs: AVX2 kernels
everywhere (OpenBLAS ``Haswell``, ATen ``avx2``, MKL ``AVX2``), numpy's own kernels capped at AVX2
(``NPY_DISABLE_CPU_FEATURES``), MKL's CPU-independent branch (``MKL_CBWR=COMPATIBLE``, ``MKL_DYNAMIC`` and
``OMP_DYNAMIC`` off), OpenBLAS's blocking fixed (``OPENBLAS_L2_SIZE=256``), oneDNN capped at AVX2, one thread for
OpenMP, OpenBLAS and MKL, and ``PYTHONHASHSEED=0``. ``TWIN_PIN=avx2``, ``avx512`` or ``off`` choose byu-vcl's other
pins; rows record which pin made them, and a row only compares with rows of the same pin.

``apply()`` sets the pin's environment and must run before numpy, scipy or torch is imported: the twin's entry
points (``twin.bench``, ``twin.gpcheck``, this module's commands, ``twin/ci``, ``twin/orc``) call it first. The hash
key can only be set when an interpreter starts, so the command-line tools re-execute themselves under it
(``reexec_pinned``). ``fingerprint()`` records what is really in force, as the libraries report it, and goes into
every row; ``problems()`` lists what is not.
"""
from __future__ import annotations

import hashlib
import json
import os
import platform
import subprocess
import sys
from pathlib import Path

PINS = {
    "avx512": {"OPENBLAS_CORETYPE": "SkylakeX", "ATEN_CPU_CAPABILITY": "avx512", "MKL_ENABLE_INSTRUCTIONS": "AVX512"},
    "avx2": {"OPENBLAS_CORETYPE": "Haswell", "ATEN_CPU_CAPABILITY": "avx2", "MKL_ENABLE_INSTRUCTIONS": "AVX2"},
    "off": {},
}
# numpy 2.5's AVX-512 dispatch groups (the pinned numpy, twin/requirements.txt); a name numpy doesn't know is ignored
# with an ImportWarning, so fingerprint()["numpy_simd"] records what numpy really enabled
NPY_AVX512_GROUPS = ("X86_V4", "AVX512_ICL", "AVX512_SPR")
PINS["portable"] = dict(PINS["avx2"], MKL_CBWR="COMPATIBLE", MKL_DYNAMIC="FALSE", OMP_DYNAMIC="FALSE",
                        NPY_DISABLE_CPU_FEATURES=",".join(NPY_AVX512_GROUPS), ONEDNN_MAX_CPU_ISA="AVX2",
                        OPENBLAS_L2_SIZE="256")
DEFAULT_PIN = "portable"
UNSET = {"portable": ("NPY_ENABLE_CPU_FEATURES",)}   # numpy refuses to start with both ENABLE and DISABLE set
THREADS = ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS")
STATE = {"pin": None, "late": False, "applied": {}}
ROOT = Path(__file__).resolve().parents[1]
TWIN = Path(__file__).resolve().parent


def cpu_info(key: str) -> str:
    try:
        with open("/proc/cpuinfo") as fh:
            for line in fh:
                if line.startswith(key):
                    return line.split(":", 1)[1].strip()
    except OSError:
        pass
    return ""


def cpu_flags() -> set:
    return set(cpu_info("flags").split())


def cpu_model() -> str:
    return cpu_info("model name") or platform.processor() or platform.machine()


def cpu_vendor() -> str:
    return cpu_info("vendor_id")


def has_avx512() -> bool:
    return {"avx512f", "avx512dq", "avx512bw", "avx512vl"} <= cpu_flags()


def pin_name() -> str:
    want = os.environ.get("TWIN_PIN", DEFAULT_PIN).lower()
    return want if want in PINS else DEFAULT_PIN


def pin_env(want: str | None = None) -> dict:
    """The environment the pin sets (threads and the hash key included)."""
    want = want or pin_name()
    env = dict(PINS.get(want, {}))
    if want != "off":
        for k in THREADS:
            env[k] = "1"
        env["PYTHONHASHSEED"] = "0"
    return env


def apply() -> dict:
    """Set the pinned environment. Call before numpy, scipy and torch are imported."""
    if STATE["pin"] is not None:
        return STATE
    want = pin_name()
    if want == "avx512" and not has_avx512():
        want, env = "unpinned (no AVX-512)", {}
    else:
        env = pin_env(want)
    STATE["late"] = any(m in sys.modules for m in ("numpy", "torch", "scipy"))
    for k, v in env.items():
        os.environ[k] = v
    for k in UNSET.get(want, ()):
        os.environ.pop(k, None)
    STATE.update(pin=want, applied=env)
    return STATE


def hash_pinned() -> bool:
    """Whether this interpreter hashes strings with the fixed key (PYTHONHASHSEED=0 when it started)."""
    return sys.flags.hash_randomization == 0


def reexec_pinned(module: str) -> None:
    """Re-execute ``python -m module args`` with PYTHONHASHSEED=0 unless this interpreter already runs with it."""
    if hash_pinned() or pin_name() == "off":
        return
    os.environ["PYTHONHASHSEED"] = "0"
    sys.stdout.flush()
    os.execv(sys.executable, [sys.executable, "-m", module] + sys.argv[1:])


def seed_globals(seed: int) -> None:
    from twin.seeding import seed_globals as sg
    sg(seed)


def torch_rng_state():
    try:
        import torch
        return torch.get_rng_state().clone()
    except ImportError:
        return None


def torch_rng_used(before) -> bool | None:
    """Whether torch's global generator moved since ``before``: a draw outside a ``SeedRecord.fit()`` fork."""
    if before is None:
        return None
    import torch
    return not torch.equal(before, torch.get_rng_state())


def numpy_simd() -> dict | None:
    try:
        from numpy._core import _multiarray_umath as U
        feats = U.__cpu_features__
        return dict(baseline=list(U.__cpu_baseline__), enabled=[k for k in U.__cpu_dispatch__ if feats.get(k)],
                    off=[k for k in U.__cpu_dispatch__ if not feats.get(k)])
    except Exception:
        return None


def mkl_state() -> dict | None:
    """MKL's own account of itself inside torch (version, code branch, CNR state, threads), read once per process
    from its verbose header for one 4 x 4 product (byu-vcl round 6)."""
    if "mkl" in STATE:
        return STATE["mkl"]
    out = None
    try:
        import ctypes
        import re
        import tempfile

        import torch
        if torch.backends.mkl.is_available():
            libc = ctypes.CDLL(None)
            sys.stdout.flush()
            libc.fflush(None)
            saved = os.dup(1)
            with tempfile.TemporaryFile() as tmp:
                try:
                    os.dup2(tmp.fileno(), 1)
                    with torch.backends.mkl.verbose(torch.backends.mkl.VERBOSE_ON):
                        a = torch.ones(4, 4, dtype=torch.double)
                        torch.mm(a, a)
                    libc.fflush(None)
                finally:
                    os.dup2(saved, 1)
                    os.close(saved)
                tmp.seek(0)
                text = tmp.read().decode(errors="replace")
            head = re.search(r"MKL_VERBOSE (oneMKL .*?) for Intel\(R\) 64 architecture (.*?), Lnx", text)
            cnr = re.search(r"CNR:([A-Z0-9_,]+)", text)
            nthr = re.search(r"NThr:(\d+)", text)
            out = dict(version=head.group(1) if head else None, branch=head.group(2) if head else None,
                       cnr=cnr.group(1) if cnr else None, threads=int(nthr.group(1)) if nthr else None)
    except Exception as e:                                  # never let the record break a run
        out = dict(error=repr(e)[:200])
    STATE["mkl"] = out
    return out


def fingerprint() -> dict:
    """Versions, the kernels and threads actually in use, the CPU and the pin: recorded in every row."""
    out = dict(python=platform.python_version(), cpu=cpu_model(), cpu_vendor=cpu_vendor(), avx512=has_avx512(),
               pin=STATE["pin"], pin_late=STATE["late"], hash_pinned=hash_pinned(),
               glibc="-".join(platform.libc_ver()))
    import numpy
    out["numpy"] = numpy.__version__
    for mod in ("scipy", "torch", "botorch", "gpytorch", "linear_operator"):
        try:
            out[mod] = __import__(mod).__version__
        except Exception:
            out[mod] = None
    try:
        import threadpoolctl
        out["blas"] = [dict(api=d.get("internal_api"), version=d.get("version"), arch=d.get("architecture"),
                            threads=d.get("num_threads")) for d in threadpoolctl.threadpool_info()]
    except Exception:
        out["blas"] = None
    try:
        import torch
        out["torch_cpu"] = torch.backends.cpu.get_cpu_capability()
        out["torch_threads"] = torch.get_num_threads()
    except Exception:
        pass
    out["numpy_simd"] = numpy_simd()
    keys = set(PINS["portable"]) | set(THREADS) | {"PYTHONHASHSEED", "NPY_ENABLE_CPU_FEATURES", "TWIN_PIN"}
    out["pin_env"] = {k: os.environ.get(k) for k in sorted(keys)}
    out["mkl"] = mkl_state() if STATE["pin"] == "portable" else None
    return out


def problems(fp: dict | None = None) -> list:
    """Why this process is not under the portable pin (empty if it is, as far as the set-up goes)."""
    fp = fp or fingerprint()
    out = []
    if fp["pin"] != "portable":
        out.append(f"the pin is {fp['pin']!r}, not 'portable'")
    if not fp.get("hash_pinned"):
        out.append("this interpreter hashes strings with a random key (start it with PYTHONHASHSEED=0)")
    if fp["pin_late"]:
        out.append("numpy, scipy or torch was imported before twin.repro.apply(), so the pins may not have applied")
    ns = fp.get("numpy_simd")
    if ns is None:
        out.append("numpy's enabled kernels can't be read")
    else:
        on = [k for k in ns["enabled"] if k != "X86_V3"]
        if on:
            out.append(f"numpy dispatches to {', '.join(on)} kernels (NPY_DISABLE_CPU_FEATURES did not take)")
    mk = fp.get("mkl")
    if mk is None or mk.get("error"):
        out.append("MKL's state inside torch can't be read")
    else:
        if mk.get("cnr") != "COMPATIBLE":
            out.append(f"MKL's CNR state is {mk.get('cnr')!r}, not 'COMPATIBLE'")
        if mk.get("threads") not in (1, None):
            out.append(f"MKL runs {mk['threads']} threads, not 1")
    pe = fp.get("pin_env") or {}
    for k, v in PINS["portable"].items():
        if pe.get(k) != v:
            out.append(f"{k} is {pe.get(k)!r}, not {v!r}")
    for d in fp.get("blas") or []:
        if d["api"] == "openblas" and d["arch"] != "Haswell":
            out.append(f"OpenBLAS runs its {d['arch']} kernels, not Haswell")
        if d["api"] in ("openblas", "mkl", "openmp") and d["threads"] not in (1, None):
            out.append(f"{d['api']} runs {d['threads']} threads, not 1")
    if fp.get("torch_cpu") not in (None, "AVX2"):
        out.append(f"torch dispatches its {fp['torch_cpu']} kernels, not AVX2")
    if fp.get("torch_threads") not in (None, 1):
        out.append(f"torch runs {fp['torch_threads']} threads, not 1")
    return out


# --------------------------------------------------------------------------------------------- provenance helpers
def _git(*args, cwd=ROOT) -> str:
    try:
        return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, timeout=30).stdout.rstrip()
    except Exception:
        return ""


# Code a row depends on: the twin, and the campaign run's virtual lab and engine that twin.recipe and the campaign70
# engine import. Outputs, documentation, tests and the CI and ORC tooling are not part of it, so committing rows, a
# plan or a brief leaves the code tree unchanged. A plan is made for one code tree; a slice refuses to run on another
# (twin/ci/twin_slices.py check-tree).
CODE_PATHS = ("twin", "simulation/campaign")
NOT_CODE = ("twin/out/", "twin/ci/", "twin/orc/", "twin/tests/", "twin/report/", "simulation/campaign/out/",
            # tools that read rows but never make them (figures, sizing, the decision-cost benchmark)
            "twin/figures/", "twin/econ_out/", "twin/sizing.py", "twin/bench_figures.py", "twin/decision_cost.py")


def is_code(path: str) -> bool:
    return not (path.startswith(NOT_CODE) or path.endswith((".md", ".png", ".svg", ".gif", ".mp4"))
                or "__pycache__" in path)


def code_tree(rev: str = "HEAD", cwd=ROOT) -> str | None:
    """One hash for the code a row depends on at ``rev``: sha256 of ``git ls-tree -r`` over the code paths (mode,
    blob hash and path of every code file), first 16 hex digits. Equal for two commits whose code is identical."""
    ls = _git("ls-tree", "-r", rev, "--", *CODE_PATHS, cwd=cwd)
    keep = [l for l in ls.splitlines() if "\t" in l and is_code(l.split("\t", 1)[1])]
    if not keep:
        return None
    return hashlib.sha256("\n".join(keep).encode()).hexdigest()[:16]


def code() -> dict:
    """The commit, the code tree at that commit, and whether any code file differed from the commit when the row
    was made (``dirty``: then the code tree does not describe the row's code)."""
    c = _git("rev-parse", "HEAD")
    st = _git("status", "--porcelain", "--", *CODE_PATHS)
    dirty = [l[3:].strip() for l in st.splitlines() if l.strip()]
    dirty = [p for p in dirty if is_code(p)]
    return dict(commit=c or None, code_tree=code_tree(), dirty=bool(dirty), dirty_files=dirty[:20])


def env_lock() -> dict:
    """pip freeze, the Python build and the CPU: the environment lock CLAUDE.md's ORC rules ask for."""
    try:
        freeze = subprocess.run([sys.executable, "-m", "pip", "freeze", "--all"], capture_output=True, text=True,
                                timeout=120).stdout
    except Exception as e:
        freeze = f"# pip freeze failed: {e!r}\n"
    head = (f"# python {platform.python_version()} ({sys.executable.rsplit('/', 1)[-1]}), {platform.platform()}\n"
            f"# cpu {cpu_model()}\n# pin {pin_name()}\n")
    text = head + freeze
    return dict(text=text, sha256=hashlib.sha256(freeze.encode()).hexdigest())


# --------------------------------------------------------------------------------------------------- the row rerun
VOLATILE = ("timing", "env", "code", "provenance", "made_utc", "host", "row_sha256", "versions")


# Fields inside a row that differ between identical reruns or only label the code and environment (the row's
# ``code`` and ``env`` hold those): child 1's facility summary times itself and its seed record carries the commit
# and the policy object's repr (rows made before the bench moved them out); every seed record carries the
# INTERFACES version and package versions.
NESTED_VOLATILE = (("result", "wall_s"), ("seeds", "facility", "commit"), ("seeds", "facility", "policy"),
                   ("seeds", "facility", "interfaces"), ("seeds", "facility", "numpy"), ("seeds", "facility", "simpy"),
                   ("seeds", "facility", "python"), ("seeds", "interfaces"), ("seeds", "versions"),
                   ("seeds", "numpy"), ("seeds", "python"), ("seeds", "torch"), ("seeds", "botorch"))


def _drop(d: dict, path: tuple) -> dict:
    if not isinstance(d, dict) or path[0] not in d:
        return d
    if len(path) == 1:
        return {k: v for k, v in d.items() if k != path[0]}
    return dict(d, **{path[0]: _drop(d[path[0]], path[1:])})


def stable(row: dict) -> dict:
    """A row without the fields that differ between identical reruns (timing, provenance, the machine)."""
    out = {k: v for k, v in row.items() if k not in VOLATILE}
    for path in NESTED_VOLATILE:
        out = _drop(out, path)
    return out


def row_hash(row: dict) -> str:
    return hashlib.sha256(json.dumps(stable(row), sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def first_diff(a, b, path="") -> tuple | None:
    """The first place two JSON values differ: (path, a's value, b's value), or None."""
    if type(a) is not type(b) and not (isinstance(a, (int, float)) and isinstance(b, (int, float))):
        return (path, a, b)
    if isinstance(a, dict):
        for k in sorted(set(a) | set(b)):
            if k not in a or k not in b:
                return (f"{path}.{k}", a.get(k, "<missing>"), b.get(k, "<missing>"))
            d = first_diff(a[k], b[k], f"{path}.{k}")
            if d:
                return d
        return None
    if isinstance(a, list):
        if len(a) != len(b):
            return (f"{path}[len]", len(a), len(b))
        for i, (x, y) in enumerate(zip(a, b)):
            d = first_diff(x, y, f"{path}[{i}]")
            if d:
                return d
        return None
    return None if a == b else (path, a, b)


def row(run_id: str, rows: str | None = None) -> dict:
    """Rerun one committed row for its whole horizon and compare it, the volatile fields aside, bit for bit."""
    from twin import bench as B
    ref = B.find_row(run_id, rows)
    if ref is None:
        raise SystemExit(f"no committed row {run_id}")
    got = B.simulate(ref["cfg"])
    got = json.loads(json.dumps(got))
    d = first_diff(stable(got), stable(ref))
    return dict(run_id=run_id, identical=d is None, ref_sha256=row_hash(ref), got_sha256=row_hash(got),
                first_diff=None if d is None else [d[0], str(d[1])[:120], str(d[2])[:120]],
                ref_pin=(ref.get("env") or {}).get("pin"), ref_cpu=(ref.get("env") or {}).get("cpu"),
                got_cpu=cpu_model(), torch_rng_used=got.get("torch_rng_used"),
                secs=(got.get("timing") or {}).get("total_s"))


def main(argv) -> int:
    from twin import repro as R              # the package's module (python -m runs this file as __main__ too)
    R.reexec_pinned("twin.repro")
    R.apply()
    if not argv or argv[0] == "env":
        fp = R.fingerprint()
        print(json.dumps(dict(fp, problems=R.problems(fp), code=R.code()), indent=1))
        return 0
    if argv[0] == "lock":
        lk = R.env_lock()
        if len(argv) > 1:
            Path(argv[1]).write_text(lk["text"])
        print(json.dumps(dict(sha256=lk["sha256"], lines=lk["text"].count("\n"))))
        return 0
    if argv[0] == "row":
        why = R.problems()
        if why:
            print("this process is not under the portable pin:\n  " + "\n  ".join(why))
            return 2
        r = R.row(argv[1], argv[2] if len(argv) > 2 else None)
        print(json.dumps(r))
        return 0 if r["identical"] else 1
    raise SystemExit(__doc__)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
