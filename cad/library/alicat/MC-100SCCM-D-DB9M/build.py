#!/usr/bin/env python3
"""Alicat MC-100SCCM-D-DB9M mass flow controller (mid-range MC body).
Geometry: ../_mc.py; method, evidence and fit: ../RECONSTRUCTION.md and part.yaml.
Color render: python ../_render.py still render.png --label "..."."""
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


def build(source: str = "auto", markings: bool = False):
    """(cadquery.Workplane, source used) in the part frame, per cad/library/libcad.py. markings=True adds Alicat's
    printed mark on the face plate (../_mc.py, part.yaml reconstruction)."""
    return S.lib_build(HERE, (lambda: _mc.build(markings=True)) if markings else drawing, source)


DATUMS = datums()


if __name__ == "__main__":
    S.cli(drawing, "Alicat MC-100SCCM-D-DB9M (reconstruction: DOC-SPECS-MC-MID drawing and calibrated photos)", datums, view=(-0.6, -1.4, 0.7))
