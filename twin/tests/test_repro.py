"""Tests of the twin's seeds, pin, rows and their reruns (twin child 5): python -m pytest twin/tests/test_repro.py"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from twin import repro as R  # noqa: E402

R.apply()

import numpy as np  # noqa: E402
import pytest  # noqa: E402

from twin import seeding as S  # noqa: E402

RUNS = ROOT / "twin" / "out" / "bench" / "runs"


def _rows(name):
    p = RUNS / f"{name}.jsonl"
    if not p.exists():
        return {}
    return {json.loads(l)["run_id"]: json.loads(l) for l in p.read_text().splitlines() if l.strip()}


# ------------------------------------------------------------------------------------------------------- seeds
def test_streams_follow_the_interface_rule():
    rec = S.SeedRecord(5)
    for name, sid in S.STREAM.items():
        assert rec.rng(name).random() == np.random.default_rng([5, sid]).random()


def test_a_stream_is_built_once_and_never_reseeded():
    rec = S.SeedRecord(0)
    g = rec.rng("truth")
    a = g.random()
    assert rec.rng("truth") is g
    assert rec.rng("truth").random() != a            # the same generator carries on
    with pytest.raises(RuntimeError):
        rec.reseed(1)
    with pytest.raises(KeyError):
        rec.rng("no-such-stream")


def test_fit_seeds_are_drawn_in_order_and_fits_leave_torch_alone():
    import torch
    a, b = S.SeedRecord(3), S.SeedRecord(3)
    assert [a.fit_seed() for _ in range(4)] == [b.fit_seed() for _ in range(4)]
    torch.manual_seed(11)
    before = torch.get_rng_state().clone()
    rec = S.SeedRecord(3)
    with rec.fit("test") as s1:
        x1 = torch.rand(3)
    with rec.fit("test"):
        pass
    assert torch.equal(before, torch.get_rng_state())   # the fork restored torch's global generator
    with S.SeedRecord(3).fit("again") as s2:
        x2 = torch.rand(3)
    assert s1 == s2 and torch.equal(x1, x2)             # the same fit seed gives the same draws
    d = rec.to_dict()
    assert d["n_fits"] == 2 and d["master"] == 3 and len(d["fit_seeds_sha256"]) == 64


def test_derive_is_stable_across_processes():
    v = S.derive("c70", "qnipv", 3)
    out = subprocess.run([sys.executable, "-c", "import sys; sys.path.insert(0, sys.argv[1]); "
                          "from twin.seeding import derive; print(derive('c70', 'qnipv', 3))", str(ROOT)],
                         capture_output=True, text=True, env=dict(os.environ, PYTHONHASHSEED="random"))
    assert int(out.stdout.strip()) == v
    assert v == 2243401571966341500


def test_seed_designs():
    ds = S.designs("cnt7")
    assert len(ds) == 7
    from twin import recipe
    lo, hi = recipe.lows_highs()
    for label, x in ds:
        assert np.all(x >= lo - 1e-9) and np.all(x <= hi + 1e-9), label
    picks, trace = S.imse_picks(S.designs_unit("cnt7")[:5])
    assert np.allclose(picks, np.array(S.IMSE_FIXED), atol=2e-6)
    assert trace[1] < trace[0] < 1.0


# --------------------------------------------------------------------------------------------------------- pin
def test_the_portable_pin_is_in_force_here():
    fp = R.fingerprint()
    assert fp["pin"] == "portable"
    if fp["cpu_vendor"] in ("GenuineIntel", "AuthenticAMD") and "avx2" in R.cpu_flags():
        assert R.problems(fp) == [] or not R.hash_pinned()


def test_code_tree_ignores_outputs_tooling_and_docs():
    assert R.is_code("twin/bench.py") and R.is_code("simulation/campaign/engine.py") and R.is_code("twin/prices.csv")
    for p in ("twin/out/bench/runs/initial.jsonl", "twin/ci/twin_slices.py", "twin/orc/orc.sh", "twin/README.md",
              "twin/tests/test_repro.py", "simulation/campaign/out/truth_max.json"):
        assert not R.is_code(p), p
    ct = R.code_tree()
    assert ct is None or len(ct) == 16
    sys.path.insert(0, str(ROOT / "twin" / "ci"))
    import twin_slices as T
    T.ROOT = ROOT
    assert T.code_tree() == ct                          # the stdlib copy agrees with twin.repro


def test_first_diff():
    assert R.first_diff({"a": [1, 2.0]}, {"a": [1, 2.0]}) is None
    assert R.first_diff({"a": [1, 2.0]}, {"a": [1, 2.5]})[0] == ".a[1]"
    assert R.stable({"timing": 1, "env": 2, "x": 3}) == {"x": 3}


def test_gpcheck_accepts_another_cpu_only_when_asked_and_only_for_torch():
    """byu-vcl's rule stays the default; --cross-cpu accepts a node of another CPU model where nothing but torch's
    arithmetic differs (twin/out/checks/cross_cpu/README.md: AMD EPYC and Intel Xeon differ there under the pin)."""
    from twin import gpcheck as G
    def check(cpu="Intel(R) Xeon(R) 6975P-C", ref="AMD EPYC 9V45", differ=("torch_blas", "torch_math", "gp_fit"),
              runs_ok=False, versions=None):
        groups = ("numpy_math", "numpy_blas", "scipy", "torch_math", "torch_blas", "gp_fit", "virtual_lab")
        return dict(pin="portable", problems=[], env=dict(cpu=cpu), reference_cpu=ref,
                    comparison=dict(match=False, probe={g: g not in differ for g in groups},
                                    runs={f"r{i}": runs_ok for i in range(3)}, versions_differ=versions or {}))
    assert G.accept(check())[0] is False                                  # strict: the runs differ
    ok, msg = G.accept(check(), cross_cpu=True)
    assert ok and msg.startswith("cross-CPU")
    assert G.accept(check(differ=("torch_blas",), runs_ok=True))[0] is True   # byu-vcl's own case
    assert G.accept(check(differ=("scipy", "torch_blas")), cross_cpu=True)[0] is False
    assert G.accept(check(ref="Intel(R) Xeon(R) 6975P-C"), cross_cpu=True)[0] is False   # same CPU: must replay
    assert G.accept(check(versions={"torch": ["2.15.0", "2.14.1"]}), cross_cpu=True)[0] is False
    assert G.accept(dict(check(), problems=["MKL_CBWR unset"]), cross_cpu=True)[0] is False


# ---------------------------------------------------------------------------------------------- committed rows
def test_gpcheck_reference_names_the_committed_rows():
    ref = json.loads((ROOT / "twin" / "out" / "checks" / "gpcheck.json").read_text())
    rows = _rows("gpcheck")
    assert set(ref["runs"]) == set(rows) and len(rows) >= 3
    for rid, r in rows.items():
        assert ref["runs"][rid]["row_sha256"] == R.row_hash(r)
        assert r["torch_rng_used"] is False             # nothing drew from torch's global generator outside a fit
        assert r["gp_state"]["n_fits"] > 0


def test_rows_record_seeds_env_and_code():
    rows = {**_rows("gpcheck"), **_rows("initial")}
    assert rows
    for rid, r in rows.items():
        assert r["seeds"]["master"] == r["cfg"]["seed"]
        assert r["env"]["pin"] == "portable" and r["env"]["problems"] == []
        assert r["code"]["commit"] and r["code"]["dirty"] is False, rid


def test_horizon_does_not_change_the_runs_before_it():
    """A run's first N runs do not depend on its horizon, so the ten-year rows give the 1, 2 and 5-year reports."""
    short, long_ = _rows("horizon"), _rows("initial")
    pairs = [(a, long_.get(a.replace("_800r", "_1y"))) for a in short]
    pairs = [(short[a], b) for a, b in pairs if b is not None]
    if not pairs:
        pytest.skip("the initial grid's seed-1 rows are not committed yet")
    for a, b in pairs:
        n = a["result"]["n_runs"]
        ca = [c for c in a["result"]["checkpoints"]]
        cb = [c for c in b["result"]["checkpoints"] if c["n_runs"] <= n]
        assert len(ca) >= 4
        for x, y in zip(ca, cb):
            for k in ("n_runs", "rmse_logH", "cover90", "rec_frac"):
                assert x[k] == y[k], (a["run_id"], k)
        ra = [r for r in a["result"]["rec_curve"] if r[0] <= n]
        rb = [r for r in b["result"]["rec_curve"] if r[0] <= n]
        assert ra == rb


@pytest.mark.slow
def test_a_row_reruns_bit_for_bit_in_fresh_interpreters():
    """Two fresh interpreters make the same tiny GP row (60 runs of qNIPV, seed 0)."""
    env = {k: v for k, v in os.environ.items() if not k.startswith(("MKL_", "OPENBLAS_", "NPY_", "OMP_"))}
    env.update(R.pin_env("portable"), PYTHONPATH=str(ROOT))
    code = ("import json, sys; from twin import bench as B, repro as R; "
            "r = B.simulate(B.cfg('campaign70', 'qnipv', 0, 60 / 5854)); print(R.row_hash(json.loads(json.dumps(r))))")
    outs = [subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, env=env, cwd=ROOT)
            for _ in range(2)]
    hashes = [o.stdout.strip().splitlines()[-1] for o in outs]
    assert len(hashes[0]) == 64 and hashes[0] == hashes[1], [o.stderr[-500:] for o in outs]


@pytest.mark.slow
def test_a_twin_row_reruns_bit_for_bit_in_fresh_interpreters():
    """Two fresh interpreters make the same twin row: the autonomous cell with an exact-GP policy and child 4's daily
    plan (qNIPV, seed 0, 110 days: the cell is ready on day 91 and has about 290 results by day 110, so the GP is
    fitted), child 2's truth and the common scorer."""
    env = {k: v for k, v in os.environ.items() if not k.startswith(("MKL_", "OPENBLAS_", "NPY_", "OMP_"))}
    env.update(R.pin_env("portable"), PYTHONPATH=str(ROOT))
    code = ("import json, sys; from twin import bench as B, repro as R; "
            "r = B.simulate(B.cfg('twin', 'proposed+qnipv-w24', 0, 110 / 365.25)); "
            "print(len(r['seeds']['fits']) if 'fits' in r['seeds'] else -1, r['timing']['n_fits']); "
            "print(R.row_hash(json.loads(json.dumps(r))))")
    outs = [subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, env=env, cwd=ROOT)
            for _ in range(2)]
    lines = [o.stdout.strip().splitlines() for o in outs]
    hashes = [ln[-1] if ln else "" for ln in lines]
    assert len(hashes[0]) == 64 and hashes[0] == hashes[1], [o.stderr[-500:] for o in outs]
    assert any(int(x) > 0 for x in lines[0][-2].split()), f"no GP fit in the row: {lines[0][-2]}"


@pytest.mark.slow
def test_twin_horizon_does_not_change_the_first_year():
    """No facility process or policy reads the horizon (the budget carries ``horizon_h``, which no policy uses), so a
    twin row run to 1.5 years reports its first year exactly as a one-year row does: the full grid's 10-year rows
    give the 1, 2 and 5-year reports (twin/out/bench/sizing.md)."""
    from twin import bench as B
    def nz(d):        # a longer row's window also lists, at zero, event types that first happen after year 1
        return {k: nz(v) for k, v in d.items() if v != 0} if isinstance(d, dict) else d
    a = B.simulate(B.cfg("twin", "proposed+sobol", 3, 1.0))
    b = B.simulate(B.cfg("twin", "proposed+sobol", 3, 1.5))
    assert nz(a["reports"]["1y"]) == nz(b["reports"]["1y"])
    assert a["reports"]["1y"]["model_rec_frac"] == b["reports"]["1y"]["model_rec_frac"]
