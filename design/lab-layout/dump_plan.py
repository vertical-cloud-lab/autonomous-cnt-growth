"""Write the plan view (2-D footprints) of the robot cell as built by ping A's cell.py, for the before/after figure.

    python design/lab-layout/dump_plan.py                        # ping A's layout -> out/plan_pingA.json
    CNT_CELL_LAYOUT=lab python design/lab-layout/dump_plan.py    # lab layout      -> out/plan_lab.json

Footprints are the convex hulls routes.py uses for people's routes (every collision item below 1.8 m), merged per
group, so the figure shows exactly what the checks saw.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[0] / "robotics" / "cell"))
import cell as CM  # noqa: E402
import routes  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

GROUPS = {"growth": "growth", "insitu": "growth", "station:growth": "growth", "atline": "atline",
          "station:mechanical": "atline", "station:hotel": "hotel", "station:balance": "balance",
          "station:optical": "optical", "cabinet": "gas_cabinet", "panel": "panel", "dma850": "dma850"}


def main():
    cell = CM.build_cell()
    fp = routes.footprints(cell)
    groups = {}
    for n, poly in fp.items():
        it = cell.items[n]
        g = GROUPS.get(it.group)
        if g is None:
            if n.startswith("vl_"):
                g = "markers"
            elif n.startswith("cam_"):
                continue
            elif n.startswith("bench_"):
                g = n.rsplit("_", 1)[0]
            elif n.startswith("hood"):
                g = "hood"
            else:
                g = n
        groups.setdefault(g, []).append(poly)
    out = dict(layout=CM.LAYOUT, L=CM.P["room_x"], W=CM.P["room_y"],
               door=list(CM.R_["door"]),
               groups={g: [list(map(list, p.exterior.coords)) for p in
                           (lambda u: list(u.geoms) if hasattr(u, "geoms") else [u])(unary_union(ps).buffer(0))]
                       for g, ps in groups.items()},
               docks={k: list(s.dock) for k, s in cell.sts.items()} | {"charger": list(CM.rob.CHARGER_DOCK)},
               entries={k: list(s.entry) for k, s in cell.sts.items()} | {"charger": list(CM.rob.CHARGER_ENTRY)})
    p = HERE / "out" / f"plan_{CM.LAYOUT}.json"
    p.parent.mkdir(exist_ok=True)
    p.write_text(json.dumps(out))
    print(f"{p}: {len(out['groups'])} groups, room {out['L']:.0f} x {out['W']:.0f} mm")


if __name__ == "__main__":
    main()
