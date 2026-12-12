"""Kurt J. Lesker QF40-150-C: KF40 cast aluminum hinged clamp with wing nut.

Reconstruction 12 (KF and ISO hardware). Measured on Lesker's own CAD (the product page's 3D viewer model, decoded and measured in /tmp; never committed or
rendered) and checked against Lesker's spec table.
Lesker's QF40-150-C the model is another maker's casting with a 3/16 in. swing bolt; its groove is two broken shells, so the groove
follows the QF16/QF50 rule.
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

VENDOR, PN = "kurt-j-lesker", "QF40-150-C"

SIZE = "KF40"
# The groove flank (14.5 deg, measured on QF16 and QF50) bears with its inner edge on the flange's 15 deg taper for
# faces kf.SEAT_GAP apart (the subsystem models' 4.0 mm; Lesker draws its clamps fully closed, 0.1 to 0.2 mm deeper).


# Lesker's STEP draws the groove bottom at r 27.026 (measured, issue 48), 2.16 mm inside the rule's r 29.188 and
# inside the KF40 flange rims, so the clamp could not close on a joint: the drawing-true default keeps the rule, and
# cad_true=True draws the file's groove bottom for the fidelity check only.
CAD_TRUE = dict(bot_r=27.026)


def own_parts(gap: float = kf.SEAT_GAP, cad_true: bool = False) -> dict:
    """The clamp's nine pieces: two half rings, hinge link, two hinge pins, pivot pin, swing bolt, washer, wing nut."""
    return kf.clamp_parts(SIZE, gap, **(CAD_TRUE if cad_true else {}))


def reconstruction(gap: float = kf.SEAT_GAP, cad_true: bool = False) -> cq.Workplane:
    """The closed clamp as one compound, its groove seated on flanges `gap` apart (cad_true: the file's groove)."""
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
