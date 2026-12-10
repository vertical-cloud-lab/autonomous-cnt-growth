"""Edmund Optics #66-855, 24 V power supply with tinned leads (USA), for the #73-830 backlight.

Envelope only: Edmund's spec sheet gives no dimensions on the page (2026-12-10); a 24 V wall-plug
adapter body is drawn 60 x 45 x 35 mm (agent-assumed) with a 1.8 m lead not modeled. Not placed in
the in-situ model (it sits in the controls enclosure or on the bench).
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import libcad as L  # noqa: E402

DATUMS = {"base": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0)}}


def drawing():
    body = L.box(-30.0, 30.0, -22.5, 22.5, 0.0, 35.0)
    return body.union(L.box(-8.0, 8.0, -3.0, 3.0, 35.0, 52.0))   # US blades (envelope)


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)
