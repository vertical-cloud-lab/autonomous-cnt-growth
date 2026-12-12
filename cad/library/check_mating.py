#!/usr/bin/env python3
"""Mating-feature census: does the reconstruction have every bore, boss, hole, knife edge and mating face the maker's file has?

    python cad/library/check_mating.py kurt-j-lesker/C6-0450 kurt-j-lesker/QF40-150-6X --json /tmp/mating.json
    python cad/library/check_mating.py --all-cached

check_fidelity.py runs this census as its mating gate, next to the envelope, surface and volume gates; this script runs it
alone. It lists the functional surfaces of the cached vendor file in the part frame (part.yaml `to_part_frame`, built
with the entry's `build_kwargs`):

  * every cylindrical face of radius 1 mm or more, as (diameter, axis line): bores, bosses, flange and tube ODs and IDs,
    through and tapped holes (a bolt circle is its holes' axes), groove walls, ports and pins;
  * every circular edge between two conical faces: a CF knife edge's tip, with both cone angles;
  * every planar face lying on one of the part's DATUMS planes: sealing and mounting faces, port faces;

and matches each one against the reconstruction's. The gates are the defaults since issue 48 (fidelity_gates.py):
diameter within 0.025 mm, axis, tip center or plane within 0.05 mm, axis direction and cone angles within 0.1 deg.
Chamfers, fillets and threads are cones, tori and helices, so they are not counted. A vendor feature with no counterpart
within the gates is listed with the nearest candidate's differences; one covered by a part.yaml `fidelity.exceptions`
entry (gates: [mating], with a region, kinds or d_range and a reason) is "excepted". Exit 1 if any part has a miss no
exception covers. Vendor files are only read.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import fidelity_gates as F  # noqa: E402
import libcad as L  # noqa: E402

R_MIN = F.R_MIN          # mm: smaller cylinders are fillets, thread roots and pins
TOL_D = F.GATES["mating_d_mm"]          # mm, diameter (was max(0.05 mm, 1 %) in radius before issue 48)
TOL_POS = F.GATES["mating_pos_mm"]      # mm (was max(0.1 mm, 1 % of the radius))
TOL_AXIS = F.GATES["mating_axis_deg"]   # deg (was about 1.1 deg)


def census(ref: str, gates: dict | None = None) -> dict:
    gates = dict(F.GATES, **(gates or {}))
    mod = L.load_module(ref)
    d = Path(mod.__file__).resolve().parent
    meta = L.info(d)
    files = F.part_frame_files(meta)
    kw = (files[0].get("build_kwargs") if files else None) or {}
    v = F.vendor_in_part_frame(mod, d)
    if v is None:
        return dict(ref=ref, status="not compared (no vendor CAD cached)")
    w = mod.build("drawing", **kw)
    w = w[0] if isinstance(w, tuple) else w
    datums = getattr(mod, "DATUMS", None)
    vs, ds = F.compound(v), F.compound(w)
    vc, dc = F.census(vs, datums), F.census(ds, datums)
    dc["all_planes"] = F.all_planes(ds)
    rows = F.match(vc, dc, gates, F.exceptions(meta))
    miss = [r for r in rows if not r["ok"] and not r["excepted"]]
    exc = [r for r in rows if not r["ok"] and r["excepted"]]
    worst = max((max(abs(r["dd"]), r["pos"]) if r["dd"] is not None else float("inf") for r in rows), default=0.0)
    for r in rows:
        r.pop("faces", None)
    return dict(ref=ref, status="FAIL" if miss else ("explained" if exc else "pass"), vendor_features=len(rows),
                cylinders=len(vc["cylinders"]), knife_tips=len(vc["knives"]), planes=len(vc["planes"]),
                matched=sum(r["ok"] for r in rows), excepted=len(exc), worst_mm=worst,
                unmatched=miss, excepted_rows=exc)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("refs", nargs="*", help="library refs (vendor/part)")
    ap.add_argument("--all-cached", action="store_true", help="every part whose vendor file is in cad/vendor-cache/")
    ap.add_argument("--mating-d", type=float, default=TOL_D, help="mm, diameter")
    ap.add_argument("--mating-pos", type=float, default=TOL_POS, help="mm")
    ap.add_argument("--mating-axis", type=float, default=TOL_AXIS, help="deg")
    ap.add_argument("--json", type=Path, help="write every row, with the unmatched features, here")
    a = ap.parse_args()
    gates = dict(mating_d_mm=a.mating_d, mating_pos_mm=a.mating_pos, mating_axis_deg=a.mating_axis)
    refs = list(a.refs)
    if a.all_cached:
        import check_fidelity
        refs += check_fidelity.cached_refs()
    rows = []
    for ref in dict.fromkeys(refs):
        try:
            rows.append(census(ref, gates))
        except Exception as e:  # noqa: BLE001
            rows.append(dict(ref=ref, status=f"error: {type(e).__name__}: {e}"[:160]))
        r = rows[-1]
        print(f"{r['status']:<10} {ref:<40} " + (f"{r['matched']}/{r['vendor_features']} matched, {r['excepted']} excepted, "
              f"worst {r['worst_mm']:.4f} mm" if "matched" in r else ""), flush=True)
    if a.json:
        a.json.write_text(json.dumps(rows, indent=1, default=str))
    return 1 if any(r["status"] == "FAIL" or r["status"].startswith("error") for r in rows) else 0


if __name__ == "__main__":
    sys.exit(main())
