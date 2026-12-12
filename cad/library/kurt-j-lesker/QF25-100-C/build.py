"""Kurt J. Lesker QF25-100-C: CLAMP, ALUMINUM, QF25, CAST (KF25 hinged clamp, swing bolt, wing nut).

Reconstruction 12 (KF and ISO hardware). Measured on Lesker's own CAD (the product page's 3D viewer model, decoded and measured in /tmp; never committed or
rendered) and checked against Lesker's spec table.
Lesker's QF25-100-C Lesker's QF25 model is a simplified envelope (ring, ears, pin and bolt lines, a block nut, in inches): those are kept, and
the groove bottom, hinge link, swing bolt, washer and wing nut follow the detailed QF16 model (rule).
Every dimension's source, uncertainty and the measured-versus-rule split are in part.yaml and
../kf_recon/measured.yaml; ../RECONSTRUCTION-KF-ISO.md has the method and the fit to Lesker's own models.
Frame: joint axis z, joint plane z = 0; the swing bolt and wing nut at the +y end (bolt along +x, nut on +x),
the hinge at the -y end, the half rings split by the plane x = 0.
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import cadquery as cq

_s = importlib.util.spec_from_file_location("lesker_kf", Path(__file__).resolve().parent.parent / "_kf.py")
kf = importlib.util.module_from_spec(_s)
_s.loader.exec_module(kf)
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import libcad  # noqa: E402

VENDOR, PN = "kurt-j-lesker", "QF25-100-C"

SIZE = "KF25"
# The groove flank (14.5 deg, measured on QF16 and QF50) bears with its inner edge on the flange's 15 deg taper for
# faces kf.SEAT_GAP apart (the subsystem models' 4.0 mm; Lesker draws its clamps fully closed, 0.1 to 0.2 mm deeper).


# Lesker's STEP is a simplified envelope that turns the wing nut 90 deg on its bolt (wings along the joint axis) and
# draws the ring as a thin-walled channel with no V-groove. cad_true=True turns the nut as the file does, for the
# fidelity check only; the channel is not drawn (a clamp without a groove cannot seat a KF joint). The default, used
# by the assemblies, keeps the nut's wings in the joint plane and the groove.
CAD_TRUE = dict(nut=dict(kf.CLAMP[SIZE]["nut"], twist=90.0))


def own_parts(gap: float = kf.SEAT_GAP, cad_true: bool = False) -> dict:
    """The clamp's nine pieces: two half rings, hinge link, two hinge pins, pivot pin, swing bolt, washer, wing nut."""
    return kf.clamp_parts(SIZE, gap, **(CAD_TRUE if cad_true else {}))


def reconstruction(gap: float = kf.SEAT_GAP, cad_true: bool = False) -> cq.Workplane:
    """The closed clamp as one compound, its groove seated on flanges `gap` apart (cad_true: the file's nut pose)."""
    return kf.clamp(SIZE, gap=gap, **(CAD_TRUE if cad_true else {}))


own = reconstruction
CONTACT = kf.clamp_contact(SIZE)
DATUMS = dict(mid_plane=dict(origin=[0, 0, 0], normal=[0, 0, 1], xref=[1, 0, 0],
                             note="joint plane; the faces sit at -/+ kf.JOINT_GAP / 2; wing nut at the +y end"),
              **kf.clamp_datums(SIZE))

def vendor():
    return None


def build(source: str = "auto", **kw):
    """(workplane, source used), the cad/library/libcad.py convention: Lesker's STEP from cad/vendor-cache/ when
    part.yaml lists it and the hash matches, otherwise the reconstruction ("drawing"). Options (kw) always use the
    reconstruction."""
    if kw:
        return reconstruction(**kw), "drawing"
    return libcad.choose(Path(__file__).parent, reconstruction, source)


if __name__ == "__main__":
    print(PN, round(sum(s.Volume() for s in build()[0].solids().vals()) / 1000, 3), "cm3")
