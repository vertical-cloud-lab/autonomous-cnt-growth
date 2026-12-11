"""Edmund Optics #65-205, 470 nm CWL, 10 nm FWHM, OD 4.0 hard-coated bandpass filter, 50 mm dia.

Part frame: +Z along the optical axis, origin at the center of the mount ring's face toward the lens,
ring face toward the object at z = 5.00. Reconstruction from the Edmund page and drawing: black
anodized ring 50.00 (+0.0/-0.1) dia x 5.0 (+/-0.1) thick, clear aperture 45 mm, glass 3.5 +/- 0.5 mm.
The lip, the glass's seat and the retaining ring are measured on Edmund's STEP (issue 48), which draws three solids:
the ring (a 45.21 mm front lip 0.38 thick, the glass seat with a small undercut, a 49.09 mm bore), the 48.8 mm glass
on the lip, and a 0.38 mm retaining ring behind it.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import libcad as L  # noqa: E402

D, T, CA, GLASS_T = 50.00, 5.00, 45.0, 3.5
# measured on Edmund's STEP (issue 48); the STEP's ring is 5.0038 thick (0.197 in.), the drawing's 5.0 kept
LIP_D, LIP_T = 45.212, 0.381               # front lip: aperture and thickness (the glass sits on it)
SEAT_D, SEAT_TOP = 49.2126, 0.6858         # undercut at the glass seat
BORE_D = 49.0856                           # the ring's bore behind the seat
GLASS_D = 48.8
RET_OD, RET_ID, RET_T = 48.9458, 45.339, 0.381   # retaining ring behind the glass
DATUMS = {"face_lens_side": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0)},
          "face_object_side": {"origin": (0.0, 0.0, T), "normal": (0.0, 0.0, 1.0)},
          "edge": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, 1.0), "diameter": D, "clear_aperture": CA}}


def drawing():
    """Ring, glass and retaining ring, three solids as in Edmund's STEP."""
    import cadquery as cq
    ring = L.revolve_profile([(LIP_D / 2, 0.0), (D / 2, 0.0), (D / 2, T), (BORE_D / 2, T), (BORE_D / 2, SEAT_TOP),
                              (SEAT_D / 2, SEAT_TOP), (SEAT_D / 2, LIP_T), (LIP_D / 2, LIP_T)]).val()
    glass = L.cyl(GLASS_D / 2, LIP_T, LIP_T + GLASS_T).val()
    ret = L.ring(RET_OD / 2, RET_ID / 2, LIP_T + GLASS_T, LIP_T + GLASS_T + RET_T).val()
    return cq.Workplane("XY").newObject([cq.Compound.makeCompound([ring, glass, ret])])


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)
