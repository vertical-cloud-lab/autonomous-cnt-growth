"""Checkpoints of the twin's rows (twin/checkpoint.py, issue 72, 2026-12-23).

    python -m pytest twin/tests/test_checkpoint.py -q              # all, about 5 minutes on the runner
    python -m pytest twin/tests/test_checkpoint.py -q -m "not slow"  # the quick ones, about 30 seconds

Every row here runs in a fresh interpreter under the portable pin, as a job of a chain on ORC does. The slow tests
use an exact-GP row (qNIPV with child 4's daily plan, seed 0, to day 103: the cell is ready near day 99, and the GP is
fitted six times by day 103) and check, bit for bit by row hash, that the row is the uninterrupted row when it is:

  - stopped at several calls and resumed each time (each stop writes a checkpoint, each resume re-simulates the lab
    from the journal and restores the policy);
  - killed hard (SIGKILL) at an arbitrary moment between interval checkpoints, then resumed from the latest one;
  - stopped by Slurm's warning signal (SIGUSR1) at the next call boundary, then resumed.

The quick ones check the same on a cheap arm (Sobol), that checkpoints on but never stopping changes nothing, that a
checkpoint is refused on another plan, CPU model or code, that saves are atomic and keep the previous checkpoint, and
that a GP's prediction caches are left out of the pickle and rebuilt with the same numbers.
"""
from __future__ import annotations

import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from twin import repro as R  # noqa: E402

R.apply()

import numpy as np  # noqa: E402
import pytest  # noqa: E402

from twin import checkpoint as CK  # noqa: E402

GP = ("proposed+qnipv-w24", 0, 103.0)        # exact GP, daily plan: six fits by day 103
CHEAP = ("proposed+sobol", 1, 104.0)

CODE = """
import json, sys
from twin import bench as B, checkpoint as CK, repro as R
c = B.cfg("twin", sys.argv[1], int(sys.argv[2]), float(sys.argv[3]) / 365.25)
try:
    r = json.loads(json.dumps(B.simulate(c)))
except CK.Stop as e:
    print(json.dumps(dict(suspended=e.info)))
    sys.exit(3)
t = r["timing"]
print(json.dumps(dict(row_sha256=R.row_hash(r), n_fits=t["n_fits"], cpu_s=t["cpu_s"],
                      checkpoints=t.get("checkpoints"))))
"""


def _env(**extra) -> dict:
    env = {k: v for k, v in os.environ.items()
           if not k.startswith(("MKL_", "OPENBLAS_", "NPY_", "OMP_", "TWIN_CKPT", "TWIN_DEADLINE", "TWIN_STOP",
                                "TWIN_PLAN"))}
    env.update(R.pin_env("portable"), PYTHONPATH=str(ROOT))
    env.update({k: str(v) for k, v in extra.items() if v is not None})
    return env


def _cmd(row):
    arm, seed, days = row
    return [sys.executable, "-c", CODE, arm, str(seed), str(days)]


def run(row, **extra) -> tuple[int, dict]:
    p = subprocess.run(_cmd(row), capture_output=True, text=True, env=_env(**extra), cwd=ROOT)
    lines = [ln for ln in p.stdout.strip().splitlines() if ln.startswith("{")]
    if not lines:
        raise AssertionError(f"exit {p.returncode}: {p.stderr[-2000:]}")
    return p.returncode, json.loads(lines[-1])


def rid(row) -> str:
    from twin import bench as B
    return B.run_id(B.cfg("twin", row[0], row[1], row[2] / 365.25))


@pytest.fixture(scope="module")
def gp_plain():
    rc, out = run(GP)
    assert rc == 0 and out["n_fits"] > 0, out
    return out["row_sha256"]


@pytest.fixture(scope="module")
def cheap_plain():
    rc, out = run(CHEAP)
    assert rc == 0, out
    return out["row_sha256"]


# --------------------------------------------------------------------------------------------- quick tests
def test_checkpoints_on_but_never_stopping_change_nothing(tmp_path, cheap_plain):
    rc, out = run(CHEAP, TWIN_CKPT_DIR=tmp_path, TWIN_CKPT_EVERY_CALLS=50)
    assert rc == 0 and out["row_sha256"] == cheap_plain
    ck = out["checkpoints"]
    assert ck["n_segments"] == 1 and ck["n_saves_this_segment"] >= 2
    assert (tmp_path / rid(CHEAP) / CK.CUR).exists() and (tmp_path / rid(CHEAP) / CK.PREV).exists()
    assert (tmp_path / rid(CHEAP) / "DONE.json").exists()


def test_a_cheap_row_stopped_twice_is_the_uninterrupted_row(tmp_path, cheap_plain):
    for n in (120, 260):
        rc, out = run(CHEAP, TWIN_CKPT_DIR=tmp_path, TWIN_CKPT_STOP_AFTER_CALLS=n)
        assert rc == 3 and out["suspended"]["n_calls"] == n, out
    rc, out = run(CHEAP, TWIN_CKPT_DIR=tmp_path)
    assert rc == 0 and out["row_sha256"] == cheap_plain
    assert out["checkpoints"]["n_segments"] == 3


def test_a_checkpoint_is_refused_on_another_plan_cpu_or_code(tmp_path):
    rc, out = run(CHEAP, TWIN_CKPT_DIR=tmp_path, TWIN_CKPT_STOP_AFTER_CALLS=80, TWIN_PLAN_ID="plan-A")
    assert rc == 3, out
    p = subprocess.run(_cmd(CHEAP), capture_output=True, text=True, cwd=ROOT,
                       env=_env(TWIN_CKPT_DIR=tmp_path, TWIN_PLAN_ID="plan-B"))
    assert p.returncode != 0 and "Mismatch" in p.stderr and "plan" in p.stderr
    d = tmp_path / rid(CHEAP)
    for key, value in (("cpu", "Some Other CPU"), ("code_sha", "0" * 64)):
        f, head, payload = CK.load_latest(d)
        payload["meta"] = dict(payload["meta"], **{key: value})
        import pickle
        import zlib
        CK._write_atomic(d, dict(head, n_calls=head["n_calls"] + 1),
                         zlib.compress(pickle.dumps(dict(payload, n_calls=payload["n_calls"]), protocol=5), 1))
        p = subprocess.run(_cmd(CHEAP), capture_output=True, text=True, cwd=ROOT,
                           env=_env(TWIN_CKPT_DIR=tmp_path, TWIN_PLAN_ID="plan-A"))
        assert p.returncode != 0 and "Mismatch" in p.stderr and key in p.stderr, p.stderr[-800:]


def test_saves_are_atomic_and_keep_the_previous_checkpoint(tmp_path):
    import pickle
    import zlib

    def body(k):
        return zlib.compress(pickle.dumps(dict(k=k), protocol=5), 1)

    CK._write_atomic(tmp_path, dict(n_calls=10), body(10))
    CK._write_atomic(tmp_path, dict(n_calls=20), body(20))
    assert CK.read(tmp_path / CK.CUR)[0]["n_calls"] == 20 and CK.read(tmp_path / CK.PREV)[0]["n_calls"] == 10
    assert CK.load_latest(tmp_path)[2] == dict(k=20)
    # a kill while writing: a partial temporary file is ignored
    (tmp_path / ".ckpt.999.tmp").write_bytes((tmp_path / CK.CUR).read_bytes()[:-5])
    assert CK.load_latest(tmp_path)[2] == dict(k=20)
    # a corrupt latest file: the previous one is used
    data = bytearray((tmp_path / CK.CUR).read_bytes())
    data[-3] ^= 0xFF
    (tmp_path / CK.CUR).write_bytes(bytes(data))
    assert CK.load_latest(tmp_path)[2] == dict(k=10)
    # a kill between the two renames (no latest file, a complete temporary one): the temporary one is newest
    (tmp_path / CK.CUR).unlink()
    tmp = tmp_path / ".ckpt.1000.tmp"
    head = dict(n_calls=30, payload_bytes=len(body(30)))
    import hashlib
    head["sha256"] = hashlib.sha256(body(30)).hexdigest()
    tmp.write_bytes(CK.MAGIC + json.dumps(head).encode() + b"\n" + body(30))
    assert CK.load_latest(tmp_path)[2] == dict(k=30)


def test_a_gp_checkpoint_leaves_out_the_prediction_caches_and_predicts_the_same():
    import pickle
    import warnings

    import torch
    warnings.filterwarnings("ignore")
    from twin import surrogates as S
    rng = np.random.default_rng(0)
    X = rng.random((1500, S.D))
    y = np.sin(X.sum(1)) + 0.1 * rng.standard_normal(1500)
    gp = S.ExactGP(n_fit_max=150, n_cond_max=4000).fit(X, y, 7)
    P = rng.random((200, S.D))
    mu0, sd0 = gp.predict(P)                         # builds the caches (n-by-n)
    assert gp.model.prediction_strategy is not None
    full, lean = pickle.dumps(gp, protocol=5), CK.dumps_state(gp)
    assert len(lean) < len(full) / 5, (len(lean), len(full))
    assert gp.model.prediction_strategy is not None  # the live model keeps its caches
    gp2 = pickle.loads(lean)
    assert gp2.model.prediction_strategy is None
    mu1, sd1 = gp2.predict(P)
    assert np.array_equal(mu0, mu1) and np.array_equal(sd0, sd1)
    with torch.no_grad():
        c0 = gp.model.posterior(torch.as_tensor(P)).distribution.covariance_matrix
        c1 = gp2.model.posterior(torch.as_tensor(P)).distribution.covariance_matrix
    assert torch.equal(c0, c1)


def test_the_digest_is_by_value_not_by_object_identity():
    import hashlib
    import pickle

    def d(o):
        h = hashlib.sha256()
        CK.feed(h, o)
        return h.hexdigest()

    s = "indent"
    a = dict(fidelity=s, again=s, x=np.arange(3.0))
    b = pickle.loads(pickle.dumps(a))
    b["again"] = "".join(["ind", "ent"])               # equal, but another object
    assert pickle.dumps(a) != pickle.dumps(b) and d(a) == d(b)
    assert d(dict(x=1.0)) != d(dict(x=1)) and d([0.0]) != d([-0.0])


# --------------------------------------------------------------------------------------------- the exact-GP row
@pytest.mark.slow
def test_a_gp_row_stopped_at_several_calls_is_the_uninterrupted_row(tmp_path, gp_plain):
    for n in (60, 140, 200):        # before the first fit, between fits, after most of them
        rc, out = run(GP, TWIN_CKPT_DIR=tmp_path, TWIN_CKPT_STOP_AFTER_CALLS=n)
        assert rc == 3 and out["suspended"]["n_calls"] == n, out
    rc, out = run(GP, TWIN_CKPT_DIR=tmp_path)
    assert rc == 0 and out["row_sha256"] == gp_plain
    ck = out["checkpoints"]
    assert ck["n_segments"] == 4 and all(s["replay_cpu_s"] is not None for s in ck["segments"][1:])


@pytest.mark.slow
def test_a_gp_row_killed_between_checkpoints_is_the_uninterrupted_row(tmp_path, gp_plain):
    d = tmp_path / rid(GP)
    p = subprocess.Popen(_cmd(GP), stdout=subprocess.PIPE, stderr=subprocess.PIPE, cwd=ROOT,
                         env=_env(TWIN_CKPT_DIR=tmp_path, TWIN_CKPT_EVERY_CALLS=25))
    t0 = time.time()
    while time.time() - t0 < 600:
        pr = CK.progress(d) if d.exists() else None
        if pr and pr.get("n_calls", 0) >= 150:
            break
        if p.poll() is not None:
            break
        time.sleep(0.2)
    assert p.poll() is None, "the row ended before it could be killed"
    time.sleep(1.7)                                  # an arbitrary moment after a save, before the next
    p.send_signal(signal.SIGKILL)
    p.wait()
    killed_at = CK.progress(d)["n_calls"]
    rc, out = run(GP, TWIN_CKPT_DIR=tmp_path)
    assert rc == 0 and out["row_sha256"] == gp_plain
    assert out["checkpoints"]["segments"][-1]["resumed_from_call"] == killed_at


@pytest.mark.slow
def test_slurms_warning_signal_stops_the_row_at_the_next_call(tmp_path, gp_plain):
    d = tmp_path / rid(GP)
    p = subprocess.Popen(_cmd(GP), stdout=subprocess.PIPE, stderr=subprocess.PIPE, cwd=ROOT, text=True,
                         env=_env(TWIN_CKPT_DIR=tmp_path, TWIN_CKPT_EVERY_CALLS=40))
    t0 = time.time()
    while time.time() - t0 < 600 and not (d / CK.CUR).exists() and p.poll() is None:
        time.sleep(0.2)
    p.send_signal(signal.SIGUSR1)
    stdout, _ = p.communicate(timeout=900)
    assert p.returncode == 3, stdout[-500:]
    info = json.loads([ln for ln in stdout.splitlines() if ln.startswith("{")][-1])["suspended"]
    assert "SIGUSR1" in info["why"] and CK.progress(d)["n_calls"] == info["n_calls"]
    rc, out = run(GP, TWIN_CKPT_DIR=tmp_path)
    assert rc == 0 and out["row_sha256"] == gp_plain
