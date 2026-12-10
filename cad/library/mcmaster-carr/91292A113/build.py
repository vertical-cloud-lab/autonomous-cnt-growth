"""McMaster-Carr 91292A113: 18-8 stainless steel socket head screw, M3 x 0.5 mm thread, 10 mm long, fully threaded. Drawn from the standard (ISO 4762 M3: head 5.5 x 3, 2.5 mm hex); no vendor CAD used."""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "thorlabs"))
sys.path.insert(0, str(HERE.parents[1]))
import _shcs  # noqa: E402
import libcad as L  # noqa: E402

D, LEN, HEAD_D, HEAD_H, KEY = 3.0, 10.0, 5.5, 3.0, 2.5
DATUMS = _shcs.datums(LEN)


def drawing():
    return _shcs.shcs(D, LEN, HEAD_D, HEAD_H, KEY)


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)
