"""Write each KF/ISO part's RECONSTRUCTION.md from its part.yaml (reconstruction 12). Run after write_part_yaml.py.

    python write_part_notes.py
"""
from __future__ import annotations

from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
KJL = HERE.parent
PARTS = ["QF16-075-C", "QF25-100-C", "QF40-150-C", "QF50-200-C", "QF16-075-SRV", "QF25-100-SRV", "QF40-150-SRV",
         "QF50-200-SRV", "QF63-SAVR", "QF25XQF16", "QF40XQF25", "QF50XQF40", "QF40-150-6X", "QF50-200-T", "QF40-150-SB",
         "MH-QF-B24", "QF-SSC-ALM", "QF40XVC100"]


def f(x, n=3):
    if x is None:
        return "-"
    if isinstance(x, float):
        return f"{x:.{n}f}"
    return str(x)


def note(pn: str) -> str:
    y = yaml.safe_load((KJL / pn / "part.yaml").read_text())
    fid = y["fidelity"]
    L = [f"# {pn}: {y['description']}", "",
         f"Reconstruction 12 of 18 (PR 40, 2026-12-10). Rebuilt from Lesker's printed dimensions, the ISO 2861 (KF) and "
         f"ISO 1609 (ISO-K) standards and Lesker's own CAD, which the product page serves as a 3D-viewer mesh "
         f"(<{y['cad_source']['maker_mesh'].split(' ')[0]}>): it was measured and scored in `/tmp` and never committed, uploaded or "
         f"rendered for publication. Method, sources and the family's results: [`../RECONSTRUCTION-KF-ISO.md`]"
         f"(../RECONSTRUCTION-KF-ISO.md). The numbers below are generated into [`part.yaml`](part.yaml) by "
         f"[`../kf_recon/write_part_yaml.py`](../kf_recon/write_part_yaml.py) from `build.py`, "
         f"[`../kf_recon/measured.yaml`](../kf_recon/measured.yaml) and the scores.", "",
         "![render of the reconstruction](render.png)", "",
         f"Frame: {y['frame']}. Units mm. Bounding box {' x '.join(f(v, 2) for v in y['reconstruction']['bounding_box_mm'])}; "
         f"volume {y['reconstruction']['volume_mm3']:.0f} mm3. Material: {y['material']}.", "",
         "## Fit table", "", "| Dimension | Model | u (mm) | Source | Confidence |", "|---|---|---|---|---|"]
    for d in y["dimensions"]:
        L.append(f"| {d['name']} | {f(d['value_mm'])} | {f(d['u_mm'])} | {d['source']} | {d['confidence']} |")
    L += ["", "## Checks against printed numbers", "", "| Check | Stated (mm) | Model (mm) | Difference | Mating | Source |",
          "|---|---|---|---|---|---|"]
    for c in fid["checks"]:
        L.append(f"| {c['name']} | {f(c['stated_mm'])} | {f(c['model_mm'])} | {f(c['diff_pct'], 2)} % | "
                 f"{'yes' if c['mating'] else 'no'} | {c.get('source', '')} |")
    L += ["", "## Against Lesker's CAD (14 orthographic views, check mesh)", "",
          "Silhouettes with through-holes kept, rasterized at the stated mm per pixel; the outline distance is the "
          "reprojection error of an orthographic view (both ways). Surface distance: 20k points on each surface to the "
          "other; median and 95th percentile.", "",
          "| State | Registration | IoU mean | IoU min | Outline mean (mm) | Outline p95, worst view (mm) | "
          "Surface ours to CAD, median / p95 (mm) | CAD to ours, median / p95 (mm) |", "|---|---|---|---|---|---|---|---|"]
    for v in fid["views"]:
        so, sl = v["surface_ours_to_cad_mm"], v["surface_cad_to_ours_mm"]
        L.append(f"| {v['name'].split('views, ')[-1]} | {v['registration']} | {f(v['iou_mean'], 4)} | {f(v['iou_min'], 4)} | "
                 f"{f(v['outline_mean_mm'])} | {f(v['outline_p95_mm_worst_view'])} | {f(so['median'])} / {f(so['p95'])} | "
                 f"{f(sl['median'])} / {f(sl['p95'])} |")
    for v in fid["views"]:
        L += ["", f"Per view ({v['name'].split('views, ')[-1]}; {v['px_mm']} mm per pixel): {v['per_view_iou']}."]
    if "video" in fid:
        vd = fid["video"]
        i, t, o, lc = vd["intrinsics"], vd["turntable"], vd["ours"], vd["lesker_cad_same_cameras"]
        fp = vd["feature_points"]
        L += ["", f"## Video: {vd['url']}", ""]
        ic = vd.get("independent_cameras")
        if ic:
            ii, io_, il_ = ic["intrinsics"], ic["ours"], ic["lesker_cad"]
            L += ["### Independent cameras (from the photos alone)", "",
                  f"{ic['method']}. Registered {ic['registered']} views, {ic['points']} points, mean reprojection "
                  f"error {ic['mean_reprojection_px']} px, mean track length {ic['mean_track_length']}. Intrinsics: "
                  f"{ii['model']}, f = {ii['f_px']} px, principal point ({ii['cx']:.0f}, {ii['cy']:.0f}) fixed at the "
                  f"image center. Loop: {ic['loop_check']}. Placement: {ic['placement']}.", "",
                  f"Over all 32 views, this model: IoU mean {io_['iou_mean']}, median {io_['iou_median']}, min "
                  f"{io_['iou_min']}; contour (reprojection) error {io_['contour_mean_px']} px mean "
                  f"({io_['contour_mean_mm']} mm), 95th percentile {io_['contour_p95_px_mean']} px (mean over views); "
                  f"the {ic['points']} SfM points lie {io_['sfm_points_to_model_median_mm']} mm (median) and "
                  f"{io_['sfm_points_to_model_p90_mm']} mm (90th percentile) from this model. Lesker's CAD, placed "
                  f"the same way: IoU mean {il_['iou_mean']}, min {il_['iou_min']}, contour {il_['contour_mean_px']} "
                  f"px ({il_['contour_mean_mm']} mm), points {il_['sfm_points_to_model_median_mm']} / "
                  f"{il_['sfm_points_to_model_p90_mm']} mm.", "",
                  "| Reference view | Timestamp (s) | IoU | Reprojection, contour mean / p95 (px) | Contour mean (mm) | "
                  "Lesker's CAD IoU / contour (px) |", "|---|---|---|---|---|---|"]
            for r in ic["reference_views"]:
                L.append(f"| {r['view']} | {r['timestamp_s']:.2f} | {r['iou']} | {r['reprojection_contour_mean_px']} / "
                         f"{r['reprojection_contour_p95_px']} | {r['contour_mean_mm']} | {r['iou_lesker_cad']} / "
                         f"{r['contour_mean_px_lesker_cad']} |")
            fb = ic["fallback_cameras_vs_sfm_deg"]
            L += ["", "### Silhouette-fitted cameras (the earlier fallback, kept for comparison)", "",
                  f"These differ from the independent cameras by {fb['median']} deg (median) and {fb['max']} deg (max) "
                  "in orientation after the best common rotation."]
        L += ["",
              f"{vd['name']}, {vd['image']}. Cameras: {vd['calibration']}. Intrinsics: f = {i['f_px']} px (range "
              f"{i['f_range_px'][0]} to {i['f_range_px'][1]}), principal point ({i['cx']:.0f}, {i['cy']:.0f}), k1 = 0 "
              f"({i['note']}); turntable step {t['step_deg']} deg, elevation {t['elevation_deg']} deg, distance "
              f"{t['distance_mm']} mm. Feature check: {fp['n']} triangulated points (two-view reprojection "
              f"{f(fp['two_view_reprojection_mean_px'], 2)} px mean) lie {fp['to_model_median_mm']} mm (median) and "
              f"{fp['to_model_p90_mm']} mm (90th percentile) from this model.", "",
              f"Over all 32 views: IoU mean {o['iou_mean']}, median {o['iou_median']}, min {o['iou_min']}; contour "
              f"(reprojection) error {o['contour_mean_px']} px mean ({o['contour_mean_mm']} mm), 95th percentile "
              f"{o['contour_p95_mm_mean']} mm (mean over views). Lesker's CAD through the same cameras: IoU mean "
              f"{lc.get('iou_mean')}, contour {lc.get('contour_mean_mm')} mm.", "",
              "| Reference view | Timestamp (s) | IoU | Reprojection, contour mean / p95 (px) | Contour mean (mm) | "
              "Lesker's CAD IoU |", "|---|---|---|---|---|---|"]
        for r in vd["reference_views"]:
            L.append(f"| {r['view']} | {r['timestamp_s']:.2f} | {r['iou']} | {r['reprojection_contour_mean_px']} / "
                     f"{r['reprojection_contour_p95_px']} | {r['contour_mean_mm']} | {r['iou_lesker_cad']} |")
        L += ["", f"Files: {vd['files']}."]
    L += ["", "## Result", "", fid["result"] + ".", "", f"Not faithful: {fid['not_faithful']}.", "",
          "## Still guessed", ""] + [f"- {g}" for g in (y["still_guessed"] or ["nothing beyond the CAD's own facet sag"])]
    if y.get("joints"):
        L += ["", "## Joints", ""] + [f"- {j}" for j in y["joints"]]
    if y.get("hand_offs"):
        L += ["", "## Hand-offs for integration", ""] + [f"- {h}" for h in y["hand_offs"]]
    L += ["", "## Datums", "", "| Datum | Origin | Normal | Note |", "|---|---|---|---|"]
    for k, d in y["datums"].items():
        L.append(f"| `{k}` | {d.get('origin')} | {d.get('normal')} | {d.get('note', '')} |")
    if y.get("animation"):
        L += ["", f"Animation: {y['animation']}."]
    L += ["", "## Sources", ""] + [f"- <{s['url']}>: {s['gives']} ({s['confidence']})" if s['url'].startswith("http")
                                    else f"- [`{s['url']}`](../{s['url']}): {s['gives']} ({s['confidence']})"
                                    for s in y["sources"]]
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    for pn in PARTS:
        (KJL / pn / "RECONSTRUCTION.md").write_text(note(pn))
        print("wrote", pn)
