#!/usr/bin/env python3
"""Compare each part's reconstruction, build("drawing"), with the maker's own CAD where cached, at hundredths of a mm.

    python cad/library/fetch_vendor_cad.py                                  # fill cad/vendor-cache/ first
    python cad/library/check_fidelity.py --all-cached --out /tmp/fidelity.md --json /tmp/fidelity.json
    python cad/library/check_fidelity.py kurt-j-lesker/C6-0450 thorlabs/TR6

Both shapes are in the part frame (part.yaml), built with the first vendor file's `build_kwargs` (the variant the file
shows: a cut-to-length size, a CAD-true variant, a ring as sold). Four gates, the defaults since issue 48
(fidelity_gates.py has them and the exception format):

  mating    every cylinder of 1 mm radius or more, every knife-edge tip (and its two cone angles) and every planar face
            on one of the part's DATUMS planes in the maker's file has a counterpart in ours: diameter within 0.025 mm,
            axis, center or plane within 0.05 mm, direction and cone angle within 0.1 deg;
  envelope  every bounding-box length, and each face of the box, within 0.1 mm or 0.1 %, whichever is larger;
  surface   the maker's faces sampled densely, the distance from each point to our surface: max within 0.1 mm on
            mating faces (the census's, tori of 1 mm minor radius or more, and part.yaml fidelity.mating_faces) and
            0.25 mm elsewhere; RMS, and the reverse direction (ours to theirs), reported;
  volume    within 0.5 % (not gated for a surfaces-only file).

A part passes when every gate holds. A miss covered by an entry of part.yaml `fidelity.exceptions` (a reason for
each: cosmetic detail, or the maker's file at odds with its own drawing) makes the part "explained"; any other miss is a
FAIL, and the script exits 1. `fidelity_note` stays a note and no longer explains a miss by itself. With
--with-default, parts compared through build_kwargs are also compared in their default variant (reported, not gated):
how far the drawing-true default sits from the file. --sections adds the old reports (12 section outlines along z,
sections at each datum). Vendor files are only read; the reports carry differences, never the maker's sizes.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import fidelity_gates as F  # noqa: E402
import libcad as L  # noqa: E402


def _parts(shapes: list) -> list:
    """The solids, or the shapes themselves for a surface file. A solid far smaller than the file (Lesker's
    CV0150SVQF: the body is open shells, plus one 4 mm solid) does not make the file solid."""
    import cadquery as cq
    solids = [s for sh in shapes for s in sh.Solids()]
    def size(xs):
        b = cq.Compound.makeCompound(xs).BoundingBox()
        return max(b.xlen, b.ylen, b.zlen)
    finite = [sh for sh in shapes if size([sh]) < 1e5]                # not unbounded construction planes
    if solids and finite and size(solids) < 0.2 * size(finite):
        return finite
    return solids or shapes


def _bb(wp):
    import cadquery as cq
    shapes = [v for v in wp.vals() if isinstance(v, cq.Shape)]
    solids = _parts(shapes)                                            # free points or curves in a vendor file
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
    solids = _parts(shapes)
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


def _datum_points(datums) -> list[tuple[str, tuple, tuple | None]]:
    """(name, point, normal or None) for every datum point: an `origin`, or each of `points` (3-vectors)."""
    out = []
    for name, d in (datums or {}).items():
        if not isinstance(d, dict):
            continue
        n = d.get("normal") or d.get("axis")
        n = tuple(float(x) for x in n) if isinstance(n, (list, tuple)) and len(n) == 3 else None
        o = d.get("origin")
        if isinstance(o, (list, tuple)) and len(o) == 3 and all(isinstance(x, (int, float)) for x in o):
            out.append((name, tuple(float(x) for x in o), n))
        for k, pt in enumerate(d.get("points") or []):
            if isinstance(pt, (list, tuple)) and len(pt) == 3 and all(isinstance(x, (int, float)) for x in pt):
                out.append((f"{name}[{k}]", tuple(float(x) for x in pt), n))
    return out


OFF = 0.5   # mm either side of a datum plane: clear of the usual chamfers and fillets at a face


def datum_check(datums, drawn, vend, d_bb) -> list[dict]:
    """Compare the two shapes at each mating datum.

    For a datum with an axis-aligned normal, both shapes are cut by thin slabs 0.5 mm either side of the datum
    plane (OFF), and the sections' outline boxes are compared (the worst in-plane edge difference, mm): a face drawn
    in the wrong place, or a head, bore or slot of the wrong size at the face, shows up here. For every datum
    point the material test at the point +- 0.5 mm along the normal must agree too (a hole drawn where the
    vendor has material). The percent is of the section's size (its larger in-plane length).
    """
    import cadquery as cq
    def solids(wp):
        return _parts([v for v in wp.vals() if isinstance(v, cq.Shape)])
    sv, sd = solids(vend), solids(drawn)
    big = max(d_bb[1] - d_bb[0], d_bb[3] - d_bb[2], d_bb[5] - d_bb[4])
    def section(so, k, c):
        lo = [d_bb[0] - big, d_bb[2] - big, d_bb[4] - big]
        ln = [d_bb[1] - d_bb[0] + 2 * big, d_bb[3] - d_bb[2] + 2 * big, d_bb[5] - d_bb[4] + 2 * big]
        lo[k], ln[k] = c - 0.01, 0.02
        slab = cq.Solid.makeBox(ln[0], ln[1], ln[2], cq.Vector(*lo))
        boxes = []
        for x in so:
            try:
                r = x.intersect(slab)
                if r.Volume() > 1e-9:
                    boxes.append(r.BoundingBox())
            except Exception:  # noqa: BLE001
                pass
        if not boxes:
            return None
        return [min(b.xmin for b in boxes), max(b.xmax for b in boxes), min(b.ymin for b in boxes),
                max(b.ymax for b in boxes), min(b.zmin for b in boxes), max(b.zmax for b in boxes)]
    def inside(so, p):
        v = cq.Vector(*p)
        return any(x.isInside(v, 1e-4) for x in so)
    rows = []
    for name, p, n in _datum_points(datums):
        worst, pct, flags = 0.0, 0.0, []
        k = max(range(3), key=lambda i: abs(n[i])) if n else None
        if n is not None and abs(n[k]) > 0.99:
            for off in (-OFF, OFF):
                c = p[k] + off
                a, b = section(sv, k, c), section(sd, k, c)
                if (a is None) != (b is None):
                    flags.append(f"{'vendor' if a else 'drawn'} only at {off:+.2f}")
                    worst = max(worst, 1e9)
                    continue
                if a is None:
                    continue
                inplane = [i for i in range(3) if i != k]
                d = max(abs(a[2 * i] - b[2 * i]) for i in inplane)
                d = max(d, max(abs(a[2 * i + 1] - b[2 * i + 1]) for i in inplane))
                size = max(a[2 * i + 1] - a[2 * i] for i in inplane)
                worst = max(worst, d)
                pct = max(pct, 100.0 * d / size if size > 1e-9 else 0.0)
        if n is not None:
            for off in (-OFF, OFF):
                q = tuple(p[i] + off * n[i] for i in range(3))
                if inside(sv, q) != inside(sd, q):
                    flags.append(f"material differs at {off:+.2f}")
        if worst >= 1e9:
            worst, pct = float("inf"), 100.0
        elif flags and worst == 0.0:
            pct = 100.0
        rows.append(dict(datum=name, diff_mm=worst, pct=pct, flags="; ".join(flags)))
    return rows


def _build(mod, kw):
    res = mod.build("drawing", **kw)
    return res[0] if isinstance(res, tuple) else res


def envelope(vb, db, gates, exc) -> dict:
    """Box lengths and faces, per axis: differences (mm), the limit, and misses not covered by an exception."""
    rows, misses, excused = [], [], []
    for i, ax in enumerate("xyz"):
        lv, ld = vb[2 * i + 1] - vb[2 * i], db[2 * i + 1] - db[2 * i]
        lim = max(gates["env_mm"], gates["env_pct"] / 100.0 * lv)
        dl, d0, d1 = ld - lv, db[2 * i] - vb[2 * i], db[2 * i + 1] - vb[2 * i + 1]
        worst = max(abs(dl), abs(d0), abs(d1))
        rows.append(dict(axis=ax, dl=dl, dmin=d0, dmax=d1, lim=lim, pct=100.0 * dl / lv if lv > 1e-9 else 0.0))
        if worst > lim + 1e-9:
            e = F.gate_excepted(exc, "envelope", ax)
            (excused if e else misses).append(dict(axis=ax, worst=worst, lim=lim, by=(e or {}).get("what")))
    return dict(rows=rows, worst=max(max(abs(r["dl"]), abs(r["dmin"]), abs(r["dmax"])) for r in rows),
                misses=misses, excused=excused)


def measure(drawn, vend, meta, datums, gates, exc, surface=True, surfaces_only=False) -> dict:
    """Every gate for one pair of shapes (workplanes in the part frame). surfaces_only: the maker's file is surfaces
    (open shells), so its volume is not computable and the volume gate does not apply."""
    t0 = time.time()
    ds, vs = F.compound(drawn), F.compound(vend)
    vb, db = F.exact_box(vs), F.exact_box(ds)
    env = envelope(vb, db, gates, exc)
    v_vol, d_vol = F.volume(vend), F.volume(drawn)
    dvol = (100.0 * (d_vol - v_vol) / v_vol if not surfaces_only and v_vol == v_vol and v_vol > 1e-9
            else float("nan"))
    vol = dict(vendor=v_vol, drawn=d_vol, pct=dvol, ok=True, by=None)
    if dvol == dvol and abs(dvol) > gates["vol_pct"] + 1e-9:
        e = F.gate_excepted(exc, "volume")
        vol.update(ok=False, by=(e or {}).get("what"))
    vc, dc = F.census(vs, datums), F.census(ds, datums)
    dc["all_planes"] = F.all_planes(ds)
    mrows = F.match(vc, dc, gates, exc)
    ids = set()
    for f in vc["cylinders"] + vc["knives"] + vc["planes"]:
        ids.update(f["faces"])
    mis = [r for r in mrows if not r["ok"] and not r["excepted"]]
    exm = [r for r in mrows if not r["ok"] and r["excepted"]]

    def wdiff(r):
        if r["dd"] is None:
            return float("inf")
        return max(abs(r["dd"]), r["pos"] or 0.0)
    worst_all = max((wdiff(r) for r in mrows), default=0.0)
    worst_gated = max((wdiff(r) for r in mrows if not r["excepted"]), default=0.0)
    out = dict(box_vendor=[round(x, 4) for x in vb], box_drawn=[round(x, 4) for x in db], envelope=env, volume=vol,
               mating=dict(n=len(mrows), matched=sum(r["ok"] for r in mrows), misses=mis, excepted=exm,
                           worst=worst_all, worst_gated=worst_gated,
                           worst_ang=max((r["ang"] or 0.0 for r in mrows if r["ang"] is not None), default=0.0),
                           rows=mrows))
    if surface:
        out["surface"] = F.surface_deviation(vs, ds, ids, meta, gates, exc)
    out["seconds"] = round(time.time() - t0, 1)
    return out


def status_of(m: dict) -> tuple[str, list, list]:
    """(status, misses, excused): pass, explained (every miss covered by an exception) or FAIL."""
    misses, excused = [], []
    for x in m["envelope"]["misses"]:
        misses.append(f"envelope {x['axis']} {x['worst']:.3f} > {x['lim']:.3f} mm")
    for x in m["envelope"]["excused"]:
        excused.append(f"envelope {x['axis']}: {x['by']}")
    v = m["volume"]
    if not v["ok"]:
        (excused if v["by"] else misses).append(f"volume {v['pct']:+.2f} %" + (f": {v['by']}" if v["by"] else ""))
    for r in m["mating"]["misses"]:
        misses.append(f"{r['kind']} d {r['d']} at {r['c']}: " + ("no counterpart" if r["dd"] is None else
                      f"dd {r['dd']:+.4f}, pos {r['pos']:.4f}, ang {r['ang']:.3f}"))
    if m["mating"]["excepted"]:
        excused.append(f"{len(m['mating']['excepted'])} mating features: " +
                       "; ".join(sorted({r['excepted'] for r in m['mating']['excepted']})))
    s = m.get("surface")
    if s:
        if not s["ok_mating"]:
            misses.append(f"surface (mating) max {s['mating']['max']:.3f} mm at {s['mating']['at']} ({s['mating']['type']})")
        if not s["ok_other"]:
            misses.append(f"surface (other) max {s['other']['max']:.3f} mm at {s['other']['at']} ({s['other']['type']})")
        if s["exceptions_used"]:
            excused.append(f"surface: {', '.join(s['exceptions_used'])} ({100 * s['excepted_share']:.1f} % of the area)")
    st = "FAIL" if misses else ("explained" if excused else "pass")
    art = (s or {}).get("mesh_artifacts") or {}
    if art.get("vendor_triangles"):                 # a note, not an exception: the status stands
        excused.append(f"{art['vendor_triangles']} vendor mesh triangle(s) cutting across their face dropped "
                       f"({art['vendor_area_mm2']:.1f} mm2)")
    return st, misses, excused


def compare(ref: str, gates: dict = F.GATES, with_default: bool = False, sections: bool = False,
            surface: bool = True) -> dict:
    mod = L.load_module(ref)
    part_dir = Path(mod.__file__).resolve().parent
    meta = L.info(part_dir)
    row = dict(ref=L.ref_of(part_dir) if (part_dir / "part.yaml").exists() else ref,
               pn=str(meta.get("part_number", part_dir.name)), vendor=str(meta.get("vendor", "")))
    files = F.part_frame_files(meta)
    kw = (files[0].get("build_kwargs") if files else None) or {}
    vend = F.vendor_in_part_frame(mod, part_dir) if (part_dir / "part.yaml").exists() else None
    if vend is None:
        row["status"] = "not compared (no vendor CAD cached, or a drawn part)"
        return row
    drawn = _build(mod, kw)
    datums = getattr(mod, "DATUMS", None)
    exc = F.exceptions(meta)
    so = bool(files) and all(f.get("surfaces_only") for f in files)
    m = measure(drawn, vend, meta, datums, gates, exc, surface=surface, surfaces_only=so)
    st, misses, excused = status_of(m)
    row.update(m, status=st, misses=misses, excused=excused, build_kwargs=kw, note=meta.get("fidelity_note"),
               exceptions=[dict(gates=e["gates"], what=e.get("what"), kind=e.get("kind"), reason=e.get("reason"))
                           for e in exc],
               surfaces_only=all(f.get("surfaces_only") for f in files),
               fidelity_only=[f.get("fidelity_only") for f in files if f.get("fidelity_only")])
    if with_default and kw:
        try:
            dm = measure(_build(mod, {}), vend, meta, datums, gates, [], surface=surface, surfaces_only=so)
            row["default_variant"] = dict(status=status_of(dm)[0], envelope_worst=dm["envelope"]["worst"],
                                          volume_pct=dm["volume"]["pct"], mating_worst=dm["mating"]["worst"],
                                          mating_matched=dm["mating"]["matched"], mating_n=dm["mating"]["n"],
                                          surface=dm.get("surface", {}).get("all"))
        except Exception as e:  # noqa: BLE001
            row["default_variant"] = dict(status=f"error: {type(e).__name__}: {e}"[:120])
    if sections:
        d_bb = tuple(m["box_drawn"])
        row["prof"] = profile(drawn, vend)
        row["datums"] = datum_check(datums, drawn, vend, d_bb)
    return row


def _f(x, nd=3):
    if x is None or (isinstance(x, float) and (math.isnan(x) or math.isinf(x))):
        return "n/a" if x is None or math.isnan(x) else "none"
    return f"{x:.{nd}f}"


def table(rows: list[dict], gates: dict = F.GATES) -> str:
    out = ["| Part | Status | Worst mating difference (mm) | Mating features matched | Envelope worst (mm) "
           "| Surface max, mating / elsewhere (mm) | Surface RMS (mm) | Volume (%) | Misses or exceptions |",
           "|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        name = f"{r.get('vendor', '')} {r.get('pn', r.get('ref'))}".strip()
        if "envelope" not in r:
            out.append(f"| {name} | {r['status']} | | | | | | | |")
            continue
        s = r.get("surface") or {}
        mm = r["mating"]
        txt = "; ".join(r["misses"] + r["excused"])
        out.append(f"| {name} | {r['status']} | {_f(mm.get('worst_gated', mm['worst']))} | {mm['matched']} of {mm['n']}"
                   + (f" ({len(mm['excepted'])} excepted)" if mm["excepted"] else "") + f" | {_f(r['envelope']['worst'])} | "
                   + (f"{_f(s['mating']['max'])} / {_f(s['other']['max'])} | {_f(s['all']['rms'])}" if s else " | ")
                   + f" | {_f(r['volume']['pct'], 2)} | {txt[:400]} |")
    out += ["", f"Gates (defaults, issue 48): mating diameter {gates['mating_d_mm']} mm, position {gates['mating_pos_mm']} mm, "
            f"axis and cone angle {gates['mating_axis_deg']} deg; every box length and face within {gates['env_mm']} mm or "
            f"{gates['env_pct']} %, whichever is larger; surface max {gates['surf_mating_mm']} mm on mating faces and "
            f"{gates['surf_other_mm']} mm elsewhere (the maker's faces to ours); volume {gates['vol_pct']} %. \"Explained\": "
            "every miss is covered by the part's fidelity.exceptions, each with its reason."]
    return "\n".join(out)


def cached_refs() -> list[str]:
    """Every library part with a 3D vendor file registered and present in the cache."""
    out = []
    for y in sorted(HERE.glob("*/*/part.yaml")):
        meta = L.info(y.parent)
        files = F.part_frame_files(meta)
        if files and all((L.cache_dir(y.parent) / f["file"]).exists() for f in files):
            out.append(L.ref_of(y.parent))
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("refs", nargs="*", help="library refs (vendor/part) or folders with a build.py")
    ap.add_argument("--all-cached", action="store_true", help="every part whose vendor file is in cad/vendor-cache/")
    ap.add_argument("--mating-d", type=float, default=F.GATES["mating_d_mm"], help="mm, diameter")
    ap.add_argument("--mating-pos", type=float, default=F.GATES["mating_pos_mm"], help="mm")
    ap.add_argument("--mating-axis", type=float, default=F.GATES["mating_axis_deg"], help="deg")
    ap.add_argument("--env-mm", type=float, default=F.GATES["env_mm"])
    ap.add_argument("--env-pct", type=float, default=F.GATES["env_pct"])
    ap.add_argument("--surf-mating", type=float, default=F.GATES["surf_mating_mm"], help="mm")
    ap.add_argument("--surf-other", type=float, default=F.GATES["surf_other_mm"], help="mm")
    ap.add_argument("--vol", type=float, default=F.GATES["vol_pct"], help="percent")
    ap.add_argument("--no-surface", action="store_true", help="skip the surface-deviation gate (faster)")
    ap.add_argument("--with-default", action="store_true", help="also compare the default variant of build_kwargs parts")
    ap.add_argument("--sections", action="store_true", help="also the old section-outline and datum-section reports")
    ap.add_argument("--out", type=Path, help="write the table here (markdown)")
    ap.add_argument("--json", type=Path, help="write every row here")
    a = ap.parse_args()
    gates = dict(mating_d_mm=a.mating_d, mating_pos_mm=a.mating_pos, mating_axis_deg=a.mating_axis, env_mm=a.env_mm,
                 env_pct=a.env_pct, surf_mating_mm=a.surf_mating, surf_other_mm=a.surf_other, vol_pct=a.vol)
    refs = list(a.refs) + (cached_refs() if a.all_cached else [])
    rows = []
    for ref in dict.fromkeys(refs):
        t0 = time.time()
        try:
            rows.append(compare(ref, gates, a.with_default, a.sections, surface=not a.no_surface))
        except Exception as e:  # noqa: BLE001
            rows.append(dict(ref=ref, pn=ref, vendor="", status=f"error: {type(e).__name__}: {e}"[:200]))
        r = rows[-1]
        extra = ""
        if "mating" in r:
            s = r.get("surface") or {}
            extra = (f" mating {_f(r['mating']['worst'])} ({r['mating']['matched']}/{r['mating']['n']}) env {_f(r['envelope']['worst'])}"
                     + (f" surf {_f(s['mating']['max'])}/{_f(s['other']['max'])} rms {_f(s['all']['rms'])}" if s else "")
                     + f" vol {_f(r['volume']['pct'], 2)}")
        print(f"{r['status']:<10} {ref:<44}{extra} ({time.time() - t0:.0f} s)", flush=True)
    text = table(rows, gates)
    if a.json:
        a.json.write_text(json.dumps(rows, indent=1, default=str))
    if a.out:
        a.out.write_text(text + "\n")
    else:
        print(text)
    return 1 if any(r["status"] == "FAIL" or r["status"].startswith("error") for r in rows) else 0


if __name__ == "__main__":
    sys.exit(main())
