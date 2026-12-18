"""The shop's tool library, feeds and speeds by material, thread data and shop-time allowances (PR 70, ping E).

Plain Python, so cam.py (FreeCAD's Python), lathe.py, sim.py and hours.py all import it. Adapted from
digital-alloy-lab's desktop-lpbf/fast-track/fab/tools.py (MIT, Vertical Cloud Lab): the same feed formulas and
allowances, with the materials this instrument uses added.

Feeds (conservative carbide ranges, as DAL's PR 266 freecad_cam.py):
  end mills: mm/min = rpm x flutes x chip load (in./tooth) x 25.4; plunge and ramp at half that
  drills:    mm/min = rpm x mm/rev
Speeds and chip loads are DAL's 6061 values scaled by a material factor (MAT below). The machine is a Haas VF-2 class
3-axis mill (8,100 rpm, 762 x 406 x 508 mm travel, 25.4 m/min rapids) and a 2-axis CNC or manual lathe.
"""
from __future__ import annotations

import math

IN = 25.4
RAPID_MM_MIN = 25400.0
MILL_TRAVEL = (762.0, 406.0, 508.0)        # Haas VF-2 class (agent assumption for BYU's shops)

# material -> (rpm factor, chip-load factor, lathe surface speed m/min, lathe roughing depth of cut mm radial)
# 6061 is DAL's base; 304 at about 30 % of the aluminum surface speed and 60 % of the chip load (carbide vendors'
# ranges: 6061 300-600 m/min, 304 60-150 m/min); PEEK like aluminum but cooler; machinable ceramic (Macor) slow and
# light (Corning's guide: 10-30 m/min, small depths). Agent estimates, not a shop's.
MAT = {
    "6061": (1.00, 1.00, 250.0, 1.5),
    "5052": (1.00, 1.00, 250.0, 1.5),
    "304": (0.30, 0.60, 90.0, 0.8),
    "PEEK": (0.80, 1.00, 200.0, 1.5),
    "ceramic": (0.25, 0.30, 25.0, 0.3),
}

# T number -> tool. shape: endmill | drill | chamfer
TOOLS = {
    1: dict(name="2.5 in. (63.5 mm) indexable face mill, 4 inserts", shape="endmill", d=63.5, flutes=4, rpm=3000,
            ipt=0.004, length=60.0, edge=8.0),
    2: dict(name="1/2 in. (12.7 mm) 3-flute carbide end mill", shape="endmill", d=12.7, flutes=3, rpm=7600,
            ipt=0.003, length=45.0, edge=32.0),
    3: dict(name="1/4 in. (6.35 mm) 3-flute carbide end mill, 1 in. flutes", shape="endmill", d=6.35,
            flutes=3, rpm=8100, ipt=0.0015, length=38.0, edge=25.4),
    4: dict(name="1/8 in. (3.175 mm) 2-flute carbide end mill", shape="endmill", d=3.175, flutes=2, rpm=8100,
            ipt=0.0008, length=16.0, edge=9.5),
    5: dict(name="2.0 mm 2-flute carbide end mill", shape="endmill", d=2.0, flutes=2, rpm=8100, ipt=0.0005,
            length=15.0, edge=6.0),
    6: dict(name="3/4 in. (19.05 mm) 3-flute carbide end mill", shape="endmill", d=19.05, flutes=3, rpm=5100,
            ipt=0.005, length=66.0, edge=38.1),
    7: dict(name="1/2 in. 90 deg carbide spot drill", shape="chamfer", d=12.7, rpm=4000, mm_rev=0.08, length=40.0,
            angle=90.0),
    8: dict(name="1/2 in. (12.7 mm) 3-flute carbide end mill, 2 in. flutes (long)", shape="endmill", d=12.7,
            flutes=3, rpm=6000, ipt=0.0025, length=70.0, edge=50.8),
    9: dict(name="3/4 in. (19.05 mm) 3-flute carbide end mill, 3 in. flutes (extra long; light cuts)",
            shape="endmill", d=19.05, flutes=3, rpm=4000, ipt=0.003, length=100.0, edge=76.2),
    10: dict(name="1 in. (25.4 mm) 4-flute HSS-Co end mill, 4 in. flutes (extra long; light cuts)", shape="endmill",
             d=25.4, flutes=4, rpm=1200, ipt=0.003, length=130.0, edge=101.6),
}
ENDMILLS = [6, 2, 3, 4, 5]       # largest first


def drill_tool(d: float) -> int:
    """T number for a drill of diameter d (mm), made on first use (T20 and up): any standard metric, number,
    letter or fractional size the shop keeps"""
    d = round(d, 3)
    for t, v in TOOLS.items():
        if v["shape"] == "drill" and abs(v["d"] - d) < 1e-6:
            return t
    t = max([k for k in TOOLS if k >= 20] or [19]) + 1
    flute = max(12.0, min(100.0, 9.0 * d + 8.0))             # jobber flute length, roughly DIN 338
    TOOLS[t] = dict(name="%.2f mm drill, jobber (%.0f mm flutes)" % (d, flute), shape="drill", d=d,
                    rpm=min(8100, int(round(60000 / d / 10.0)) * 10), mm_rev=round(min(0.15, 0.025 * d), 3),
                    length=flute + 6.0, edge=flute, angle=118.0)
    return t


def rpm(t: int, mat: str = "6061") -> float:
    return TOOLS[t]["rpm"] * MAT[mat][0]


def feed_mm_min(t: int, mat: str = "6061") -> float:
    v = TOOLS[t]
    if v["shape"] in ("drill", "chamfer"):
        return rpm(t, mat) * v["mm_rev"] * (1.0 if mat in ("6061", "5052", "PEEK") else 0.7)
    return rpm(t, mat) * v["flutes"] * v["ipt"] * MAT[mat][1] * IN


# --- threads: drawn diameter -> thread. Models draw a tapped hole either at its tap drill (growth: 4.2 for M5) or at
# its major diameter (mechanical: 4.0 for M4); pieces.py says which convention each model uses.
TAP_DRILL = {"M2": 1.6, "M2.5": 2.05, "M3": 2.5, "M4": 3.3, "M5": 4.2, "M6": 5.0, "M8": 6.8,
             "4-40": 2.26, "6-32": 2.85, "8-32": 3.45, "10-32": 4.04, "1/4-20": 5.1, "1/4-28": 5.41}
MAJOR = {"M2": 2.0, "M2.5": 2.5, "M3": 3.0, "M4": 4.0, "M5": 5.0, "M6": 6.0, "M8": 8.0,
         "4-40": 2.845, "6-32": 3.505, "8-32": 4.166, "10-32": 4.826, "1/4-20": 6.35, "1/4-28": 6.35}
PITCH_MM = {"M2": 0.4, "M2.5": 0.45, "M3": 0.5, "M4": 0.7, "M5": 0.8, "M6": 1.0, "M8": 1.25,
            "4-40": IN / 40, "6-32": IN / 32, "8-32": IN / 32, "10-32": IN / 32, "1/4-20": IN / 20, "1/4-28": IN / 28}


def thread_of(d: float, convention: str, tol: float = 0.03):
    """drawn hole diameter -> thread name or None. convention: 'tapdrill' or 'major'"""
    table = TAP_DRILL if convention == "tapdrill" else MAJOR
    best = min(table, key=lambda k: abs(table[k] - d))
    return best if abs(table[best] - d) <= tol else None


# --- shop-time allowances: DAL's hours (PR 266 hours.py, robot-shop.md), unchanged ---------------------------------
ALLOW = dict(cam_base=0.5, cam_per_setup=0.6, cam_per_hole=0.015, cam_lathe=1.0, setup_vise=0.75, setup_large=1.25,
             setup_lathe=0.5, deburr=0.25, deburr_extra=0.05, deburr_seal=1.0, low_cam_per_part=0.7,
             low_setup=20 / 60.0, high_setup=1.5, high_setup_large=2.0, high_setup_lathe=1.0,
             tap_s_per_hole=12.0, hand_tap_s_per_hole=90.0, tool_change_s=4.2, sheet_cam=0.5, sheet_receive=0.25)
RATE_USD_H = 50.0      # this repo's machine-shop rate (design/growth/bom.csv X2, mechanical XM1); DAL used $65/h


# --- standard drill sizes the shop keeps (mm): metric 0.1 mm steps from 1.0 to 13.0, fractional 1/16 to 1/2 in.,
# number drills #1 to #60 and letter drills A to Z (Machinery's Handbook tables)
_NUM = [5.791, 5.613, 5.410, 5.309, 5.220, 5.182, 5.105, 5.055, 4.991, 4.915, 4.851, 4.800, 4.701, 4.623, 4.572,
        4.496, 4.394, 4.305, 4.218, 4.089, 4.039, 3.988, 3.912, 3.861, 3.797, 3.734, 3.658, 3.569, 3.454, 3.264,
        3.048, 2.946, 2.870, 2.819, 2.794, 2.705, 2.642, 2.578, 2.527, 2.489, 2.438, 2.375, 2.261, 2.184, 2.083,
        2.057, 1.994, 1.930, 1.880, 1.778, 1.702, 1.613, 1.511, 1.397, 1.321, 1.181, 1.067, 1.041, 1.016, 0.991]
_LET = [5.944, 6.045, 6.147, 6.248, 6.350, 6.528, 6.629, 6.756, 6.909, 7.036, 7.137, 7.366, 7.493, 7.671, 8.026,
        8.204, 8.433, 8.611, 8.839, 9.093, 9.347, 9.576, 9.804, 10.084, 10.262, 10.490]
STD_DRILLS = sorted(set([round(x / 10.0, 2) for x in range(10, 131)] + [round(IN * k / 64.0, 3) for k in range(4, 33)]
                        + _NUM + _LET))


def std_drill(d: float, tap: bool = False) -> float:
    """the standard drill for a hole drawn at d: a tap drill as is; a clearance hole by the nearest size not more
    than 0.02 under d (else the nearest)"""
    if tap:
        return d
    ok = [s for s in STD_DRILLS if s >= d - 0.02]
    return min(ok, key=lambda s: abs(s - d)) if ok and min(ok) - d < 0.15 else min(STD_DRILLS, key=lambda s: abs(s - d))
