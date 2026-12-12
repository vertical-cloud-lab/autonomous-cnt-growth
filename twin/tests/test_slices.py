"""Tests of the slice and ORC tooling (twin/ci/twin_slices.py, twin/orc/twin_orc.py) on made-up rows: no simulation.
python -m pytest twin/tests/test_slices.py"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CI = ROOT / "twin" / "ci" / "twin_slices.py"
ORC = ROOT / "twin" / "orc" / "twin_orc.py"


def _row(rid):
    return json.dumps(dict(run_id=rid, cfg={}, result={}, timing=dict(total_s=1.0)))


def _plan(tmp, name="t"):
    p = dict(name=name, code_tree="x", jobs=[dict(job=0, runs=["a_s0_1y", "a_s1_1y"]), dict(job=1, runs=["b_s0_1y"])])
    path = tmp / "twin" / "out" / "bench" / "plans" / f"{name}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(p))
    return path


def _py(args, cwd):
    return subprocess.run([sys.executable, *map(str, args)], capture_output=True, text=True, cwd=cwd)


def test_manifest_and_fold_round_trip(tmp_path):
    job_wt, home = tmp_path / "job", tmp_path / "home"
    for d in (job_wt, home):
        _plan(d)
    runs = job_wt / "twin" / "out" / "bench" / "runs"
    runs.mkdir(parents=True)
    (runs / "exp.slice-t-0.jsonl").write_text(_row("a_s0_1y") + "\n")
    log = job_wt / "ids.log"
    log.write_text("a_s1_1y: not started (the slice's hours are up)\n")
    r = _py([CI, "manifest", "twin/out/bench/plans/t.json", 0, log, tmp_path / "stage" / "rows-t-0"], job_wt)
    assert r.returncode == 0, r.stderr
    m = json.loads((tmp_path / "stage" / "rows-t-0" / "slices" / "t" / "job-0" / "manifest.json").read_text())
    assert m["runs"] == {"a_s0_1y": "row", "a_s1_1y": "not started"} and m["n_rows"] == 1
    r = _py([CI, "fold", tmp_path / "stage", "twin/out/bench/plans/t.json", "test"], home)
    assert r.returncode == 0, r.stderr
    assert "1 of 3 runs have rows (1 new in this wave); 2 left" in r.stdout
    r = _py([CI, "fold", tmp_path / "stage", "twin/out/bench/plans/t.json", "test"], home)   # idempotent
    assert "(0 new in this wave)" in r.stdout
    assert json.loads(_py([CI, "jobs", "twin/out/bench/plans/t.json"], home).stdout) == [0, 1]
    assert _py([CI, "done-ids"], home).stdout.split() == ["a_s0_1y"]


def test_orc_helpers(tmp_path):
    assert _py([ORC, "hours", "24:00:00"], tmp_path).stdout.strip() == "23.25"
    assert _py([ORC, "hours", "1-00:00:00"], tmp_path).stdout.strip() == "23.25"
    sys.path.insert(0, str(ORC.parent))
    import twin_orc as T
    assert T.array_spec([1, 2, 3, 5, 7, 8]) == "1-3,5,7-8"


def test_scrub_replaces_home_and_host_and_stops_on_rows(tmp_path):
    home = tmp_path / "h" / "someone"
    d = tmp_path / "pack"
    (d / "rows" / "runs").mkdir(parents=True)
    (d / "rows" / "log.out").write_text(f"working in {home}/cnt_hpc on m8-1-2.rc.example.byu.edu\n")
    env = dict(os.environ, HOME=str(home), USER="someone")
    r = subprocess.run([sys.executable, str(ORC), "scrub", str(d)], capture_output=True, text=True, env=env)
    assert r.returncode == 0, r.stdout + r.stderr
    txt = (d / "rows" / "log.out").read_text()
    assert str(home) not in txt and "someone" not in txt and "byu.edu" not in txt and "~/cnt_hpc" in txt
    (d / "rows" / "runs" / "x.jsonl").write_text(json.dumps(dict(run_id="x", note=f"{home}/x")) + "\n")
    r = subprocess.run([sys.executable, str(ORC), "scrub", str(d)], capture_output=True, text=True, env=env)
    assert r.returncode == 1 and "nothing is packed" in r.stdout
