"""Shared helpers for the parts library: cad/library/<vendor-slug>/<part-number>/.

Each part folder holds
  part.yaml  what the part is, who sells it, where every feature and key dimension comes from (with a
             confidence), the vendor CAD file and its terms, and the named mating datums;
  build.py   build(source="auto") -> (cadquery.Workplane, source used), in the part's own frame
             (part.yaml `frame`), plus DATUMS, the same datums as numbers the models use;
  render.png a render of the committed reconstruction.

Vendor CAD whose terms do not allow redistribution is never committed. `fetch_vendor_cad.py` downloads
it into cad/vendor-cache/<vendor-slug>/<part-number>/ (ignored by git) and checks its sha256 against
part.yaml. build("auto") uses the vendor file when it is cached and its hash matches, and otherwise the
reconstruction from the maker's dimensioned drawing that build.py itself draws (always available, so
checks and renders run on a fresh checkout). build("drawing") and build("vendor") force one of them.

Units: millimeters. PyYAML is optional: without it, build("auto") uses the reconstruction.
"""
from __future__ import annotations

import hashlib
import importlib.util
import math
import sys
from pathlib import Path

import cadquery as cq

LIB = Path(__file__).resolve().parent
ROOT = LIB.parents[1]
CACHE = ROOT / "cad" / "vendor-cache"

try:  # optional: only needed to read part.yaml (vendor CAD records)
    import yaml  # type: ignore
except Exception:  # pragma: no cover
    yaml = None


def info(part_dir: Path) -> dict:
    """part.yaml as a dict ({} without PyYAML)."""
    f = Path(part_dir) / "part.yaml"
    if yaml is None or not f.exists():
        return {}
    return yaml.safe_load(f.read_text()) or {}


def ref_of(part_dir: Path) -> str:
    p = Path(part_dir).resolve()
    return f"{p.parent.name}/{p.name}"


def cache_dir(part_dir: Path) -> Path:
    return CACHE / ref_of(part_dir)


def sha256(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _place(shape: cq.Shape, tf: dict | None) -> cq.Shape:
    """Vendor frame -> part frame: rotations (in order) about the origin, then a translation."""
    tf = tf or {}
    for r in tf.get("rotate", []):
        shape = shape.rotate(cq.Vector(0, 0, 0), cq.Vector(*r["axis"]), float(r["deg"]))
    t = tf.get("translate")
    if t:
        shape = shape.translate(cq.Vector(*t))
    return shape


def vendor_shape(part_dir: Path) -> cq.Workplane | None:
    """The vendor's own CAD in the part frame, or None if not cached, hash mismatch or no PyYAML."""
    meta = info(part_dir).get("vendor_cad") or {}
    files = meta.get("files") or []
    if not files:
        return None
    shapes = []
    for rec in files:
        f = cache_dir(part_dir) / rec["file"]
        if not f.exists():
            return None
        if rec.get("sha256") and sha256(f) != rec["sha256"]:
            print(f"warning: {f} does not match part.yaml sha256; using the reconstruction", file=sys.stderr)
            return None
        vals = cq.importers.importStep(str(f)).vals()
        comp = cq.Compound.makeCompound([v for v in vals if isinstance(v, cq.Shape)])
        shapes.append(_place(comp, rec.get("to_part_frame")))
    return cq.Workplane("XY").add(cq.Compound.makeCompound(shapes))


def choose(part_dir: Path, drawing, source: str = "auto"):
    """Return (workplane, source used) for build(source)."""
    if source not in ("auto", "vendor", "drawing"):
        raise ValueError(source)
    if source in ("auto", "vendor"):
        v = vendor_shape(part_dir)
        if v is not None:
            return v, "vendor"
        if source == "vendor":
            raise FileNotFoundError(f"vendor CAD for {ref_of(part_dir)} is not in {cache_dir(part_dir)}; "
                                    "run cad/library/fetch_vendor_cad.py")
    return drawing(), "drawing"


def load_module(ref: str):
    """Import cad/library/<ref>/build.py (ref like 'edmund-optics/62-932') or any folder with build.py."""
    d = Path(ref) if Path(ref).is_absolute() else LIB / ref
    name = "libpart_" + "".join(c if c.isalnum() else "_" for c in str(d))
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, d / "build.py")
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


def part(ref: str, source: str = "auto"):
    """(workplane, DATUMS, source used) for a library part."""
    m = load_module(ref)
    wp, used = m.build(source)
    return wp, m.DATUMS, used


# ---------------------------------------------------------------- geometry helpers for reconstructions
def revolve_profile(pts: list[tuple[float, float]]) -> cq.Workplane:
    """Solid of revolution about +Z from (r, z) points listed around a closed outline (r >= 0)."""
    return cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))


def ring(r_out: float, r_in: float, z0: float, z1: float) -> cq.Workplane:
    w = cq.Workplane("XY").circle(r_out)
    if r_in > 0:
        w = w.circle(r_in)
    return w.extrude(z1 - z0).translate((0, 0, z0))


def cyl(r: float, z0: float, z1: float, x: float = 0.0, y: float = 0.0) -> cq.Workplane:
    return cq.Workplane("XY").circle(r).extrude(z1 - z0).translate((x, y, z0))


def box(x0, x1, y0, y1, z0, z1) -> cq.Workplane:
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def bolt_circle(n: int, bc_d: float, start_deg: float = 0.0) -> list[tuple[float, float]]:
    r = bc_d / 2
    return [(r * math.cos(math.radians(start_deg + 360 * i / n)), r * math.sin(math.radians(start_deg + 360 * i / n)))
            for i in range(n)]


def placement(wp: cq.Workplane, origin, x_dir, z_dir) -> cq.Workplane:
    """Move a part from its own frame to a frame with the given origin and axes (x_dir, z_dir unit vectors)."""
    loc = cq.Location(cq.Plane(origin=cq.Vector(*origin), xDir=cq.Vector(*x_dir), normal=cq.Vector(*z_dir)))
    return wp.newObject([o.moved(loc) if isinstance(o, cq.Shape) else o for o in wp.vals()])


def bbox_dims(wp: cq.Workplane) -> tuple[float, float, float]:
    bb = cq.Compound.makeCompound([v for v in wp.vals() if isinstance(v, cq.Shape)]).BoundingBox()
    return bb.xlen, bb.ylen, bb.zlen
