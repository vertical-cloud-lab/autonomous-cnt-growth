"""Fast checks of the report's statistics and of the reader for child 5's twin rows (seconds, no simulation).

    python -m pytest twin/report/tests -q
"""
import math
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import compare as CMP  # noqa: E402
import stats as S  # noqa: E402


def test_km_median_all_reached():
    assert S.km_median([10, 20, 30, 40], [True] * 4) == 20.0


def test_km_median_with_censoring():
    # two of four seeds got there: the survival curve reaches 0.5 exactly at the second event
    assert S.km_median([10, 20, 100, 100], [True, True, False, False]) == 20.0
    # one of four: the curve stays above 0.5
    assert math.isinf(S.km_median([10, 100, 100, 100], [True, False, False, False]))


def test_factor_refuses_fewer_than_twelve_seeds():
    t, ok = [1.0] * 11, [True] * 11
    assert S.factor(t, ok, t, ok) is None
    assert S.factor([2.0] * 12, [True] * 12, [1.0] * 12, [True] * 12, n_boot=50)["factor"] == pytest.approx(2.0)


def test_factor_bound_when_one_lab_never_gets_there():
    f = S.factor([3650.0] * 12, [False] * 12, [100.0] * 12, [True] * 12, n_boot=50)
    assert math.isinf(f["median_conv"]) and f["bound"][0] == "lower"
    assert f["bound"][1] == pytest.approx(36.5)
    assert f["auto_first"] == 12 and f["conv_first"] == 0


def _twin_row(arm="conventional+conventional", seed=3, years=2.0):
    """The fields of child 5's twin rows (twin/bench.py ``_sim_twin`` at claude/twin-repro 1711f0d) the reader uses."""
    win = {"1y": dict(results=370, forests_grown=368, forests_tested=183),
           "2y": dict(results=900, forests_grown=890, forests_tested=440)}
    reports = {k: dict(w, model_rmse_logH=1.0 + i, model_cover90=0.8, model_rmse_logH_forest=0.9,
                       model_rec_frac=0.3 + 0.1 * i, model_n_results=w["results"])
               for i, (k, w) in enumerate(win.items())}
    return dict(cfg=dict(engine="twin", arm=arm, seed=seed, years=years), lab="conventional", policy="ofat",
                horizon_days=years * 365.25, H_max_um=10_000.0, best_curve=[[91.6, 0.01], [300.0, 0.33]],
                reports=reports, result=dict(ready_day=90.8, windows=win), run_id="t", row_sha256="0")


def test_from_twin_row_maps_counts_quality_and_arm():
    x = CMP.from_twin_row(_twin_row())
    assert x["arm"] == "conv" and x["seed"] == 3 and x["furnace_max_um"] is None
    assert CMP.count_in_year(x, "tested", 1) == 183 and CMP.count_in_year(x, "tested", 2) == 440 - 183
    assert CMP.count_in_year(x, "runs", 2) == 900 - 370
    assert CMP.quality_at(x, 365, "rmse_logH") == 1.0 and CMP.quality_at(x, 730, "rmse_logH") == 2.0
    assert CMP.time_to(x, 0.3) == (300.0, True)
    assert CMP.time_to(x, 0.95) == (730.5, False)



def test_state_hours_adds_the_furnace_hours_before_the_facility_is_ready():
    r = _twin_row(years=1.0)
    hz = 24 * r["horizon_days"]                                   # 8,766 h
    ready = 24 * r["result"]["ready_day"]
    r["result"]["cell_state_h"] = {"closed (people's hours)": hz - ready - 900.0, "growth run": 900.0}
    st = CMP.from_twin_row(r)["state_h"]
    assert st["before the facility is ready"] == pytest.approx(ready)
    assert "not accounted for" not in st and sum(st.values()) == pytest.approx(hz)
    r["result"]["cell_state_h"]["growth run"] = 800.0             # 100 h missing from the log: reported, not hidden
    assert CMP.from_twin_row(r)["state_h"]["not accounted for"] == pytest.approx(100.0)
    H = CMP.hours({"conv": {3: CMP.from_twin_row(r)}})["conv"]
    assert H["groups"]["growing forests"]["median"] == 800.0
    assert H["groups"]["lab closed (outside people's hours)"]["median"] == pytest.approx(hz - ready - 900.0)
    assert CMP.hours({"conv": {3: CMP.from_twin_row(_twin_row())}}) == {}    # no log, no hours

def test_from_bench_keeps_other_arms_and_skips_errors(tmp_path):
    import json
    p = tmp_path / "initial_twin.jsonl"
    rows = [_twin_row(), _twin_row("proposed+sobol", seed=0), dict(cfg=dict(engine="twin", arm="x+y", seed=0),
                                                                    error="raised")]
    p.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    (tmp_path / "initial_twin.errors.jsonl").write_text(json.dumps(rows[2]) + "\n")
    A = CMP.from_bench([p, tmp_path / "initial_twin.errors.jsonl"])
    assert set(A) == {"conv", "proposed+sobol"}
    assert A["proposed+sobol"][0]["arm"] == "proposed+sobol"


def test_from_bench_sparse_arm_stands_in_for_the_autonomous_lab_only_when_needed(tmp_path):
    import json
    p = tmp_path / "full_twin.jsonl"
    p.write_text(json.dumps(_twin_row("proposed+sparse_hybrid", seed=1)) + "\n")
    A = CMP.from_bench([p])
    assert set(A) == {"auto"} and A["auto"][1]["twin_arm"] == "proposed+sparse_hybrid"
    q = tmp_path / "initial_twin.jsonl"                  # with the exact-GP arm present, the sparse one keeps its name
    q.write_text(json.dumps(_twin_row("proposed+nipv_then_lognei", seed=1)) + "\n")
    A = CMP.from_bench([p, q])
    assert set(A) == {"auto", "proposed+sparse_hybrid"} and A["auto"][1]["twin_arm"] == "proposed+nipv_then_lognei"



def test_from_bench_sparse_furnace_arm_stands_in_for_the_like_with_like_furnace(tmp_path):
    import json
    p = tmp_path / "adhoc.jsonl"
    p.write_text("".join(json.dumps(_twin_row(a, seed=1)) + "\n"
                         for a in ("proposed+sparse_hybrid", "conventional+sparse_hybrid")))
    A = CMP.from_bench([p])
    assert set(A) == {"auto", "conv_bo"} and A["conv_bo"][1]["twin_arm"] == "conventional+sparse_hybrid"
    assert CMP._like_pairs(A)[0][2] == "the same optimizer (qNIPV then EI, sparse GP) in both labs"
    q = tmp_path / "orc.jsonl"                           # the exact-GP furnace arm, when present, takes the slot
    q.write_text(json.dumps(_twin_row("conventional+nipv_then_lognei", seed=1)) + "\n")
    A = CMP.from_bench([p, q])
    assert A["conv_bo"][1]["twin_arm"] == "conventional+nipv_then_lognei" and "conventional+sparse_hybrid" in A
    assert CMP._like_pairs(A) == CMP.LIKE

def test_seed_floor_leaves_out_arms_below_twelve_seeds():
    A = {"auto": {i: {} for i in range(12)}, "conv": {i: {} for i in range(11)}}
    kept, short = CMP.seed_floor(A)
    assert set(kept) == {"auto"} and short == {"conv": 11}


def test_drop_leaves_an_arm_out_and_says_why(tmp_path):
    import json
    p = tmp_path / "rows.jsonl"
    p.write_text("".join(json.dumps(_twin_row(arm, seed=s, years=1.0)) + "\n"
                         for arm in ("conventional+conventional", "proposed+conventional") for s in range(2)))
    s = CMP.run(bench=[p], min_seeds=2, n_boot=10, out=tmp_path / "out",
                drop={"proposed+conventional": "a bug in the policy"})
    assert "auto_ofat" not in s["seeds"] and s["dropped"] == {"proposed+conventional": "a bug in the policy"}
    assert "Left out on purpose: proposed+conventional (a bug in the policy)" in (tmp_path / "out" / "tables.md").read_text()


def test_stand_in_rows_load_and_count():
    rows = Path(__file__).resolve().parents[1] / "out" / "standin" / "rows"
    if not rows.exists():
        pytest.skip("no stand-in rows")
    A = CMP.load_rows(rows)
    assert {"auto", "conv", "conv_w", "auto_ofat", "conv_bo"} <= set(A)
    assert all(len(s) >= CMP.MIN_SEEDS for s in A.values())
    r = A["auto"][0]
    y2 = CMP.count_in_year(r, "tested", 2)
    assert y2 is not None and y2 > 1000
    assert np.all(np.diff([d for d, _ in r["best_curve"]]) >= 0)


def test_whatif_summary_pairs_seeds_and_groups_hours(tmp_path):
    import json
    from types import SimpleNamespace

    import whatif_remote_reset as WR

    def row(arm, seed, grow, wait, tested):
        return dict(cfg=dict(arm=arm, seed=seed), horizon_days=10.0,
                    result=dict(ready_day=2.0, cell_state_h={"growth run": grow, "waiting for a person (fault)": wait,
                                                            "before the facility is ready": 48.0,
                                                            "no request from the policy": 192.0 - grow - wait},
                                windows={"1.0y": dict(forests_tested=tested, forests_grown=tested, results=tested)}))

    what, base = tmp_path / "what.jsonl", tmp_path / "base.jsonl"
    what.write_text("\n".join(json.dumps(row("remote_reset+sobol", s, 110.0, 10.0, 105)) for s in range(12)) + "\n")
    base.write_text("\n".join(json.dumps(row("proposed+sobol", s, 100.0, 20.0, 100)) for s in range(12)) + "\n")
    out = tmp_path / "s.json"
    WR.summary(SimpleNamespace(rows=str(what), baseline=str(base), policy="sobol", out=str(out)))
    s = json.loads(out.read_text())
    assert s["n"] == 12 and s["ready_day_same"]
    assert s["hours_median"]["waiting for a person after a fault"]["paired_change"] == -10.0
    assert s["hours_median"]["growing forests"]["remote_reset"] == 110.0
    assert s["tested_paired_ratio"]["median"] == pytest.approx(1.05)
    assert "check" not in s


def test_diag_sweeps_figure_is_labeled_and_lays_out(tmp_path, monkeypatch):
    import figures as F

    root = Path(__file__).resolve().parents[3]
    summary = root / "twin/report/out/twin/diag_sweeps/compare/summary.json"
    if not summary.exists():
        pytest.skip("no diag_sweeps comparison")
    monkeypatch.chdir(root)                    # the summary lists its row files relative to the repo
    bad = F.main(summary, tmp_path, diag_sweeps=True)
    assert not bad and (tmp_path / "year1_arms.png").exists()
    assert F.DIAG_SWEEPS is True
    F.DIAG_SWEEPS = False
