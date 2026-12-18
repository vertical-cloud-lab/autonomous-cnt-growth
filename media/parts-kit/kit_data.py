#!/usr/bin/env python3
"""The parts kit: every bought line of bom/bom.csv, grouped into one kit per subsystem and one box per vendor, with a
mesh for each line (PR 70, ping G; Sterling at 7:56 of the v3 video: "I'd like to see all of the parts laid out /
taken out from boxes (with labels of which vendor / supplier they came from, like Kurt Lesker, along with a part ID
that shows briefly for each and the price)").

What counts as bought: a line with qty > 0 that is not made here (vendor "BYU shop" or "BYU machine shop", or a
drawn or machined part with no vendor) and is not a service (ids X*). Raw stock that the shop machines (bar, plate,
sheet) is bought, so it is in the kit as stock.

Where each line's geometry comes from, in this order:
  1. the library reconstruction with the line's vendor or manufacturer part number (cad/library/<vendor>/<part>/,
     build("drawing") or parts(); with markings and threads switched on where the part offers them). Vendor CAD is
     never used (CNT_VENDOR_CAD=off): renders use our reconstructions only;
  2. the subsystem model's parts named in the line's cad_part column (design/build-animations/meshcache.py, from
     each model's own build());
  3. none: the line is shown as its box and label, marked "no model".

Prices are the BOM's unit range (unit_low_usd to unit_high_usd) with its price_date; subtotals are qty x unit.

    CNT_VENDOR_CAD=off /tmp/cadvenv/bin/python media/parts-kit/kit_data.py      # writes cache/kit.pkl and out/kit.json
"""
from __future__ import annotations

import csv
import hashlib
import inspect
import json
import math
import os
import pickle
import re
import sys
import time
from collections import OrderedDict
from pathlib import Path

import numpy as np

os.environ.setdefault("CNT_VENDOR_CAD", "off")
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LIB = ROOT / "cad" / "library"
CACHE = HERE / "cache"
OUT = HERE / "out"
sys.path.insert(0, str(LIB))
sys.path.insert(0, str(ROOT / "design" / "build-animations"))

KITS = OrderedDict([          # kit slug -> (title, BOM modules, meshcache models for cad_part names)
    ("growth", ("Growth module", ["growth"], ["growth"])),
    ("in-situ", ("In-situ imaging", ["in-situ"], ["insitu", "growth"])),
    ("mechanical", ("Custom at-line indenter", ["mechanical"], ["mechanical"])),
    ("robotics", ("Robot cell", ["robotics"], ["robotics"])),
    ("control-safety", ("Control and safety", ["control", "safety"], ["safety"])),
    ("metrology", ("Thickness station and benches", ["metrology", "lab-layout"], ["metrology"])),
])
MADE = {"BYU shop", "BYU machine shop"}
COMPOSITES = {   # one BOM line, several library parts (shown side by side, as they ship)
    "R1": ["mobile-industrial-robots/mir250", "enabled-robotics/102450", "universal-robots/ur12e-1300"],
    "R2": ["robotiq/hnd-grp", "robotiq/grp-es-cpl-077"],
}
FASTENER = re.compile(r"\b(screws?|bolts?|nuts?|washers?|dowel pins?|pins?|set screws?|shcs|bhcs|fhcs)\b", re.I)
TOL, ANG = 0.25, 0.35
SMALL_MM = 40.0               # a line whose largest size is under this travels in a small-parts bag


def norm(s: str) -> str:
    return re.sub(r"[^A-Z0-9]", "", (s or "").upper())


def library_index() -> tuple[dict, dict, dict]:
    """(normalized part number -> library ref, BOM line id -> library ref, ref -> part.yaml text), from each
    cad/library/<vendor>/<part>/part.yaml (its part_number and its `bom: [file, line id]`)."""
    import yaml
    by_pn, by_line, text = {}, {}, {}
    for py in sorted(LIB.glob("*/*/part.yaml")):
        if not (py.parent / "build.py").exists():
            continue
        try:
            raw = py.read_text()
            y = yaml.safe_load(raw)
        except Exception:
            continue
        if not isinstance(y, dict):
            continue
        ref = str(py.parent.relative_to(LIB))
        text[ref] = raw
        for k in ("part_number", "manufacturer_pn", "vendor_pn"):
            v = y.get(k)
            if v:
                by_pn.setdefault(norm(str(v)), ref)
        by_pn.setdefault(norm(py.parent.name), ref)
        b = y.get("bom")
        if isinstance(b, list) and len(b) >= 2:
            for lid in re.split(r"[;,\s]+", str(b[1])):
                if lid:
                    by_line.setdefault(lid.strip(), ref)
    return by_pn, by_line, text


MATERIAL_COLORS = [   # first keyword found in a library part's part.yaml material or description -> render color
    ("black anodized", "#2e3034"), ("black", "#2e3034"), ("copper", "#c87533"), ("brass", "#c9a54a"),
    ("ptfe", "#f2f2ee"), ("white", "#e9eaec"), ("ceramic", "#ece8df"), ("alumina", "#ece8df"),
    ("quartz", "#dfe9ef"), ("glass", "#cfe0e8"), ("viton", "#2a2a2a"), ("fkm", "#2a2a2a"), ("nylon", "#e8e4d8"),
    ("aluminum", "#c4c8cd"), ("stainless", "#b5b9be"), ("steel", "#a7abb0"), ("plastic", "#3c3f44"),
]


def library_color(text: str) -> str:
    import yaml
    try:
        y = yaml.safe_load(text) or {}
    except Exception:
        y = {}
    s = " ".join(str(y.get(k, "")) for k in ("material", "color_note", "description")).lower()
    for kw, c in MATERIAL_COLORS:
        if kw in s:
            return c
    return "#b8bcc2"


def is_service(r) -> bool:
    """A service, not a part: ids X* (as bom/rollup.py counts them) and send-out measurements (MTR15's RBS)."""
    return r["id"].startswith("X") or "send-out service" in r["item"].lower()


def bought_lines() -> list[dict]:
    rows = list(csv.DictReader(open(ROOT / "bom" / "bom.csv")))
    out = []
    for r in rows:
        try:
            q = float(r["qty"] or 0)
        except ValueError:
            q = 0.0
        if q <= 0 or is_service(r) or r["status"].strip() == "dropped":
            continue                       # services, options and dropped lines (as bom/rollup.py counts them)
        if r["vendor"].strip() in MADE:
            continue
        if not r["vendor"].strip() and not r["vendor_pn"].strip() and not r["manufacturer_pn"].strip():
            continue                       # a drawn part with no catalog number: made, not bought
        out.append(r)
    return out


def price(r) -> tuple:
    def f(x):
        try:
            return float(x)
        except (TypeError, ValueError):
            return None
    lo, hi = f(r["unit_low_usd"]), f(r["unit_high_usd"])
    if lo is None and hi is not None:
        lo = hi
    if hi is None and lo is not None:
        hi = lo
    return lo, hi


def _tess(shape) -> list:
    import cadquery as cq
    sh = shape
    if isinstance(sh, cq.Workplane):
        vals = [v for v in sh.vals() if isinstance(v, cq.Shape)]
        sh = vals[0] if len(vals) == 1 else cq.Compound.makeCompound(vals)
    solids = sh.Solids() if hasattr(sh, "Solids") else [sh]
    out = []
    for so in solids or [sh]:
        try:
            vs, tris = so.tessellate(TOL, ANG)
        except Exception:
            continue
        if tris:
            out.append((np.array([(v.x, v.y, v.z) for v in vs], np.float32), np.asarray(tris, np.int32)))
    return out


def _kw(fn) -> dict:
    """markings=True, threads=True and knurl=True where the part's function takes them (ping G's threads and
    markings). A build(**kw) that hands its options to reconstruction() is read through reconstruction's own
    signature (the Lesker bolt sets)."""
    try:
        sig = inspect.signature(fn).parameters
    except (TypeError, ValueError):
        return {}
    names = set(sig)
    if any(q.kind == inspect.Parameter.VAR_KEYWORD for q in sig.values()):
        rec = getattr(inspect.getmodule(fn), "reconstruction", None)
        try:
            names |= set(inspect.signature(rec).parameters) if rec else set()
        except (TypeError, ValueError):
            pass
    return {k: True for k in ("markings", "threads", "knurl") if k in names}


def _parts_fn(m):
    """The part's colored-solids function: its own parts() or build_parts(), else the parts() of the module its
    drawing comes from (the three Alicat MCs set drawing = _mc.build and keep parts() in alicat/_mc.py)."""
    for name in ("parts", "build_parts"):
        if callable(getattr(m, name, None)):
            return getattr(m, name)
    d = getattr(m, "drawing", None)
    src = sys.modules.get(getattr(d, "__module__", "") or "")
    fn = getattr(src, "parts", None) if src is not None and src is not m else None
    return fn if callable(fn) else None


def library_mesh(ref: str, color: str) -> list:
    """[(points, triangles, color hex)] for a library part: its parts() where it has one (named solids with their
    own colors), else build("drawing"). Vendor CAD is never loaded (CNT_VENDOR_CAD=off and source "drawing")."""
    import libcad as L
    m = L.load_module(ref)
    out = []
    fn = _parts_fn(m)
    if fn is not None:
        try:
            ps = fn(**_kw(fn))
            # {name: (shape, color)}, {name: {"shape", "color", ...}} or [(name, shape, color)] (Alicat's _mc.parts)
            items = ps.items() if isinstance(ps, dict) else ((t[0], tuple(t[1:])) for t in ps)
            for _n, v in items:
                if isinstance(v, tuple):
                    shape, c = v[0], next((x for x in v[1:] if isinstance(x, str)), color)
                elif isinstance(v, dict):
                    shape, c = v.get("shape"), v.get("color") or color
                else:
                    shape, c = v, color
                if shape is None:
                    continue
                for pts, tris in _tess(shape):
                    out.append((pts, tris, c))
            if out:
                return out
        except Exception as e:  # noqa: BLE001
            print(f"  {ref}: parts() failed ({type(e).__name__}: {e}); using build()", flush=True)
    r = m.build("drawing", **_kw(m.build))
    wp = r[0] if isinstance(r, tuple) else r
    for pts, tris in _tess(wp):
        out.append((pts, tris, color))
    return out


NUM = r"(\d+-\d+/\d+|\d+/\d+|\d*\.\d+|\d+)"


def _num(t: str) -> float:
    if "-" in t:
        a, b = t.split("-")
        return float(a) + _num(b)
    if "/" in t:
        a, b = t.split("/")
        return float(a) / float(b)
    return float(t)


def stock_dims(item: str) -> tuple | None:
    """Raw stock's size in mm from the BOM's wording: in inches 'A x B x C in.', 'A x B in. x L ft', 'A x B in., L ft',
    'T in. (stock A x B in.)', 'T in., A x B in.'; in mm 'A x B x C mm', 'T mm, A x B mm' (foil). None when the line
    is not stock or gives no size."""
    t = item.replace("\u00d7", "x")
    if not re.search(r"\b(stock|bar|sheet|plate|rod|block|foil|polycarbonate|acrylic)\b", t, re.I):
        return None
    pats = [(rf"{NUM}\s*x\s*{NUM}\s*x\s*{NUM}\s*in", lambda g: (g[0], g[1], g[2]), 25.4),
            (rf"{NUM}\s*x\s*{NUM}\s*in\.?,?\s*x?\s*{NUM}\s*ft", lambda g: (g[0], g[1], 12 * g[2]), 25.4),
            (rf"{NUM}\s*in\.?,?\s*\(?stock\s*{NUM}\s*x\s*{NUM}\s*in", lambda g: (g[0], g[1], g[2]), 25.4),
            (rf"{NUM}\s*in\.?,\s*{NUM}\s*x\s*{NUM}\s*in", lambda g: (g[0], g[1], g[2]), 25.4),
            (rf"{NUM}\s*x\s*{NUM}\s*x\s*{NUM}\s*mm", lambda g: (g[0], g[1], g[2]), 1.0),
            (rf"{NUM}\s*mm,\s*{NUM}\s*x\s*{NUM}\s*mm", lambda g: (g[0], g[1], g[2]), 1.0)]
    for pat, f, unit in pats:
        m = re.search(pat, t)
        if m:
            d = sorted((unit * v for v in f([_num(x) for x in m.groups()])), reverse=True)
            if d[0] > 0 and d[2] > 0:
                return tuple(d)
    return None


def stock_color(item: str) -> str:
    t = item.lower()
    for kw, c in (("peek", "#c8a165"), ("polycarbonate", "#cfe3f0"), ("acrylic", "#d9edf5"), ("ptfe", "#f2f2ee"),
                  ("stainless", "#b5b9be"), ("copper", "#c87533"), ("brass", "#c9a54a"), ("steel", "#a7abb0")):
        if kw in t:
            return c
    return "#c4c8cd"                                     # aluminum


def box_mesh(dx: float, dy: float, dz: float, color: str) -> list:
    import cadquery as cq
    return [(p, t, color) for p, t in _tess(cq.Workplane().box(dx, dy, dz, centered=(True, True, False)))]


ISO_SHCS = {1.6: (3.0, 1.5), 2: (3.8, 1.5), 2.5: (4.5, 2), 3: (5.5, 2.5), 4: (7.0, 3), 5: (8.5, 4), 6: (10.0, 5),
            8: (13.0, 6), 10: (16.0, 8), 12: (18.0, 10)}         # ISO 4762: head diameter, hex socket size
UNC = {"#2": 2.184, "#4": 2.845, "#6": 3.505, "#8": 4.166, "#10": 4.826, "1/4": 6.35, "5/16": 7.938, "3/8": 9.525}


def fastener_mesh(item: str) -> list:
    """A plain fastener from the BOM's wording: socket head (ISO 4762), flat head (ISO 10642), button head
    (ISO 7380), set screw, dowel pin, washer or hex nut, with its stated diameter and length. No thread helix: the
    kit only shows the size. Returns [] when the wording gives no size."""
    import cadquery as cq
    t = item.lower().replace("\u00d7", "x")
    d = L = None
    m = re.search(r"\bm(\d+(?:\.\d+)?)\s*(?:x\s*\d+(?:\.\d+)?\s*)?x\s*(\d+(?:\.\d+)?)\s*(?:mm)?", t)
    if m:
        d, L = float(m.group(1)), float(m.group(2))
    else:
        m = re.search(r"(#?\d+/\d+|#?\d+)-\d+\s*x\s*" + NUM + r"\s*in", t)
        g = m.group(1) if m else ""
        g = g if (g.startswith("#") or "/" in g) else "#" + g
        if m and g in UNC:
            d, L = UNC[g], 25.4 * _num(m.group(2))
        else:
            m = re.search(r"(\d+(?:\.\d+)?)\s*mm\s*x\s*(\d+(?:\.\d+)?)\s*mm", t)
            if m:
                d, L = float(m.group(1)), float(m.group(2))
            else:
                m = re.search(r"\bm(\d+(?:\.\d+)?)\b", t)
                if m:
                    d = float(m.group(1))
    if d is None:
        return []
    steel = "#b5b9be"
    near = min(ISO_SHCS, key=lambda k: abs(k - d))
    dk, s = ISO_SHCS[near]
    dk, s = dk * d / near, s * d / near
    if "washer" in t:
        od = (3.0 if "oversized" in t or "fender" in t else 2.0) * d + 1.0
        w = cq.Workplane().circle(od / 2).circle(d * 0.54).extrude(max(0.8, 0.18 * d))
    elif re.search(r"\bnuts?\b", t):
        w = cq.Workplane().polygon(6, 1.8 * d / math.cos(math.pi / 6)).extrude(0.8 * d).faces(">Z").workplane() \
            .hole(d * 0.85)
    elif "pin" in t:
        L = L or 4 * d
        w = cq.Workplane().circle(d / 2).extrude(L).edges().chamfer(min(0.2 * d, 0.4))
    else:
        L = L or 3 * d
        shank = cq.Workplane().circle(d / 2).extrude(-L)
        if "flat head" in t or "fhcs" in t or "countersunk" in t:
            dkf = 2.0 * d
            head = cq.Workplane().circle(d / 2).workplane(offset=0.0).circle(d / 2).extrude(0.01)
            head = (cq.Workplane("XY").workplane(offset=-(dkf - d) / 2).circle(d / 2)
                    .workplane(offset=(dkf - d) / 2).circle(dkf / 2).loft())
            w = shank.union(head).faces(">Z").workplane().polygon(6, s / math.cos(math.pi / 6)).cutBlind(-0.45 * d)
        elif "set screw" in t:
            w = cq.Workplane().circle(d / 2).extrude(-L).faces(">Z").workplane() \
                .polygon(6, 0.5 * d / math.cos(math.pi / 6)).cutBlind(-0.5 * d)
        elif "button" in t or "bhcs" in t:
            head = cq.Workplane().sphere(1.0).val().scale(1.0)
            head = cq.Workplane().circle(0.875 * d).extrude(0.55 * d).edges(">Z").fillet(0.5 * d)
            w = shank.union(head).faces(">Z").workplane().polygon(6, s * 0.8 / math.cos(math.pi / 6)).cutBlind(-0.3 * d)
        else:
            head = cq.Workplane().circle(dk / 2).extrude(d).edges(">Z").chamfer(0.08 * d)
            w = shank.union(head).faces(">Z").workplane().polygon(6, s / math.cos(math.pi / 6)).cutBlind(-0.5 * d)
    return [(p, tr, steel) for p, tr in _tess(w)]


def composite_mesh(refs: list, colors: list) -> list:
    """Several library parts side by side along x, 80 mm apart, each with its bottom at z = 0."""
    out, x = [], 0.0
    for ref, col in zip(refs, colors):
        ms = library_mesh(ref, col)
        if not ms:
            continue
        p = np.concatenate([m[0] for m in ms])
        lo, hi = p.min(0), p.max(0)
        off = np.array([x - lo[0], -(lo[1] + hi[1]) / 2, -lo[2]], np.float32)
        out += [(m[0] + off, m[1], m[2]) for m in ms]
        x += (hi[0] - lo[0]) + 80.0
    return out


def model_mesh(models: list, names: list, first_solid: bool = False) -> list:
    """[(points, triangles, color)] for the first named part and every other named part next to it (one instance:
    'viewport_cam; window_cam; viewport_bl; window_bl' gives the camera-side viewport and its window)."""
    import meshcache
    if "metrology" not in meshcache.MODELS:
        # the thickness station (metrology/cad/station.py) is not in the shared mesh cache's list yet; registered
        # here so design/build-animations/meshcache.py stays as ping B left it (same part format as the others)
        def _metrology():
            return meshcache._load(meshcache.ROOT / "metrology/cad/station.py", "metrology_station").build()
        meshcache.MODELS["metrology"] = ("metrology/cad/station.py", _metrology)
    found = []
    for nm in names:
        for mod in models:
            d = meshcache.get(mod)
            if nm in d:
                found.append((nm, d[nm]))
                break
    if not found:
        return []

    def bb(sols):
        p = np.concatenate([s[0] for s in sols])
        return p.min(0), p.max(0)
    lo0, hi0 = bb(found[0][1]["solids"])
    out = []
    for k, (nm, d) in enumerate(found):
        lo, hi = bb(d["solids"])
        if k and (np.any(lo > hi0 + 20.0) or np.any(hi < lo0 - 20.0)):
            continue                                   # another instance somewhere else in the assembly
        for s in (d["solids"][:1] if first_solid else d["solids"]):
            out.append((np.asarray(s[0], np.float32), np.asarray(s[1], np.int32), d["color"]))
        if first_solid:
            break
    return out


def key() -> str:
    """Changes with the BOM, this file and any library part's build.py (threads and markings included)."""
    h = hashlib.sha256()
    h.update((ROOT / "bom" / "bom.csv").read_bytes())
    h.update(Path(__file__).read_bytes())
    for f in sorted(LIB.glob("*/*/build.py")) + sorted((LIB / "standards").glob("*.py")):
        h.update(f.read_bytes())
    return h.hexdigest()[:12]


def build(force: bool = False) -> dict:
    CACHE.mkdir(exist_ok=True)
    f = CACHE / f"kit-{key()}.pkl"
    if f.exists() and not force:
        return pickle.loads(f.read_bytes())
    t0 = time.time()
    by_pn, by_line, ytext = library_index()
    lines = bought_lines()
    libcache: dict[str, list] = {}
    kits = OrderedDict()
    for slug, (title, modules, models) in KITS.items():
        items = []
        for r in [x for x in lines if x["module"] in modules]:
            ref = by_line.get(r["id"])
            for pn in (r["vendor_pn"], r["manufacturer_pn"]):
                if ref:
                    break
                for tok in re.split(r"[;,]\s*", pn or ""):
                    if norm(tok) and norm(tok) in by_pn:
                        ref = by_pn[norm(tok)]
                        break
            mesh, src = [], "none"
            fast = bool(FASTENER.search(r["item"])) and not stock_dims(r["item"])
            if r["id"] in COMPOSITES:
                refs = COMPOSITES[r["id"]]
                try:
                    mesh = composite_mesh(refs, [library_color(ytext.get(x, "")) for x in refs])
                except Exception as e:  # noqa: BLE001
                    print(f"  {r['id']}: composite failed ({type(e).__name__}: {e})", flush=True)
                src = ("library: " + " + ".join(f"cad/library/{x}" for x in refs)) if mesh else "none"
            if not mesh and ref:
                if ref not in libcache:
                    try:
                        libcache[ref] = library_mesh(ref, library_color(ytext.get(ref, "")))
                    except Exception as e:  # noqa: BLE001
                        print(f"  {r['id']} {ref}: library build failed ({type(e).__name__}: {e})", flush=True)
                        libcache[ref] = []
                mesh = libcache[ref]
                src = f"library: cad/library/{ref}" if mesh else "none"
            if not mesh and stock_dims(r["item"]):
                a, b, c = stock_dims(r["item"])
                mesh = box_mesh(a, b, c, stock_color(r["item"]))
                src = f"stock: {a:.0f} x {b:.0f} x {c:.1f} mm block from the BOM's stock size"
            if not mesh and fast:
                try:
                    mesh = fastener_mesh(r["item"])
                except Exception as e:  # noqa: BLE001
                    print(f"  {r['id']}: fastener failed ({type(e).__name__}: {e})", flush=True)
                    mesh = []
                src = "fastener: plain ISO shape from the BOM's size" if mesh else "none"
            if not mesh and r["cad_part"].strip():
                names = [n.strip() for n in r["cad_part"].split(";") if n.strip()]
                try:
                    mesh = model_mesh(models, names, first_solid=fast)   # a fastener line: one of the set
                except Exception as e:  # noqa: BLE001
                    print(f"  {r['id']}: model mesh failed ({type(e).__name__}: {e})", flush=True)
                    mesh = []
                src = f"model: {models[0]} ({names[0]})" if mesh else "none"
            lo, hi = price(r)
            q = float(r["qty"])
            size = 0.0
            if mesh:
                p = np.concatenate([m[0] for m in mesh])
                size = float((p.max(0) - p.min(0)).max())
            items.append(dict(id=r["id"], vendor=r["vendor"].strip() or r["manufacturer"].strip() or "vendor to pick",
                              item=r["item"].strip(), pn=(r["vendor_pn"] or r["manufacturer_pn"]).strip(),
                              manufacturer=r["manufacturer"].strip(), mpn=r["manufacturer_pn"].strip(),
                              qty=q, unit=r["unit"].strip(), lo=lo, hi=hi, date=r["price_date"].strip(),
                              basis=r["price_basis"].strip(), status=r["status"].strip(), source=src,
                              size_mm=size, small=bool(mesh) and size < SMALL_MM, mesh=mesh, module=r["module"]))
            print(f"  {slug:15s} {r['id']:6s} {src[:60]:60s} {size:7.1f} mm ({time.time() - t0:.0f} s)", flush=True)
        # boxes: one per vendor, in BOM order of each vendor's first line
        boxes = OrderedDict()
        for it in items:
            boxes.setdefault(it["vendor"], []).append(it)
        kits[slug] = dict(title=title, modules=modules, boxes=boxes)
    data = dict(kits=kits, key=key(), built=time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()))
    f.write_bytes(pickle.dumps(data, protocol=pickle.HIGHEST_PROTOCOL))
    summary(data)
    print(f"kit data: {sum(len(v) for k in kits.values() for v in k['boxes'].values())} lines "
          f"({time.time() - t0:.0f} s)", flush=True)
    return data


def money(x: float) -> str:
    return f"${x:,.0f}"


def excluded() -> dict:
    """BOM lines with qty > 0 that the kit leaves out, by module, with the reason and their cost range."""
    out = {}
    bought = {r["id"] for r in bought_lines()}
    for r in csv.DictReader(open(ROOT / "bom" / "bom.csv")):
        try:
            q = float(r["qty"] or 0)
        except ValueError:
            q = 0.0
        if q <= 0 or r["id"] in bought or r["status"].strip() == "dropped":
            continue
        why = ("service" if is_service(r) else "made in the BYU shop" if r["vendor"].strip() in MADE
               else "drawn part, no catalog number")
        lo, hi = price(r)
        m = out.setdefault(r["module"], dict(lines=0, low_usd=0.0, high_usd=0.0, items=[]))
        m["lines"] += 1
        m["low_usd"] += (lo or 0.0) * q
        m["high_usd"] += (hi or 0.0) * q
        m["items"].append(dict(id=r["id"], item=r["item"][:80], why=why))
    for m in out.values():
        m["low_usd"], m["high_usd"] = round(m["low_usd"], 2), round(m["high_usd"], 2)
    return out


def summary(data: dict) -> dict:
    """out/kit.json: per kit and box, every line's label fields and source (no meshes); the counts and subtotals."""
    OUT.mkdir(exist_ok=True)
    js = dict(built=data["built"], kits=OrderedDict())
    for slug, k in data["kits"].items():
        lines = [it for b in k["boxes"].values() for it in b]
        lo = sum((it["lo"] or 0.0) * it["qty"] for it in lines)
        hi = sum((it["hi"] or 0.0) * it["qty"] for it in lines)
        unpriced = [it["id"] for it in lines if it["lo"] is None]
        dates = sorted({it["date"] for it in lines if it["date"]})
        js["kits"][slug] = dict(
            title=k["title"], modules=k["modules"], lines=len(lines), boxes=len(k["boxes"]),
            vendors=list(k["boxes"]), subtotal_low_usd=round(lo, 2), subtotal_high_usd=round(hi, 2),
            unpriced=unpriced, price_dates=[dates[0], dates[-1]] if dates else [],
            modeled=sum(1 for it in lines if it["mesh"]), not_modeled=[it["id"] for it in lines if not it["mesh"]],
            items=[{kk: it[kk] for kk in ("id", "vendor", "item", "pn", "qty", "unit", "lo", "hi", "date", "basis",
                                          "status", "source", "size_mm", "small")} for it in lines])
    js["excluded"] = excluded()
    (OUT / "kit.json").write_text(json.dumps(js, indent=1))
    return js


if __name__ == "__main__":
    build(force="--force" in sys.argv)
