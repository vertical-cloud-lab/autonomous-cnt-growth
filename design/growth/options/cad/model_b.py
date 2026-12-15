"""Option B: today's cold-wall cell heated from both sides (issue 84, child 1).

The challenger to option C in DEC-340 (agent-proposed). Guzman de Villoria et al. 2009 found that heating the
substrate from below only gave "sparse and unaligned CNT forests regardless of various pre-heater and heater
temperature combinations", and that a second heater above the substrate fixed it. Option B adds that heater to
today's cell (design/growth/cad/model.py, unchanged): a second HeatWave 102746-01 button, face down, 8 mm above the
coupon's top face, on its own Accu-Glass 100800 stage flange on the cross's +z port. Today's top reducer, nipple and
blank (G18 to G20) come off; the top port is the heater's.

The top stage is today's bottom stage (cad/library/heatwave-labs/102746/stage.py, as model.py places it) mirrored
about a horizontal plane, so its heater face sits 8 mm above the coupon, with its flange on the +z port and its posts
13.9 mm longer than the bottom stage's. Its wires, beads and in-line connectors are not drawn (FIDELITY).

Run:  python design/growth/options/cad/model_b.py --out design/growth/options/cad/out
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import cadquery as cq
import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "design" / "growth" / "cad"))
import model as G  # noqa: E402  today's cell, unchanged

PB = yaml.safe_load((HERE.parent / "params.yaml").read_text())["option_b"]
GAP = PB["top_heater"]["face_gap_to_coupon"]          # 8.0 mm, heater face to the coupon's top
HEATER_GROUP = ["heater_body", "heater_element", "heater_leads", "heater_tc", "stage_clamp_px", "stage_clamp_mx",
                "stage_screws", "stage_plate", "stage_shield_lower", "stage_shield_upper", "stage_posts"]
FLANGE_GROUP = ["stage_flange", "stage_feedthrough_pins", "stage_connector", "stage_contacts", "stage_post_studs"]
REMOVED = ["top_reducer", "top_nipple", "top_blank", "hw_top"]   # hw_top: the reducer and nipple joints
BOM_TOP = {"heater_body": "GB01", "heater_element": "GB01", "heater_leads": "GB01", "heater_tc": "GB02",
           "stage_clamp_px": "GB05", "stage_clamp_mx": "GB05", "stage_screws": "GB05", "stage_plate": "GB05",
           "stage_shield_lower": "GB05", "stage_shield_upper": "GB05", "stage_posts": "GB05",
           "stage_flange": "GB03", "stage_feedthrough_pins": "GB03", "stage_connector": "GB04", "stage_contacts": "GB04",
           "stage_post_studs": "GB05"}
_CACHE: dict = {}


def solid(P, k) -> cq.Shape:
    s = P[k]["shape"]
    return s.val() if isinstance(s, cq.Workplane) else s


def build(p: G.Params = G.Params()) -> tuple[dict, dict]:
    """Today's cell with the top stage added and the top reducer stack removed. Returns (parts, info)."""
    key = repr(p)
    if key in _CACHE:
        return dict(_CACHE[key][0]), dict(_CACHE[key][1])
    P = G.build(p)
    z_coupon_top = solid(P, "substrate").BoundingBox().zmax
    z_face_bottom = solid(P, "heater_body").BoundingBox().zmax          # the bottom button's face (-12.0)
    z_face_top = z_coupon_top + GAP
    zm = (z_face_bottom + z_face_top) / 2                                 # mirror plane
    port_face = G.Params().cross_c2f                                      # +z port face (104.775)
    z_flange_mirrored = 2 * zm - solid(P, "stage_flange").BoundingBox().zmax   # where the mirrored flange face lands
    lift = port_face - z_flange_mirrored                                  # the flange group moves up by this much
    mir = cq.Matrix([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, -1, 2 * zm]])
    T: dict = {}
    for k in HEATER_GROUP + FLANGE_GROUP:
        if k not in P:
            continue
        s = solid(P, k).transformGeometry(mir)
        if k in FLANGE_GROUP:
            s = s.translate(cq.Vector(0, 0, lift))
        T["top_" + k] = dict(shape=cq.Workplane("XY").newObject([s]), material=P[k]["material"], color=P[k]["color"],
                             opacity=P[k].get("opacity", 1.0), bom=BOM_TOP[k], step=15, explode=(0, 0, 300))
    # post extensions: each mirrored post continued up to the moved flange
    ext = []
    zp_top = solid(P, "stage_posts").transformGeometry(mir).BoundingBox().zmax
    for sol in solid(P, "stage_posts").transformGeometry(mir).Solids():
        b = sol.BoundingBox()
        r = min(b.xlen, b.ylen) / 2
        ext.append(cq.Solid.makeCylinder(r, lift, cq.Vector((b.xmin + b.xmax) / 2, (b.ymin + b.ymax) / 2, zp_top)))
    T["top_post_extensions"] = dict(shape=cq.Workplane("XY").newObject([cq.Compound.makeCompound(ext)]),
                                    material="stainless 304", color=P["stage_posts"]["color"], opacity=1.0, bom="GB05",
                                    step=15, explode=(0, 0, 300))
    # the +z joint: the same GA-0450 gasket and bolts as the -z stage joint (hw_stage), mirrored about the cross center
    T["top_hw_stage"] = dict(shape=cq.Workplane("XY").newObject([solid(P, "hw_stage").transformGeometry(
        cq.Matrix([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, -1, 0]]))]), material="stainless 304", color=P["hw_stage"]["color"],
        opacity=1.0, bom="GB06", step=15, explode=(0, 0, 300))
    for k in REMOVED:
        P.pop(k, None)
    P.update(T)
    info = dict(z_coupon_top=round(z_coupon_top, 2), z_face_top=round(z_face_top, 2), mirror_plane=round(zm, 3),
                flange_lift=round(lift, 2), removed=REMOVED)
    _CACHE[key] = (P, info)
    return dict(P), dict(info)


def bb_overlap(A, B, pad=0.0) -> bool:
    return not (A.xmax + pad < B.xmin or B.xmax + pad < A.xmin or A.ymax + pad < B.ymin or B.ymax + pad < A.ymin
                or A.zmax + pad < B.zmin or B.zmax + pad < A.zmin)


def min_dist(a: cq.Shape, b: cq.Shape) -> float:
    from OCP.BRepExtrema import BRepExtrema_DistShapeShape
    d = BRepExtrema_DistShapeShape(a.wrapped, b.wrapped)
    d.Perform()
    return d.Value()


# designed contacts: today's stage contacts (model.py STAGE_CONTACTS) under the top_ names, the post extensions, and
# the +z joint (the flange's knife edge in the uncrushed gasket is bounded at 150 mm3, as model.py bounds the -z one)
ALLOWED = {frozenset("top_" + G.STAGE_PARTS[n][0] for n in x) for x in G.STAGE_CONTACTS}
ALLOWED |= {frozenset(x) for x in [("top_stage_posts", "top_post_extensions"), ("top_post_extensions", "top_stage_flange"),
                                   ("top_post_extensions", "top_stage_post_studs")]}
BOUNDED = {frozenset(("top_hw_stage", "top_stage_flange")): 150.0}


def check(p: G.Params = G.Params()) -> tuple[list, dict]:
    P, info = build(p)
    R = []
    top = [k for k in P if k.startswith("top_")]
    others = [k for k in P if not k.startswith("top_") and P[k]["bom"] is not None]
    # 1. interference: every top-stage part against everything else and against each other
    hits = []
    for a in top:
        A = solid(P, a)
        for b in others + [t for t in top if t > a]:
            if frozenset((a, b)) in ALLOWED:
                continue
            B = solid(P, b)
            if not bb_overlap(A.BoundingBox(), B.BoundingBox()):
                continue
            v = A.intersect(B).Volume()
            if v > BOUNDED.get(frozenset((a, b)), 1e-3):
                hits.append(f"{a}/{b} {v:.0f} mm3")
    R.append(("interference: top stage against the cell and itself", not hits, "none" if not hits else "; ".join(hits[:8])))
    # 2. the top stage goes in from above: everything below the +z flange face must pass the arm's bore (model.py's rule)
    r_bore = p.cross_tube_od / 2 - p.cross_wall
    r_max = 0.0
    for k in top:
        if k in ("top_stage_flange", "top_stage_feedthrough_pins", "top_hw_stage"):
            continue
        for vx in P[k]["shape"].vertices().vals():
            if vx.Z < p.cross_c2f - 0.01:
                r_max = max(r_max, (vx.X ** 2 + vx.Y ** 2) ** 0.5)
    R.append(("top stage passes the +z arm's bore", r_bore - r_max >= p.min_insert_clearance,
              f"{r_bore - r_max:.1f} mm radial (widest {2 * r_max:.1f} mm); limit {p.min_insert_clearance} mm"))
    # 3. load path: carrier and coupon, lifted 4 mm, against the top stage at 41 positions (today's path)
    car0, sub0 = solid(P, "carrier"), solid(P, "substrate")
    worst = (1e9, "")
    for i in range(41):
        t = i / 40
        y_off, z_off, _ = G.load_pose(p, t)
        mv = cq.Vector(0, y_off, z_off)
        for nm, s in (("carrier", car0.translate(mv)), ("coupon", sub0.translate(mv))):
            for k in top:
                T = solid(P, k)
                if not bb_overlap(s.BoundingBox(), T.BoundingBox(), pad=6.0):
                    continue
                d = min_dist(s, T)
                if d < worst[0]:
                    worst = (d, f"{nm} to {k} at t = {t:.3f}")
    R.append(("robot load path under the top heater (limit 3.0 mm)", worst[0] >= 3.0, f"{worst[0]:.2f} mm, {worst[1]}"))
    # 4. camera line of sight: forest band (coupon top to 4 mm above it) to the +y viewport glass
    zc = info["z_coupon_top"]
    sb = solid(P, "substrate").BoundingBox()
    glass_y = solid(P, "viewport_glass").BoundingBox().ymin
    field = cq.Solid.makeBox(14.2, glass_y - sb.ymax, 4.0, cq.Vector(-7.1, sb.ymax, zc))
    blocked = [k for k in top if bb_overlap(field.BoundingBox(), solid(P, k).BoundingBox())
               and field.intersect(solid(P, k)).Volume() > 0.5]
    R.append(("side camera still sees the forest band (coupon top to 4 mm above it)", not blocked,
              "clear" if not blocked else ", ".join(blocked)))
    # 5. face gap, 6. top heater to the viewport glass, 7. to the gate seal (today's 50 mm rule)
    gap = solid(P, "top_heater_body").BoundingBox().zmin - zc
    R.append(("top heater face 8 mm above the coupon", abs(gap - GAP) < 0.05, f"{gap:.2f} mm"))
    dg = min_dist(solid(P, "top_heater_body"), solid(P, "viewport_glass"))
    R.append(("viewport glass 50 mm or more from the top heater", dg >= 50.0, f"{dg:.1f} mm"))
    dg2 = min_dist(solid(P, "top_heater_body"), solid(P, "gate_valve_gate"))
    R.append(("gate seal 60 mm or more from the top heater", dg2 >= p.min_gate_from_heater, f"{dg2:.1f} mm"))
    # 8. the top port's other claimants (IF-07): the probe and top-down sensors lose it
    R.append(("top port free for the in-situ probe or a top-down sensor (IF-07)", False,
              "taken by the top heater: the probe and any top-down sensor need another way in (a bored heater, quote)"))
    return R, info


def export_step(out: Path) -> Path:
    """The parts option B adds (the top stage and its joint), in today's cell frame; the rest is today's cell STEP."""
    P, _ = build()
    comp = cq.Compound.makeCompound([solid(P, k) for k in P if k.startswith("top_")])
    f = out / "option_b_top_stage_revA.step"
    cq.exporters.export(cq.Workplane("XY").newObject([comp]), str(f))
    return f


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=HERE / "out")
    ap.add_argument("--no-step", action="store_true")
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    R, info = check()
    lines = ["# Option B model checks", "", f"Generated by `model_b.py` ({time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime())}),"
             f" {time.time() - t0:.0f} s. Today's cell (`design/growth/cad/model.py`, unchanged) with a mirrored top stage.",
             "Check 7 records a known cost of option B, not a modeling error.", "",
             "| Check | Result | Detail |", "|---|---|---|"]
    lines += [f"| {n} | {'pass' if r else 'FAIL'} | {d} |" for n, r, d in R]
    lines += ["", "```json", json.dumps(info, indent=1), "```"]
    (a.out / "report_b.md").write_text("\n".join(lines) + "\n")
    (a.out / "info_b.json").write_text(json.dumps(dict(checks=[dict(name=n, ok=r, detail=d) for n, r, d in R], **info), indent=1))
    if not a.no_step:
        export_step(a.out)
    print("\n".join(lines))
    # exit 0 when every check but the IF-07 note passes
    return 0 if all(r for n, r, _ in R if not n.startswith("top port free")) else 1


if __name__ == "__main__":
    raise SystemExit(main())
