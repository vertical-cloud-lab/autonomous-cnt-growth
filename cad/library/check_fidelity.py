#!/usr/bin/env python3
"""Compare each part's reconstruction, build("drawing"), with the maker's own CAD, build("vendor"), where cached.

    python cad/library/fetch_vendor_cad.py edmund-optics/62-932          # fill cad/vendor-cache/ first
    python cad/library/check_fidelity.py edmund-optics/62-932 thorlabs/TR6 --out design/in-situ/cad/FIDELITY.md

Both shapes are in the part frame (part.yaml), so the bounding boxes compare directly: lengths along X, Y
and Z, and how far each face of the box moved (a mating face drawn in the wrong place shows up there even
when the lengths agree). A part passes when every length is within --tol percent (default 2) of the
vendor's and no face moved more than --tol percent of the largest length. Volume is reported, not gated:
vendor files carry internals (lens elements, boards, threads) that a drawing-based envelope leaves out or
fills in. Parts without a cached vendor file, and drawn parts, are listed as not compared.
A `fidelity_note` in part.yaml turns a miss into "explained" (for example when the maker's drawing and STEP
disagree). Exit 1 if a compared part fails without one.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import libcad as L  # noqa: E402


def _bb(wp):
    import cadquery as cq
    shapes = [v for v in wp.vals() if isinstance(v, cq.Shape)]
    solids = [s for sh in shapes for s in sh.Solids()] or shapes      # free points or curves in a vendor file
    big = lambda s: max(s.BoundingBox().xlen, s.BoundingBox().ylen, s.BoundingBox().zlen) > 1e5  # noqa: E731
    shapes = [s for s in solids if not big(s)] or solids               # unbounded construction planes saved as
    bb = cq.Compound.makeCompound(shapes).BoundingBox()
    try:
        vol = sum(abs(s.Volume()) for s in shapes)
    except Exception:  # noqa: BLE001 - vendor shells without solids
        vol = float("nan")
    return (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax), vol


def _solids(wp):
    import cadquery as cq
    shapes = [v for v in wp.vals() if isinstance(v, cq.Shape)]
    solids = [s for sh in shapes for s in sh.Solids()] or shapes
    keep = [s for s in solids if max(s.BoundingBox().xlen, s.BoundingBox().ylen, s.BoundingBox().zlen) < 1e5]
    return cq.Compound.makeCompound(keep or solids)


def profile(drawn, vend, n: int = 12):
    """Worst outline difference over n thin slabs along the part's Z: (mm, z). Box of each slab's section."""
    import cadquery as cq
    d, v = _solids(drawn), _solids(vend)
    bb = v.BoundingBox()
    worst = (0.0, None)
    for k in range(n):
        z = bb.zmin + (k + 0.5) * bb.zlen / n
        slab = cq.Solid.makeBox(4 * bb.xlen + 10, 4 * bb.ylen + 10, 0.2,
                                cq.Vector(bb.center.x - 2 * bb.xlen - 5, bb.center.y - 2 * bb.ylen - 5, z - 0.1))
        try:
            a, b = v.intersect(slab).BoundingBox(), d.intersect(slab).BoundingBox()
        except Exception:  # noqa: BLE001
            continue
        if a.xlen < 1e-6 or b.xlen < 1e-6:     # one of them has nothing here
            diff = max(bb.xlen, bb.ylen) if (a.xlen > 1e-6) != (b.xlen > 1e-6) else 0.0
        else:
            diff = max(abs(a.xmin - b.xmin), abs(a.xmax - b.xmax), abs(a.ymin - b.ymin), abs(a.ymax - b.ymax))
        if diff > worst[0]:
            worst = (diff, z)
    return worst


def compare(ref: str, tol: float) -> dict:
    mod = L.load_module(ref)
    part_dir = Path(mod.__file__).resolve().parent
    meta = L.info(part_dir)
    row = dict(ref=ref, pn=str(meta.get("part_number", part_dir.name)), vendor=str(meta.get("vendor", "")))
    files = (meta.get("vendor_cad") or {}).get("files") or []
    kw = (files[0].get("build_kwargs") if files and isinstance(files[0], dict) else None) or {}
    res = mod.build("drawing", **kw)          # build_kwargs: the vendor file's size of a cut-to-length part
    drawn = res[0] if isinstance(res, tuple) else res
    vend = L.vendor_shape(part_dir) if (part_dir / "part.yaml").exists() else None
    if vend is None:
        row["status"] = "not compared (no vendor CAD cached, or a drawn part)"
        return row
    (d_bb, d_vol), (v_bb, v_vol) = _bb(drawn), _bb(vend)
    d_len = [d_bb[1] - d_bb[0], d_bb[3] - d_bb[2], d_bb[5] - d_bb[4]]
    v_len = [v_bb[1] - v_bb[0], v_bb[3] - v_bb[2], v_bb[5] - v_bb[4]]
    dl = [100.0 * (a - b) / b if b > 1e-9 else 0.0 for a, b in zip(d_len, v_len)]
    shift = max(abs(a - b) for a, b in zip(d_bb, v_bb))
    big = max(v_len)
    ok = all(abs(x) <= tol for x in dl) and shift <= tol / 100.0 * big
    prof = profile(drawn, vend)
    note = meta.get("fidelity_note")          # a documented reason, e.g. the maker's drawing and STEP disagree
    row.update(status="pass" if ok else ("explained" if note else "FAIL"), note=note, d_len=d_len, v_len=v_len, dl=dl, shift=shift,
               shift_pct=100.0 * shift / big, d_vol=d_vol, v_vol=v_vol, prof=prof,
               dvol=100.0 * (d_vol - v_vol) / v_vol if v_vol and v_vol == v_vol else float("nan"))
    return row


def table(rows: list[dict], tol: float) -> str:
    out = ["| Part | Status | Vendor box X x Y x Z (mm) | Drawn box (mm) | Length diff X / Y / Z (%) "
           "| Largest face shift (mm, % of size) | Worst section outline diff (mm, at z) | Volume vendor / drawn (cm3, diff %) |",
           "|---|---|---|---|---|---|---|---|"]
    for r in rows:
        name = f"{r['vendor']} {r['pn']}".strip()
        if "d_len" not in r:
            out.append(f"| {name} | {r['status']} | | | | | | |")
            continue
        f3 = lambda v: " x ".join(f"{x:.1f}" for x in v)  # noqa: E731
        st = r["status"] + (f": {r['note']}" if r["status"] == "explained" else "")
        out.append(f"| {name} | {st} | {f3(r['v_len'])} | {f3(r['d_len'])} | "
                   f"{' / '.join(f'{x:+.1f}' for x in r['dl'])} | {r['shift']:.2f} ({r['shift_pct']:.1f} %) | "
                   f"{r['prof'][0]:.2f}" + (f" (z {r['prof'][1]:.1f})" if r['prof'][1] is not None else "") + " | "
                   f"{r['v_vol'] / 1000:.1f} / {r['d_vol'] / 1000:.1f} ({r['dvol']:+.0f} %) |")
    out.append("")
    out.append("Section outline: the part is cut into 12 thin slabs along its own Z and each slab's outline box is "
               "compared (reported, not gated; it catches a step or waist drawn in the wrong place).")
    out.append("")
    out.append(f"Pass: every bounding-box length within {tol:g} % of the vendor file's and no box face moved more "
               f"than {tol:g} % of the part's largest size. Volume is not gated. \"Explained\" means the part "
               f"misses that limit for the reason its part.yaml gives (fidelity_note).")
    return "\n".join(out)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("refs", nargs="+", help="library refs (vendor/part) or folders with a build.py")
    ap.add_argument("--tol", type=float, default=2.0, help="percent")
    ap.add_argument("--out", type=Path, help="write the table here (markdown)")
    a = ap.parse_args()
    rows = []
    for ref in a.refs:
        try:
            rows.append(compare(ref, a.tol))
        except Exception as e:  # noqa: BLE001
            rows.append(dict(ref=ref, pn=ref, vendor="", status=f"error: {type(e).__name__}: {e}"[:160]))
        print(f"{rows[-1]['status']:<10} {ref}")
    text = table(rows, a.tol)
    if a.out:
        a.out.write_text(text + "\n")
    print(text)
    return 1 if any(r["status"] == "FAIL" or r["status"].startswith("error") for r in rows) else 0


if __name__ == "__main__":
    sys.exit(main())
