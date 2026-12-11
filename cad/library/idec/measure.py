"""Measure a built part for its fidelity table: slab extents and point scans on the solid (IDEC parts, Reconstruction 15).

Every published dimension is measured on the solid that build("drawing") returns, not read back from the constants,
so a typo or a failed boolean shows up as a difference.
"""
from __future__ import annotations

import cadquery as cq


def solid_of(wp) -> cq.Shape:
    v = wp.val() if hasattr(wp, "val") else wp
    return v


def _vertex_bounds(shape, tol: float = 0.002):
    """Bounds from the tessellated surface (exact on planar and conical edges; BoundingBox() pads by tolerances)."""
    vs, _ = shape.tessellate(tol, 0.05)
    xs, ys, zs = [v.x for v in vs], [v.y for v in vs], [v.z for v in vs]
    return (min(xs), max(xs)), (min(ys), max(ys)), (min(zs), max(zs))


def extent(wp, lo: float, hi: float, slab_axis: str = "z", along: str = "x") -> tuple[float, float]:
    """(min, max) along `along` of the part's material between slab_axis = lo and hi."""
    s = solid_of(wp)
    big = 1000.0
    lims = {"x": (-big, big), "y": (-big, big), "z": (-big, big)}
    lims[slab_axis] = (lo, hi)
    (x0, x1), (y0, y1), (z0, z1) = lims["x"], lims["y"], lims["z"]
    box = cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0))
    bx, by, bz = _vertex_bounds(s.intersect(box))
    return {"x": bx, "y": by, "z": bz}[along]


class _BB:
    def __init__(self, b):
        (self.xmin, self.xmax), (self.ymin, self.ymax), (self.zmin, self.zmax) = b


def bbox(wp):
    return _BB(_vertex_bounds(solid_of(wp)))


def inside(wp, p) -> bool:
    return solid_of(wp).isInside(cq.Vector(*p), 1e-4)


def first_change(wp, p0, d, length: float, step: float = 0.001) -> float | None:
    """Distance from p0 along unit vector d to the first change of inside/outside (to `step`), or None."""
    s0 = inside(wp, p0)
    n = int(length / step)
    lo, hi = 0.0, None
    coarse = max(step, 0.2)
    t = coarse
    while t <= length + 1e-9:                     # coarse march, then bisect
        if inside(wp, [p0[i] + d[i] * t for i in range(3)]) != s0:
            hi = t
            break
        lo = t
        t += coarse
    if hi is None:
        return None
    while hi - lo > step / 2:
        mid = (lo + hi) / 2
        if inside(wp, [p0[i] + d[i] * mid for i in range(3)]) != s0:
            hi = mid
        else:
            lo = mid
    del n
    return round((lo + hi) / 2, 3)


def row(feature: str, published, model, unc: float, note: str = "") -> dict:
    """Fidelity row in the library's part.yaml format (feature, drawing_mm, model_mm, diff_pct) plus the difference
    in mm and the reading uncertainty."""
    r = {"feature": feature, "drawing_mm": published, "model_mm": round(model, 2) if isinstance(model, float) else model}
    if isinstance(published, (int, float)) and isinstance(model, (int, float)):
        r["diff_mm"] = round(model - published, 2)
        r["diff_pct"] = round(100.0 * (model - published) / published, 2) if published else 0.0
    else:
        r["diff_pct"] = None
    r["uncertainty_mm"] = unc
    if note:
        r["note"] = note
    return r
