"""Thorlabs KAD11F: SM1-threaded kinematic pitch/yaw mount for 11 mm collimators (+/-6 deg).

Part frame (same as Thorlabs' STEP): +Z is the beam direction; origin on the axis at the front face of
the SM1-threaded body. From Thorlabs drawing TTN021739: SM1 (1.035-40) body 11.43 long, SM1NT
locking ring 31.8 dia x 2.8, kinematic plate 23.6 dia x 5.7 holding the 11.0 bore, 19.7 overall.
Adjuster screws are drawn as two 3.2 dia pins (positions from the STEP, agent-placed).
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import libcad as L  # noqa: E402

SM1_D, BODY_L, RING_D, RING_Z, PLATE_D, PLATE_Z, BORE = 26.3, 11.43, 31.8, (-7.11, -4.32), 23.6, (-19.69, -13.97), 11.0
DATUMS = {"sm1_thread": {"origin": (0.0, 0.0, -BODY_L), "normal": (0.0, 0.0, 1.0), "thread": "SM1 (1.035-40) external, 11.43 long"},
          "bore": {"origin": (0.0, 0.0, PLATE_Z[0]), "normal": (0.0, 0.0, 1.0), "diameter": BORE, "mates": "thorlabs/CPS635R barrel"}}


def drawing():
    body = L.ring(SM1_D / 2, 8.0, -BODY_L, 0.0)
    ring = L.ring(RING_D / 2, SM1_D / 2, *RING_Z)
    plate = L.ring(PLATE_D / 2, BORE / 2, *PLATE_Z)
    pins = L.cyl(1.6, -20.51, 0.82, 7.2, 6.6).union(L.cyl(1.6, -20.51, 0.82, -7.2, 6.6))
    links = L.ring(10.0, BORE / 2, PLATE_Z[1], -BODY_L)
    return body.union(ring).union(plate).union(links).union(pins)


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)
