"""The facility's events as the economics wants them: child 3's per-event consumption records (twin/ECON.md on
claude/twin-econ, "What econ needs from the facility's event log"), and a per-day ledger table.

    from twin.campaign import run_one
    from twin.records import econ_records, ledger_table
    s, f = run_one("proposed", "random", seed=0, years=1, record_events=True)
    recs = econ_records(f)              # -> econ.ledger(recs, "autonomous")
    rows = ledger_table(f)              # one row a day, every consumption key as a column

    python -m twin.records              # writes the samples in twin/out/records/ (two weeks of records, a year of days)

Mapping (child 1's choices, to be confirmed by child 3):

* skills to roles: operator and cleanroom operator -> ``undergrad`` (operations/data/labor_rates.csv: undergraduate
  research assistants); trained gas operator and technician -> ``staff``; vendor field service -> ``vendor``;
  researcher -> ``gra``; PI -> ``pi``.
* task categories to tasks: stock -> ``stocking``; load -> ``loading``; maintain and repair -> ``maintenance``;
  review -> ``data_review``; decide -> ``decisions``; handson and prep (coupon making) -> ``hands_on``.
* coupons: the in-cell evaporator's coupons are ``made``; BYU cleanroom coupons are ``cleanroom`` (made by people,
  not bought; econ's route test reads ``made`` against ``bought``).
* items are uses, not wear: ``carrier_use`` a run, ``indenter_tip_use`` an indentation; wear rates are econ's.
"""
from __future__ import annotations

import csv
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROLE = {"operator": "undergrad", "operator (cleanroom trained)": "undergrad", "trained operator (gas)": "staff",
        "technician": "staff", "technician (vendor service)": "vendor", "researcher": "gra", "PI": "pi"}
TASK = {"stock": "stocking", "load": "loading", "maintain": "maintenance", "repair": "maintenance",
        "review": "data_review", "decide": "decisions", "handson": "hands_on", "prep": "hands_on"}
EVENT = {"run": "growth_run", "indent": "indent", "indent+cyclic": "indent", "measure_film": "thickness",
         "evaporate": "deposition", "image": "sem", "cylinder_change": "cylinder_change", "maintain": "maintenance",
         "fault": "fault", "make_coupons": "coupon_batch", "selftest": "selftest", "leaktest": "leaktest",
         "core-facility session": "indent", "grow": "growth_run"}
GAS = {"Ar": "Ar", "H2": "H2", "C2H4": "C2H4", "He": "He"}


def _items(use: dict) -> dict:
    out = {}
    for k, v in (use or {}).items():
        if k in ("gas_sL", "coupons", "person_min", "energy_kWh", "robot_min"):
            continue
        if isinstance(v, dict):
            for k2, v2 in v.items():
                out[f"{k}_{k2}"] = out.get(f"{k}_{k2}", 0.0) + float(v2)
        elif isinstance(v, list):
            for part, q in v:
                out[f"part_{part}"] = out.get(f"part_{part}", 0.0) + float(q)
        elif k == "carrier":
            out["carrier_use"] = out.get("carrier_use", 0.0) + float(v)
        elif k == "indenter_tip":
            out["indenter_tip_use"] = out.get("indenter_tip_use", 0.0) + float(v)
        else:
            out[k] = out.get(k, 0.0) + float(v)
    return out


def econ_records(f, t0_h: float = 0.0, t1_h: float | None = None) -> list[dict]:
    """Child 3's records from a facility run with ``Config(record_events=True)``."""
    if f.events is None:
        raise ValueError("run the facility with Config(record_events=True)")
    arm = "conventional" if f.cfg.kind == "conventional" else "autonomous"
    t1_h = f.horizon_h if t1_h is None else t1_h
    tested_runs = {h["run_id"] for h in f.history
                   if h["obs"].get("ok", True) and h["fidelity"] in ("indent", "indent_cyclic", "sem")}
    out = []
    for e in f.events:
        if not (t0_h <= e["t0_h"] < t1_h):
            continue
        what, st, use = e["what"], e["station"], e.get("use") or {}
        if st == "growth" and what in ("purge", "heat", "reduce", "grow", "cool"):
            continue                              # the run's summary record carries them
        if st == "robot" and not use:
            continue
        rec = dict(t_start_h=e["t0_h"], t_end_h=e["t1_h"], arm=arm,
                   station={"furnace": "growth", "person": "bench"}.get(st, st),
                   event=EVENT.get(what, what), forest_id=None if e["run_id"] is None else f"R{e['run_id']:06d}",
                   tested=False, gas_sl={}, substrates={}, items={}, energy_kwh=float(use.get("energy_kWh", 0.0)),
                   labor_min={}, outcome="ok", what=what, fault=e.get("fault"))
        if what in ("indent", "indent+cyclic", "core-facility session"):
            rec["tested"] = e["run_id"] in tested_runs if e["run_id"] is not None else True
        if what in ("run", "grow"):
            rec["outcome"] = "fault" if e.get("fault") else "ok"
        for g, v in (use.get("gas_sL") or {}).items():
            rec["gas_sl"][GAS.get(g, g)] = float(v)
        for k, v in (use.get("coupons") or {}).items():
            key = "made" if k == "made_evaporator" else ("cleanroom" if k == "made_cleanroom" else k)
            rec["substrates"][key] = rec["substrates"].get(key, 0.0) + float(v)
        rec["items"] = _items(use)
        if "robot_min" in use:
            rec["items"]["robot_min"] = float(use["robot_min"])
        if e.get("person"):
            p = e["person"]
            role, task = ROLE.get(p["skill"], p["skill"]), TASK.get(p["task"], p["task"])
            rec["labor_min"] = {role: {task: float(p["minutes"])}}
            rec["event"] = what
        out.append(rec)
    return out


def ledger_table(f) -> list[dict]:
    """One row a day: the date, staffed or not, and every ledger key (consumption and busy hours)."""
    import datetime as dt
    L = f.ledger
    keys = sorted(L.use)
    bk = sorted(L.busy)
    ck = sorted(L.count)
    rows = []
    n = int(np.ceil(f.horizon_h / 24.0))
    for d in range(n):
        r = dict(day=d, date=str(f.start + dt.timedelta(days=d)), staffed=bool(f.cal.staffed_day[d]),
                 ready=bool(d * 24.0 >= f.ready_h))
        for k in keys:
            r[k] = round(float(L.use[k][d]), 4)
        for k in bk:
            r[f"busy_h.{k}"] = round(float(L.busy[k][d]), 4)
        for k in ck:
            r[f"count.{k}"] = float(L.count[k][d])
        rows.append(r)
    return rows


def write_csv(rows, path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    cols = []
    for r in rows:
        for k in r:
            if k not in cols:
                cols.append(k)
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        for r in rows:
            w.writerow({k: (json.dumps(v) if isinstance(v, (dict, list)) else v) for k, v in r.items()})


def main():
    from twin.campaign import run_one
    out = HERE / "out" / "records"
    s, f = run_one("proposed", "random", seed=0, years=1.0, record_events=True)
    recs = econ_records(f, t0_h=f.ready_h, t1_h=f.ready_h + 14 * 24.0)
    write_csv(recs, out / "econ_records_2weeks_proposed_s0.csv")
    write_csv(ledger_table(f), out / "ledger_days_proposed_s0.csv")
    sf, ff = run_one("conventional", "random_mixed", seed=0, years=1.0, record_events=True)
    write_csv(econ_records(ff, t0_h=ff.ready_h, t1_h=ff.ready_h + 14 * 24.0), out / "econ_records_2weeks_conventional_s0.csv")
    write_csv(ledger_table(ff), out / "ledger_days_conventional_s0.csv")
    tot = defaultdict(float)
    for r in econ_records(f):
        for role, tasks in r["labor_min"].items():
            for task, m in tasks.items():
                tot[f"{role}/{task}"] += m / 60.0
    (out / "README.md").write_text(
        "# Sample facility records for the economics (twin child 1)\n\n"
        "Written by `python -m twin.records` (proposed case and conventional lab, stub policy, master seed 0).\n\n"
        "- `econ_records_2weeks_*.csv`: child 3's per-event records (twin/ECON.md format) for the first two weeks "
        "after the ready day. Dict-valued columns are JSON.\n"
        "- `ledger_days_*.csv`: one row a day for the first year: every consumption key of INTERFACES.md section 5, "
        "busy hours by station, and counts (forests tested, faults, maintenance by id).\n\n"
        f"Person-hours in the proposed case's first year, by role and task: "
        + ", ".join(f"{k} {v:.0f} h" for k, v in sorted(tot.items(), key=lambda kv: -kv[1])) + ".\n")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
