"""Tube-wall temperature profiles for the preheater: a bracketing set built from MTI's own data, used until
run 2's CFD profile (simulation/cfd/out/profiles.csv) lands, then the CFD profile itself.

What is known (sources):
- MTI's OTF-1200X-S temperature distribution chart (product page image Temp._Distribution_OTF-1200X-S.jpg,
  fetched 2026-12-11, sha256 9bec23c9...): along the 20 cm heating zone at a 600 C setting the tube reads
  596.3 C in the middle (9 to 12 cm), 593.5 C at 6 and 15 cm and about 574 C at 1 and 20 cm (curve read
  off the chart, +/-3 C); at about 450 C: 446.1 middle, 443 at 6 and 15 cm, about 421 at the ends. So the
  ends of the heated zone run 4 to 6 % of (T - 25 C) below the middle, and the middle about 0.7 % below
  the setting. The chart is an empty tube at no flow.
- MTI: "uniform temp zone 2.3 in. (60 mm) (+/-2 C) @ 600 C" (product page).
- Nothing published gives the tube temperature beyond the heated zone (liner, end caps, thermal blocks,
  bare tube in air, inside the cell). Those regions are bracketed (agent-proposed values below) and are
  the main reason this model needs run 2's CFD and POC-301's thermocouple traverse.

Three wall profiles bracket the unknowns; each is a function of s (mm from the tube inlet, geometry.py):
- "cold": steep fall-off at the zone ends, end caps at 30 % of (T - 25 C), the bare tube cooling within
  8 mm, the tube inside the cell at 50 C and its last 20 mm at 200 C;
- "nominal": 4.2 % (the 600 C chart: 24 C below the middle at 95 mm), 50 %, 15 mm, 150 C, 350 C;
- "hot": 3 %, 70 %, 30 mm, 300 C, 600 C (the tube tip heated by the stage 32 mm away).
"""
from __future__ import annotations

import csv
import math
from pathlib import Path

import numpy as np

import geometry as G

T_AMB_C = 25.0

BRACKETS = {
    #            zone-end drop  end cap   fin length  tube in cell  tube tip (last 20 mm)
    "cold":    dict(f_end=0.08, f_cap=0.30, fin_mm=8.0, t_cell_c=50.0, t_tip_c=200.0),
    "nominal": dict(f_end=0.042, f_cap=0.50, fin_mm=15.0, t_cell_c=150.0, t_tip_c=350.0),
    "hot":     dict(f_end=0.03, f_cap=0.70, fin_mm=30.0, t_cell_c=300.0, t_tip_c=600.0),
}
F_CENTER = 0.007     # middle of the zone below the setting, fraction of (T - 25 C): MTI chart (596.3 at 600)
HALF_CHART_MM = 95.0  # the chart's end points (1 and 20 cm) sit 95 mm from the middle (10.5 cm)
SHAPE_P = 3.0        # drop ~ |d / 95 mm|^3: fits 593.5 C at 45 mm and ~574 C at 95 mm (chart, 600 C)


def _smoothstep(u: float) -> float:
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)


def wall_c(s_mm: float, t_set_c: float | None, bracket: str = "nominal") -> float:
    """Tube wall temperature (C) at s; t_set_c None means the preheater is off (room temperature)."""
    b = BRACKETS[bracket]
    s_tip0 = G.S_OUT - 20.0
    if s_mm >= G.S_CF_FACE:  # inside the cell's -x arm: set by the cell, not by the furnace
        if s_mm >= s_tip0:
            return b["t_cell_c"] + (b["t_tip_c"] - b["t_cell_c"]) * _smoothstep((s_mm - s_tip0) / 20.0)
        return b["t_cell_c"] if t_set_c is not None else min(b["t_cell_c"], 50.0)
    if t_set_c is None:
        return T_AMB_C
    th = t_set_c - T_AMB_C
    d = abs(s_mm - G.S_CENTER)
    t_mid = t_set_c - F_CENTER * th
    if d <= G.HEATED_L_MM / 2:
        return t_mid - b["f_end"] * th * (d / HALF_CHART_MM) ** SHAPE_P
    t_end = t_mid - b["f_end"] * th * ((G.HEATED_L_MM / 2) / HALF_CHART_MM) ** SHAPE_P
    t_cap = T_AMB_C + b["f_cap"] * th
    half_ch = G.CHAMBER_L_MM / 2
    if d <= half_ch:  # liner, thermal block and end cap
        u = (d - G.HEATED_L_MM / 2) / (half_ch - G.HEATED_L_MM / 2)
        return t_end + (t_cap - t_end) * _smoothstep(u)
    t_out = T_AMB_C + (t_cap - T_AMB_C) * math.exp(-(d - half_ch) / b["fin_mm"])
    if s_mm > G.S_SEAL:  # O-ring coupling and adapter (metal, water-cooled cell side): no warmer than the bare tube
        return max(min(t_out, 60.0), b["t_cell_c"] if s_mm >= G.S_CF_FACE else T_AMB_C)
    return t_out


def wall_profile(t_set_c: float | None, bracket: str = "nominal", ds_mm: float = 1.0):
    s = np.arange(0.0, G.S_OUT + 1e-9, ds_mm)
    return s, np.array([wall_c(x, t_set_c, bracket) for x in s])


def load_cfd_profile(path: Path) -> dict | None:
    """Read run 2's simulation/cfd/out/profiles.csv if it exists (columns with units in the header).

    Returns arrays keyed by column name, or None. The column names are matched loosely because the file
    did not exist when this was written; check the README of simulation/cfd/ for its definitions.
    """
    if not path.exists():
        return None
    rows = []
    with open(path) as f:
        lines = [ln for ln in f if not ln.startswith("#") and ln.strip()]
    rd = csv.DictReader(lines)
    for r in rd:
        rows.append(r)
    if not rows:
        return None
    cols = {k: np.array([float(r[k]) for r in rows]) for k in rows[0] if _isnum(rows[0][k])}
    return cols


def _isnum(v: str) -> bool:
    try:
        float(v)
        return True
    except (TypeError, ValueError):
        return False


if __name__ == "__main__":
    for br in BRACKETS:
        s, tw = wall_profile(750.0, br, 5.0)
        hot = s[tw >= 700.0]
        print(br, f"wall >= 700 C over {hot.min():.0f}-{hot.max():.0f} mm" if hot.size else "",
              f"max {tw.max():.1f} C at {s[tw.argmax()]:.0f} mm; at seal {wall_c(G.S_SEAL, 750, br):.0f} C")
