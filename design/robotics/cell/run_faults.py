#!/usr/bin/env python3
"""Run every planted fault (run.py --plant-fault <fault>), one after another, and write out/planted_faults.json.
Each fault must make its check FAIL; this script exits 1 if any one passes.

    CNT_VENDOR_CAD=off MUJOCO_GL=egl /tmp/cadvenv/bin/python design/robotics/cell/run_faults.py [fault ...]
"""
from __future__ import annotations

import json
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
# same folders as cell.py (OUT_DIR) without importing the 3-D cell: CNT_CELL_LAYOUT=lab writes to design/lab-layout
OUT = (HERE / "out" if __import__("os").environ.get("CNT_CELL_LAYOUT", "pingA") == "pingA"
       else HERE.parents[1] / "lab-layout" / "out" / "cell")
FAULTS = ["shuttle", "standoff", "hub", "pod_lid", "dock", "grip", "keepout", "pads", "centered"]
WORKERS = __import__("os").environ.get("CELL_WORKERS", "2")


def found(fault: str, r: dict) -> str:
    """What the check found, in one line."""
    if fault in ("shuttle", "standoff", "hub", "pod_lid", "dock"):
        e = r.get("exact", {})
        if not e.get("n_fail"):
            return f"nothing ({e.get('unresolved', 0)} unresolved intervals)"
        w = min(e["worst"], key=lambda x: x["mm"])
        part = w["part"].replace("arm_", "UR12e ").replace("_", " ")
        return (f"{e['n_fail']} failing pairs; worst {part} against {w['nearest'].replace('_', ' ')}, "
                f"{w['mm']:.0f} mm at t = {w['t']:.1f} s ({w['caption']})")
    if fault == "grip":
        m = r.get("mujoco", {})
        slip = max(m.get("carrier_slip_mm", {}).values(), default=0.0)
        dev = max((v["mm"] for v in m.get("set_down_dev", {}).values()), default=0.0)
        return (f"with {m.get('grip_force_n', 0):g} N per finger the carrier slipped {slip:.1f} mm in the fingers and "
                f"came to rest {dev:.0f} mm from its planned pose (limits 0.5 mm and 1 mm)")
    if fault == "keepout":
        d = r.get("dock", {})
        return f"charging lane blocked by {', '.join(d.get('lane_blocked_by', [])) or 'nothing'}"
    if fault in ("pads", "centered"):
        d = r.get("dock", {})
        return (f"a pad hangs {-d.get('pad_margin_mm', 0):.1f} mm off its contact strip at the docked pose "
                f"({-d.get('pad_margin_worst_mm', 0):.1f} mm at MiR's worst docking error)")
    return ""


def main() -> int:
    todo = sys.argv[1:] or FAULTS
    path = OUT / "planted_faults.json"
    res = json.loads(path.read_text()) if path.exists() else {}
    bad = []
    for f in todo:
        d = Path("/tmp/cell_faults") / f
        t0 = time.time()
        p = subprocess.run([sys.executable, "-u", str(HERE / "run.py"), "--plant-fault", f, "--out", str(d),
                            "--workers", WORKERS], capture_output=True, text=True)
        rj = d / "results.json"
        if not rj.exists():
            print(p.stdout[-2000:], p.stderr[-2000:])
            res[f] = dict(result="ERROR", found="run.py crashed")
            bad.append(f)
            continue
        r = json.loads(rj.read_text())
        res[f] = dict(result=r["result"], fails=r["fails"], found=found(f, r), seconds=round(time.time() - t0),
                      commit=r.get("commit"))
        print(f"{f}: {r['result']} {r['fails']}: {res[f]['found']} ({time.time() - t0:.0f} s)", flush=True)
        if r["result"] != "FAIL":
            bad.append(f)
        OUT.mkdir(exist_ok=True)
        path.write_text(json.dumps(res, indent=1))
    print("planted faults:", "all caught" if not bad else f"MISSED {bad}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
