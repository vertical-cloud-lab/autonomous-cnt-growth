"""Write part.yaml for the 18 KF/ISO parts of reconstruction 12 from build.py, measured.yaml and the scores.

Keeps each file's vendor, link, price, BOM and vendor_cad record (libcad reads vendor_cad), and regenerates the rest:
frame, reconstruction record, dimensions with uncertainty and source, datums (from the module), checks against
published numbers, the per-view scores against Lesker's CAD (scores_vs_cad.json) and, for the two clamps on video,
the cameras and per-view scores (video/<pn>/), sources, what is still guessed, and hand-offs.

    python write_part_yaml.py            # rewrites ../<PN>/part.yaml for the 18 parts
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
KJL = HERE.parent
sys.path.insert(0, str(KJL.parent))
import libcad  # noqa: E402

M = yaml.safe_load((HERE / "measured.yaml").read_text())
S = json.loads((HERE / "scores_vs_cad.json").read_text())
IN = 25.4
RENDER_AT = "915c5d0"
CLIP = "https://www.youtube.com/watch?v=DSh0u9FwRlE"
REC = "reconstruction 12 of 18 (PR 40), 2026-12-10"
FAMILY = "../RECONSTRUCTION-KF-ISO.md"

SRC = {
    "note_kf": dict(url="https://www.lesker.com/newweb/flanges/flanges_technicalnotes_kf_1.cfm",
                    gives="KF flange OD, ring-lip counterbore diameter and depth, 0.12 in. rim, 15 deg back taper, blank "
                          "thickness and lip groove (Figure 6C)", confidence="high"),
    "note_iso": dict(url="https://www.lesker.com/newweb/flanges/flanges_technicalnotes_iso_1.cfm",
                     gives="ISO centering ring (Table 1: ISO63 lip OD 2.756, ID 2.63, thickness 0.154 in.), ISO-K flange "
                           "(Table 2) and ISO-F bolt circle (Table 3)", confidence="high"),
    "leybold": dict(url="https://www.leybold.com/content/dam/brands/leybold/downloads/catalogue-chapters-pdf/080_EN_Flange_Fittings.pdf",
                    gives="another maker's ISO-KF rings (lip length 8, web 3.9), clamp envelopes (ring OD, lug length, "
                          "width; 2 N m wing nut) and DN25 hose bend limits (pp. 11 to 27)", confidence="high (another maker)"),
    "pfeiffer": dict(url="https://www.idealvac.com/files/literature/19_Pfeiffer_Adixen_Alcatel_Vacuum_Components_Flanges_And_Fittings.pdf",
                     gives="another maker's clamp envelope, ISO-K DN63 flange, ring and single claw (M8, 35 and 23.5 mm)",
                     confidence="high (another maker)"),
    "measured": dict(url="kf_recon/measured.yaml",
                     gives="every dimension measured on Lesker's CAD in stage S2, with its uncertainty",
                     confidence="high"),
}


def mesh_src(pn):
    return dict(url=f"https://www.lesker.com/inline3d/{pn.lower()}.iv3d",
                gives="the maker's CAD as a tessellated mesh (Lesker's product-page 3D viewer; metadata names Lesker's "
                      "STEP); measured and scored in /tmp only, never committed, uploaded or rendered for publication",
                confidence="high")


def svg_src(pn):
    return dict(url=f"https://www.lesker.com/part/api/{pn}.svg", gives="printed dimensions (schematic, not to scale)",
                confidence="high for the printed numbers")


def r3(x, n=3):
    return None if x is None else round(float(x), n)


def views_entry(key, label):
    r = S[key]
    so, sl = r["surface_ours_to_lesker"], r["surface_lesker_to_ours"]
    per = ", ".join(f"{v['view']} {v['iou']:.4f}" for v in r["views"])
    return {"name": f"Lesker's CAD mesh, 14 orthographic views, {label}", "source": "check mesh (Lesker viewer)",
            "registration": r.get("registration", "ICP"), "px_mm": r3(r["px_mm"], 3),
            "iou_mean": r3(r["iou_mean"], 4), "iou_min": r3(r["iou_min"], 4),
            "outline_mean_mm": r3(r["outline_mean_mm"]), "outline_p95_mm_worst_view": r3(r["outline_p95_mm"]),
            "surface_ours_to_cad_mm": {"median": r3(so["median"]), "p95": r3(so["p95"]), "within_0p5": r3(so["within_0p5"])},
            "surface_cad_to_ours_mm": {"median": r3(sl["median"]), "p95": r3(sl["p95"]), "within_0p5": r3(sl["within_0p5"])},
            "per_view_iou": per}


def video_entry(pn):
    d = HERE / "video" / pn
    s, c = json.loads((d / "score_ours.json").read_text()), json.loads((d / "cameras.json").read_text())
    sl = c["lesker_score_summary"]
    ref = []
    for name, rv in s["reference_views"].items():
        f = c["frames"][rv["view"]]
        ref.append({"view": f"v{rv['view']:02d} ({name.replace('_', '-')})", "timestamp_s": f["timestamp_s"],
                    "iou": rv["iou"], "reprojection_contour_mean_px": rv["contour_mean_px"],
                    "reprojection_contour_p95_px": rv["contour_p95_px"], "contour_mean_mm": rv["contour_mean_mm"],
                    "iou_lesker_cad": f["iou_lesker"]})
    i, t = c["intrinsics"], c["turntable"]
    lo, hi = i["f_range_within_0.005_iou"]
    return {"name": "turntable video, 32 distinct views (one turn)", "url": c["source_video"],
            "image": f"{c['image_size'][0]} x {c['image_size'][1]} (4K stream, area-downscaled)",
            "intrinsics": {"f_px": round(i["f"]), "f_range_px": [lo, hi], "cx": i["cx"], "cy": i["cy"], "k1": 0.0,
                           "note": "f trades off with distance (near weak perspective); k1 not observable"},
            "turntable": {"step_deg": round(t["step_deg"], 2), "elevation_deg": round(t["elevation_deg"], 1),
                          "distance_mm": round(t["distance_mm"])},
            "calibration": "silhouette fallback: a uniform-step turntable fitted to Lesker's mesh over all 32 masks "
                           "(SAM 2.1), not independent of Lesker's CAD; superseded for scoring by the independent SfM "
                           "cameras below (SIFT SfM had fragmented on the polished part; SuperPoint + LightGlue "
                           "registers all 32 views)",
            "feature_points": {"n": s["points_to_mesh_mm"]["n"], "to_model_median_mm": s["points_to_mesh_mm"]["median"],
                               "to_model_p90_mm": s["points_to_mesh_mm"]["p90"],
                               "two_view_reprojection_mean_px": r3(c["triangulated_points"].get("mean_reproj_px"), 2)
                               if isinstance(c.get("triangulated_points"), dict) else None},
            "ours": {"iou_mean": s["summary"]["iou_mean"], "iou_median": s["summary"]["iou_median"],
                     "iou_min": s["summary"]["iou_min"], "contour_mean_px": s["summary"]["contour_mean_px"],
                     "contour_mean_mm": s["summary"]["contour_mean_mm"], "contour_p95_mm_mean": s["summary"]["contour_p95_mm_mean"]},
            "lesker_cad_same_cameras": {k: sl[k] for k in ("iou_mean", "iou_median", "iou_min", "contour_mean_mm")
                                        if k in sl},
            "reference_views": ref,
            "independent_cameras": independent_entry(pn, c),
            "files": f"kf_recon/video/{pn}/ (cameras.json, score_ours.json, score_lesker.json, sfm_summary.json, "
                     "independent_ours.json, independent_lesker.json); frames and masks in /tmp only"}


def independent_entry(pn, c):
    """Cameras from the photos alone (SuperPoint + LightGlue + COLMAP), each model placed by a 7-DoF silhouette fit."""
    d = HERE / "video" / pn
    sm = json.loads((d / "sfm_summary.json").read_text())
    io, il = (json.loads((d / f"independent_{w}.json").read_text()) for w in ("ours", "lesker"))
    m, lc, fb = sm["models"][0], sm["loop_check"], sm["fallback_cameras_vs_sfm"]
    ref = []
    for name, rv in io["reference_views"].items():
        rl = il["reference_views"][name]
        ref.append({"view": f"v{rv['view']:02d} ({name.replace('_', '-')})", "timestamp_s": rv["timestamp_s"],
                    "iou": rv["iou"], "reprojection_contour_mean_px": rv["contour_mean_px"],
                    "reprojection_contour_p95_px": rv["contour_p95_px"], "contour_mean_mm": rv["contour_mean_mm"],
                    "iou_lesker_cad": rl["iou"], "contour_mean_px_lesker_cad": rl["contour_mean_px"]})

    def summ(x):
        return {"iou_mean": x["summary"]["iou_mean"], "iou_median": x["summary"]["iou_median"],
                "iou_min": x["summary"]["iou_min"], "contour_mean_px": x["summary"]["contour_mean_px"],
                "contour_mean_mm": x["summary"]["contour_mean_mm"],
                "contour_p95_px_mean": x["summary"]["contour_p95_px_mean"],
                "sfm_points_to_model_median_mm": x["points_to_mesh_mm"]["median"],
                "sfm_points_to_model_p90_mm": x["points_to_mesh_mm"]["p90"],
                "scale_mm_per_sfm_unit": x["alignment"]["scale_mm_per_sfm_unit"]}
    a = sm["args"]
    return {"method": f"SuperPoint ({a['max_kp']} keypoints at {a['resize']} px, inside the SAM 2.1 masks dilated "
                      f"{a['dilate']} px) and LightGlue matches between each view and its {a['k']} neighbors on both "
                      f"sides of the loop ({sm['pairs']} pairs), COLMAP incremental mapping and bundle adjustment "
                      "(pycolmap 4.2.1); nothing from either CAD model enters the cameras",
            "registered": f"{m['registered']} / 32", "points": m["points"],
            "mean_reprojection_px": round(m["mean_reproj_px"], 3), "mean_track_length": round(m["mean_track_length"], 2),
            "intrinsics": {"model": "SIMPLE_RADIAL, k1 fixed at 0", "f_px": round(m["params"][0], 1),
                           "cx": m["params"][1], "cy": m["params"][2], "k1": m["params"][3]},
            "loop_check": f"{lc['sum_deg']} deg over the 32 steps (the loop closes); {lc['small_steps']['n']} steps of "
                          f"{lc['small_steps']['mean_deg']} deg and {lc['large_steps']['n']} of "
                          f"{lc['large_steps']['mean_deg']} deg, as if the spin had 40 positions 9 deg apart and the "
                          "clip shows 32",
            "placement": "each model gets one 7-DoF placement of the whole SfM model (rotation, translation, scale), "
                         "fitted to 16 of the 32 silhouettes at half resolution (Nelder-Mead), started from the "
                         "fallback cameras' centers scaled by the focal-length ratio; intrinsics and the cameras' "
                         "poses relative to each other stay as SfM found them",
            "fallback_cameras_vs_sfm_deg": {"median": fb["orientation_diff_deg_median"],
                                            "max": fb["orientation_diff_deg_max"]},
            "ours": summ(io), "lesker_cad": summ(il), "reference_views": ref}


def check(name, stated, model, mating, src=None):
    d = {"name": name, "stated_mm": r3(stated), "model_mm": r3(model),
         "diff_pct": round(100 * (model - stated) / stated, 2) if stated else None, "mating": mating}
    if src:
        d["source"] = src
    return d


def dim(name, value, u, source, confidence):
    return {"name": name, "value_mm": value if isinstance(value, str) else r3(value), "u_mm": u, "source": source,
            "confidence": confidence}


def datums(m):
    out = {}
    for k, v in m.DATUMS.items():
        e = {kk: ([r3(x, 4) for x in vv] if isinstance(vv, (list, tuple)) else vv) for kk, vv in v.items()}
        out[k] = e
    return out


def bbox(m, **kw):
    wp = m.reconstruction(**kw)
    import cadquery as cq
    shapes = [v for v in wp.vals() if isinstance(v, cq.Shape)]
    bb = cq.Compound.makeCompound(shapes).BoundingBox()
    vol = sum(s.Volume() for sh in shapes for s in sh.Solids())
    return [r3(bb.xlen, 2), r3(bb.ylen, 2), r3(bb.zlen, 2)], round(vol, 1)


# ------------------------------------------------------------------------------------------------- families
def clamp(pn, m):
    kf = m.kf
    size = m.SIZE
    c = kf.CLAMP[size]
    me = M["clamps"][pn]
    lugs = {"KF16": (45, 63, 16), "KF25": (55, 72, 16), "KF40": (70, 90, 16), "KF50": (92, 113, 20)}[size]
    parts = kf.clamp_parts(size)
    import cadquery as cq
    ring_bb = cq.Compound.makeCompound([parts["half_ring_nut_side"].val(), parts["half_ring_pivot_side"].val()]).BoundingBox()
    detailed = size in ("KF16", "KF50")
    src_word = {"KF16": "Lesker's QF16-075-C model (detailed)", "KF50": "Lesker's QF50-200-C model (detailed)",
                "KF40": "Lesker's QF40-150-C model (another maker's casting, detailed)",
                "KF25": "Lesker's QF25-100-C model (an envelope in inches: ring, ears, bolt line, simplified nut)"}[size]
    u_meas = 0.03
    dims = [
        dim("ring OD", c["od"], u_meas, src_word, "high"),
        dim("ring width (along the joint axis)", c["w"], u_meas, src_word, "high"),
        dim("groove lip diameter (where the flank bears)", 2 * c["lip_r"], u_meas if size != "KF25" else 0.5,
            src_word if size != "KF25" else "rule: the QF16/QF50 lip-to-flange-OD offset (Lesker's QF25 has a plain bore)",
            "high" if size != "KF25" else "medium"),
        dim("groove bottom diameter", 2 * c["bot_r"], u_meas if size != "KF25" else 0.5,
            src_word if size != "KF25" else "rule from QF16/QF50", "high" if size != "KF25" else "medium"),
        dim("groove flank angle", "14.5 deg (+-0.2)", None, "QF16 and QF50 meshes, slope 0.2586 on both; flange taper "
            "15 deg, so the flank bears at its lip edge", "high"),
        dim("hinge pins (two, through a link)", f"{c['pin_d']} dia., {2 * c['hinge']['y']:.2f} apart, "
            f"{c['hinge']['x']:.2f} from the axis", u_meas if size != "KF25" else 0.3,
            src_word if size != "KF25" else "pin line from Lesker's QF25; pin, link and spacing follow QF16 (rule)",
            "high" if size != "KF25" else "medium"),
        dim("swing-bolt pivot", f"{abs(c['pivot'][0]):.2f} from the axis, {abs(c['pivot'][1]):.2f} off the split plane",
            u_meas, src_word, "high" if size != "KF25" else "medium"),
        dim("wing nut", f"hub {c['nut']['hub'][0]:.2f} to {c['nut']['hub'][1]:.2f} dia., {c['nut']['hub_h']:.2f} tall; "
            f"wings to {c['nut']['top']:.2f} above the washer", u_meas if size != "KF25" else 0.5,
            src_word if size != "KF25" else "QF16's nut (rule); the video shows a two-wing nut, Lesker's QF25 model a single wing",
            "high" if size != "KF25" else "medium"),
    ]
    checks = [check(f"ring OD vs Leybold clamping ring a ({size})", lugs[0], c["od"], False, "Leybold p. 15 (another maker)"),
              check("length over the lugs vs Leybold b", lugs[1], ring_bb.ylen, False, "Leybold p. 15 (another maker)"),
              check("width vs Leybold c", lugs[2], c["w"], False, "Leybold p. 15 (another maker)")]
    views = [views_entry(pn, "as built (4.0 mm seat gap)")]
    if pn == "QF25-100-C":
        views.append(views_entry("QF25-100-C:nut90", "wing nut turned 90 deg on its bolt to Lesker's pose"))
    fid = {"compared_to": "Lesker's CAD (mesh, check only) in 14 orthographic views and by surface distance, in "
                          "Lesker's own frame" + ("; the turntable video (32 views)" if pn in ("QF16-075-C", "QF25-100-C") else ""),
           "checks": checks, "views": views}
    if pn in ("QF16-075-C", "QF25-100-C"):
        fid["video"] = video_entry(pn)
    guessed = ["the casting's draft and the hidden faces inside the ears (not in the mesh)",
               "the swing-bolt thread form (modeled plain at the measured diameter)"]
    if size == "KF25":
        guessed = ["the hinge link, pins, swing bolt, washer and wing nut (QF16 rules scaled to Lesker's QF25 lines; "
                   "the video confirms the two-wing nut and the hinge layout)",
                   "the groove (Lesker's QF25 model has a plain bore): lip and bottom diameters from the QF16/QF50 "
                   "offsets to the flange OD"] + guessed
    if size == "KF40":
        guessed.insert(0, "the groove: Lesker's QF40 mesh has two overlapping shells there (an 8 deg flank and a bottom "
                          "inside the flange OD); the QF16/QF50 14.5 deg rule is used")
    still = guessed
    return dict(material="cast aluminum (clamp), stainless or zinc-plated steel (bolt, pins, washer, wing nut)",
                frame="joint axis +z, joint mid-plane z = 0; wing nut and swing bolt on +y (bolt along +x, nut on +x), "
                      "hinge on -y; the two halves split by the plane x = 0. Lesker's file frame is this one turned "
                      "+90 deg about z" + {"KF40": ", then 180 deg about y", "KF25": ", then +90 deg about x (inches)"}.get(size, ""),
                dims=dims, fid=fid, still=still,
                result=f"mean IoU {S[pn]['iou_mean']:.4f} against Lesker's CAD over 14 views"
                       + (f" ({S['QF25-100-C:nut90']['iou_mean']:.4f} with the nut in Lesker's pose)" if size == "KF25" else ""),
                not_faithful=("the hinge link reaches about 1.5 mm further than Lesker's envelope; Lesker's nut is a "
                              "single wing" if size == "KF25" else
                              "corner views 0.984: a band of about 0.15 mm along one side of the outline, at the ears' split "
                              "faces: Lesker draws the halves 0.10 to 0.17 mm further closed (half rings to Lesker's surface: "
                              "median 0.003, p95 0.18 mm; the pins, link and bolt tails inside holes have no counterpart in "
                              "Lesker's shells)" if size == "KF16" else
                              "Lesker draws the clamp 0.10 to 0.17 mm deeper (fully closed); ours bears on both tapers "
                              "at the 4.0 mm face gap"),
                joints=[f"closes over two {size} flange tapers and a {pn.replace('-C', '-SRV')} centering ring at the "
                        "4.0 mm face gap; the flank bears at its lip edge (clamp_contact clearance 0.000)",
                        "wing nut hand tight (Leybold: 2 N m maximum); about 35 mm of radial room on +y to turn it",
                        "closing: each half turns about its own hinge pin; the link lets the halves ride outward "
                        "(animate_joint.py found 1.0 mm3 rim overlap without it)"])


def ring(pn, m):
    size = m.SIZE
    k = "QF" + size[2:]
    R = M["centering_rings_kf"]
    lip_id, lip_od, web_od, as568 = m.kf.RING[size]
    grooved = size in ("KF25", "KF50")
    dims = [dim("lip ID", lip_id, 0.01, "Lesker's mesh", "high"),
            dim("lip OD", lip_od, 0.01, "Lesker's mesh", "high"),
            dim("lip length", m.kf.RING_LIP_LEN, 0.01, "Lesker's mesh (8.001; 8.000 used so the lip clears 2.0 mm-deep "
                "standards counterbores); Leybold h = 8", "high"),
            dim("web thickness (the joint's face gap)", m.kf.GAP, 0.01, "Lesker's mesh 0.155 in.; Leybold h1 3.9", "high"),
            dim("web OD", web_od, 0.01, "Lesker's mesh", "high"),
            dim("O-ring groove in the web OD", "0.572 deep, R 2.41", 0.05,
                "Lesker's QF25 and QF50 meshes" + ("" if grooved else "; applied here by rule (Lesker's model for this "
                                                                     "size has a plain web)"),
                "high" if grooved else "medium"),
            dim("O-ring", f"AS568 cord 5.334, free ID {as568} in.; installed squeezed to {m.kf.ORING_SQUEEZE_H:.3f} "
                "(cross-section area kept)", 0.01, "Lesker's mesh (cord, center) and the AS568 table", "high")]
    pub = R["lip_id"]["published_dim_A"][k], R["lip_od"]["published_dim_B"][k]
    checks = [check("lip ID vs Lesker's dimension A", pub[0], lip_id, True, "Lesker part page"),
              check("lip OD vs Lesker's dimension B", pub[1], lip_od, True, "Lesker part page"),
              check("web thickness vs Leybold h1", 3.9, m.kf.GAP, True, "Leybold p. 12"),
              check("lip length vs Leybold h", 8.0, m.kf.RING_LIP_LEN, False, "Leybold p. 12")]
    views = [views_entry(pn, "free O-ring (as sold)"), views_entry(pn + ":metal", "metal ring only")]
    note = ("Lesker's model stretches the O-ring onto the groove bottom, as ours does" if size == "KF25" else
            f"Lesker's model draws the O-ring at its free {as568} in. ID, through the metal web (an overlap no real ring "
            "has); ours sits it on the groove bottom, so its OD is larger by the stretch")
    return dict(material="304 stainless ring, FKM (Viton) O-ring",
                frame="joint axis +z, joint mid-plane z = 0 (the web's mid-plane); face_a and face_b at z = -+1.968",
                dims=dims, fid={"compared_to": "Lesker's CAD (mesh, check only) in 14 orthographic views and by surface "
                                               "distance, with the free O-ring and as the metal ring alone; Lesker's "
                                               "printed dimensions A and B",
                                "checks": checks, "views": views},
                still=["the O-ring's installed shape (a stadium of the same area; real squeeze bulges)",
                       "the lip's lead-in rounds (0.25) and the lip-to-web fillet (0.15 used so the ring clears the "
                       "flanges' counterbore edges)"] + ([] if grooved else ["the web groove (by rule from KF25 and KF50)"]),
                result=f"Lesker's printed A and B within {max(abs(c['diff_pct']) for c in checks[:2]):.2f} %; mean IoU "
                       f"{S[pn + ':metal']['iou_mean']:.4f} (metal) and {S[pn]['iou_mean']:.4f} (with O-ring) against Lesker's CAD",
                not_faithful=note,
                joints=[f"sits between two {size} flanges: the lip in both 2.667-deep counterbores, the web sets the "
                        f"{m.kf.GAP} face gap (the models use it too: _kf.JOINT_GAP, since the PR 40 integration pass)",
                        "build(installed=True) is the squeezed O-ring assemblies use; installed=False is the free cord "
                        "(it overlaps the faces of a closed joint)"])


def generic(pn, m):
    """Nipples, cross, tee, blank, bellows, claw, quick-connect, ISO63 ring."""
    T = {}
    if pn in ("QF25XQF16", "QF40XQF25"):
        big, small = ("KF25", "KF16") if pn == "QF25XQF16" else ("KF40", "KF25")
        nm = M["nipples"][pn]
        T = dict(material="304 stainless",
                 frame=f"axis +z; the {big} face at z = 0 (body toward -z), the {small} face at z = -{m.L}",
                 dims=[dim("overall length", m.L, 0.01, "Lesker drawing 1.70 in.; mesh 43.180", "high"),
                       dim(f"{big} end", "lip-style plate: a 2.032-deep socket for the tube and a thin weld lip rising "
                           "inside the counterbore", 0.01, "Lesker's mesh", "high"),
                       dim(f"{small} end", "integral flange on the tube", 0.01, "Lesker's mesh", "high"),
                       dim("bore", nm["bore"], 0.01, "Lesker's mesh (welded tube ID)", "high")],
                 checks=[check("overall length vs drawing (1.70 in.)", 43.18, m.L, True, "Lesker part page")],
                 still=["weld fillets (not in the CAD)"], not_faithful="none found at this resolution")
    elif pn == "QF50XQF40":
        nm = M["nipples"][pn]
        T = dict(material="304L stainless",
                 frame="axis +z; the KF50 face at z = 0 (body toward +z), the KF40 face at z = L = 43.18",
                 dims=[dim("overall length", m.L, 0.01, "Lesker drawing 1.70 in. (Lesker's CAD is 39.878: they disagree)", "medium"),
                       dim("bore", m.BORE, 0.01, "drawing: 1.5 in. OD x 0.083 in. wall tube (Lesker's CAD 34.798, 0.065 wall)", "medium"),
                       dim("KF40 end", "ring-style plate (bore 36.449, 1.270-deep socket)", 0.01, "Lesker's mesh", "high"),
                       dim("KF50 end", "lip-style plate, 5.08 thick", 0.01, "Lesker's mesh", "high")],
                 checks=[check("overall length vs drawing (1.70 in.)", 43.18, m.L, True, "Lesker part page"),
                         check("overall length vs Lesker's CAD", nm["oal_mesh"], m.L, True, "Lesker's mesh")],
                 still=["which of the drawing (43.18 long, 0.083 wall) and the CAD (39.878, 0.065 wall) the shipped part "
                        "matches; the model follows the drawing"],
                 not_faithful="3.30 mm longer and 0.89 mm smaller bore than Lesker's CAD, by choice (the drawing); "
                              "reconstruction(**CAD_TRUE) builds the CAD's version (IoU 0.998 against it)")
    elif pn == "QF40-150-6X":
        T = dict(material="304L stainless", frame="center at the origin; six KF40 faces at +-65.024 on x, y and z",
                 dims=[dim("center to face", m.A, 0.01, "Lesker drawing 2.56 in.; mesh 65.024", "high"),
                       dim("tube", "38.100 OD x 34.798 ID (1.5 x 0.065 in.)", 0.01, "Lesker's mesh", "high"),
                       dim("flanges", "ring style: bore 36.449 for 1.143, then a 38.354 x 1.270 socket for the tube", 0.01,
                           "Lesker's mesh (P0001506)", "high")],
                 checks=[check("center to face vs drawing (2.56 in.)", 65.024, m.A, True, "Lesker part page")],
                 still=["the inside intersection of the six tubes (modeled as plain cylinder cuts; welds not in the CAD)"],
                 not_faithful="none found at this resolution")
    elif pn == "QF50-200-T":
        T = dict(material="304L stainless", frame="center at the origin; run along z (faces at +-70.104), branch along -y",
                 dims=[dim("center to face A", 70.104, 0.01, "Lesker drawing 2.76 in.; mesh 70.104", "high"),
                       dim("tube", "50.800 OD x 47.498 ID (2 x 0.065 in.)", 0.01, "Lesker's mesh and page", "high"),
                       dim("flanges", "ring style KF50: bore 49.276, 51.054 x 1.270 socket", 0.01, "Lesker's mesh (P0001514)", "high")],
                 checks=[check("center to face vs drawing (2.76 in.)", 70.104, 70.104, True, "Lesker part page")],
                 still=["weld fillets (not in the CAD)"], not_faithful="none found at this resolution")
    elif pn == "QF40-150-SB":
        T = dict(material="304 stainless", frame="the KF40 face at z = 0 facing +z; back face at z = -5.08",
                 dims=[dim("thickness", m.T, 0.01, "Lesker KF note: 0.20 in.; mesh 5.080", "high"),
                       dim("OD", 54.991, 0.01, "Lesker's mesh (the page prints 2.16 in., 54.86)", "high"),
                       dim("lip groove", "35.052 ID, 41.402 OD, 2.667 deep", 0.01, "Lesker KF note Figure 6C (1.38 in.) and mesh", "high")],
                 checks=[check("thickness vs KF note (0.20 in.)", 5.08, m.T, True, "Lesker KF note"),
                         check("OD vs page (2.16 in.)", 54.864, 54.991, True, "Lesker part page")],
                 still=[], not_faithful="none found at this resolution")
    elif pn == "MH-QF-B24":
        b = M["bellows_mh_qf_b24"]
        T = dict(material="316L or 321 stainless bellows (Lesker: stainless), 304 stainless KF25 ends",
                 frame="axis +z; end_a face at z = 0, end_b at z = 609.6 (straight); swept(path) bends it along a path",
                 dims=[dim("face to face", m.L, 0.01, "Lesker page 24 in.; mesh 609.592", "high"),
                       dim("convolutions", f"{m.N_CONV} at {m.PITCH} pitch, crest OD {m.OD}, root ID {m.ROOT_ID}, wall {m.WALL}",
                           0.02, "Lesker's mesh (crest count, pitch, radii); page 0.008 in. wall", "high"),
                       dim("ends", "stub KF25 flange, 19.996 long: 15 deg taper onto a 27.2 neck, 30 deg cone to the "
                           "37.5 cuff", 0.02, "Lesker's mesh", "high"),
                       dim("minimum centerline bend radius", f"{m.MIN_BEND_R} single, {m.MIN_BEND_R_REPEATED} repeated",
                           5.0, "rule: Leybold DN25 hose inside radius (63, 103) plus half the 36.0 OD; Lesker publishes none",
                           "medium")],
                 checks=[check("face to face vs page (24 in.)", 609.6, m.L, True, "Lesker part page"),
                         check("ID vs page (1 in.)", 25.4, m.ID, True, "Lesker part page"),
                         check("wall vs page (0.008 in.)", 0.2032, m.WALL, False, "Lesker part page")],
                 still=["the bend limit is another maker's (Leybold DN25 hose); Lesker publishes none"],
                 not_faithful="convolutions are toroidal arcs at the measured crest and root radii; the mesh's are faceted")
    elif pn == "QF-SSC-ALM":
        f = m.fit(3.914)
        T = dict(material="aluminum claw, stainless M8 hex-head screw and washer",
                 frame="the ISO-F face of the mating flange at z = 0 (datum f_face); the claw's nose radial outward "
                       "toward -x into the ISO-K flange's back groove; screw axis along z at x = 9.073",
                 dims=[dim("claw outline", f"{m.WIDTH} wide; nose {m.NOSE_DROP} above the heel; top {m.TOP_Y}", 0.01,
                           "Lesker's mesh", "high"),
                       dim("screw", f"M8 x 1.25, {m.SCREW_L} long (1.375 in.), hex 12.548 A/F", 0.03,
                           "Lesker's mesh and spec table", "high"),
                       dim("seat in the ISO63-K back groove", f"0.135 inward of the bolt axis within the 8.4 hole; nose "
                           f"{f['nose_above_floor']:.3f} above the groove floor on its 0.38 corner chamfers; 0.057 "
                           "clear of both walls", 0.02, "computed (seat()); groove from F0450XQF63 (reconstruction 11)", "high"),
                       dim("heel lift off the F face", f"{f['lift']:.3f} at the 3.914 ISO63 gap", 0.02, "computed", "high")],
                 checks=[check("screw length vs Pfeiffer single claw (M8 x 35)", 35.0, m.SCREW_L, False, "Pfeiffer C26"),
                         check("claw radial length vs Pfeiffer 23.5", 23.5, 23.876, False, "Pfeiffer C26 (another maker)")],
                 still=["the claw is straight (as Lesker draws it); a real ISO claw nose may be curved to the groove"],
                 not_faithful="none at the claw; the seat height depends on F0450XQF63's groove chamfers")
    elif pn == "QF40XVC100":
        q = M["quick_connect_qf40xvc100"]
        T = dict(material="304 stainless body and nut, FKM O-ring",
                 frame="the KF40 face at z = 0 facing +z; the coupling toward -z, tube entry (datum tube_entry) at z = -50.267",
                 dims=[dim("overall length B", m.B, 0.01, "Lesker's mesh (the page prints 2.00 in., 50.8)", "medium"),
                       dim("bore", m.BORE, 0.01, "Lesker's mesh (the page prints 25.9)", "high"),
                       dim("nut", "41.275 OD (1.625 in.), thread 33.693 minor, knurl band", 0.01, "Lesker's mesh", "high"),
                       dim("O-ring", "AS568-120 (O-V120), cord 2.616, in the gland at 27.548 center", 0.01,
                           "Lesker's mesh and replacement-part listing", "high")],
                 checks=[check("length vs page B (2.00 in.)", 50.8, m.B, True, "Lesker part page"),
                         check("bore vs page A", 25.9, m.BORE, True, "Lesker part page")],
                 still=["the threads (modeled plain at the measured diameters)"],
                 not_faithful="0.53 mm shorter than the page's B (the CAD's length is used)")
    elif pn == "QF63-SAVR":
        i = M["iso63_centering_ring"]
        T = dict(material="304 stainless inner ring, aluminum outer ring, FKM O-ring",
                 frame="joint axis +z, mid-plane z = 0; face_a and face_b at -+1.957",
                 dims=[dim("lip OD", i["lip_od"]["value"], 0.01, "Lesker's mesh (Table 1 prints 70 nominal)", "high"),
                       dim("lip ID", i["lip_id"]["value"], 0.01, "Lesker's mesh and ISO note Table 1 (66.8)", "high"),
                       dim("web thickness (the ISO joint's gap)", i["web_thickness"]["value"], 0.01,
                           "Lesker's mesh; Table 1 0.154 in.", "high"),
                       dim("outer ring OD", 94.996, 0.01, "Lesker's mesh", "high"),
                       dim("inner web OD and outer ring ID", f"{2 * m.WEB_R:.2f}, {2 * m.OUTER_ID_R:.2f}", 0.5,
                           "rule: the O-ring squeezed to the web fills 98 % of the gland (Lesker's model is one merged "
                           "shell there)", "medium"),
                       dim("O-ring", "AS568-336 (O-V336), cord 5.334, center 81.686", 0.02, "Lesker's mesh", "high")],
                 checks=[check("lip ID vs ISO note Table 1 (2.63 in.)", 66.802, i["lip_id"]["value"], True, "Lesker ISO note"),
                         check("web vs Table 1 (0.154 in.)", 3.9116, i["web_thickness"]["value"], True, "Lesker ISO note"),
                         check("lip OD vs F0450XQF63 counterbore 70.004 (fits)", 70.004, i["lip_od"]["value"], True,
                               "reconstruction 11")],
                 still=["the inner web OD and the outer ring ID (inside the merged O-ring shell of Lesker's model)"],
                 not_faithful="end-on IoU 0.963: the free O-ring leaves two 0.28 mm see-through rings, to the inner web "
                              "and to the outer ring's ID, that Lesker's model hides in one merged shell; elsewhere none found")
    views = [views_entry(pn, "free O-ring" if pn in ("QF63-SAVR", "QF40XVC100") else
                         "Lesker's three pieces (claw, washer, screw)" if pn == "QF-SSC-ALM" else "as built")]
    if pn == "QF50XQF40":
        views.append(views_entry("QF50XQF40:cad", "reconstruction(**CAD_TRUE), Lesker's 3D-model length 39.878 and bore 34.798"))
    return dict(material=T["material"], frame=T["frame"], dims=T["dims"],
                fid={"compared_to": "Lesker's CAD (mesh, check only) in 14 orthographic views and by surface distance; "
                                    "printed dimensions", "checks": T["checks"], "views": views},
                still=T["still"], not_faithful=T["not_faithful"],
                result=f"mean IoU {S[pn]['iou_mean']:.4f} (min {S[pn]['iou_min']:.4f}) against Lesker's CAD over 14 views",
                joints=[])


CLAMPS = ["QF16-075-C", "QF25-100-C", "QF40-150-C", "QF50-200-C"]
RINGS = ["QF16-075-SRV", "QF25-100-SRV", "QF40-150-SRV", "QF50-200-SRV"]
OTHER = ["QF63-SAVR", "QF25XQF16", "QF40XQF25", "QF50XQF40", "QF40-150-6X", "QF50-200-T", "QF40-150-SB", "MH-QF-B24",
         "QF-SSC-ALM", "QF40XVC100"]
KF40_SCENE = {"QF40-150-C", "QF40-150-SRV", "QF40-150-SB", "QF40-150-6X"}
HANDOFF = {
    "QF50XQF40": ["mechanical model: the drawing's 43.18 length is kept; if the shipped part matches Lesker's CAD "
                  "(39.878), the stack shortens by 3.30 mm: build(**CAD_TRUE) gives that version; measure the part on "
                  "arrival"],
    "QF40XVC100": ["growth model: x_seal0 uses B = 50.267 (Lesker's CAD) instead of the page's 50.8"],
    "MH-QF-B24": ["design/growth exhaust.py routes the 609.6 mm bellows over a 545.2 mm drop as an 80.4 mm bow whose "
                  "smallest centerline bend radius is 59.6 mm, under the 81.0 mm single-bend limit (121.0 for repeated "
                  "flexing); info['bellows'] computes it but no check gates it. Take up the 64 mm by axial compression "
                  "(10.6 % of the length; Lesker's compression limit not published) or widen the offset, and add the "
                  "check"],
    "QF63-SAVR": ["standards/vacuum_flanges.py ISO['ISO63']['gap'] is 8.0; the ring's web is 3.914 (the claw lift "
                  "then drops from 4.64 to 0.55)"],
    "QF-SSC-ALM": ["standards/vacuum_flanges.py ISO['ISO63']['gap'] 8.0 vs the 3.914 web (see QF63-SAVR)"],
}


def main():
    for pn in CLAMPS + RINGS + OTHER:
        m = libcad.load_module(f"kurt-j-lesker/{pn}")
        y = yaml.safe_load((KJL / pn / "part.yaml").read_text())
        fam = clamp(pn, m) if pn in CLAMPS else ring(pn, m) if pn in RINGS else generic(pn, m)
        box, vol = bbox(m)
        srcs = [svg_src(pn), dict(url=y["link"], gives="spec table and price", confidence="high"), mesh_src(pn),
                SRC["measured"]]
        if pn in CLAMPS or pn in RINGS:
            srcs.append(SRC["leybold"])
        if pn in CLAMPS[:2]:
            srcs.append(dict(url=video_entry(pn)["url"], gives="32-view turntable of the part (John Morris Group); "
                             "silhouettes and feature points; frames in /tmp only", confidence="high for shape"))
        if pn in ("QF63-SAVR", "QF-SSC-ALM"):
            srcs += [SRC["note_iso"], SRC["pfeiffer"]]
        if pn not in ("QF-SSC-ALM", "QF63-SAVR", "MH-QF-B24") and pn not in CLAMPS:
            srcs.append(SRC["note_kf"])
        if pn == "MH-QF-B24":
            srcs.append(SRC["leybold"])
        out = {k: y[k] for k in ("vendor", "vendor_slug", "part_number", "description", "link", "price_usd", "bom")}
        out.update(units="mm", material=fam["material"], frame=fam["frame"])
        out["reconstruction"] = {
            "run": REC, "record": f"RECONSTRUCTION.md here; method and sources in {FAMILY}",
            "model": "build.py reconstruction()" + ("; shared KF code in ../_kf.py" if pn not in ("MH-QF-B24", "QF-SSC-ALM", "QF40XVC100", "QF63-SAVR") else ""),
            "bounding_box_mm": box, "volume_mm3": vol,
            "uncertainty": "measured on Lesker's CAD: 0.01 mm (vertex levels) to 0.03 mm (sections); rules 0.3 to 0.5 mm"}
        out["cad_source"] = {"vendor_step": (y.get("cad_source") or {}).get("vendor_step")   # set by hand since issue 45
                                             or y["vendor_cad"]["terms"].split(";")[0],
                             "maker_mesh": f"https://www.lesker.com/inline3d/{pn.lower()}.iv3d (check only)",
                             "own_model": "build.py"}
        out["dimensions"] = fam["dims"]
        out["datums"] = datums(m)
        if fam["joints"]:
            out["joints"] = fam["joints"]
        f = fam["fid"]
        f["result"] = fam["result"]
        f["not_faithful"] = fam["not_faithful"]
        f["scores_file"] = "kf_recon/scores_vs_cad.json (score_vs_cad.py)"
        for k in ("exceptions", "mating_faces", "dimension_checks"):   # written by hand (issue 48): keep them
            if k in (y.get("fidelity") or {}):
                f[k] = y["fidelity"][k]
        out["fidelity"] = f
        out["sources"] = srcs
        out["still_guessed"] = fam["still"]
        if pn in HANDOFF:
            out["hand_offs"] = HANDOFF[pn]
        out["render"] = f"render.png (cad/library/render_library.py at {RENDER_AT})"
        if pn in KF40_SCENE:
            out["animation"] = f"{CLIP} (unlisted; kf_recon/animate_joint.py, motion-checked)"
        out["vendor_cad"] = y["vendor_cad"]
        if "fidelity_note" in y:   # readings of Lesker's VacuCAD files (issue 45), written by hand
            out["fidelity_note"] = y["fidelity_note"]
        txt = yaml.safe_dump(out, sort_keys=False, width=118, allow_unicode=True)
        (KJL / pn / "part.yaml").write_text(f"# Generated by kf_recon/write_part_yaml.py ({REC}); edit the generator, not this file.\n" + txt)
        print("wrote", pn, box, vol)


if __name__ == "__main__":
    main()
