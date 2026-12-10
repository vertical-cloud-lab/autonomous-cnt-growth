#!/usr/bin/env python3
"""Alicat MC-100SCCM-D-DB9M mass flow controller (mid-range MC body). Geometry and sources: ../_mc.py."""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parents[1] / "swagelok"))
import _mc  # noqa: E402
import _swagelok as S  # noqa: E402

drawing = _mc.build
datums = _mc.datums


def build(source: str = "auto"):
    """(cadquery.Workplane, source used) in the part frame, per cad/library/libcad.py."""
    return S.lib_build(HERE, drawing, source)


DATUMS = datums()


if __name__ == "__main__":
    S.cli(drawing, "Alicat MC-100SCCM-D-DB9M (reconstruction from DOC-SPECS-MC-MID)", datums, view=(-0.6, -1.4, 0.7))
