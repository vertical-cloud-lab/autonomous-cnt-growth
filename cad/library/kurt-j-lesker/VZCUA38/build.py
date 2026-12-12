"""Kurt J. Lesker VZCUA38: fully annealed OFE copper gasket for 2-3/4" (DN40CF) flanges, for viewports.

Reconstruction 11 (2026-12-10). 1.895 x 1.543 x 0.080 in. (48.133 x 39.192 x 2.032 mm), the numbers on
Lesker's drawing for this part. Lesker's 3D viewer shows a generic 48.0 x 37.0 x 2.0 metric gasket for it, which
contradicts the drawing's ID, so the drawing wins (part.yaml). Annealed copper needs less bolt load than the
half-hard GA-0275, which is why Lesker pairs it with viewports.
Frame: mm, axis z, origin on the gasket's mid-plane (free: z from -t/2 to t/2). installed=True draws it pressed
in a made-up joint (faces meet); kinds names the flange above and below ('fixed', 'rotatable' or 'VPZL-275Q').
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import libcad  # noqa: E402

_s = importlib.util.spec_from_file_location("lesker_cf", HERE.parent / "_cf.py")
CF = importlib.util.module_from_spec(_s)
_s.loader.exec_module(CF)

VENDOR, PN = "kurt-j-lesker", "VZCUA38"
SIZE = "DN40CF"
OD, ID, T = CF._in(1.895), CF._in(1.543), CF._in(0.080)
DATUMS = {"mid_plane": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, 1.0), "xref": (1.0, 0.0, 0.0),
                        "od": OD, "id": ID, "t": T}}


def knives(kinds=("VPZL-275Q", "fixed")):
    return tuple(CF.knife(SIZE, k) for k in kinds)


CAD_TRUE = (48.0, 37.0, 2.0)            # Lesker's STEP (and 3D view): a generic metric gasket, OD, ID, thickness


def reconstruction(installed: bool = False, kinds=("VPZL-275Q", "fixed"), gap: float = CF.MADE_UP_GAP,
                   cad_true: bool = False) -> cq.Workplane:
    """The gasket to Lesker's drawing (default) or, cad_true, to its STEP's generic 48.0 x 37.0 x 2.0 (comparison
    only; the assemblies use the drawing's 1.895 x 1.543 x 0.080 in.)."""
    if cad_true:
        return CF.gasket(*CAD_TRUE)
    if not installed:
        return CF.gasket(OD, ID, T)
    ka, kb = knives(kinds)
    return CF.gasket(OD, ID, T, installed=True, knives=(ka, kb), gap=gap,
                     recess_d=min(ka["recess_d"], kb["recess_d"]))


def crush(kinds=("VPZL-275Q", "fixed"), gap: float = CF.MADE_UP_GAP) -> dict:
    return CF.joint(SIZE, *kinds, gap=gap, gasket_t=T, gasket_od=OD, gasket_id=ID)


def drawing():
    return reconstruction()


def build(source: str = "auto", **kw):
    """(Workplane, source used). Lesker's STEP from cad/vendor-cache/ when part.yaml lists it and the hash
    matches, otherwise the reconstruction. Options (kw) always use the reconstruction."""
    if kw:
        return reconstruction(**kw), "drawing"
    return libcad.choose(HERE, reconstruction, source)


if __name__ == "__main__":
    print(PN, round(sum(s.Volume() for s in build()[0].solids().vals()) / 1000, 2), "cm3")
