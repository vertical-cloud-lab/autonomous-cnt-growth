#!/usr/bin/env python3
"""Agilent KASW025025: adapter, KF25 (NW25) flange to 1/4 in. Swagelok tube fitting, 304L SS.

No vendor CAD or drawing reachable: agilent.com returns HTTP 403 to the runner and to the lab tunnel (store
page, Swagelok-adapter family page), and the Wayback copy of Agilent's vacuum-components catalog stops at
1 MiB. Agilent's product listing (search-engine copy, 2026-12-10) gives the one published body number:
1.47 in. long, the same for KASW025040 (NW40), and 1.77 in. for the 1/2 in. KASW050025. Read here as the KF
sealing face to the back of the finger-tight nut, which puts the tube stop at 1.47 in. - D 0.60 in. = 22.10 mm
(if the listing excludes the nut, the stop moves 7.2 mm further out; see part.yaml).
The KF25 flange is the shared ISO-KF profile (Lesker's OD 1.57 in., 15 deg clamp taper; the QF25-100-SRV ring
and QF25-100-C clamp mate with it); the Swagelok end is MS-01-140 (D 0.60 in., 9/16 in. nut, 1/2 in. hex). The
neck and hex lengths are agent estimates. Frame: KF sealing face at z = 0 facing +Z, adapter below, tube port
pointing -Z. Units: mm.
"""
from __future__ import annotations

import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "swagelok"))
import _swagelok as S  # noqa: E402
sys.path.insert(0, str(HERE.parents[1] / "standards"))
import vacuum_flanges as V  # noqa: E402

OVERALL = 1.47 * S.IN     # 37.34: KF face to the finger-tight nut's back face (Agilent listing, 1.47 in. long)
STOP = OVERALL - S.INSERT_D   # 22.10: KF face to the tube stop (D = 0.60 in., MS-01-140)
FLANGE_OD = 1.57 * S.IN   # 39.88, Lesker's KF25 OD (vacuum_flanges.KF)
HUB_D = 19.05      # neck behind the flange taper (agent estimate, low)
HEX_L = 10.0       # 1/2 in. body hex, from the Swagelok body face back toward the flange (agent estimate, low)
HEX_FACE = -(STOP + S.BODY_FACE)   # -19.40: body hex face toward the nut (BODY_FACE -2.7 behind the stop)
HUB_END = HEX_FACE + HEX_L         # -9.40: where the neck meets the hex


def drawing() -> cq.Workplane:
    # KF25 flange from the shared ISO-KF profile (cad/library/standards/vacuum_flanges.py: Lesker's OD 1.57 in.,
    # rim, 15 deg clamp taper, ring-lip counterbore), so the task-1 QF25-100-SRV ring and QF25-100-C clamp mate
    zt = V.kf_flange_depth("KF25", HUB_D)
    fl = V.kf_flange("KF25", HUB_D, 4.8, hub_len=-HUB_END - zt).val()
    hexb = S.hex_prism(S.BODY_HEX, HEX_FACE, HUB_END - HEX_FACE + 0.1)
    body = S.fuse([fl, hexb]).cut(S.zcyl(4.8, -STOP - 1, STOP + 2))
    return cq.Workplane().add(S.assemble(body, [S.tube_port(STOP, (0, 0, -1))]))


def datums() -> dict:
    return {"ports": {"tube": S.port_datum(STOP, (0, 0, -1))},
            "kf_face": {"point": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, 1.0), "size": "KF25"}}


def build(source: str = "auto"):
    """(cadquery.Workplane, source used) in the part frame, per cad/library/libcad.py."""
    return S.lib_build(HERE, drawing, source)


DATUMS = datums()


if __name__ == "__main__":
    S.cli(drawing, "Agilent KASW025025 KF25 to 1/4 in. Swagelok adapter (envelope reconstruction)", datums)
