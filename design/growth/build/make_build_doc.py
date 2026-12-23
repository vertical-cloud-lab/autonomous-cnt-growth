#!/usr/bin/env python3
"""Render every assembly step from the CAD replay and write ASSEMBLY.md from steps.json.

    xvfb-run -a python design/growth/build/make_build_doc.py            # renders and document
    python design/growth/build/make_build_doc.py --no-render            # document only

Each step image shows the parts fitted so far in gray and the parts added in that step in color,
labeled with their callouts. steps.json is the single source; edit it, then rerun this and
check_assembly.py.
"""
import argparse, importlib.util, json, sys, tempfile
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
CAD = HERE.parent / "cad"


def load_render():
    spec = importlib.util.spec_from_file_location("growth_render", CAD / "render.py")
    r = importlib.util.module_from_spec(spec)
    sys.modules["growth_render"] = r
    spec.loader.exec_module(r)
    return r


def cad_of(doc, part):
    return part.get("cad_parts") or doc["callouts"][part["callout"]].get("cad_parts", [])


def render(doc, out: Path):
    import imageio.v2 as imageio
    import numpy as np
    R = load_render()
    parts = R.M.build(R.M.Params(), hose="full")
    tag = f"Concept model at commit {R.commit()}; render, not a photo. Gray: fitted earlier. Color: this step."
    with tempfile.TemporaryDirectory() as tmp:
        meshes = R.meshes_for(parts, Path(tmp), "s")
        fitted = []
        for s in doc["steps"]:
            new = [(p["callout"], n) for p in s["parts"] for n in cad_of(doc, p)]
            pl = R.plotter((1280, 720))
            for n in fitted:
                pl.add_mesh(meshes[n], color="#c8ccd0", opacity=0.35, smooth_shading=True)
            pts, txt = [], []
            # "label_with": a part another part of the step covers (the DAQ's keyhole screws, under the DAQ) is
            # named on that part's label ("B3, H80"); its own label would land on the covering part.
            joined = {}
            for p in s["parts"]:
                if p.get("label_with"):
                    joined.setdefault(p["label_with"], []).append(p["callout"])
            for c, n in new:
                R.add(pl, meshes[n], parts[n], opacity=1.0)
                if any(c in v for v in joined.values()):
                    continue
                b = meshes[n].bounds
                pts.append(((b[0] + b[1]) / 2, (b[2] + b[3]) / 2, b[5] + 15))
                txt.append(", ".join([c] + joined.get(c, [])))
            if pts:
                pl.add_point_labels(np.array(pts), txt, font_size=16, point_size=6, shape_opacity=0.85,
                                    always_visible=True, text_color="black", shape_color="#ffe08a")
            if new:   # frame the parts added in this step (bench steps stay wide)
                bs = np.array([meshes[n].bounds for _, n in new])
                lo, hi = bs[:, 0::2].min(0), bs[:, 1::2].max(0)
                ctr, size = (lo + hi) / 2, max(float((hi - lo).max()), 350.0)
                view = np.array([-1170.0, -2300.0, 1250.0]); view /= np.linalg.norm(view)
                pl.camera_position = [tuple(ctr + view * size * 2.6), tuple(ctr), (0, 0, 1)]
            else:
                pl.camera_position = [(-1500, -2300, 1000), (-330, 0, -250), (0, 0, 1)]
                pl.camera.zoom(1.1)
            img = pl.screenshot(return_img=True)
            pl.close()
            imageio.imwrite(out / s["render"], R.caption(img, [f"Step {s['n']}: {s['title']}", tag]))
            fitted += [n for _, n in new]
            print("rendered", s["render"])


def document(doc) -> str:
    C = doc["callouts"]
    total = Counter()
    for s in doc["steps"]:
        for p in s["parts"]:
            total[p["callout"]] += p.get("qty", 1) * s.get("repeat", 1)
    L = [f"# Assembly instructions: {doc['assembly']}", "",
         f"Rev {doc['rev']}. **Draft:** generated from [`steps.json`](steps.json) by `make_build_doc.py` and replayed "
         "against the CAD model and the BOM by `check_assembly.py` ([`check_assembly.txt`](check_assembly.txt)). Nobody "
         "has built from it yet; the first build is the final check. Callout letters are assembly classes "
         "(A custom, B bought, H hardware, W wires, G gas and vacuum fittings), not BOM ids.", "",
         "![Finished module](../cad/img/overview.png)", "", "## Before you start", ""]
    for k in ("tools", "consumables", "safety"):
        L += [f"**{k.capitalize()}:**", ""] + [f"- {x}" for x in doc["before"][k]] + [""]
    L += ["Time: not estimated until a build has been timed.", "", "## Parts", "",
          "| Callout | Part | Qty | BOM line |", "|---|---|---|---|"]
    for c in C:
        L.append(f"| {c} | {C[c]['label']} | {total[c]:g} | {C[c]['bom_id']} |")
    L += ["", "Parts cards with a picture of each part come with the vendor drawings; for now the BOM "
          "([`../bom.csv`](../bom.csv)) carries the part numbers and links.", ""]
    for s in doc["steps"]:
        box = ", ".join(f"{p['callout']} x{p.get('qty', 1)}" for p in s["parts"])
        L += [f"## {s['n']}. {s['title']}", "", f"![Step {s['n']}]({s['render']})", "", f"**Parts:** {box}", ""]
        tools = [t["tool"] for t in s.get("tools_at", [])]
        if tools:
            L += [f"**Tools:** {', '.join(tools)}", ""]
        L += [s["action"], ""]
        for c in s.get("checks", []):
            L.append(f"- [ ] **Check:** {c}")
        for nt in s.get("notes", []):
            L.append(f"- Note: {nt}")
        L.append("")
    L += ["## What the replay cannot see", "",
          "Hands, tube stiffness, wrench swing (only tool cylinders were checked, at assumed sizes), forces, "
          "and bought parts drawn as envelopes until the vendors' drawings replace them (furnace body, gate "
          "valve body, heater, stage flange, MFCs, pump). The cooling coil and the gas tubing are fitted in "
          "place and are not swept.", ""]
    return "\n".join(L)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--no-render", action="store_true")
    a = ap.parse_args()
    doc = json.loads((HERE / "steps.json").read_text())
    (HERE / "img").mkdir(exist_ok=True)
    if not a.no_render:
        render(doc, HERE)
    (HERE / "ASSEMBLY.md").write_text(document(doc))
    print("wrote", HERE / "ASSEMBLY.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
