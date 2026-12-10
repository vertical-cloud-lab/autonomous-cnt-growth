"""Self-checks of build.py: pairwise interference of the colored parts (covered and open), the published
dimensions (80 mm hang-down spacing, NW10 30 mm OD and 10 mm bore, S35 35 mm seat), parts inside the plate's
footprint where they must be, and the envelope. Writes results/model_check.json; exit 1 on a failure."""
from __future__ import annotations

import importlib.util
import itertools
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("mk2m5_build", HERE.parent / "build.py")
B = importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)
L = B.L

ALLOWED = {("ring", "gasket"), ("ring", "cover"), ("plate", "ring"), ("plate", "gasket"), ("plate", "blocks"),
           ("blocks", "screws"), ("plate", "connectors"), ("plate", "fittings"), ("plate", "nw10"),
           ("fittings", "orings_black"), ("fittings", "oring_green"), ("plate", "oring_green"), ("fittings", "dogs"),
           ("plate", "dogs"), ("fittings", "wires"), ("plate", "wires"), ("movement", "coil"), ("beam", "wires"),
           ("plate", "movement"), ("movement", "beam"), ("coil", "beam"), ("oring_green", "dogs"),
           ("movement", "wires"), ("dogs", "wires")}
TOL = 0.5  # mm^3: touching faces and tessellation slivers


def vol(a, b):
    try:
        return a.val().intersect(b.val()).Volume() if len(a.vals()) == 1 and len(b.vals()) == 1 else \
            a.intersect(b).val().Volume()
    except Exception:  # noqa: BLE001
        return float("nan")


def main() -> int:
    out, fails = {"interference": {}, "published": {}, "envelope": {}}, []
    for state in ("covered", "open"):
        P = {k: v[0] for k, v in B.parts(state).items()}
        rows = []
        for a, b in itertools.combinations(sorted(P), 2):
            v = vol(P[a], P[b])
            if v > TOL or math.isnan(v):
                key = tuple(sorted((a, b)))
                ok = key in {tuple(sorted(p)) for p in ALLOWED} and v < 400
                rows.append({"pair": [a, b], "volume_mm3": round(v, 2), "allowed_contact": ok})
                if not ok:
                    fails.append(f"{state}: {a} x {b} {v:.2f} mm3")
        out["interference"][state] = rows
    # the interior is drawn only with the cover off; with the cover on it must still fit inside the cover and ring
    PC, PO = ({k: v[0] for k, v in B.parts(st).items()} for st in ("covered", "open"))
    rows = []
    for a in sorted(set(PO) - set(PC)):
        for b in ("cover", "ring", "gasket"):
            v = vol(PO[a], PC[b])
            rows.append({"pair": [a, b], "volume_mm3": round(v, 2)})
            if v > TOL or math.isnan(v):
                fails.append(f"interior {a} x covered {b} {v:.2f} mm3")
    out["interference"]["interior_inside_covered_head"] = rows
    # published dimensions
    xs = [B.XB - B.S_HANG / 2, B.XB + B.S_HANG / 2]
    out["published"]["hang_down_spacing_mm"] = round(xs[1] - xs[0], 6)
    out["published"]["nw10_od_mm"] = B.NW10_OD
    out["published"]["nw10_bore_mm"] = B.NW10_BORE
    out["published"]["s35_seat_sphere_d_mm"] = 2 * B.S35_R
    if abs(xs[1] - xs[0] - 80.0) > 1e-9 or B.NW10_OD != 30.0 or B.NW10_BORE != 10.0 or B.S35_R != 17.5:
        fails.append("published dimension changed")
    nw = B.nw10_port().val().BoundingBox()
    out["published"]["nw10_model_od_mm"] = round(nw.xlen, 3)
    if abs(nw.xlen - 30.0) > 0.01:
        fails.append(f"NW10 flange OD in the model {nw.xlen:.3f}")
    # placement checks
    for name, (x, y) in {"nw10": B.NW_XY, "fit_minus": (xs[0], B.YB), "fit_plus": (xs[1], B.YB)}.items():
        r = math.hypot(x - B.XC, y - B.YC)
        inside = r + 3.0 < B.RING_RI
        out["envelope"][f"{name}_axis_r_from_cover_axis"] = round(r, 2)
        if not inside:
            fails.append(f"{name} bore not inside the ring's bore (r {r:.1f})")
    d = math.hypot(B.NW_XY[0] - xs[1], B.NW_XY[1] - B.YB)
    out["envelope"]["nw10_to_plus_fitting_axis_mm"] = round(d, 2)
    for x, y in B.HOLES:
        if not (abs(x) + B.HOLE_D / 2 < B.W / 2 and abs(y) + B.HOLE_D / 2 < B.D / 2):
            fails.append(f"hole ({x}, {y}) breaks the plate edge")
    for az in B.BLOCK_AZ:
        a = math.radians(az)
        for r in (B.BLOCK_R_IN, B.BLOCK_R_IN + B.BLOCK_L):
            for w in (-B.BLOCK_W / 2, B.BLOCK_W / 2):
                x = B.XC + r * math.cos(a) - w * math.sin(a)
                y = B.YC + r * math.sin(a) + w * math.cos(a)
                if abs(x) > B.W / 2 + 0.01 or abs(y) > B.D / 2 + 0.01:
                    fails.append(f"block at az {az} overhangs the plate ({x:.1f}, {y:.1f})")
    bb = B.drawing().val().BoundingBox()
    out["envelope"]["covered_bbox_mm"] = [round(bb.xmin, 2), round(bb.xmax, 2), round(bb.ymin, 2), round(bb.ymax, 2),
                                         round(bb.zmin, 2), round(bb.zmax, 2)]
    bo = B.drawing_open().val().BoundingBox()
    out["envelope"]["open_bbox_mm"] = [round(bo.xmin, 2), round(bo.xmax, 2), round(bo.ymin, 2), round(bo.ymax, 2),
                                      round(bo.zmin, 2), round(bo.zmax, 2)]
    out["fails"] = fails
    (HERE / "results/model_check.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
