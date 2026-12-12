#!/usr/bin/env python3
"""Export every custom (made, not bought) piece's solid from the subsystem models, for CAM (PR 70, ping E).

Each model's own build() is the geometry source (cad-and-visualization rule 2.1); this file calls it through
ping B's loader (design/build-animations/meshcache.py, which already knows how to build each model and place the
robotics parts) and writes each solid of each custom part key as an OCCT BREP that FreeCAD reads:

    /tmp/cnt-fab/raw/<model>__<key>__<i>.brep    and   /tmp/cnt-fab/raw/index.json (volume, bbox, faces per solid)

    /tmp/cadvenv/bin/python fab/extract.py [growth insitu mechanical robotics safety]
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "design" / "build-animations"))
import meshcache as MC  # noqa: E402

OUT = Path("/tmp/cnt-fab/raw")
# the part keys that hold custom pieces (design/build-animations/custom_parts.md); a key's compound is split into
# its solids, and identical solids are grouped later (pieces.py)
KEYS = {
    "growth": ["stage_posts", "stage_plate", "stage_clamp_px", "stage_clamp_mx", "stage_shield_lower",
               "stage_shield_upper", "cell_stand", "deck", "shelf", "furnace_riser", "furnace_shims", "gas_panel",
               "gas_spacers", "gas_spacers_hv", "gas_spacers_mfc", "gas_brackets", "gas_brackets_deck",
               "gas_spacers_deck", "carrier", "preheat_tube", "cooling_coil"],
    "insitu": ["purge_spacer_cam", "purge_spacer_bl", "filter_cell", "backlight_bracket"],
    "mechanical": ["atline_column", "atline_arm", "atline_tip_holder", "atline_flag", "atline_cell_bracket",
                   "laser_bracket", "camera_mount", "lens_mount", "backlight_mount", "backlight_cap",
                   "specimen_riser", "specimen_carrier", "bend_fixture", "probe_spider", "probe_sheath",
                   "probe_heat_shield", "probe_substrate_post", "reed_clamp", "reed_active", "reed_reference",
                   "probe_cell_hub", "probe_cell_plate", "probe_push_pad", "probe_frame"],
    "robotics": ["finger_px", "insert_px", "camera_bracket", "hotel_plate", "pod_plate", "fiducial", "vl_marker",
                 "hotel_lid", "pod_lid"],
    "safety": None,     # print the keys; the battery tray is picked by name
}


def main(names):
    OUT.mkdir(parents=True, exist_ok=True)
    idx_path = OUT / "index.json"
    index = json.loads(idx_path.read_text()) if idx_path.exists() else {}
    for name in names:
        t0 = time.time()
        parts = MC.MODELS[name][1]()
        print(f"[extract] {name}: built {len(parts)} parts in {time.time() - t0:.0f} s", flush=True)
        keys = KEYS[name]
        if keys is None:
            print("   keys:", sorted(parts))
            keys = [k for k in parts if any(w in k.lower() for w in ("tray", "battery"))]
        missing = [k for k in keys if k not in parts]
        if missing:
            print("   MISSING keys:", missing, "\n   have:", sorted(parts)[:400], flush=True)
        for k in keys:
            if k not in parts or parts[k].get("shape") is None:
                continue
            sh = MC._shape(parts[k]["shape"])
            sols = sh.Solids() if hasattr(sh, "Solids") else [sh]
            for i, so in enumerate(sols):
                f = OUT / f"{name}__{k}__{i}.brep"
                so.exportBrep(str(f))
                bb = so.BoundingBox()
                kinds = {}
                for fa in so.Faces():
                    kinds[fa.geomType()] = kinds.get(fa.geomType(), 0) + 1
                index[f.name] = dict(model=name, key=k, i=i, volume=round(so.Volume(), 2),
                                     bbox=[round(v, 3) for v in (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)],
                                     faces=kinds, material=parts[k].get("material"), bom=parts[k].get("bom"))
            print(f"   {k}: {len(sols)} solid(s)", flush=True)
        idx_path.write_text(json.dumps(index, indent=1))




def specimen_disc():
    """The specimen carrier disc alone (the model fuses it with the bought KB25/M top plate and its screw):
    Ø carrier_d x carrier_t with the Ø4.0 blind hole from below, as design/mechanical/cad/model.py line 648 draws it."""
    import cadquery as cq
    M = MC._load(ROOT / "design/mechanical/cad/model.py", "mech_model")
    p = M.Params()
    disc = (cq.Workplane("XY").circle(p.carrier_d / 2).extrude(p.carrier_t)
            .cut(cq.Workplane("XY").workplane(offset=-1.0).circle(2.0).extrude(p.carrier_t + 1.0 - 0.5)))
    so = disc.val()
    f = OUT / "mechanical__specimen_carrier_disc__0.brep"
    so.exportBrep(str(f))
    idx_path = OUT / "index.json"
    index = json.loads(idx_path.read_text())
    bb = so.BoundingBox()
    index[f.name] = dict(model="mechanical", key="specimen_carrier_disc", i=0, volume=round(so.Volume(), 2),
                         bbox=[round(v, 3) for v in (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)],
                         faces={}, material="stainless 304", bom="XM1 (carrier disc)")
    idx_path.write_text(json.dumps(index, indent=1))
    print("   specimen_carrier_disc: built from Params", flush=True)


if __name__ == "__main__":
    _names = sys.argv[1:] or list(KEYS)
    main(_names)
    if "mechanical" in _names:
        specimen_disc()
