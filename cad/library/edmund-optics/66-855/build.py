"""Edmund Optics #66-855 (Advanced Illumination PS24-TL), 24 V power supply with tinned leads (USA), for the #73-830 backlight.

Envelope of the desktop supply's body from Advanced Illumination's PS24-TL datasheet (Edmund document 525877, p. 2,
Mechanical Specs, inches [mm]): 3.73 x 2.11 x 1.22 in. [94.66 x 53.60 x 31.00 mm]. The detachable US AC cord and the
tinned DC lead are not modeled. Until issue 48 this was an agent-assumed 60 x 45 x 35 wall-plug body with blades;
the datasheet shows a brick with a separate cord. Not placed in the in-situ model (it sits in the controls
enclosure or on the bench).
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import libcad as L  # noqa: E402

BODY_L, BODY_W, BODY_H = 94.66, 53.60, 31.00   # PS24-TL datasheet p. 2, the bracketed mm values

DATUMS = {"base": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0)}}


def drawing():
    return L.box(-BODY_L / 2, BODY_L / 2, -BODY_W / 2, BODY_W / 2, 0.0, BODY_H)


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)
