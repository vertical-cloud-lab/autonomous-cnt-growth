"""Kurt J. Lesker QF40-150-SRV: KF40 centering ring, stainless steel with an FKM O-ring. Our reconstruction.

No public drawing (placeholder image on Lesker's page; STEP behind a login). The lip fits the ring-lip
seat measured on Accu-Glass's KF40 STEP (groove dia 37 to 42 mm, 2.5 mm deep); the O-ring is drawn as
its band compressed to the 4 mm face gap (../_kf.py). Frame: joint axis z, joint plane z = 0.
own() returns the metal ring and the O-ring as one compound; own_parts() returns them apart.
"""
from __future__ import annotations

import importlib.util
from pathlib import Path

_s = importlib.util.spec_from_file_location("lesker_kf", Path(__file__).resolve().parent.parent / "_kf.py")
kf = importlib.util.module_from_spec(_s)
_s.loader.exec_module(kf)


def own_parts():
    return kf.ring("KF40")


def own():
    metal, oring = kf.ring("KF40")
    return metal.union(oring)


def vendor():
    return None


def build(prefer: str = "vendor"):
    return own()


DATUMS = {
    "joint_plane": dict(origin=(0.0, 0.0, 0.0), normal=(0, 0, 1)),
    "face_a": dict(origin=(0.0, 0.0, -kf.GAP / 2), normal=(0, 0, -1)),
    "face_b": dict(origin=(0.0, 0.0, kf.GAP / 2), normal=(0, 0, 1)),
}
