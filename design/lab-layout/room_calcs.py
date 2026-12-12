#!/usr/bin/env python3
"""Room numbers for ROOM-NEEDS.md, computed from the lab plan (layout.py) and the safety model's own formulas.

    python design/lab-layout/room_calcs.py      # writes out/room_calcs.json, prints a summary; exit 1 if a margin fails

1. design/safety/safety_calcs.py run unchanged except for the room size: 6.0 x 4.65 x 3.0 m instead of its
   7 x 6 x 3 m candidate room (the hydrogen release into the room, and the O2 left after a whole inert cylinder).
2. Utility lengths read off the plan: the five process gas lines from the gas cabinet to the growth module, and the
   exhaust each drop needs (REQ-931 plus the fume hood).
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "design" / "safety"))
import layout as LY  # noqa: E402
import safety_calcs as SC  # noqa: E402

WALL_H = 3000.0   # REQ-930 ceiling (lab_cell.WALL_H)


def main() -> int:
    pl = LY.build()
    L, W = pl.L, pl.W
    cfg = dict(SC.BASE)
    cfg["room_m"] = ((L / 1000.0, W / 1000.0, WALL_H / 1000.0), "lab layout (design/lab-layout/layout.py)")
    o = SC.compute(cfg)
    res = SC.check(o)
    base = SC.compute(dict(SC.BASE))
    # process gas lines: cabinet's west side, up to 2.15 m, along the north wall, down to the growth module's gas
    # panel (lab_cell._gas_lines draws the same path), plus 0.5 m at each end for fittings and service loops
    gb = pl.fixtures["gas_cabinet"].poly.bounds
    xg0 = pl.params["x_g"] - 1010.0
    run_h = (gb[0] + 200.0) - xg0
    drops = (2150.0 - 1900.0) + (2150.0 - 1300.0)
    per_line = (run_h + drops) / 1000.0 + 1.0
    c60, c100 = round(LY.HOOD_CFM[60]), round(LY.HOOD_CFM[100])
    out = {
        "room": {"L_m": L / 1000, "W_m": W / 1000, "H_m": WALL_H / 1000, "area_m2": round(L * W / 1e6, 1),
                 "volume_m3": round(L * W * WALL_H / 1e9, 1)},
        "safety_calcs_lab_room": {
            "room": o["room"], "inert": o["inert"],
            "margins": [dict(margin=r["margin"], passed=r["pass"]) for r in res]},
        "safety_calcs_candidate_room": {"volume_m3": base["room"]["volume_m3"],
                                        "min_o2_pct": base["inert"]["min_o2_pct"],
                                        "rfo_release_pct_LFL": base["room"]["rfo_release_pct_LFL"]},
        "gas_lines": {"n": 5, "gases": ["H2", "C2H4", "Ar", "He", "O2 mix"],
                      "horizontal_m": round(run_h / 1000, 2), "drops_m": round(drops / 1000, 2),
                      "per_line_m_with_1m_allowance": round(per_line, 1),
                      "total_m": round(5 * per_line, 1),
                      "growth_bom_G33_m": round(10 * 6 * 0.3048, 1)},
        "exhaust_cfm": {"gas_cabinet_1179F": 450, "growth_enclosure": 150, "hepa_or_snorkel": 150,
                        "req_931_total": 750,
                        "fume_hood_60fpm": c60, "fume_hood_100fpm": c100,
                        "with_hood_low": 750 + c60, "with_hood_high": 750 + c100,
                        "if_hood_replaces_hepa_low": 600 + c60, "if_hood_replaces_hepa_high": 600 + c100},
    }
    (HERE / "out").mkdir(exist_ok=True)
    (HERE / "out" / "room_calcs.json").write_text(json.dumps(out, indent=2) + "\n")
    r, inert = out["room"], o["inert"]
    print(f"room {r['L_m']} x {r['W_m']} x {r['H_m']} m = {r['area_m2']} m2, {r['volume_m3']} m3")
    print(f"lowest O2 after a whole inert cylinder: {inert['min_o2_pct']} % (candidate room "
          f"{base['inert']['min_o2_pct']} %); O2 monitor fitted: {inert['o2_monitor_fitted']}")
    print(f"H2 release into the room, steady state: {o['room']['rfo_release_pct_LFL']} % of LFL")
    g = out["gas_lines"]
    print(f"gas lines: 5 x {g['per_line_m_with_1m_allowance']} m = {g['total_m']} m (G33 buys {g['growth_bom_G33_m']} m)")
    e = out["exhaust_cfm"]
    print(f"exhaust: {e['req_931_total']} cfm (REQ-931) + hood {e['fume_hood_60fpm']}-{e['fume_hood_100fpm']} cfm = "
          f"{e['with_hood_low']}-{e['with_hood_high']} cfm")
    for m in res:
        print(("PASS " if m["pass"] else "FAIL ") + m["margin"])
    return 0 if all(m["pass"] for m in res) else 1


if __name__ == "__main__":
    raise SystemExit(main())
