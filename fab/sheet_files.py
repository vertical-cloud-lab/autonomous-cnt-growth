"""Files to upload for the sheet, laser and router pieces (SendCutSend), from the model's own solids (PR 70, ping E).

Flat pieces get a DXF of their largest face (outline and every through cut, in mm, laid flat on XY); bent pieces get a
STEP of the bent solid, which SendCutSend unfolds with its own bend tables. Each file's size, thickness and cut length
go in fab/out/sheet_parts.json for the README table. Nothing is uploaded or quoted: the files are ready for Sterling.

    /tmp/cadvenv/bin/python fab/sheet_files.py   -> fab/sheet/<pid>.dxf or .step, fab/out/sheet_parts.json
"""
from __future__ import annotations

import json
import pathlib
import sys

import cadquery as cq

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import pieces as P  # noqa: E402

RAW = pathlib.Path("/tmp/cnt-fab/raw")
OUT = HERE / "sheet"


def main():
    OUT.mkdir(exist_ok=True)
    res = []
    for pc in P.PIECES:
        if pc["route"] != "SendCutSend" or not pc.get("raw"):
            continue
        shape = cq.importers.importBrep(str(RAW / (pc["raw"] + ".brep")))
        solid = shape.val()
        faces = [f for f in solid.Faces() if f.geomType() == "PLANE"]
        big = max(faces, key=lambda f: f.Area())
        n = big.normalAt()
        # thickness: the distance to the parallel planar face on the other side
        opp = [f for f in faces if f is not big and abs(abs(f.normalAt().dot(n)) - 1) < 1e-6 and
               abs(f.Area() - big.Area()) / big.Area() < 0.02]
        thick = min(abs((f.Center() - big.Center()).dot(n)) for f in opp) if opp else None
        bent = pc["process"] == "laser+bend"
        if bent:
            path = OUT / (pc["pid"] + ".step")
            cq.exporters.export(shape, str(path))
            cut_mm = None
            bb = solid.BoundingBox()
            size = (bb.xlen, bb.ylen, bb.zlen)
        else:
            c = big.Center()
            pl = cq.Plane(origin=c, xDir=None, normal=n) if False else cq.Plane(origin=c, normal=n)
            flat = big.transformShape(pl.fG)
            path = OUT / (pc["pid"] + ".dxf")
            cq.exporters.exportDXF(cq.Workplane("XY").add(flat), str(path))
            cut_mm = sum(e.Length() for e in flat.Edges())
            bb = flat.BoundingBox()
            size = (bb.xlen, bb.ylen)
        res.append(dict(pid=pc["pid"], name=pc["name"], qty=pc["qty"], process=pc["process"], bom=pc.get("bom", ""),
                        material=pc["stock"][2] if pc.get("stock") else pc["mat"], file="sheet/" + path.name,
                        thickness_mm=round(thick, 3) if thick else None, size_mm=[round(v, 1) for v in size],
                        cut_length_mm=round(cut_mm, 0) if cut_mm else None, note=pc.get("note", "")))
        print("%-6s %-34s %-10s %-24s t %s  %s" % (pc["pid"], pc["name"][:34], pc["process"], path.name,
                                                   res[-1]["thickness_mm"], res[-1]["size_mm"]))
    (HERE / "out" / "sheet_parts.json").write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
