"""Smoke test for the twin's engine (twin child 1): a one-year, 2-seed campaign on the proposed facility with the
stub truth and stub policy, in under a minute, plus determinism and the INTERFACES.md fields.

    python -m pytest twin/tests/test_smoke.py -q
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402

from twin import INTERFACES_VERSION  # noqa: E402
from twin.calendar import check_against_operations  # noqa: E402
from twin.campaign import run_one  # noqa: E402

EVENT_FIELDS = {"t0_h", "t1_h", "station", "unit", "what", "run_id", "person", "wait_h", "fault", "use"}
STATIONS = {"hotel", "growth", "indenter", "metrology", "evaporator", "sem", "robot", "person", "cleanroom", "gas", "bench",
            "furnace"}


def test_one_year_two_seeds_under_a_minute():
    t0 = time.time()
    out = []
    for seed in (0, 1):
        s, f = run_one("proposed", "random", seed=seed, years=1.0, record_events=(seed == 0))
        out.append((s, f))
    wall = time.time() - t0
    assert wall < 60.0, f"took {wall:.1f} s"
    for s, f in out:
        assert 60.0 <= s["ready_day"] <= 100.0
        w = s["windows"]["1y"]
        # the operations model gives 5,661 tested forests in a full year (4,989 to 6,110); the first year here
        # loses 60 to 100 days to the ready day
        assert 3000 < w["forests_tested"] < 6500, w["forests_tested"]
        assert s["utilization"]["growth"] > 0.5
        assert s["bottleneck"]["busiest_station"] == "growth"
        assert not any(h["t_start_h"] < f.ready_h - 1e-9 for h in f.history)
        use = w["use"]
        for key in ("gas_sL.Ar", "gas_sL.C2H4", "gas_sL.H2", "coupons.made_cleanroom", "carrier", "energy_kWh", "indenter_tip", "robot_min",
                    "person_min.stock", "person_min.load", "person_min.review", "person_min.maintain"):
            assert use.get(key, 0) > 0, key
        assert s["seed_record"]["interfaces"] == INTERFACES_VERSION
    # the event record (INTERFACES.md section 4)
    ev = out[0][1].events
    assert ev and EVENT_FIELDS <= set(ev[0])
    assert {e["station"] for e in ev} <= STATIONS
    assert all(e["t1_h"] >= e["t0_h"] for e in ev)
    # human steps happen in staffed hours (8 am to 5 pm on staffed days), except fault calls answered next morning
    f = out[0][1]
    for e in ev:
        if e["station"] == "person" and e["what"].startswith(("restock", "carrier prep", "data review")):
            assert f.cal.is_staffed(e["t0_h"]), e


def test_same_seed_same_year():
    a, _ = run_one("proposed", "random", seed=3, years=0.3)
    b, _ = run_one("proposed", "random", seed=3, years=0.3)
    for k in ("counts", "faults", "cell_state_h", "person_h", "ready_day"):
        assert a[k] == b[k], k
    c, _ = run_one("proposed", "random", seed=4, years=0.3)
    assert a["counts"] != c["counts"]


def test_observations_follow_interfaces():
    s, f = run_one("evaporator_sem", "random_sem", seed=2, years=0.35)
    done = [h for h in f.history if h["obs"].get("ok", True)]
    assert done
    h = done[-1]
    o = h["obs"]
    assert np.shape(o["H_um"]) == (3, 4) and np.shape(o["E_MPa"]) == (3,)
    assert h["film_measured"] is not None and "Fe_nm" in h["film_measured"]
    assert "sigma" in o and "H_um" in o["sigma"]
    assert s["windows"] == {}  # under a year: no yearly windows
    assert s["counts"].get("forests_imaged", 0) > 0


def test_holidays_match_operations_table():
    r = check_against_operations()
    assert not r["missing"] and not r["extra"], r
