"""Rebuild the facility fixtures that twin/tests/test_econ.py reads, from child 1's engine.

    python twin/tests/make_fixtures.py --engine <checkout of claude/twin-facility>

Each fixture is the engine's summary for seed 0 over two years with the random policy (the keys econ reads), plus
``events_person_h``: the event record's person-hours by 'skill|category' in the 1- and 2-year windows (cumulative from
day 0, ending at y x 365.25 days as the engine's windows do), which the tests compare with econ's fit. The engine's
commit is written into ``_provenance``.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

KEEP = ("case", "config", "horizon_days", "interfaces", "person_h", "person_h_skill", "policy", "ready_day", "seed",
        "windows")
CASES = ("proposed", "conventional", "evaporator")
H_YEAR = 365.25 * 24.0
OUT = Path(__file__).resolve().parent / "fixtures"


def build(engine: Path, case: str, years: float = 2.0, commit: str = "?") -> dict:
    from twin.campaign import run_one
    s, f = run_one(case, "random", seed=0, years=years, record_events=True)
    d = {k: s[k] for k in KEEP if k in s}
    d["events_person_h"] = {}
    for y in range(1, int(years) + 1):
        t1 = y * H_YEAR
        by = {}
        for e in f.events:
            p = e.get("person")
            if p and e["t0_h"] < t1:
                k = f"{p['skill']}|{p['task']}"
                by[k] = by.get(k, 0.0) + float(p["minutes"]) / 60.0
        d["events_person_h"][f"{y}y"] = {k: round(v, 3) for k, v in sorted(by.items())}
    d["_provenance"] = (f"child 1's engine (twin/campaign.py run_one, branch claude/twin-facility at {commit}), case "
                        f"'{case}', policy 'random', seed 0, {years:g} years, record_events=True; events_person_h is the "
                        "event record's person-hours by 'skill|category', added for this test; rebuilt with "
                        "twin/tests/make_fixtures.py")
    return dict(sorted(d.items()))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--engine", required=True, help="a checkout of claude/twin-facility")
    ap.add_argument("--years", type=float, default=2.0)
    a = ap.parse_args(argv)
    engine = Path(a.engine).resolve()
    sys.path.insert(0, str(engine))
    commit = subprocess.run(["git", "-C", str(engine), "rev-parse", "--short=7", "HEAD"], capture_output=True,
                            text=True).stdout.strip() or "?"
    OUT.mkdir(parents=True, exist_ok=True)
    for case in CASES:
        d = build(engine, case, a.years, commit)
        path = OUT / f"facility_{case}_seed0_{int(a.years)}y.json"
        path.write_text(json.dumps(d, sort_keys=True, separators=(",", ":")))
        print(f"wrote {path.name}: ready day {d['ready_day']:.1f}, "
              f"{d['windows'][f'{int(a.years)}y']['forests_tested']:,} tested in {a.years:g} years")
    return 0


if __name__ == "__main__":
    sys.exit(main())
