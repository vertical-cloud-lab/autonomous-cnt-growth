"""Kurt J. Lesker GA-0450: OFE copper gasket for 4-1/2" (DN63CF) CF flanges.

Reconstruction 11 (2026-12-10): 3.2409 x 2.5060 x 0.080 in. (82.319 x 63.652 x 2.032 mm) as measured on Lesker's own model (Lesker's accessory text says 3.243 x 2.506 in.); the installed shape is
pressed by the knife edges of ../_cf.py. Frame: mm, axis z, origin on the gasket's mid-plane. As sold
(installed=False) it is the flat ring, z from -t/2 to t/2. Installed, it is centered on the joint plane of a
made-up joint (faces meet, Lesker's CF technical note): each knife sinks 0.36 mm into the copper, the
displaced copper fills the clearance to the recess wall and the rest shrinks the bore, so the volume is the
free gasket's. crush() gives the numbers for any pair of flange kinds.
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

VENDOR, PN = "kurt-j-lesker", "GA-0450"
SIZE = "DN63CF"
OD, ID, T = CF.SIZES[SIZE]["gasket"]
DATUMS = dict(mid_plane=dict(origin=[0, 0, 0], normal=[0, 0, 1], xref=[1, 0, 0],
                             note="installed: the joint plane, where the flange faces meet"))


def knives(kinds=("fixed", "fixed")):
    return tuple(CF.knife(SIZE, k) for k in kinds)


def reconstruction(installed: bool = False, kinds=("fixed", "fixed"), gap: float = CF.MADE_UP_GAP) -> cq.Workplane:
    """kinds: the flange above and below the joint plane ('fixed' or 'rotatable')."""
    if not installed:
        return CF.gasket(OD, ID, T)
    ka, kb = knives(kinds)
    return CF.gasket(OD, ID, T, installed=True, knives=(ka, kb), gap=gap,
                     recess_d=min(ka["recess_d"], kb["recess_d"]))


def crush(kinds=("fixed", "fixed"), gap: float = CF.MADE_UP_GAP) -> dict:
    """Knife penetration, copper left between the tips and radial clearance for this gasket in a joint."""
    return CF.joint(SIZE, *kinds, gap=gap, gasket_t=T, gasket_od=OD, gasket_id=ID)


def build(source: str = "auto", **kw):
    """(Workplane, source used). Lesker's STEP from cad/vendor-cache/ when part.yaml lists it and the hash
    matches, otherwise the reconstruction. Options (kw) always use the reconstruction."""
    if kw:
        return reconstruction(**kw), "drawing"
    return libcad.choose(HERE, reconstruction, source)


if __name__ == "__main__":
    print(PN, round(sum(s.Volume() for s in build()[0].solids().vals()) / 1000, 2), "cm3")
