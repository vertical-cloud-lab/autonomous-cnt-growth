"""Tests of the chained-plan helpers in twin/orc/twin_orc.py (issue 72, 2026-12-23) on made-up checkpoints: no
simulation, no Slurm. The batch script and orc.sh that call them are checked with bash -n and shellcheck here too.
python -m pytest twin/tests/test_orc_chain.py"""
from __future__ import annotations

import csv
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
ORC = ROOT / "twin" / "orc"
sys.path.insert(0, str(ORC))
import twin_orc as T  # noqa: E402

RUNS = ["twin_proposed+ucb-w24_s0_1y", "twin_proposed+ucb-w24_s1_1y"]


def _plan_dir(tmp: Path) -> Path:
    d = tmp / "plan"
    d.mkdir()
    (d / "p.json").write_text(json.dumps(dict(name="p", jobs=[dict(job=0, runs=RUNS)])))
    return d


def _ckpt(d: Path, run: str, n_calls: int, day: float, name="ckpt.bin", keep=True) -> Path:
    """A file in twin/checkpoint.py's format: the magic line, a JSON header, a body."""
    rd = d / "ckpt" / run
    rd.mkdir(parents=True, exist_ok=True)
    body = f"state at call {n_calls}".encode()
    head = dict(run_id=run, n_calls=n_calls, day=day, why="interval", job="111", written_utc="2026-12-23T00:00:00Z",
                sha256=hashlib.sha256(body).hexdigest(), payload_bytes=len(body))
    p = rd / name
    p.write_bytes(T.CKPT_MAGIC + json.dumps(head).encode() + b"\n" + body)
    if keep:
        (rd / "keep").mkdir(exist_ok=True)
        k = rd / "keep" / f"call{n_calls:07d}.bin"
        if not k.exists():
            k.hardlink_to(p)
    return p


def _done(d: Path, run: str):
    rd = T.runs_dir(d, 0)
    rd.mkdir(parents=True, exist_ok=True)
    with open(rd / "x.slice-p-0.jsonl", "a") as fh:
        fh.write(json.dumps(dict(run_id=run)) + "\n")


def test_slurm_times():
    assert T.slurm_seconds("3-00:00:00") == 259200
    assert T.slurm_seconds("2-23:59:12") == 259152
    assert T.slurm_seconds("72:00:00") == 259200
    assert T.slurm_seconds("45:00") == 2700
    assert T.slurm_seconds("90") == 5400
    for bad in ("UNLIMITED", "NOT_SET", "INVALID", ""):
        with pytest.raises(ValueError):
            T.slurm_seconds(bad)


def test_verdicts():
    before = {r: dict(n_calls=100, done=False) for r in RUNS}
    moved = dict(before, **{RUNS[0]: dict(n_calls=180, done=False)})
    finished = {r: dict(n_calls=900, done=True) for r in RUNS}
    assert T.chain_verdict(before, finished, 3600, 0, [], 7200) == "done"
    assert T.chain_verdict(before, moved, 250000, 0, [], 7200) == "continue"
    one_done = dict(before, **{RUNS[1]: dict(n_calls=100, done=True)})
    assert T.chain_verdict(before, one_done, 250000, 0, [], 7200) == "continue"
    # a long job in which no row advanced ends the chain
    assert T.chain_verdict(before, before, 250000, 0, [], 7200).startswith("stop: no row advanced")
    # short jobs without progress (preempted, a failed GP check) may repeat, three in a row at most
    led = []
    for i in range(1, 4):
        v = T.chain_verdict(before, before, 600, 143, led, 7200, short_max=3)
        assert v == f"continue (short job without progress, {i} of 3)"
        led.append(dict(verdict=v, core_h="0.2"))
    assert T.chain_verdict(before, before, 600, 143, led, 7200, short_max=3).startswith("stop: 4 short jobs")
    # a job with progress resets the count
    led.append(dict(verdict="continue", core_h="72"))
    assert T.chain_verdict(before, before, 600, 143, led, 7200, short_max=3).startswith("continue (short")
    # and the chain has a length limit
    assert T.chain_verdict(before, moved, 250000, 0, [{}] * 39, 7200, max_jobs=40).startswith("stop: 40 jobs")


def test_progress_reads_the_newest_checkpoint_and_rows_done(tmp_path):
    d = _plan_dir(tmp_path)
    _ckpt(d, RUNS[0], 120, 101.7, name="ckpt.prev.bin")
    _ckpt(d, RUNS[0], 200, 102.5)
    pr = T.ckpt_progress(d, 0)
    assert pr[RUNS[0]]["n_calls"] == 200 and pr[RUNS[0]]["file"] == "ckpt.bin" and not pr[RUNS[0]]["done"]
    assert pr[RUNS[1]] == dict(n_calls=0, day=None, done=False, file=None)
    # a half-written temporary file is skipped (no magic), a complete one counts
    (d / "ckpt" / RUNS[1]).mkdir(parents=True)
    (d / "ckpt" / RUNS[1] / ".ckpt.9.tmp").write_bytes(b"TWINCK")
    assert T.ckpt_progress(d, 0)[RUNS[1]]["n_calls"] == 0
    _done(d, RUNS[1])
    assert T.ckpt_progress(d, 0)[RUNS[1]]["done"]


def test_every_kept_checkpoint_is_listed_once_with_its_sha256(tmp_path):
    d = _plan_dir(tmp_path)
    _ckpt(d, RUNS[0], 40, 101.0)
    _ckpt(d, RUNS[0], 80, 101.5)
    _ckpt(d, RUNS[1], 60, 101.2, keep=False)          # a row that kept only its rolling files
    kept = T.keep_checkpoints(d, 0, T.ckpt_progress(d, 0), "111")
    files = sorted(k["file"] for k in kept)
    assert files == [f"ckpt/{RUNS[0]}/keep/call0000040.bin", f"ckpt/{RUNS[0]}/keep/call0000080.bin",
                     f"ckpt/{RUNS[1]}/keep/call0000060.bin"]
    for k in kept:
        assert k["sha256"] == hashlib.sha256((d / k["file"]).read_bytes()).hexdigest()
    # the rolling file is then replaced (as twin/checkpoint.py does: a new file renamed over it); the kept one stays
    old = (d / "ckpt" / RUNS[0] / "keep" / "call0000080.bin").read_bytes()
    tmp = d / "ckpt" / RUNS[0] / ".ckpt.1.tmp"
    tmp.write_bytes(b"new")
    tmp.replace(d / "ckpt" / RUNS[0] / "ckpt.bin")
    assert (d / "ckpt" / RUNS[0] / "keep" / "call0000080.bin").read_bytes() == old
    # listed once: a second pass adds only new ones
    assert T.keep_checkpoints(d, 0, T.ckpt_progress(d, 0), "112") == []
    _ckpt(d, RUNS[0], 120, 102.0)
    assert [k["n_calls"] for k in T.keep_checkpoints(d, 0, T.ckpt_progress(d, 0), "112")] == [120]
    with open(d / "CHECKPOINTS.csv", newline="") as fh:
        assert len(list(csv.DictReader(fh))) == 4


def test_chain_ledger_gate_and_core_hours(tmp_path, monkeypatch, capsys):
    d = _plan_dir(tmp_path)
    monkeypatch.setenv("SLURM_JOB_ID", "111")
    monkeypatch.setenv("SLURM_CPUS_PER_TASK", "2")
    assert T.cmd_chain_gate(d, 0) == "go"
    before = tmp_path / "before.json"          # the batch script keeps it in chain/, beside the ledger
    before.write_text(json.dumps(T.ckpt_progress(d, 0)))
    _ckpt(d, RUNS[0], 50, 101.3)
    import time
    T.cmd_chain(d, 0, str(int(time.time()) - 7200), "3", str(before))
    assert capsys.readouterr().out.strip() == "continue"
    led = T.chain_ledger(d, 0)
    assert len(led) == 1 and led[0]["verdict"] == "continue" and abs(float(led[0]["core_h"]) - 4.0) < 0.01
    assert T.cmd_chain_gate(d, 0) == "go"
    # a long job without progress stops the chain, and the next job's gate ends it
    monkeypatch.setenv("SLURM_JOB_ID", "112")
    before.write_text(json.dumps(T.ckpt_progress(d, 0)))
    T.cmd_chain(d, 0, str(int(time.time()) - 250000), "0", str(before))
    assert capsys.readouterr().out.strip() == "stop"
    assert T.cmd_chain_gate(d, 0).startswith("end: the chain ended (stop")
    T.cmd_chain_status(d)
    out = capsys.readouterr().out
    assert "| 0 | 2 |" in out and "core-hours across every chain" in out


def test_gate_ends_a_job_whose_rows_are_done(tmp_path):
    d = _plan_dir(tmp_path)
    for r in RUNS:
        _done(d, r)
    assert T.cmd_chain_gate(d, 0) == "end: every row of this job is done"


@pytest.mark.skipif(shutil.which("bash") is None, reason="bash")
def test_the_scripts_parse():
    for f in ("orc.sh", "twin_slices.sbatch"):
        assert subprocess.run(["bash", "-n", str(ORC / f)]).returncode == 0
    if shutil.which("shellcheck"):
        r = subprocess.run(["shellcheck", "-S", "warning", str(ORC / "orc.sh"), str(ORC / "twin_slices.sbatch")],
                           capture_output=True, text=True)
        assert r.returncode == 0, r.stdout
