"""Thorlabs SH4MS06: M4 x 0.7 stainless steel cap screw, 6 mm long, 50 pack. Drawn from the standard (ISO 4762 M4: head 7 x 4, 3 mm hex); no vendor CAD used."""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "thorlabs"))
sys.path.insert(0, str(HERE.parents[1]))
import _shcs  # noqa: E402
import libcad as L  # noqa: E402

D, LEN, HEAD_D, HEAD_H, KEY = 4.0, 6.0, 7.0, 4.0, 3.05  # socket: middle of ISO 4762:2004 Table 1 s 3.02 to 3.08 (3 mm key)
DATUMS = _shcs.datums(LEN)


def drawing():
    return _shcs.shcs(D, LEN, HEAD_D, HEAD_H, KEY)


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)
