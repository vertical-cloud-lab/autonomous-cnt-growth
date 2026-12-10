#!/usr/bin/env python3
"""Agilent KASW025025: adapter, KF25 (NW25) flange to 1/4 in. Swagelok tube fitting, 304L SS.

No vendor CAD or drawing reachable: agilent.com returned HTTP 403 to the runner on 2026-12-10 (the part's
store page and the Swagelok-adapter family page). Envelope reconstruction, low confidence except the
flange: KF25 flange OD 40.0 mm and 15 deg clamping taper per ISO 2861 (matches Lesker's listing for the
mating QF25-100-T flange, "1.57 in / 39.88 mm OD"); the Swagelok end uses MS-01-140 (D 0.60 in., nut 9/16 in.).
Body length (KF face to tube stop 34 mm) is an agent estimate; fetch Agilent's drawing through the lab Pi.
Frame: KF sealing face at z = 0 facing +Z, adapter below, tube port pointing -Z. Units: mm.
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

STOP = 34.0        # KF face to the tube stop (agent estimate, low)
FLANGE_OD = 1.57 * S.IN   # 39.88, Lesker's KF25 OD (vacuum_flanges.KF)


HUB_D = 19.05      # hub behind the flange taper (agent estimate, low)
HUB_END = -20.0    # where the hub meets the Swagelok hex (agent estimate, low)


def drawing() -> cq.Workplane:
    # KF25 flange from the shared ISO-KF profile (cad/library/standards/vacuum_flanges.py: Lesker's OD 1.57 in.,
    # rim, 15 deg clamp taper, ring-lip counterbore), so the task-1 QF25-100-SRV ring and QF25-100-C clamp mate
    zt = V.kf_flange_depth("KF25", HUB_D)
    fl = V.kf_flange("KF25", HUB_D, 4.8, hub_len=-HUB_END - zt).val()
    hexb = S.hex_prism(0.5 * S.IN, -(STOP + S.HEX_TOP), STOP + S.HEX_TOP + HUB_END + 0.1)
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
