"""Accu-Glass Products 100791 (9D-8TC-K40): ISO NW40 KF flange with a 9D-4TC feedthrough, four type K
pairs (chromel pins on one row, alumel on the other), so a thermocouple passes the flange without a copper
junction. Our reconstruction, and the vendor STEP when cached.

Sources: Accu-Glass drawing 100791.pdf (rev A, 11/11/2009) and STEP 100791_agp_3.zip from the product
page's Downloads tab (fetched 2026-12-10; not committed: the drawing prohibits reproduction). The drawing
gives the same flange (dia 2.16, .20 thick) and depth (.59) as the 9D-K40 (100201), and the maker's STEP
draws the same body (measured, issue 48), so own() reuses 100201's reconstruction, jackscrew holes included, with
this part's eight thermocouple pins: 0.99 mm across with r 0.46 rounded tips, from z -1.07 to -13.26, on the 9D
layout less its center pin. As for 100201, the default keeps the drawing's depth and the D-sub standard's pin rows,
and own(cad_true=True) draws the STEP's. Frame: axis z, the seal face at z = 0 facing the vacuum (+z); the air-side
shell toward -z; the D's long axis along x.
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))   # cad/library: libcad
ROOT = HERE.parents[3]
CACHE = ROOT / "cad/vendor-cache/accu-glass/100791/100791 AGP.stp"
_s = importlib.util.spec_from_file_location("ag_100201", HERE.parent / "100201" / "build.py")
base = importlib.util.module_from_spec(_s)
_s.loader.exec_module(base)

DEPTH_TOTAL = base.DEPTH_TOTAL
CHROMEL_ROW_Y, ALUMEL_ROW_Y = 1.42, -1.42      # drawing: chromel pins on the upper row, alumel on the lower
TC_PIN_D, TC_PIN_TIP, TC_PIN_ENDS = 0.9906, 0.4572, (1.0668, 13.2588)   # measured on the STEP (issue 48)
# the STEP turns the insert 0.085 deg about z against the flange and sets the flange 0.04 mm off the insert's axis:
# vendor() turns the file back by that much and splits the offset, so both sit within 0.03 mm of this frame
STEP_TURN_DEG, STEP_SHIFT_Y = -0.0847, -0.0343
RIM_SHIFT = -0.123      # the STEP sets the rim lettering (as 100201's) 0.123 mm further along the text, measured


def _pins(cad_true: bool):
    if cad_true:
        return [(x, base.PINS_STEP[0][1]) for x in (-5.537, -2.7685, 2.7685, 5.537)] + \
               [(x, base.PINS_STEP[-1][1]) for x in (-4.153, -1.3845, 1.3845, 4.153)]
    return [(x, CHROMEL_ROW_Y) for x in (-5.54, -2.77, 2.77, 5.54)] + \
           [(x, ALUMEL_ROW_Y) for x in (-4.155, -1.385, 1.385, 4.155)]


def own(cad_true: bool = False, markings: bool = False):
    """100201's body with the eight thermocouple pins; cad_true as there (the STEP's depth, pin rows and holes);
    markings: the maker's name engraved on the rim, as 100201's."""
    return base.own(cad_true=cad_true, pins=_pins(cad_true), pin_d=TC_PIN_D, pin_tip=TC_PIN_TIP,
                    pin_ends=TC_PIN_ENDS, markings=markings, rim_shift=RIM_SHIFT)


def vendor():
    if not CACHE.exists():
        return None
    # same frame as 100201 once turned 90 deg about z (the file has the D's long axis along y), then squared to the
    # insert (STEP_TURN_DEG, STEP_SHIFT_Y; issue 48)
    v = cq.importers.importStep(str(CACHE)).rotate((0, 0, 0), (0, 0, 1), 90)
    return v.rotate((0, 0, 0), (0, 0, 1), STEP_TURN_DEG).translate((0, STEP_SHIFT_Y, 0))


def build(source: str = "auto", **kw):
    """(workplane, source used), the cad/library/libcad.py convention: the maker's CAD from the cache for "vendor",
    otherwise own(), the reconstruction ("drawing"). "auto" keeps the reconstruction too while part.yaml marks the
    file fidelity_only (it is: the STEP's depth and pin rows depart from the drawing; issue 48), as libcad.choose
    does."""
    import libcad as _L          # the render guard: renders and CNT_VENDOR_CAD=off keep the reconstruction (issue 48)
    if source == "vendor" or (source == "auto" and _L.vendor_allowed() and not _L._surfaces_only(HERE)):
        v = vendor()
        if v is not None:
            _L.VENDOR_USED.add(_L.ref_of(HERE))   # arms libcad's write guard in this process
            return v, "vendor"
        if source == "vendor":
            raise FileNotFoundError("vendor CAD not cached: run cad/library/fetch_vendor_cad.py")
    return own(**kw), "drawing"


DATUMS = {
    "seal_face": dict(origin=(0.0, 0.0, 0.0), normal=(0, 0, 1)),
    "vacuum_pins": dict(origin=(0.0, 0.0, -base.RECESS_DEPTH), normal=(0, 0, 1),
                        note="row y = +1.42 chromel, y = -1.42 alumel"),
    "air_connector": dict(origin=(0.0, 0.0, -DEPTH_TOTAL), normal=(0, 0, -1)),
    "vacuum_jackscrews": base.DATUMS["vacuum_jackscrews"],
}
