"""Register the private vendor CAD cache in the parts library: one `vendor_cad.files` entry per cached file.

The cache (`vertical-cloud-lab/cnt-vendor-cad`, cloned read-only into cad/vendor-cache/, ignored by git) lists
each file in its MANIFEST.md with the sha256 of the maker's download. For each file this script

  1. imports it (STEP or IGES) in the maker's frame,
  2. finds the vendor-frame -> part-frame transform (`to_part_frame`): of the 24 axis-aligned rotations it
     keeps those whose bounding box matches the reconstruction's (build("drawing")) best, breaks ties by the
     overlap of the two solids (Monte Carlo, fixed seed), and centers the boxes,
  3. prints the entry and, with --write, puts it in the part's part.yaml (`vendor_cad.files`), keeping the rest
     of the file as it is.

Nothing from the vendor file is written anywhere but part.yaml's file name, hash and transform. Run
cad/library/check_fidelity.py afterwards to compare the reconstruction against the vendor geometry.

2D drawings (DXF, DWG, PDF) are registered by name and hash only, with `kind: 2D drawing`: libcad never loads
them as geometry. `--manifest` adds rows from another file in MANIFEST.md's table format, for files that are in
the local cache but not yet in the private repo's MANIFEST.md (Lesker's VacuCAD files, issue 45). `--terms`
and `--note` replace `vendor_cad.terms` and `cache_note` in every part.yaml written.

    /tmp/cadvenv/bin/python cad/library/register_vendor_cache.py                 # dry run, all files
    /tmp/cadvenv/bin/python cad/library/register_vendor_cache.py --write mcmaster-carr/91292A113
    /tmp/cadvenv/bin/python cad/library/register_vendor_cache.py --manifest /tmp/lesker/MANIFEST-lesker.md \
        --write --terms "..." --note "..." kurt-j-lesker/C6-0450
"""
from __future__ import annotations

import argparse
import itertools
import json
import random
import re
import sys
from pathlib import Path

import cadquery as cq

sys.path.insert(0, str(Path(__file__).resolve().parent))
import libcad as L  # noqa: E402

MANIFEST = L.CACHE / "MANIFEST.md"


TWO_D = (".dxf", ".dwg", ".pdf")     # drawings: registered by hash, never loaded as geometry


def manifest_rows(extra: list[Path] | None = None) -> list[dict]:
    rows = []
    lines = MANIFEST.read_text().splitlines() if MANIFEST.exists() else []
    for f in extra or []:
        lines += Path(f).read_text().splitlines()
    for line in lines:
        m = re.match(r"\|\s*([\w.-]+)\s*\|\s*([\w.-]+)\s*\|\s*`([^`]+)`\s*\|\s*([^|]*)\|\s*([0-9a-f]{64})\s*\|", line)
        if m:
            rows.append(dict(vendor=m[1], part=m[2], file=m[3], source=m[4].strip(), sha256=m[5]))
    return rows


def _rotations() -> list[list[dict]]:
    """The 24 proper axis-aligned rotations, each as a short list of (axis, deg) steps."""
    seen, out = set(), []
    steps = [[]] + [[{"axis": a, "deg": d}] for a in ([1, 0, 0], [0, 1, 0], [0, 0, 1]) for d in (90, 180, 270)]
    for s1, s2 in itertools.product(steps, steps):
        seq = s1 + s2
        key = []
        for p in ((1, 0, 0), (0, 1, 0)):
            q = cq.Vertex.makeVertex(*p)
            for r in seq:
                q = q.rotate(cq.Vector(0, 0, 0), cq.Vector(*r["axis"]), r["deg"])
            c = q.Center()
            key.append((round(c.x), round(c.y), round(c.z)))
        if tuple(key) not in seen:
            seen.add(tuple(key))
            out.append(seq)
    assert len(out) == 24, len(out)
    return out


def _bb(shape):
    b = shape.BoundingBox()
    return (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)


def _solids(shape) -> list:
    s = list(shape.Solids())
    return s if s else [shape]


def _inside(solids, p) -> bool:
    for s in solids:
        try:
            if s.isInside(p, 1e-3):
                return True
        except Exception:
            pass
    return False


def _iou(a, b, n: int, seed: int = 1) -> float:
    ba, bb = _bb(a), _bb(b)
    lo = [min(ba[i], bb[i]) for i in (0, 2, 4)]
    hi = [max(ba[i + 1], bb[i + 1]) for i in (0, 2, 4)]
    rnd = random.Random(seed)
    sa, sb = _solids(a), _solids(b)
    both = either = 0
    for _ in range(n):
        p = cq.Vector(*(rnd.uniform(l, h) for l, h in zip(lo, hi)))
        ia, ib = _inside(sa, p), _inside(sb, p)
        both += ia and ib
        either += ia or ib
    return both / either if either else 0.0


def _apply(shape, seq, t=None):
    for r in seq:
        shape = shape.rotate(cq.Vector(0, 0, 0), cq.Vector(*r["axis"]), r["deg"])
    if t:
        shape = shape.translate(cq.Vector(*t))
    return shape


def _main(shape):
    """The largest solid (the part's body; vendor files often add screws, chains or labels as extra solids)."""
    sols = list(shape.Solids())
    return max(sols, key=lambda x: x.Volume()) if sols else shape


def align(vendor_raw, drawn, n_iou: int = 200, whole: bool = False) -> dict:
    """Best axis-aligned rotation and translation of the vendor file onto the reconstruction.

    Matches the largest solid of each (bounding-box sizes, then overlap), identity first on ties, and centers
    the two bodies' boxes. Reports the body's size error and overlap, and the whole file's box error.
    """
    mv, md = (vendor_raw, drawn) if whole else (_main(vendor_raw), _main(drawn))
    d = _bb(md)
    dl = [d[1] - d[0], d[3] - d[2], d[5] - d[4]]
    dc = [(d[0] + d[1]) / 2, (d[2] + d[3]) / 2, (d[4] + d[5]) / 2]
    cands = []
    for seq in _rotations():
        v = _bb(_apply(mv, seq))
        vl = [v[1] - v[0], v[3] - v[2], v[5] - v[4]]
        err = max(abs(a - b) / max(b, 1e-6) for a, b in zip(vl, dl))
        t = [dc[i] - (v[2 * i] + v[2 * i + 1]) / 2 for i in range(3)]
        cands.append((round(err, 4), len(seq), seq, t))
    cands.sort(key=lambda c: (c[0], c[1]))
    best = cands[0][0]
    near = [c for c in cands if c[0] <= best + 0.005][:6]
    if n_iou <= 0:                                   # --iou-samples 0: box sizes only, identity first on ties
        err, _, seq, t = near[0]
        full = _bb(_apply(vendor_raw, seq, t))
        fd = _bb(drawn)
        full_err = max(abs((full[2 * i + 1] - full[2 * i]) - (fd[2 * i + 1] - fd[2 * i])) for i in range(3))
        return dict(rotate=seq, translate=[round(x, 3) + 0.0 for x in t], body_bbox_err_pct=round(100 * err, 2),
                    body_iou=None, file_bbox_diff_mm=round(full_err, 2), n_candidates=len(near),
                    vendor_solids=len(vendor_raw.Solids()))
    if len(near) > 1:
        scored = [(round(_iou(_apply(mv, seq, t), md, n_iou), 3), -n, seq, t, err) for err, n, seq, t in near]
        scored.sort(key=lambda x: (x[0], x[1]), reverse=True)
        iou, _, seq, t, err = scored[0]
    else:
        err, _, seq, t = near[0]
        iou = round(_iou(_apply(mv, seq, t), md, n_iou), 3)
    full = _bb(_apply(vendor_raw, seq, t))
    fd = _bb(drawn)
    full_err = max(abs((full[2 * i + 1] - full[2 * i]) - (fd[2 * i + 1] - fd[2 * i])) for i in range(3))
    return dict(rotate=seq, translate=[round(x, 3) + 0.0 for x in t], body_bbox_err_pct=round(100 * err, 2),
                body_iou=iou, file_bbox_diff_mm=round(full_err, 2), n_candidates=len(near),
                vendor_solids=len(vendor_raw.Solids()))


def yaml_entry(fname: str, sha: str, tf: dict, surfaces_only: bool = False, build_kwargs: dict | None = None,
               fidelity_only=None) -> str:
    rot = ", ".join(f"{{axis: {r['axis']}, deg: {r['deg']}}}" for r in tf["rotate"])
    parts = [f"file: {json.dumps(fname)}", f"sha256: {sha}"] + (["surfaces_only: true"] if surfaces_only else [])
    if fidelity_only:     # compared, but build("auto") keeps the reconstruction (libcad.choose); the value says why
        parts.append(f"fidelity_only: {json.dumps(fidelity_only)}")
    frame = []
    if tf["rotate"]:
        frame.append(f"rotate: [{rot}]")
    if any(abs(x) > 1e-9 for x in tf["translate"]):
        frame.append(f"translate: {tf['translate']}")
    if frame:
        parts.append("to_part_frame: {" + ", ".join(frame) + "}")
    if build_kwargs:      # the reconstruction's variant that the file is compared with (check_fidelity.py)
        parts.append("build_kwargs: {" + ", ".join(f"{k}: {json.dumps(v)}" for k, v in build_kwargs.items()) + "}")
    return "{" + ", ".join(parts) + "}"


def yaml_entry_2d(fname: str, sha: str) -> str:
    return f"{{file: {json.dumps(fname)}, sha256: {sha}, kind: 2D drawing}}"


def _set_key(blk: str, key: str, value: str) -> str:
    """Replace (or add, first) a two-space-indented key of the vendor_cad block, with its continuation lines."""
    m = re.search(rf"^  {key}:.*\n(?:    .*\n)*", blk, re.M)
    line = f"  {key}: {json.dumps(value)}\n"
    return blk[:m.start()] + line + blk[m.end():] if m else line + blk


def write_entry(part_dir: Path, entry: str, note: str, terms: str | None = None) -> str:
    """Put the entry in part.yaml's vendor_cad.files (appended, or replacing the same file's entry), keeping
    the rest of the file. A block with terms only gets a cache_note and a files list."""
    f = part_dir / "part.yaml"
    s = f.read_text()
    flow = re.search(r"^vendor_cad: \{terms: (\"[^\"]*\"|'[^']*'), files: \[\]\}\s*$", s, re.M)
    if flow:
        s = s[:flow.start()] + f"vendor_cad:\n  terms: {flow[1]}\n" + s[flow.end() + 1:]
    m = re.search(r"^vendor_cad:[ \t]*\n((?:[ \t]+.*\n)*)", s, re.M)
    if not m:
        raise ValueError(f"{f}: no vendor_cad block")
    blk = m[1]
    fm = re.search(r"^([ \t]+)files: \[\][^\n]*\n", blk, re.M)
    if fm:
        blk = blk[:fm.start()] + f"{fm[1]}cache_note: {json.dumps(note)}\n{fm[1]}files:\n" + blk[fm.end():]
    elif not re.search(r"^[ \t]+files:\s*\n", blk, re.M):
        blk += f"  cache_note: {json.dumps(note)}\n  files:\n"
    fm = re.search(r"^([ \t]+)files:\s*\n((?:\1  - .*\n)*)", blk, re.M)
    ind, key = fm[1], entry.split(",")[0]
    items = [ln for ln in fm[2].splitlines(keepends=True) if key not in ln] + [f"{ind}  - {entry}\n"]
    blk = blk[:fm.start(2)] + "".join(items) + blk[fm.end(2):]
    if terms:
        blk = _set_key(blk, "terms", terms)
    if note and "cache_note:" in blk:
        blk = _set_key(blk, "cache_note", note)
    s = s[:m.start(1)] + blk + s[m.end(1):]
    f.write_text(s)
    return "written"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("refs", nargs="*", help="vendor/part refs (default: every file in the cache's MANIFEST.md)")
    ap.add_argument("--write", action="store_true", help="write the entries into part.yaml")
    ap.add_argument("--json", type=Path, help="write the alignment results (no vendor geometry) here")
    ap.add_argument("--iou-samples", type=int, default=200, help="0: match box sizes only (large vendor files)")
    ap.add_argument("--manifest", type=Path, action="append", default=[],
                    help="more rows in MANIFEST.md's table format (files cached here but not yet in the private repo)")
    ap.add_argument("--whole", action="store_true",
                    help="align the whole file on the whole reconstruction, not the largest solid of each "
                         "(assemblies whose reconstruction has the same parts, like Lesker's fittings)")
    ap.add_argument("--terms", help="replace vendor_cad.terms in every part.yaml written")
    ap.add_argument("--note", help="the cache_note for every part.yaml written")
    a = ap.parse_args()
    note = a.note or ("Cached privately in cad/vendor-cache/ (vertical-cloud-lab/cnt-vendor-cad, retrieved 2026-12-10) "
                      "for fit and fidelity checks only: never committed, published or rendered; build('auto') uses it "
                      "in checks, and renders and exports use the reconstruction (libcad, CNT_VENDOR_CAD).")
    results = []
    for row in manifest_rows(a.manifest):
        ref = f"{row['vendor']}/{row['part']}"
        if a.refs and ref not in a.refs:
            continue
        part_dir = L.LIB / row["vendor"] / row["part"]
        f = L.CACHE / row["file"]
        res = dict(ref=ref, file=Path(row["file"]).name)
        if not f.exists():
            res["status"] = "not in the cache"
        elif not L.sha256_matches(f, row["sha256"]):
            res["status"] = "sha256 differs from MANIFEST.md"
        elif not (part_dir / "build.py").exists():
            res["status"] = "no library folder"
        elif f.suffix.lower() in TWO_D:              # a drawing: name and hash only
            entry = yaml_entry_2d(Path(row["file"]).name, row["sha256"])
            res["entry"] = entry
            res["status"] = write_entry(part_dir, entry, note, a.terms) if a.write else "dry run (2D)"
        else:
            try:
                mod = L.load_module(ref)
                old = {x.get("file"): x for x in (L.info(part_dir).get("vendor_cad") or {}).get("files") or []
                       if isinstance(x, dict)}
                prev = old.get(Path(row["file"]).name) or {}   # hand-set keys are kept on re-registration
                kw = prev.get("build_kwargs") or {}   # kept, and aligned with
                r = mod.build("drawing", **kw)
                drawn = (r[0] if isinstance(r, tuple) else r).val()
                if a.whole or not isinstance(drawn, cq.Shape) or len(drawn.Solids()) == 0:
                    drawn = cq.Compound.makeCompound([v for v in (r[0] if isinstance(r, tuple) else r).vals()
                                                      if isinstance(v, cq.Shape)])
                raw = cq.Compound.makeCompound(L._import_cad(f))
                tf = align(raw, drawn, a.iou_samples, a.whole)
                res.update(tf)
                # a file with no solids (surfaces only) is kept for fidelity checks; build("auto") then keeps the
                # reconstruction, since interference checks need solids (libcad.choose)
                entry = yaml_entry(Path(row["file"]).name, row["sha256"], tf,
                                   surfaces_only=len(raw.Solids()) == 0 or bool(prev.get("surfaces_only")),
                                   build_kwargs=kw, fidelity_only=prev.get("fidelity_only"))
                res["entry"] = entry
                res["status"] = write_entry(part_dir, entry, note, a.terms) if a.write else "dry run"
            except Exception as e:  # report and go on
                res["status"] = f"error: {type(e).__name__}: {e}"[:300]
        results.append(res)
        print(json.dumps({k: v for k, v in res.items() if k != "entry"}), flush=True)
    if a.json:
        a.json.write_text(json.dumps(results, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
