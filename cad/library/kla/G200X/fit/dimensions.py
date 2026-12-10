#!/usr/bin/env python3
"""The reconstruction's fit table: every reported dimension with its uncertainty, from the joint fit
(fit_result.yaml), its leave-one-view-out refits (jackknife.yaml) and the frame back-projection (frame_from_S1.yaml).

    python dimensions.py [dimensions.yaml]

stat: the main fit's 1-sigma, propagated numerically through the dimension's formula (parameters taken as independent).
sys:  half the largest departure of the dimension among the refits in jackknife.yaml, as for the raw parameters.
total = sqrt(stat^2 + sys^2). pct: total as a percentage of the dimension, or, for a position, of the envelope
dimension along that axis (x: W, y: D, z: closed height). Targets: 1 % for the envelope and mating features,
2 % for the other visible features.

Every length is in the scale of W = 813 mm (the G200 site guide's 32 in), whose own uncertainty (from the
isolator cross-check, 0.74 % in this fit) is common to all of them. total and pct leave it out (it cancels in ratios and in fits to
other KLA drawings at the same scale); total_with_scale and pct_with_scale add it (lengths and positions, not angles).
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
import model_points as mp  # noqa: E402

W = 813.0
# The frame's numbers depend on the S1 camera, which moved when the model put the fixed enclosure's outer face
# 10 mm inside the cabinet's side (stage 6c; before, ac045a0): half that change, as a model-dependence term
FRAME_MODEL = {"base_width": 0.8, "front_arc_radius": 4.8, "arch_width": 0.2, "arch_top_above_platform": 0.1}


def lid_peak(p, deg):
    """Highest z of the lid's side outline (hexagon) rotated to `deg` about the fitted hinge axis."""
    pts = mp.points(p, deg)
    return max(v[2] for k, v in pts.items() if k[0] == "L" and k[1].isdigit())


DIMS = {   # name: (formula of the parameter dict p, kind, axis for positions, target %, provenance)
    "width_W": (lambda p: W, "envelope", None, 1, "input: G200 site guide, 32 in (S5); see width_check_from_isolator"),
    "width_check_from_isolator": (lambda p: 457.0 * W / p["iso_w"], "envelope", None, 1,
                                  "W implied by the BM-8 catalog width (457 mm, S13) and the measured isolator/cabinet ratio"),
    "depth_D": (lambda p: p["D"], "envelope", None, 1, "joint fit"),
    "top_z": (lambda p: p["tz"], "envelope", None, 1, "joint fit: top of the lid and the fixed strip"),
    "height_closed": (lambda p: p["tz"] + p["hdz"] + 7.0, "envelope", None, 1,
                      "top of the hinge knuckles: the fitted hinge axis plus their 7 mm radius (build.py)"),
    "lid_peak_at_fitted_angle": (lambda p: lid_peak(p, p["_lid"]), "envelope", None, 1,
                                 "the fitted lid outline rotated to S1's fitted lid angle (build.py's datum lid_swing_peak.rendered, "
                                 "with the fittings, agrees within 1 mm)"),
    "enclosure_floor_z": (lambda p: p["zc"], "mating", "z", 1, "joint fit: isolator seat, cabinet top"),
    "hinge_axis_y": (lambda p: p["hy"] + p["hdy"], "mating", "y", 1, "joint fit"),
    "hinge_axis_z": (lambda p: p["tz"] + p["hdz"], "mating", "z", 1, "joint fit"),
    "isolator_top_z": (lambda p: p["zc"] + p["iso_h"], "mating", "z", 1, "joint fit: frame seat"),
    "isolator_x": (lambda p: p["iso_x"], "mating", "x", 1, "joint fit"),
    "isolator_front_y": (lambda p: p["iso_yf"], "mating", "y", 1, "joint fit"),
    "loading_opening_inner_width": (lambda p: W - 2 * p["t_wall"], "mating", None, 1,
                                    "W less two fixed walls (joint fit: S1's wall top-face edges)"),
    "wall_thickness": (lambda p: p["t_wall"], "visible", None, 2, "joint fit: S1's wall top-face edges"),
    "wall_top_outer_inset": (lambda p: p["w_in"], "visible", "x", 2,
                             "joint fit: the wall's outer face inside the cabinet's side (build.py: 12 mm, the lid panel)"),
    "lid_open_angle_S1_deg": (lambda p: p["_lid"], "visible", None, 2, "joint fit, S1 camera"),
    "lid_lip_height": (lambda p: p["lip_z"] - p["zc"], "visible", None, 2, "joint fit"),
    "lid_slant_length": (lambda p: math.hypot(p["slant_y"] - p["fy"], p["tz"] - p["lip_z"]), "visible", None, 2, "joint fit"),
    "lid_top_depth": (lambda p: p["hy"] - p["slant_y"], "visible", None, 2, "joint fit"),
    "lid_rear_edge_height": (lambda p: p["tz"] - p["sz"], "visible", None, 2, "joint fit"),
    "lid_side_bottom_edge": (lambda p: p["y6"] - p["fy"], "visible", None, 2, "joint fit"),
    "lid_front_setback_fy": (lambda p: p["fy"], "visible", "y", 2, "joint fit: lid front behind the cabinet front"),
    "wall_split_top_above_floor": (lambda p: p["wsz"] - p["zc"], "visible", None, 2, "joint fit"),
    "tile_border": (lambda p: p["tile_b"], "visible", None, 2, "joint fit"),
    "window_width": (lambda p: p["win_x1"] - p["win_x0"], "visible", None, 2, "joint fit (S1's window edges, S2c, V1)"),
    "window_height": (lambda p: p["win_z1"] - p["win_z0"], "visible", None, 2, "joint fit (S1's window edges, S2c, V1)"),
    "window_center_x": (lambda p: (p["win_x1"] + p["win_x0"]) / 2, "visible", "x", 2, "joint fit (S1's window edges, S2c, V1)"),
    "isolator_width": (lambda p: p["iso_w"], "visible", None, 2, "joint fit (catalog BM-8: 457)"),
    "isolator_height": (lambda p: p["iso_h"], "visible", None, 2, "joint fit (catalog BM-8: 117; the 6 % of the old model)"),
    "door_latch_x": (lambda p: p["latch_x"], "visible", "x", 2, "joint fit (S2c only)"),
    "door_latch_z": (lambda p: p["latch_z"], "visible", "z", 2, "joint fit (S2c only)"),
}


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "dimensions.yaml"
    fit = yaml.safe_load(open(HERE / "fit_result.yaml"))
    jk = yaml.safe_load(open(HERE / "jackknife.yaml"))
    fr = yaml.safe_load(open(HERE / "frame_from_S1.yaml"))["frame_from_S1"]
    ann = yaml.safe_load(open(HERE / "annotations.yaml"))
    base = dict(mp.START); base.update(ann.get("fixed") or {})
    p0 = dict(base); p0.update({k: v[0] for k, v in fit["params"].items()})
    sd = {k: v[1] for k, v in fit["params"].items()}
    lid, lid_sd = fit["views"]["S1"]["lid_deg"]
    p0["_lid"] = lid; sd["_lid"] = lid_sd
    refits = {}
    for k, v in jk["params"].items():
        for name, val in v["refits"].items():   # None: the refit's views do not determine the parameter
            if name in (v.get("noise") or []):  # departure within the refit's own scatter: no systematic
                val = p0[k]
            refits.setdefault(name, dict(p0))[k] = float("nan") if val is None else val
    if "S1_lid_deg" in jk:
        lr = jk["S1_lid_deg"].get("refits") or {}
        if isinstance(lr, list):        # the refits that keep S1, in jackknife.yaml's order
            lr = dict(zip([n for n in refits if n != "no_S1"], lr))
        for name, val in lr.items():
            refits.setdefault(name, dict(p0))["_lid"] = val
    envelope = {"x": W, "y": p0["D"], "z": p0["tz"] + p0["hdz"] + 7.0}
    res = {}
    for name, (f, kind, axis, target, prov) in DIMS.items():
        v0 = float(f(p0))
        var = 0.0
        for k, s in sd.items():
            if not s:
                continue
            p1 = dict(p0); p1[k] = p0[k] + s
            var += (float(f(p1)) - v0) ** 2
        stat = math.sqrt(var)
        deps = [d for d in (abs(float(f(p)) - v0) for p in refits.values()) if not math.isnan(d)]
        sys_ = 0.5 * max(deps) if deps else 0.0
        tot = math.hypot(stat, sys_)
        ref = envelope[axis] if axis else abs(v0)
        pct = 100 * tot / ref if ref else float("nan")
        res[name] = {"value": round(v0, 2), "stat": round(stat, 2), "sys": round(sys_, 2), "total": round(tot, 2),
                     "pct": round(pct, 2), "pct_of": f"envelope {axis}" if axis else "value",
                     "class": kind, "target_pct": target, "meets": bool(pct <= target), "source": prov}
        res[name]["_ref"] = ref
    # frame: back-projected through the five fitted cameras (half-spread) and the platform plane's height
    for k, lab in [("base_width", "frame_base_width"), ("front_arc_radius", "frame_front_arc_radius"),
                   ("arch_width", "frame_arch_width"), ("arch_top_above_platform", "frame_arch_height_above_platform")]:
        v, hs, pl = fr[k]
        sys_ = round(math.hypot(pl, FRAME_MODEL[k]), 2)
        tot = round(math.hypot(hs, sys_), 2)
        res[lab] = {"value": v, "stat": hs, "sys": sys_, "total": tot, "pct": round(100 * tot / v, 2),
                    "pct_of": "value", "class": "visible", "target_pct": 2, "meets": bool(100 * tot / v <= 2),
                    "source": "measure_frame.py: S1 back-projected through five fitted cameras (stat: half-spread; sys: "
                              "the platform plane's height at +- 1 sigma and the model dependence)", "_ref": v}
    # the scale: W's relative uncertainty (the isolator cross-check's), common to every length and position
    c = res["width_check_from_isolator"]
    scale = c["total"] / c["value"]
    for name, r in res.items():
        ref = r.pop("_ref")
        if name.endswith("_deg") or name.startswith("width_"):
            continue
        tws = math.hypot(r["total"], scale * abs(r["value"]))
        pws = 100 * tws / ref if ref else float("nan")
        r.update(total_with_scale=round(tws, 2), pct_with_scale=round(pws, 2), meets_with_scale=bool(pws <= r["target_pct"]))
    # W is the input scale; its uncertainty is the isolator cross-check's
    w, c = res["width_W"], res["width_check_from_isolator"]
    w.update(total=c["total"], pct=c["pct"], meets=c["meets"],
             source=w["source"] + "; uncertainty from the isolator cross-check")
    hdr = ("# Generated by dimensions.py. value, stat, sys, total in mm (degrees for angles); pct = total as a percentage of\n"
           "# the value (or, for positions, of the envelope along that axis); meets = pct <= target_pct. *_with_scale add W's\n"
           f"# own {100 * scale:.2f} % (the isolator cross-check), common to every length and position.\n")
    out.write_text(hdr + yaml.safe_dump(res, sort_keys=False, width=200, default_flow_style=None))
    for k, r in res.items():
        ws = (f"  | with scale +- {r['total_with_scale']:6.1f} {r['pct_with_scale']:5.2f} % {'ok' if r['meets_with_scale'] else 'MISS'}"
              if "pct_with_scale" in r else "")
        print(f"{k:36s} {r['value']:9.1f} +- {r['total']:6.1f}  {r['pct']:5.2f} %  ({r['class']}, {r['target_pct']} %)  "
              f"{'ok' if r['meets'] else 'MISS'}{ws}")


if __name__ == "__main__":
    main()
