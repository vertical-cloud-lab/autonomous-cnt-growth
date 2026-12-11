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

Vendor files are for checks only. Set CNT_VENDOR_CAD=off in the environment to make build("auto") use the
reconstruction everywhere (every run that writes committed exports, renders or animations does this, since
most makers' terms forbid redistributing or rendering their files). The cached copy may differ from the
maker's download in line endings only (the private cache repo stores text files with LF), so the sha256
check accepts the hash of the file as stored or of its CRLF form.
"""
from __future__ import annotations

import hashlib
import importlib.util
import math
import os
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


def sha256_matches(path: Path, want: str) -> bool:
    """True if the file, or its CRLF form (text files stored with LF by git), has the recorded sha256."""
    data = Path(path).read_bytes()
    if hashlib.sha256(data).hexdigest() == want:
        return True
    if b"\r\n" not in data[:65536]:
        return hashlib.sha256(data.replace(b"\n", b"\r\n")).hexdigest() == want
    return False


# Refs whose vendor file a build("auto") or build("vendor") used in this process. Kept on `sys` so every copy
# of this module (one loaded by file path, one imported by name) shares it, and so do the write guards below.
VENDOR_USED: set[str] = sys.__dict__.setdefault("_cnt_vendor_used", set())


_RENDER_WORDS = ("render", "animate", "anim", "orbit", "sheet", "video", "still", "frames", "turntable")


def vendor_allowed() -> bool:
    """Whether build("auto") may use a cached vendor file in this process.

    False when CNT_VENDOR_CAD=off, and in any process that renders: a script whose name or arguments say
    render, animate, orbit, sheet, video, still or frames. Most makers' terms (McMaster-Carr, Omron,
    Agilent, Vaisala) forbid publishing their models or renders of them, so published renders always show
    the reconstruction. Checks (interference, fit, fidelity) may use the vendor file.
    """
    if os.environ.get("CNT_VENDOR_CAD", "on").strip().lower() in ("off", "0", "no", "false"):
        return False
    words = " ".join([Path(sys.argv[0]).name if sys.argv and sys.argv[0] else ""] + sys.argv[1:]).lower()
    return not any(w in words for w in _RENDER_WORDS)


def _in_repo(path) -> bool:
    """True for a path inside the repo that git would publish (not the vendor cache or private/)."""
    try:
        p = Path(path).resolve()
        rel = p.relative_to(ROOT)
    except (TypeError, ValueError, OSError):
        return False
    return not (rel.parts[:2] == ("cad", "vendor-cache") or rel.parts[:1] == ("private",))


def _guard(fn, path_arg: int):
    """Wrap a CadQuery exporter so it refuses to write into the repo after vendor geometry was loaded."""
    def wrapped(*a, **k):
        target = a[path_arg] if len(a) > path_arg else (k.get("fname") or k.get("fileName") or k.get("path"))
        if VENDOR_USED and target is not None and _in_repo(target):
            raise RuntimeError(f"refusing to write {target}: this process loaded vendor CAD "
                               f"({', '.join(sorted(VENDOR_USED))}), which may not be published. "
                               "Re-run with CNT_VENDOR_CAD=off, or write outside the repo.")
        return fn(*a, **k)
    wrapped.__wrapped__ = fn
    return wrapped


if not getattr(cq.exporters.export, "__wrapped__", None):
    cq.exporters.export = _guard(cq.exporters.export, 1)
    for _cls, _name in ((cq.Shape, "exportStl"), (cq.Shape, "exportStep"), (cq.Shape, "exportBrep"),
                        (cq.Assembly, "save"), (cq.Assembly, "export"), (cq.Workplane, "export")):
        if hasattr(_cls, _name) and not getattr(getattr(_cls, _name), "__wrapped__", None):
            setattr(_cls, _name, _guard(getattr(_cls, _name), 1))


# Files that can carry geometry or a picture of it: a process that loaded vendor CAD may not write any of these
# into the repo, whatever writes them (matplotlib, PIL, imageio, gzip, a copy, an ffmpeg subprocess). Text
# reports (md, json, csv) stay allowed: they carry our numbers, not the maker's model.
_MEDIA = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp", ".tif", ".tiff", ".svg", ".pdf", ".eps",
          ".mp4", ".webm", ".mov", ".avi", ".mkv", ".step", ".stp", ".stl", ".brep", ".brp", ".iges", ".igs",
          ".glb", ".gltf", ".obj", ".3mf", ".ply", ".off", ".vtk", ".vtp", ".x3d", ".wrl", ".dxf", ".gz", ".zip",
          ".xz", ".bz2", ".7z", ".tar", ".npz", ".npy", ".pkl", ".pickle"}
_WRITE_FLAGS = os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_APPEND | os.O_TRUNC


def _media_in_repo(path) -> bool:
    try:
        s = os.fsdecode(os.fspath(path))
    except TypeError:
        return False
    return Path(s).suffix.lower() in _MEDIA and _in_repo(s)


def _refuse(target):
    raise PermissionError(f"refusing to write {target}: this process loaded vendor CAD "
                          f"({', '.join(sorted(VENDOR_USED))}), which may not be published. "
                          "Re-run with CNT_VENDOR_CAD=off, or write outside the repo.")


def _vendor_write_audit(event: str, args: tuple) -> None:
    """Audit hook (sys.addaudithook): once vendor CAD is loaded, refuse to create or overwrite a geometry,
    image, video or archive file inside the repo, by open(), os.open(), a rename or copy, or as an argument
    of a subprocess (ffmpeg). CadQuery's own STEP, STL and BREP writers run in C++ and are wrapped above."""
    if not VENDOR_USED:
        return
    if event == "open":
        path, mode, flags = (tuple(args) + (None, None, None))[:3]
        if isinstance(path, int):
            return
        writing = (isinstance(mode, str) and any(c in mode for c in "wax+")) or \
                  (isinstance(flags, int) and bool(flags & _WRITE_FLAGS))
        if writing and _media_in_repo(path):
            _refuse(path)
    elif event in ("os.rename", "os.replace", "os.link", "os.symlink", "shutil.copyfile", "shutil.copytree"):
        if len(args) > 1 and _media_in_repo(args[1]):
            _refuse(args[1])
    elif event == "subprocess.Popen":
        argv = args[1] if len(args) > 1 else None
        items = argv.split() if isinstance(argv, (str, bytes)) else list(argv or [])
        for a in items:
            if isinstance(a, (str, bytes, os.PathLike)) and _media_in_repo(a):
                _refuse(a)


if not getattr(sys, "_cnt_vendor_audit", False):
    sys.addaudithook(_vendor_write_audit)
    sys._cnt_vendor_audit = True


def _step_free_shapes(f: Path) -> list:
    """The top-level shapes of a STEP file (XDE free shapes): an assembly once, with its parts placed.

    Some exporters (Lesker's VacuCAD files) also write every part and subassembly as a root of its own, so
    the plain reader returns each part twice, once at its own origin. The free shapes leave those out."""
    from OCP.IFSelect import IFSelect_RetDone
    from OCP.STEPCAFControl import STEPCAFControl_Reader
    from OCP.TCollection import TCollection_ExtendedString
    from OCP.TDF import TDF_LabelSequence
    from OCP.TDocStd import TDocStd_Document
    from OCP.XCAFDoc import XCAFDoc_DocumentTool
    doc = TDocStd_Document(TCollection_ExtendedString("XmlOcaf"))
    r = STEPCAFControl_Reader()
    if r.ReadFile(str(f)) != IFSelect_RetDone or not r.Transfer(doc):
        return []
    tool = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
    labels = TDF_LabelSequence()
    tool.GetFreeShapes(labels)
    return [cq.Shape.cast(tool.GetShape_s(labels.Value(i))) for i in range(1, labels.Length() + 1)]


def _import_cad(f: Path) -> list:
    """Shapes from a STEP or IGES file (a STEP file's top-level shapes; see _step_free_shapes)."""
    if f.suffix.lower() in (".igs", ".iges"):
        from OCP.IGESControl import IGESControl_Reader
        from OCP.IFSelect import IFSelect_RetDone
        r = IGESControl_Reader()
        if r.ReadFile(str(f)) != IFSelect_RetDone:
            raise ValueError(f"cannot read IGES {f}")
        r.TransferRoots()
        return [cq.Shape.cast(r.OneShape())]
    try:
        shapes = _step_free_shapes(f)
    except Exception:  # noqa: BLE001 - an OCP without XDE: the plain reader
        shapes = []
    return shapes or [v for v in cq.importers.importStep(str(f)).vals() if isinstance(v, cq.Shape)]


def _place(shape: cq.Shape, tf: dict | None) -> cq.Shape:
    """Vendor frame -> part frame: rotations (in order) about the origin, then a translation."""
    tf = tf or {}
    for r in tf.get("rotate", []):
        shape = shape.rotate(cq.Vector(0, 0, 0), cq.Vector(*r["axis"]), float(r["deg"]))
    t = tf.get("translate")
    if t:
        shape = shape.translate(cq.Vector(*t))
    return shape


def _is_2d(rec: dict) -> bool:
    """A registered 2D drawing (Lesker's DXF, a PDF): kept with its hash, never loaded as geometry."""
    return rec.get("kind") == "2D drawing" or Path(str(rec.get("file", ""))).suffix.lower() in (".dxf", ".dwg", ".pdf")


# Vendor shapes already imported in this process, keyed by each file's path, size, mtime, registered hash and frame,
# so a model that rebuilds its parts many times (a motion sweep) imports and hashes each file once.
_VENDOR_SHAPES: dict = {}


def vendor_shape(part_dir: Path) -> cq.Workplane | None:
    """The vendor's own CAD in the part frame, or None if not cached, hash mismatch or no PyYAML."""
    meta = info(part_dir).get("vendor_cad") or {}
    files = [r for r in meta.get("files") or [] if not _is_2d(r)]
    if not files:
        return None
    key = []
    for rec in files:
        f = cache_dir(part_dir) / rec["file"]
        if not f.exists():
            return None
        st = f.stat()
        key.append((str(f), st.st_size, st.st_mtime_ns, rec.get("sha256"), repr(rec.get("to_part_frame"))))
    key = tuple(key)
    comp = _VENDOR_SHAPES.get(key)
    if comp is None:
        shapes = []
        for rec in files:
            f = cache_dir(part_dir) / rec["file"]
            if rec.get("sha256") and not sha256_matches(f, rec["sha256"]):
                print(f"warning: {f} does not match part.yaml sha256; using the reconstruction", file=sys.stderr)
                return None
            shapes.append(_place(cq.Compound.makeCompound(_import_cad(f)), rec.get("to_part_frame")))
        comp = _VENDOR_SHAPES[key] = cq.Compound.makeCompound(shapes)
    VENDOR_USED.add(ref_of(part_dir))
    return cq.Workplane("XY").add(comp)


def _surfaces_only(part_dir: Path) -> bool:
    """True when every registered vendor file is marked surfaces_only (no solids: no use for interference checks) or
    fidelity_only (drawn in another state than the models need, simplified, generic, or at odds with the maker's own
    drawing; the value says why) in part.yaml. build("auto") then keeps the reconstruction; check_fidelity.py and
    check_mating.py still compare the file."""
    files = [r for r in (info(part_dir).get("vendor_cad") or {}).get("files") or [] if not _is_2d(r)]
    return bool(files) and all(rec.get("surfaces_only") or rec.get("fidelity_only") for rec in files)


def choose(part_dir: Path, drawing, source: str = "auto"):
    """Return (workplane, source used) for build(source).

    "auto" keeps the reconstruction when the cached vendor file has no solids (surfaces only, like Agilent's IDP-3
    STEP or Omron's E5CC IGES): interference and fit checks need solids. It also keeps it for a file marked
    fidelity_only (Lesker's rings drawn as sold, a simplified or generic file, one at odds with its drawing).
    check_fidelity.py still compares them."""
    if source not in ("auto", "vendor", "drawing"):
        raise ValueError(source)
    if source == "vendor" or (source == "auto" and vendor_allowed() and not _surfaces_only(part_dir)):
        ref = ref_of(part_dir)
        seen = ref in VENDOR_USED
        v = vendor_shape(part_dir)
        if v is not None:
            if source == "vendor" or any(x.Solids() for x in v.vals() if isinstance(x, cq.Shape)):
                return v, "vendor"
            if not seen:
                VENDOR_USED.discard(ref)
            print(f"note: {ref}: the cached vendor file has no solids; build('auto') keeps the reconstruction",
                  file=sys.stderr)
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
