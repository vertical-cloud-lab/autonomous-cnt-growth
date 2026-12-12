"""Makers' markings for library parts: engraved or raised lettering and logo outlines on a planar or cylindrical face,
and flat printed labels (nameplates, warning labels), for a part's build(markings=True) variant.

Sterling's note on the narrated status video (2026-12-12): "don't skimp on getting threads and labels highly accurate".
Each part's build.py takes `markings=False` (the light model the assemblies, renders and long checks use) and, with
`markings=True`, adds the maker's markings from its own source (the maker's STEP, drawing or product photos; part.yaml
`reconstruction:` says which, with a confidence). check_fidelity.py builds the marked variant through part.yaml
`vendor_cad.files[].build_kwargs: {markings: true}`.

    import sys; sys.path.insert(0, "cad/library/standards"); import markings as M
    faces = M.text_faces("MB3030/M", cap_height=2.5, font="Liberation Sans", kind="bold")   # flat glyphs, XY
    tool = M.on_plane(M.prism(faces, -0.1, 0.5), origin, normal, xdir)                      # engraving cut tool
    body = body.cut(tool)
    ring = M.rim_text_tool("100791", radius=27.432, depth=0.127, cap_height=1.2, angle_deg=180, z=-1.5)

Units mm. Text is laid out from the font file's own metrics (fontTools) and drawn by OpenCascade's font builder
(CadQuery's Compound.makeText), so a glyph's outline is the font's: TrueType quadratic curves as B-splines. Free fonts
metric-compatible with the common CAD fonts ship with most Linux systems (Liberation Sans = Arial/Helvetica metrics,
Liberation Mono = Courier New, DejaVu Sans); font_file() finds them, and every text call names its font so a missing
font fails loudly instead of silently substituting another. Keep face counts modest: one cut or union per marking.
"""
from __future__ import annotations

import math
import os
from functools import lru_cache
from pathlib import Path

import cadquery as cq

FONT_DIRS = ["/usr/share/fonts/truetype/liberation", "/usr/share/fonts/truetype/liberation2",
             "/usr/share/fonts/truetype/dejavu", "/usr/share/fonts/truetype", "/usr/share/fonts",
             "/usr/local/share/fonts", "~/.local/share/fonts", "~/.fonts", "/Library/Fonts", "C:/Windows/Fonts"]
FONTS = {   # family -> kind -> file name
    "Liberation Sans": {"regular": "LiberationSans-Regular.ttf", "bold": "LiberationSans-Bold.ttf",
                        "italic": "LiberationSans-Italic.ttf", "bolditalic": "LiberationSans-BoldItalic.ttf"},
    "Liberation Sans Narrow": {"regular": "LiberationSansNarrow-Regular.ttf", "bold": "LiberationSansNarrow-Bold.ttf"},
    "Liberation Mono": {"regular": "LiberationMono-Regular.ttf", "bold": "LiberationMono-Bold.ttf"},
    "Liberation Serif": {"regular": "LiberationSerif-Regular.ttf", "bold": "LiberationSerif-Bold.ttf"},
    "DejaVu Sans": {"regular": "DejaVuSans.ttf", "bold": "DejaVuSans-Bold.ttf", "italic": "DejaVuSans-Oblique.ttf"},
    "DejaVu Sans Condensed": {"regular": "DejaVuSansCondensed.ttf", "bold": "DejaVuSansCondensed-Bold.ttf"},
    "DejaVu Sans Mono": {"regular": "DejaVuSansMono.ttf", "bold": "DejaVuSansMono-Bold.ttf"},
}

INK = 0.02          # mm: thickness of a printed (ink or film) layer drawn as a solid, so a renderer can color it
OVER = 0.5          # mm: how far an engraving tool reaches past the face it cuts (a clean boolean)


# ------------------------------------------------------------------------------------------------ fonts and text
def font_file(family: str = "Liberation Sans", kind: str = "regular") -> str:
    """The TrueType file of a font family and kind ("regular", "bold", "italic", "bolditalic"); FileNotFoundError if
    it is not installed (the marking's geometry depends on it, so no silent substitute)."""
    name = FONTS.get(family, {}).get(kind)
    if name is None:
        raise KeyError(f"font {family!r} {kind!r} not in markings.FONTS")
    for d in FONT_DIRS:
        for p in Path(os.path.expanduser(d)).glob(f"**/{name}") if Path(os.path.expanduser(d)).is_dir() else []:
            return str(p)
    raise FileNotFoundError(f"{name} ({family} {kind}) not found in {FONT_DIRS}; install the fonts-liberation or "
                            "fonts-dejavu package")


@lru_cache(maxsize=None)
def _metrics(path: str):
    from fontTools.ttLib import TTFont
    f = TTFont(path, lazy=True)
    upm = f["head"].unitsPerEm
    cap = getattr(f["OS/2"], "sCapHeight", 0) or 0
    if not cap:                                   # older fonts: the height of "H"
        g = f["glyf"][f.getBestCmap()[ord("H")]]
        cap = g.yMax
    cmap = f.getBestCmap()
    adv = {c: f["hmtx"][g][0] for c, g in cmap.items()}
    kern = {}
    if "kern" in f:
        for t in f["kern"].kernTables:
            if hasattr(t, "kernTable"):
                kern.update(t.kernTable)
    return upm, cap, adv, kern, {c: g for c, g in cmap.items()}


def em_size(cap_height: float, font: str = "Liberation Sans", kind: str = "regular") -> float:
    """The font size (em, what makeText takes) whose capital letters are cap_height tall."""
    upm, cap, *_ = _metrics(font_file(font, kind))
    return cap_height * upm / cap


def advances(txt: str, cap_height: float, font: str = "Liberation Sans", kind: str = "regular",
             tracking: float = 0.0, kerning: bool = True) -> list[float]:
    """Pen x of each character (mm, the first at 0) and the end, from the font's advance widths and kerning pairs,
    plus `tracking` mm between characters."""
    upm, cap, adv, kern, gname = _metrics(font_file(font, kind))
    s = cap_height / cap
    xs, x = [], 0.0
    for i, c in enumerate(txt):
        xs.append(x)
        a = adv.get(ord(c), adv.get(ord(" "), upm // 2))
        if kerning and i + 1 < len(txt):
            a += kern.get((gname.get(ord(c)), gname.get(ord(txt[i + 1]))), 0)
        x += a * s + tracking
    xs.append(x - tracking)
    return xs


def _char_faces(c: str, size: float, path: str, kind: str) -> list:
    if c.isspace():
        return []
    s = cq.Compound.makeText(c, size, 0, fontPath=path, kind="bold" if "bold" in kind else
                             ("italic" if "italic" in kind else "regular"), halign="left", valign="bottom")
    return s.Faces()


def text_faces(txt: str, cap_height: float, font: str = "Liberation Sans", kind: str = "regular",
               tracking: float = 0.0, positions: list[float] | None = None, halign: str = "left",
               valign: str = "baseline", slant_deg: float = 0.0, width_scale: float = 1.0) -> list:
    """Flat glyph faces in the XY plane, reading along +x, capitals cap_height tall, the baseline on y = 0.

    positions  pen x of each character (mm), e.g. fitted to the maker's file; otherwise the font's advances
               plus tracking (mm between characters);
    halign     left (pen start at x = 0), center or right (of the ink's box);
    valign     baseline (y = 0), cap (capital tops at y = 0), center (half the cap height at y = 0);
    slant_deg  shear for an oblique (positive leans right); width_scale stretches x (condensed or wide lettering).
    """
    path = font_file(font, kind)
    size = em_size(cap_height, font, kind)
    xs = positions if positions is not None else advances(txt, cap_height, font, kind, tracking)
    faces = []
    for c, x in zip(txt, xs):
        for f in _char_faces(c, size, path, kind):
            faces.append(f.translate(cq.Vector(x, 0, 0)))
    if not faces:
        return []
    if slant_deg or width_scale != 1.0:
        k = math.tan(math.radians(slant_deg))
        faces = [_affine(f, width_scale, k) for f in faces]
    b = cq.Compound.makeCompound(faces).BoundingBox()
    dx = {"left": 0.0, "center": -(b.xmin + b.xmax) / 2, "right": -b.xmax}[halign]
    dy = {"baseline": 0.0, "cap": -cap_height, "center": -cap_height / 2}[valign]
    return [f.translate(cq.Vector(dx, dy, 0)) for f in faces]


def boxed_text(txt: str, boxes, font: str = "Liberation Sans", kind: str = "bold", slant: float = 0.0,
               flat: bool = False) -> list:
    """Glyph faces fitted letter by letter to measured ink boxes [(x0, x1, y0, y1), ...] (one per non-space
    character, e.g. read off a maker's file or a scaled photo): each glyph's own ink box is stretched onto its box,
    so the lettering's size, spacing and weight follow the source even where the font is only a near match.
    slant: an oblique's lean as measured (x shift per unit height, about the baseline y = 0 of the boxes); each
    glyph is sheared so that its finished lean is `slant`, then boxed. flat: rebuild each face on a true plane
    (the stretch leaves B-spline surfaces; the fidelity check's mating census looks for planes)."""
    path = font_file(font, kind)
    size = 10.0
    faces, k = [], 0
    for c in txt:
        fs = _char_faces(c, size, path, kind)
        if not fs:
            continue
        x0, x1, y0, y1 = boxes[k]
        k += 1
        if not slant:
            b = cq.Compound.makeCompound(fs).BoundingBox()
            sx, sy = (x1 - x0) / b.xlen, (y1 - y0) / b.ylen
            out = [_affine2(f.translate(cq.Vector(-b.xmin, -b.ymin, 0)), sx, sy).translate(cq.Vector(x0, y0, 0))
                   for f in fs]
        else:
            b0 = cq.Compound.makeCompound(fs).BoundingBox()
            sy = (y1 - y0) / b0.ylen
            yb = b0.ymin - y0 / sy           # the glyph's baseline for this box (the boxes' y = 0)
            sx = (x1 - x0) / b0.xlen
            for _ in range(4):               # finished lean sx * k / sy = slant; the sheared width sets sx
                kk = slant * sy / sx
                sh = [_affine(f.translate(cq.Vector(0, -yb, 0)), 1.0, kk) for f in fs]
                b = cq.Compound.makeCompound(sh).BoundingBox()
                sx = (x1 - x0) / b.xlen
            out = [_affine2(f.translate(cq.Vector(-b.xmin, 0, 0)), sx, sy).translate(cq.Vector(x0, 0, 0))
                   for f in sh]
        if flat:
            out = [cq.Face.makeFromWires(f.outerWire(), f.innerWires()) for f in out]
        faces += out
    return faces


def _affine2(face, sx: float, sy: float):
    from OCP.gp import gp_GTrsf, gp_Mat, gp_XYZ
    from OCP.BRepBuilderAPI import BRepBuilderAPI_GTransform
    g = gp_GTrsf()
    g.SetVectorialPart(gp_Mat(sx, 0, 0, 0, sy, 0, 0, 0, 1))
    g.SetTranslationPart(gp_XYZ(0, 0, 0))
    return cq.Face(BRepBuilderAPI_GTransform(face.wrapped, g, True).Shape())


def _affine(face, sx: float, k: float):
    """x' = sx * x + k * y (a stretch along x and a shear), y' = y."""
    from OCP.gp import gp_GTrsf, gp_Mat, gp_XYZ
    from OCP.BRepBuilderAPI import BRepBuilderAPI_GTransform
    g = gp_GTrsf()
    g.SetVectorialPart(gp_Mat(sx, k, 0, 0, 1, 0, 0, 0, 1))
    g.SetTranslationPart(gp_XYZ(0, 0, 0))
    return cq.Face(BRepBuilderAPI_GTransform(face.wrapped, g, True).Shape())


# ------------------------------------------------------------------------------------------------ logo outlines
def outline_face(contours) -> cq.Face:
    """A planar face from closed contours in XY, the first the outside and the rest holes. Each contour is a start
    point then segments: ("line", end), ("arc", mid, end) through three points, ("arc_c", center, end, ccw) by its
    center, or ("spline", [points...], end)."""
    wires = []
    for con in contours:
        start, segs = con[0], con[1:]
        edges, p = [], cq.Vector(*start, 0)
        for s in segs:
            if s[0] == "line":
                q = cq.Vector(*s[1], 0)
                edges.append(cq.Edge.makeLine(p, q))
            elif s[0] == "arc":
                q = cq.Vector(*s[2], 0)
                edges.append(cq.Edge.makeThreePointArc(p, cq.Vector(*s[1], 0), q))
            elif s[0] == "arc_c":
                c, q, ccw = cq.Vector(*s[1], 0), cq.Vector(*s[2], 0), (s[3] if len(s) > 3 else True)
                r = (p - c).Length
                a0, a1 = math.atan2(p.y - c.y, p.x - c.x), math.atan2(q.y - c.y, q.x - c.x)
                if ccw and a1 <= a0:
                    a1 += 2 * math.pi
                if not ccw and a1 >= a0:
                    a1 -= 2 * math.pi
                am = (a0 + a1) / 2
                edges.append(cq.Edge.makeThreePointArc(p, cq.Vector(c.x + r * math.cos(am), c.y + r * math.sin(am), 0), q))
            elif s[0] == "spline":
                q = cq.Vector(*s[2], 0)
                edges.append(cq.Edge.makeSpline([p] + [cq.Vector(*t, 0) for t in s[1]] + [q]))
            else:
                raise ValueError(f"unknown segment {s[0]!r}")
            p = q
        wires.append(cq.Wire.assembleEdges(edges))
    return cq.Face.makeFromWires(wires[0], wires[1:])


def rounded_rect(w: float, h: float, r: float = 0.0, cx: float = 0.0, cy: float = 0.0) -> list:
    """A contour (for outline_face) of a w x h rectangle centered on (cx, cy) with corner radius r."""
    x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - h / 2, cy + h / 2
    if r <= 0:
        return [(x0, y0), ("line", (x1, y0)), ("line", (x1, y1)), ("line", (x0, y1)), ("line", (x0, y0))]
    k = r * (1 - math.sqrt(0.5))
    return [(x0 + r, y0), ("line", (x1 - r, y0)), ("arc", (x1 - k, y0 + k), (x1, y0 + r)), ("line", (x1, y1 - r)),
            ("arc", (x1 - k, y1 - k), (x1 - r, y1)), ("line", (x0 + r, y1)), ("arc", (x0 + k, y1 - k), (x0, y1 - r)),
            ("line", (x0, y0 + r)), ("arc", (x0 + k, y0 + k), (x0 + r, y0))]


# ------------------------------------------------------------------------------------------------ solids and placement
def prism(faces, z0: float, z1: float) -> cq.Shape:
    """The faces (in XY at z = 0) swept from z0 to z1, as one compound of solids."""
    faces = faces if isinstance(faces, (list, tuple)) else [faces]
    out = []
    for f in faces:
        f = f.translate(cq.Vector(0, 0, z0))
        out.append(cq.Solid.extrudeLinear(f, cq.Vector(0, 0, z1 - z0)))
    return cq.Compound.makeCompound(out)


def frame(origin, normal, xdir) -> cq.Location:
    """The placement taking XY (x along the text, z out of the face) to a face: origin, outward normal, reading
    direction."""
    return cq.Location(cq.Plane(cq.Vector(*origin), cq.Vector(*xdir), cq.Vector(*normal)))


def on_plane(shape, origin, normal, xdir):
    """A shape built in XY (x along the text, +z out of the face) moved onto the face at origin."""
    return shape.moved(frame(origin, normal, xdir))


def engrave_tool(faces, origin, normal, xdir, depth: float, over: float = OVER) -> cq.Shape:
    """The cut tool for faces engraved `depth` deep into the face (origin on the face, normal pointing out of the
    material, xdir the reading direction): body.cut(tool) leaves floors `depth` below the face."""
    return on_plane(prism(faces, -depth, over), origin, normal, xdir)


def raised(faces, origin, normal, xdir, height: float, sink: float = 0.0) -> cq.Shape:
    """Faces standing `height` proud of the face (sink: also reaching that far into it, for a clean union)."""
    return on_plane(prism(faces, -sink, height), origin, normal, xdir)


def rim_tool(faces, radius: float, depth: float, angle_deg: float, z: float = 0.0, axis_origin=(0.0, 0.0, 0.0),
             reading: int = 1, over: float = OVER) -> cq.Shape:
    """Engrave flat faces (XY: x along the text, y along the cylinder's axis, centered on x = 0) into a cylindrical
    rim of `radius` about the z axis (through axis_origin), centered at angle_deg (from +x, counterclockwise seen from
    +z) with their y = 0 line at height z. Each glyph is turned to its own angle (arc length = x), swept radially and
    cut back to the cylinder radius - depth, so the floors are one true cylinder coaxial with the rim (what a mating
    check sees) and the walls are radial within the glyph's half width over the radius. reading = +1 reads left to
    right seen from outside with +z up (the angle increasing along the text), -1 upright with -z up."""
    import cadquery as cq_
    faces = faces if isinstance(faces, (list, tuple)) else [faces]
    pieces = []
    for f in faces:
        b = f.BoundingBox()
        xc = (b.xmin + b.xmax) / 2
        g = f.translate(cq_.Vector(-xc, 0, 0))
        # local: x tangent, y up (axis), z radial out; the face sits on the tangent plane at the rim
        sol = cq_.Solid.extrudeLinear(g.translate(cq_.Vector(0, 0, -depth - over)), cq_.Vector(0, 0, depth + 2 * over))
        th = math.radians(angle_deg) + reading * xc / radius
        n = cq_.Vector(math.cos(th), math.sin(th), 0)
        t = cq_.Vector(-math.sin(th), math.cos(th), 0) * reading        # n x t = +z (reading +1) or -z
        o = cq_.Vector(*axis_origin) + n * radius + cq_.Vector(0, 0, z)
        pieces.append(sol.moved(cq_.Location(cq_.Plane(o, t, n))))
    tool = cq_.Compound.makeCompound(pieces)
    bb = tool.BoundingBox()
    ring = (cq_.Workplane("XY").circle(radius + over + 1.0).circle(radius - depth)
            .extrude(bb.zlen + 2.0).translate(cq_.Vector(axis_origin[0], axis_origin[1], bb.zmin - 1.0)))
    return tool.intersect(ring.val())


def rim_text_tool(txt: str, radius: float, depth: float, cap_height: float, angle_deg: float, z: float,
                  font: str = "Liberation Sans", kind: str = "regular", tracking: float = 0.0,
                  positions: list[float] | None = None, valign: str = "baseline", reading: int = 1,
                  axis_origin=(0.0, 0.0, 0.0), width_scale: float = 1.0) -> cq.Shape:
    """Text engraved along a cylindrical rim (a flange's edge): centered on angle_deg, baseline (or valign) at z,
    `depth` deep with its floors on one cylinder of radius - depth. See text_faces() and rim_tool()."""
    faces = text_faces(txt, cap_height, font, kind, tracking, positions, "center", valign, width_scale=width_scale)
    return rim_tool(faces, radius, depth, angle_deg, z, axis_origin, reading)


# ------------------------------------------------------------------------------------------------ labels
def label_plate(w: float, h: float, origin, normal, xdir, t: float = 0.1, r: float = 0.0, sink: float = 0.0) -> cq.Shape:
    """A flat label or nameplate w x h (corner radius r), t thick, standing on a face (centered on origin)."""
    return raised([outline_face([rounded_rect(w, h, r)])], origin, normal, xdir, t, sink)


def printed(faces, origin, normal, xdir, t: float = INK) -> cq.Shape:
    """Printed artwork (text or logo faces) as an ink layer t thick on a face or a label's top."""
    return raised(faces, origin, normal, xdir, t)


def cavity(tool: cq.Shape, body) -> cq.Shape:
    """The engraved cavity (tool within the part before the cut), for a renderer to fill with the engraving's color."""
    b = body.val() if hasattr(body, "val") else body
    return tool.intersect(b)


def as_wp(shape) -> cq.Workplane:
    return cq.Workplane("XY").newObject([shape])
