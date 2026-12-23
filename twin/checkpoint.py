"""Checkpoints for the twin's long rows: a row stops at a Slurm limit and carries on in the next job, bit for bit.

    TWIN_CKPT_DIR=<folder> python -m twin.bench ids <run ids> ...     # every row checkpoints into <folder>/<run id>/
    python -m twin.checkpoint show <folder>/<run id>                  # what a row's checkpoints hold (no unpickling)

Why (issue 72, 2026-12-23): an exact-GP UCB one-year row needs far more than m12's 72 h job limit, and a row wrote
nothing until it ended. With this, a row saves its state on an interval and when Slurm warns, stops cleanly, and the
next job resumes it; twin/orc/orc.sh chains the jobs.

How. The facility is a SimPy simulation whose processes are Python generators, which cannot be pickled. But the
lab is cheap and deterministic once the policy's answers are fixed (a simulated year of the lab costs about a
CPU-minute; the decisions cost hours). So a checkpoint holds:

- the **journal**: every call the facility made to the policy (``propose``, ``catalyst_lots``, ``observe``), in
  order, each with a digest of what the lab passed in and the policy's pickled answer;
- the **lab's state**, as a digest per call: the history (a running hash of every entry), the budget, the simulated
  time and the states of every one of the facility's random streams;
- the **policy's state** after the last call (its ``__dict__``, pickled): the data it has synced, its fitted GP with
  the hyperparameters (and the warm starts and refit counters), its plan, decision counter and seed log, and its
  SeedRecord with every stream's generator. The GP's prediction caches are left out; the model rebuilds them, with
  the same numbers, when it next predicts (the caches depend on the data and hyperparameters only);
- the states of Python's, numpy's legacy and torch's global generators;
- the timing log (cumulative CPU and wall seconds at every decision) and each job's segment.

To resume, the row starts again from day 0 with the same seeds. The journal answers the facility's calls, and each
call's digest must match the recorded one (a lab that re-simulates differently stops the row with ``Mismatch``).
After the last journaled call the policy's state and the global generators are restored and the policy decides
again. Nothing the row computes depends on where it stopped: tests/test_checkpoint.py checks rows stopped and resumed
at several points, and killed hard between checkpoints, against the uninterrupted row, bit for bit.

Files, in ``<TWIN_CKPT_DIR>/<run id>/``: ``ckpt.bin`` (the latest) and ``ckpt.prev.bin`` (the one before it),
each one file written to a temporary name, flushed and renamed (atomic); a header line of JSON (the row, the code,
the plan, the CPU, the call count, the simulated day, the payload's sha256) and the zlib-compressed pickle. A
checkpoint is never resumed on another code tree (the code files' contents), plan (``TWIN_PLAN_ID``), CPU model,
pin or library version: rows replay on the CPU model that made them (twin/orc/BRIEF.md), and a resumed row is only
the uninterrupted row if every call in it ran on that CPU. Every checkpoint written is also kept, as
``keep/call<N>.bin``, a hard link to the same file (``TWIN_CKPT_KEEP=last`` keeps only the two rolling files):
CLAUDE.md's ORC provenance rules keep restart and checkpoint files, and any of them resumes the same row.

When it saves: after a live call once ``TWIN_CKPT_EVERY_S`` seconds (default 1800) have passed since the last save;
and before a live call when the row must stop: Slurm's warning (SIGUSR1, or SIGTERM), the file ``TWIN_STOP_FILE``
exists, or the next decision would not finish before ``TWIN_DEADLINE`` (epoch seconds; the guess is 1.5 times the
longest of the last eight decisions, plus ``TWIN_CKPT_MARGIN_S``, default 120 s). A row that stops raises ``Stop``
(a BaseException, so nothing in the lab catches it); twin.bench records it as suspended, writes no row and exits 3.

Pickles execute code when loaded: load only checkpoints this code wrote (they stay on ORC and in the lab's archive).
"""
from __future__ import annotations

import contextlib
import hashlib
import io
import json
import os
import pickle
import random
import signal
import struct
import sys
import time
import zlib
from collections import deque
from datetime import datetime, timezone
from pathlib import Path

FORMAT = "twin-checkpoint-1"
MAGIC = b"TWINCKPT1\n"
CUR, PREV = "ckpt.bin", "ckpt.prev.bin"
WRAPPED = ("propose", "catalyst_lots", "observe")     # the facility's only calls into a policy (twin/facility.py)
# what must match for a resume: the environment fields of a row (twin/bench.py _env_short)
ENV_KEYS = ("python", "cpu", "cpu_vendor", "pin", "hash_pinned", "numpy", "scipy", "torch", "botorch", "gpytorch",
            "torch_cpu", "glibc", "numpy_simd", "blas")


class Stop(BaseException):
    """The row stopped at a call boundary after saving a checkpoint (``info``: run id, call count, day, file).
    A BaseException, so no ``except Exception`` in the lab or the policy catches it; SimPy re-raises it from
    ``env.run`` (it rebuilds the exception from its args, so ``info`` is the only arg)."""

    def __init__(self, info=None):
        super().__init__(info)
        self.info = info


class Mismatch(RuntimeError):
    """A checkpoint that belongs to other code, another plan, another CPU model or another row, or a lab that
    re-simulated differently from the journal: the row is not resumed."""


# ------------------------------------------------------------------------------------------------- settings
class Settings:
    def __init__(self, root=None, every_s=1800.0, deadline=None, margin_s=120.0, stop_file=None, plan=None,
                 stop_after_calls=None, every_calls=None, keep="all"):
        self.root = Path(root) if root else None
        # "all": every checkpoint written is also kept, as keep/call<N>.bin (a hard link: no second copy on disk),
        # which CLAUDE.md's ORC provenance rules ask for; "last": only ckpt.bin and ckpt.prev.bin
        self.keep = keep if keep in ("all", "last") else "all"
        self.every_s = float(every_s)
        self.deadline = float(deadline) if deadline else None
        self.margin_s = float(margin_s)
        self.stop_file = Path(stop_file) if stop_file else None
        self.plan = plan or None
        # for tests: stop (with a checkpoint) once this many calls have been made, and save every this many calls
        self.stop_after_calls = int(stop_after_calls) if stop_after_calls else None
        self.every_calls = int(every_calls) if every_calls else None

    @classmethod
    def from_env(cls):
        e = os.environ
        return cls(root=e.get("TWIN_CKPT_DIR"), every_s=e.get("TWIN_CKPT_EVERY_S", 1800.0),
                   deadline=e.get("TWIN_DEADLINE"), margin_s=e.get("TWIN_CKPT_MARGIN_S", 120.0),
                   stop_file=e.get("TWIN_STOP_FILE"), plan=e.get("TWIN_PLAN_ID"),
                   stop_after_calls=e.get("TWIN_CKPT_STOP_AFTER_CALLS"), every_calls=e.get("TWIN_CKPT_EVERY_CALLS"),
                   keep=e.get("TWIN_CKPT_KEEP", "all"))


# --------------------------------------------------------------------------------------------- identity
def code_sha(root: Path | None = None) -> str:
    """sha256 of the code a row runs, as it is in the working tree: every code file of twin.repro's CODE_PATHS
    (tracked or not, ``is_code``), path and content. Stricter than the code tree: it also catches edits not yet
    committed."""
    from twin import repro as R
    root = Path(root or R.ROOT)
    out = R._git("ls-files", "-co", "--exclude-standard", "--", *R.CODE_PATHS, cwd=root)
    h = hashlib.sha256()
    for p in sorted(set(out.splitlines())):
        if not p or not R.is_code(p):
            continue
        f = root / p
        if f.is_file():
            h.update(p.encode() + b"\0" + hashlib.sha256(f.read_bytes()).digest())
    return h.hexdigest()


def row_meta(run_id: str, cfg: dict, settings: Settings) -> dict:
    """What a checkpoint must share with the process that resumes it."""
    from twin import bench as B
    from twin import repro as R
    env = B._env_short()
    return dict(run_id=run_id, cfg=dict(cfg), code_tree=R.code_tree(), code_sha=code_sha(), plan=settings.plan,
                cpu=R.cpu_model(), env={k: env.get(k) for k in ENV_KEYS})


def differences(saved: dict, now: dict) -> list:
    out = []
    for k in ("run_id", "cfg", "code_sha", "code_tree", "plan", "cpu"):
        if saved.get(k) != now.get(k):
            out.append(f"{k}: checkpoint {saved.get(k)!r}, this process {now.get(k)!r}")
    for k in ENV_KEYS:
        a, b = (saved.get("env") or {}).get(k), (now.get("env") or {}).get(k)
        if a != b:
            out.append(f"env.{k}: checkpoint {a!r}, this process {b!r}")
    return out


# ------------------------------------------------------------------------------------------------- files
def _header_of(path: Path) -> dict | None:
    try:
        with open(path, "rb") as fh:
            if fh.read(len(MAGIC)) != MAGIC:
                return None
            return json.loads(fh.readline())
    except (OSError, ValueError):
        return None


def read(path: Path, verify: bool = True) -> tuple[dict, bytes] | None:
    """(header, payload bytes) of a checkpoint file, or None if it is missing, truncated or corrupt."""
    try:
        data = Path(path).read_bytes()
    except OSError:
        return None
    if not data.startswith(MAGIC):
        return None
    nl = data.find(b"\n", len(MAGIC))
    if nl < 0:
        return None
    try:
        head = json.loads(data[len(MAGIC):nl])
    except ValueError:
        return None
    body = data[nl + 1:]
    if len(body) != head.get("payload_bytes") or (verify and hashlib.sha256(body).hexdigest() != head.get("sha256")):
        return None
    return head, body


def candidates(d: Path) -> list:
    """The row folder's checkpoint files, newest call count first: the latest, any complete temporary file (a kill
    between the two renames of a save), and the previous one."""
    files = [d / CUR, d / PREV] + sorted(d.glob(".ckpt.*.tmp"))
    out = []
    for f in files:
        h = _header_of(f) if f.exists() else None
        if h is not None:
            out.append((int(h.get("n_calls", -1)), f, h))
    return [f for _, f, _ in sorted(out, key=lambda x: -x[0])]


def load_latest(d: Path) -> tuple[Path, dict, dict] | None:
    """The newest valid checkpoint in a row folder: (file, header, payload), or None."""
    for f in candidates(d):
        r = read(f)
        if r is None:
            continue
        head, body = r
        return f, head, pickle.loads(zlib.decompress(body))
    return None


def _write_atomic(d: Path, head: dict, body: bytes) -> Path:
    """Write ``ckpt.bin`` atomically and keep the one it replaces as ``ckpt.prev.bin``."""
    d.mkdir(parents=True, exist_ok=True)
    head = dict(head, payload_bytes=len(body), sha256=hashlib.sha256(body).hexdigest())
    tmp = d / f".ckpt.{os.getpid()}.tmp"
    with open(tmp, "wb") as fh:
        fh.write(MAGIC + json.dumps(head, sort_keys=True).encode() + b"\n" + body)
        fh.flush()
        os.fsync(fh.fileno())
    cur = d / CUR
    if cur.exists():
        os.replace(cur, d / PREV)
    os.replace(tmp, cur)
    try:
        fd = os.open(d, os.O_RDONLY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)
    except OSError:
        pass
    return cur


@contextlib.contextmanager
def bound(journal):
    """While a row runs, bind ``journal`` (or nothing, if None) to the facility it runs: ``Facility.run`` is wrapped for
    the duration, so the journal reads the lab's clock and random streams into each call's digest. A hook argument
    in twin.campaign.run_one would do the same, but campaign.py is an input of three committed outputs (twin/out's
    battery, records and throughput manifests), and this leaves it as it was."""
    if journal is None:
        yield
        return
    from twin import facility as F
    orig = F.Facility.run

    def run(self, *a, **k):
        journal.bind_lab(self)
        return orig(self, *a, **k)
    F.Facility.run = run
    try:
        yield
    finally:
        F.Facility.run = orig


# --------------------------------------------------------------------------------------- pickling the policy
class _NoCachePickler(pickle.Pickler):
    """Pickles a policy's state without the GPyTorch models' prediction caches (the n-by-n training covariance, its
    Cholesky factor and their products, up to several hundred MB at 4,000 conditioned points): the model rebuilds
    them from its data and hyperparameters when it next predicts, with the same numbers (twin.surrogates.release;
    no random draw is involved). The live model keeps its caches: only the pickled copy leaves them out."""

    def reducer_override(self, obj):
        ps = getattr(obj, "__dict__", {}).get("prediction_strategy") if hasattr(obj, "__dict__") else None
        if ps is None:
            return NotImplemented
        try:
            import gpytorch
        except ImportError:
            return NotImplemented
        if not isinstance(obj, gpytorch.models.ExactGP):
            return NotImplemented
        rv = obj.__reduce_ex__(pickle.HIGHEST_PROTOCOL)
        if not isinstance(rv, tuple) or len(rv) < 3 or not isinstance(rv[2], dict):
            return NotImplemented
        state = dict(rv[2])
        state["prediction_strategy"] = None
        return (rv[0], rv[1], state) + tuple(rv[3:])


def dumps_state(obj) -> bytes:
    buf = io.BytesIO()
    _NoCachePickler(buf, protocol=pickle.HIGHEST_PROTOCOL).dump(obj)
    return buf.getvalue()


def global_rngs() -> dict:
    out = dict(python=random.getstate())
    import numpy as np
    out["numpy"] = np.random.get_state()
    try:
        import torch
        out["torch"] = torch.get_rng_state().clone()
    except ImportError:
        pass
    return out


def set_global_rngs(st: dict) -> None:
    random.setstate(st["python"])
    import numpy as np
    np.random.set_state(st["numpy"])
    if "torch" in st:
        import torch
        torch.set_rng_state(st["torch"])


# ------------------------------------------------------------------------------------------------- signals
_STOP = {"why": None}


def _on_signal(signum, _frame):
    _STOP["why"] = f"signal {signal.Signals(signum).name}"


def install_signals() -> None:
    """SIGUSR1 (Slurm's warning, ``--signal=USR1@...``) and SIGTERM (the limit or a preemption): stop at the next call
    boundary with a checkpoint. Main thread only (a pool worker runs its task there)."""
    for s in (signal.SIGUSR1, signal.SIGTERM):
        try:
            signal.signal(s, _on_signal)
        except (ValueError, OSError):
            pass


# ------------------------------------------------------------------------------------------------- digests
def feed(h, o) -> None:
    """Feed a value to a hash by value, the same way whatever objects hold it: pickle's bytes depend on which objects
    are shared (an unpickled string is not the interned literal it was), so equal lab states could hash apart.
    Floats by their bits, arrays by dtype, shape and bytes, dicts in their (deterministic) insertion order."""
    import numpy as np
    t = type(o)
    if o is None:
        h.update(b"N")
    elif t is bool or t is np.bool_:
        h.update(b"T" if o else b"F")
    elif isinstance(o, (int, np.integer)) and not isinstance(o, bool):
        h.update(b"I" + t.__name__.encode() + b":" + str(int(o)).encode() + b";")
    elif isinstance(o, (float, np.floating)):
        h.update(b"R" + t.__name__.encode() + b":" + struct.pack("<d", float(o)))
    elif isinstance(o, str):
        b = o.encode("utf-8", "surrogatepass")
        h.update(b"S" + str(len(b)).encode() + b":" + b)
    elif isinstance(o, (bytes, bytearray)):
        h.update(b"Y" + str(len(o)).encode() + b":" + bytes(o))
    elif isinstance(o, np.ndarray):
        h.update(b"A" + o.dtype.str.encode() + str(o.shape).encode())
        if o.dtype.hasobject:
            for v in o.ravel():
                feed(h, v)
        else:
            h.update(np.ascontiguousarray(o).tobytes())
    elif isinstance(o, dict):
        h.update(b"D" + str(len(o)).encode() + b":")
        for k, v in o.items():
            feed(h, k)
            feed(h, v)
    elif isinstance(o, (list, tuple, deque)):
        h.update((b"L" if isinstance(o, list) else b"U") + str(len(o)).encode() + b":")
        for v in o:
            feed(h, v)
    elif isinstance(o, (set, frozenset)):
        hs = []
        for v in o:
            hv = hashlib.sha256()
            feed(hv, v)
            hs.append(hv.digest())
        h.update(b"E" + b"".join(sorted(hs)))
    elif hasattr(o, "bit_generator"):                    # a numpy Generator: its state
        h.update(b"G")
        feed(h, o.bit_generator.state)
    elif hasattr(o, "isoformat"):                        # dates and times
        h.update(b"t" + o.isoformat().encode())
    else:                                                # anything else: its pickle (identity-sensitive, but rare)
        h.update(b"P" + t.__name__.encode() + pickle.dumps(o, protocol=pickle.HIGHEST_PROTOCOL))


# ------------------------------------------------------------------------------------------------- the journal
class Journal:
    """Wraps a policy instance in place: the facility's calls into it go through the journal, which records them
    (live) or answers them from a checkpoint (replay), restores the policy after the last journaled call, saves
    checkpoints and stops the row when it must. The policy object keeps its identity (the facility holds it)."""

    def __init__(self, pol, run_id: str, cfg: dict, settings: Settings, log=None):
        self.pol, self.run_id, self.cfg, self.s = pol, run_id, dict(cfg), settings
        self.dir = settings.root / run_id
        self.meta = row_meta(run_id, cfg, settings)
        self.log = log or (lambda *a: print(*a, file=sys.stderr, flush=True))
        self.lab = None
        self.calls = []              # [(name, digest, answer pickle)] from day 0
        self.replay = []
        self.i = 0                   # calls made so far (replayed and live)
        self.state = None            # the restored policy's state and the global generators, until the switch
        self.tlog = []               # (day, results, wall s, CPU s) at every propose, cumulative over the chain
        self.segments = []           # earlier jobs' segments
        self.recent = deque(maxlen=8)  # CPU seconds of the last decisions (calls that took over a second)
        self.w_prior = self.c_prior = 0.0
        self.w0, self.c0 = time.time(), time.process_time()
        self.replay_cpu_s = None
        self.resumed_from = None
        self.last_save = time.time()
        self.saved_at_call = 0
        self.n_saves = 0
        self.save_s = []             # seconds each save took
        self.stopping = None
        self.day = 0.0
        self._hist_n = 0
        self._hist_h = hashlib.sha256()
        found = load_latest(self.dir) if self.dir.exists() else None
        if found is not None:
            self._load(*found)
        self._install()
        install_signals()

    # ---- the wrappers
    def _install(self):
        pol = self.pol
        self.inner = {}
        for name in WRAPPED:
            f = getattr(pol, name, None)
            if f is None:
                continue
            self.inner[name] = f
            setattr(pol, name, self._wrap(name))

    def _wrap(self, name):
        def call(*args, **kwargs):
            return self._call(name, args, kwargs)
        call.__name__ = name
        return call

    def bind_lab(self, facility):
        """The facility (bound(), as the row starts), so each call's digest covers its random streams and clock."""
        self.lab = facility

    # ---- digests
    def _history_hash(self, history) -> str:
        for e in history[self._hist_n:]:
            feed(self._hist_h, e)
        self._hist_n = len(history)
        return self._hist_h.hexdigest()

    def _digest(self, name, args, kwargs) -> str:
        """What the lab passes in, and the lab's own clock and random streams, as one hash: the history by a running
        hash of its entries (each fed once, when first seen), the other arguments by value."""
        h = hashlib.sha256(name.encode())
        if name in ("propose", "catalyst_lots") and args:
            h.update(f"{len(args[0])}:{self._history_hash(args[0])}".encode())
            rest = args[1:]
        else:
            rest = args
        feed(h, (rest, sorted(kwargs.items())))
        if self.lab is not None:
            feed(h, (float(self.lab.env.now), sorted((k, g.bit_generator.state) for k, g in self.lab.S.rngs.items())))
        return h.hexdigest()

    # ---- the call
    def _call(self, name, args, kwargs):
        if self.stopping is not None:
            raise Stop(self.stopping)
        dig = self._digest(name, args, kwargs)
        if self.i < len(self.replay):
            return self._replay_one(name, dig)
        if name == "propose" and len(args) > 1 and isinstance(args[1], dict):
            self.day = float(args[1].get("t_now_h", 0.0)) / 24.0
        why = self._must_stop()
        if why:
            self._stop(why)
        c0 = time.process_time()
        out = self.inner[name](*args, **kwargs)
        dc = time.process_time() - c0
        self.calls.append((name, dig, pickle.dumps(out, protocol=pickle.HIGHEST_PROTOCOL)))
        self.i += 1
        if dc > 1.0:
            self.recent.append(dc)
        if name == "propose":
            hist = args[0] if args else []
            self.tlog.append((round(self.day, 3), len(hist), round(self.wall(), 3), round(self.cpu(), 3)))
        if self.s.stop_after_calls and self.i >= self.s.stop_after_calls:
            self.stopping = self._stop_info(f"stop after {self.i} calls (test)")
            self.save(self.stopping["why"])
            raise Stop(self.stopping)
        if (time.time() - self.last_save >= self.s.every_s
                or (self.s.every_calls and self.i - self.saved_at_call >= self.s.every_calls)):
            self.save("interval")
        return out

    def _replay_one(self, name, dig):
        rname, rdig, blob = self.replay[self.i]
        if rname != name or rdig != dig:
            raise Mismatch(f"{self.run_id}: the lab re-simulated differently from the journal at call {self.i} "
                           f"({name} {dig[:12]}, journal {rname} {rdig[:12]})")
        out = pickle.loads(blob)
        self.calls.append(self.replay[self.i])
        self.i += 1
        if self.i == len(self.replay):
            self._switch()
        return out

    def _switch(self):
        """After the last journaled call: the policy's state and the global generators as they were then."""
        pol_state, rngs = pickle.loads(self.state)
        keep = {k: v for k, v in self.pol.__dict__.items() if k in WRAPPED}
        self.pol.__dict__.clear()
        self.pol.__dict__.update(pol_state)
        self.pol.__dict__.update(keep)
        set_global_rngs(rngs)
        self.state = None
        self.replay = []
        self.replay_cpu_s = round(time.process_time() - self.c0, 3)
        self.last_save = time.time()
        self.log(f"{self.run_id}: resumed at call {self.i} (day {self.day:.2f}) after re-simulating the lab in "
                 f"{self.replay_cpu_s:.1f} CPU-s")

    # ---- stopping
    def _must_stop(self) -> str | None:
        if _STOP["why"]:
            return _STOP["why"]
        if self.s.stop_file is not None and self.s.stop_file.exists():
            return f"stop file {self.s.stop_file.name}"
        if self.s.deadline is not None:
            nxt = 1.5 * max(self.recent, default=60.0) + self.s.margin_s
            if time.time() + nxt > self.s.deadline:
                return f"deadline (next decision may take {nxt:.0f} s)"
        return None

    def _stop_info(self, why) -> dict:
        return dict(run_id=self.run_id, why=why, n_calls=self.i, day=round(self.day, 4),
                    checkpoint=str(self.dir / CUR), cpu_s=round(self.cpu(), 1))

    def _stop(self, why):
        self.stopping = self._stop_info(why)
        if self.i > self.saved_at_call:
            self.save(why)
        else:
            self.log(f"{self.run_id}: stopping ({why}); nothing new since the checkpoint at call {self.i}")
        raise Stop(self.stopping)

    # ---- timing
    def wall(self) -> float:
        return self.w_prior + time.time() - self.w0

    def cpu(self) -> float:
        return self.c_prior + time.process_time() - self.c0

    def segment(self, end: str | None = None) -> dict:
        import resource
        return dict(job=os.environ.get("SLURM_JOB_ID"), task=os.environ.get("SLURM_ARRAY_TASK_ID"),
                    restart=os.environ.get("SLURM_RESTART_COUNT"),
                    resumed_from_call=self.resumed_from, replay_cpu_s=self.replay_cpu_s,
                    calls=self.i, day=round(self.day, 4), cpu_s=round(time.process_time() - self.c0, 2),
                    wall_s=round(time.time() - self.w0, 2), saves=self.n_saves,
                    save_s=round(sum(self.save_s), 3),
                    maxrss_mb=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 1), end=end)

    # ---- saving and loading
    def save(self, why: str) -> Path:
        t0 = time.time()
        pol_state = {k: v for k, v in self.pol.__dict__.items() if k not in WRAPPED}
        state = dumps_state((pol_state, global_rngs()))
        payload = dict(format=FORMAT, meta=self.meta, n_calls=self.i, day=self.day, calls=self.calls, state=state,
                       tlog=self.tlog, segments=self.segments + [self.segment(end=why)],
                       cum_cpu_s=self.cpu(), cum_wall_s=self.wall(), recent=list(self.recent),
                       hist=(self._hist_n, self._hist_h.copy().hexdigest()))
        body = zlib.compress(pickle.dumps(payload, protocol=pickle.HIGHEST_PROTOCOL), 1)
        head = dict(format=FORMAT, run_id=self.run_id, cfg=self.cfg, n_calls=self.i, day=round(self.day, 4),
                    code_tree=self.meta["code_tree"], code_sha=self.meta["code_sha"], plan=self.meta["plan"],
                    cpu=self.meta["cpu"], why=why, cum_cpu_s=round(self.cpu(), 1),
                    written_utc=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                    job=os.environ.get("SLURM_JOB_ID"), segments=len(self.segments) + 1)
        p = _write_atomic(self.dir, head, body)
        if self.s.keep == "all":
            k = self.dir / "keep" / f"call{self.i:07d}.bin"
            k.parent.mkdir(exist_ok=True)
            if not k.exists():
                try:
                    os.link(p, k)          # the rolling files are replaced, never rewritten: the link stays as is
                except OSError:
                    k.write_bytes(p.read_bytes())
        dt = time.time() - t0
        self.save_s.append(dt)
        self.n_saves += 1
        self.saved_at_call = self.i
        self.last_save = time.time()
        self.log(f"{self.run_id}: checkpoint at call {self.i} (day {self.day:.2f}, {why}): "
                 f"{len(body) / 2 ** 20:.1f} MB in {dt:.2f} s")
        return p

    def _load(self, path: Path, head: dict, payload: dict):
        if payload.get("format") != FORMAT:
            raise Mismatch(f"{path}: format {payload.get('format')!r}, this code reads {FORMAT!r}")
        diff = differences(payload["meta"], self.meta)
        if diff:
            raise Mismatch(f"{self.run_id}: not resuming {path.name}: " + "; ".join(diff))
        self.replay = list(payload["calls"])
        self.state = payload["state"]
        self.tlog = list(payload["tlog"])
        self.segments = list(payload["segments"])
        self.recent = deque(payload.get("recent") or [], maxlen=8)
        self.c_prior, self.w_prior = float(payload["cum_cpu_s"]), float(payload["cum_wall_s"])
        self.day = float(payload["day"])
        self.resumed_from = int(payload["n_calls"])
        self.saved_at_call = int(payload["n_calls"])
        self.log(f"{self.run_id}: resuming from {path.name} (call {payload['n_calls']}, day {payload['day']:.2f}, "
                 f"{len(self.segments)} earlier segment(s))")
        if not self.replay:            # a checkpoint before any call: restore now
            self._switch()

    # ---- the end of a row
    def finish(self) -> dict:
        """The chain's timing for the row (twin.bench puts it under timing.checkpoints) and a DONE marker."""
        if self.replay and self.i < len(self.replay):
            raise Mismatch(f"{self.run_id}: the row ended after {self.i} calls, the journal has {len(self.replay)}")
        segs = self.segments + [self.segment(end="done")]
        out = dict(n_segments=len(segs), segments=segs, n_saves_this_segment=self.n_saves,
                   save_s_this_segment=round(sum(self.save_s), 3), n_calls=self.i,
                   cum_cpu_s=round(self.cpu(), 2), cum_wall_s=round(self.wall(), 2),
                   replay_cpu_s=sum(s.get("replay_cpu_s") or 0.0 for s in segs))
        try:
            self.dir.mkdir(parents=True, exist_ok=True)
            (self.dir / "DONE.json").write_text(json.dumps(dict(run_id=self.run_id, n_calls=self.i,
                                                                 cum_cpu_s=out["cum_cpu_s"],
                                                                 segments=len(segs)), indent=1) + "\n")
        except OSError:
            pass
        return out


def open_row(pol, run_id: str, cfg: dict, settings: Settings | None = None, log=None) -> Journal | None:
    """The row's journal if checkpoints are on (``TWIN_CKPT_DIR``), else None (the row runs exactly as before)."""
    s = settings or Settings.from_env()
    if s.root is None:
        return None
    return Journal(pol, run_id, cfg, s, log=log)


def progress(d: Path) -> dict | None:
    """A row folder's state without unpickling: the newest checkpoint's call count, day and CPU, or done."""
    d = Path(d)
    if (d / "DONE.json").exists():
        out = json.loads((d / "DONE.json").read_text())
        return dict(out, done=True)
    for f in candidates(d):
        h = _header_of(f)
        if h is not None:
            return dict(run_id=h.get("run_id"), n_calls=h.get("n_calls"), day=h.get("day"),
                        cum_cpu_s=h.get("cum_cpu_s"), file=f.name, done=False, written_utc=h.get("written_utc"))
    return None


def main(argv) -> int:
    if len(argv) >= 2 and argv[0] == "show":
        for d in argv[1:]:
            d = Path(d)
            rows = [d] if (d / CUR).exists() or (d / "DONE.json").exists() else sorted(p for p in d.iterdir()
                                                                                         if p.is_dir())
            for r in rows:
                print(json.dumps(dict(folder=r.name, **(progress(r) or {}))))
        return 0
    if len(argv) >= 2 and argv[0] == "progress":         # one line per row folder: run id, day, calls, done
        for d in argv[1:]:
            p = progress(Path(d)) or {}
            print(f"{Path(d).name}\t{p.get('day', '')}\t{p.get('n_calls', '')}\t{int(bool(p.get('done')))}")
        return 0
    print(__doc__.split("\n\n")[0])
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
