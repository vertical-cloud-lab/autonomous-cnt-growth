"""McMaster-Carr 92196A151: 18-8 stainless steel socket head screw, 6-32 thread, 3/4 in. long, fully threaded. Drawn from the standard (ASME B18.3 No. 6); no vendor CAD used."""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "thorlabs"))
sys.path.insert(0, str(HERE.parents[1]))
import _shcs  # noqa: E402
import libcad as L  # noqa: E402

D, LEN, HEAD_D, HEAD_H, KEY = 3.505, 19.05, 5.74, 3.51, 2.78
DATUMS = _shcs.datums(LEN)


def drawing():
    return _shcs.shcs(D, LEN, HEAD_D, HEAD_H, KEY)


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)
