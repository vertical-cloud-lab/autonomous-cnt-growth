"""CAM for every piece the BYU shop mills, in FreeCAD 1.0.2's CAM workbench, headless (PR 70, ping E).

Follows digital-alloy-lab's desktop-lpbf/fast-track/fab/cam.py (MIT, Vertical Cloud Lab): one FreeCAD Job per setup,
a box stock, tool controllers from a small library (tools.py), FreeCAD's own MillFace, Adaptive, Pocket, Profile,
Helix and Drilling operations, the linuxcnc post, and a recount of the posted G-code. DAL built its pieces with every
cut recorded as a feature; this instrument's pieces come from the subsystem models (fab/extract.py), so the features
are found here from each solid's faces:

- orientation: Z is the direction the piece shows the most flat area and hole wall to (a plate's thickness); X its
  longest remaining side; a turned piece's Z is its axis;
- holes: full concave cylinders parallel to a setup's axis that open toward the spindle (Ø up to 13.2 mm drilled, with
  G83 pecks; larger bored with a helix). A drawn diameter that matches a tap drill or a major diameter (the model's
  convention, pieces.py) is drilled at the tap drill and tapped;
- floors: flat faces looking up below the top: closed ones by a 3D Pocket, open ones (steps) by MillFace over the
  face's region;
- the outside: Adaptive round the widest flat outline, from the top down to the piece's bottom (a block keeps a 6 mm
  skin that the flipped setup faces off) or 0.3 mm through (a plate on a sacrificial plate).

Run:  /tmp/setup/squashfs-root/usr/bin/freecadcmd -c "import runpy; runpy.run_path('fab/cam.py', run_name='__main__')"
      (from the repo root; CNT_CAM_ONLY=FP-07,FP-02 limits the pieces)
Writes fab/gcode/<pid>_<setup>.ngc, fab/out/cam.json, /tmp/cnt-fab/pieces/<pid>.brep|.stl (oriented, for sim.py)
and /tmp/cnt-fab/pieces/<pid>_profile.json (turned pieces, for lathe.py).
"""
import json
import math
import os
import sys

try:
    HERE = os.path.dirname(os.path.abspath(__file__))
except NameError:
    HERE = os.path.join(os.getcwd(), "fab")
sys.path.insert(0, HERE)
import gcodeutil as GU  # noqa: E402
import pieces as P  # noqa: E402
import tools as T  # noqa: E402

RAW = "/tmp/cnt-fab/raw"
PCS = "/tmp/cnt-fab/pieces"
GDIR = os.path.join(HERE, "gcode")
OUT_JSON = os.path.join(HERE, "out", "cam.json")
ROT = {"+Z": ((1, 0, 0), (0, 1, 0), (0, 0, 1)), "-Z": ((1, 0, 0), (0, -1, 0), (0, 0, -1)),
       "+X": ((0, 1, 0), (0, 0, 1), (1, 0, 0)), "-X": ((0, -1, 0), (0, 0, 1), (-1, 0, 0)),
       "+Y": ((1, 0, 0), (0, 0, -1), (0, 1, 0)), "-Y": ((-1, 0, 0), (0, 0, -1), (0, -1, 0))}
DIRS = {"+Z": (2, 1), "-Z": (2, -1), "+X": (0, 1), "-X": (0, -1), "+Y": (1, 1), "-Y": (1, -1)}
STEP = {1: 2.0, 2: 6.0, 3: 3.0, 4: 1.0, 5: 0.5, 6: 10.0, 8: 6.0}
ADAPT_STEP = {2: 12.0, 3: 6.0, 4: 2.0, 6: 19.0, 8: 12.0}
DRILL_MAX_D = 13.2
SKIN = 6.0           # mm of stock left under a block for the vise; the flipped setup faces it off (agent-proposed)
MIN_SKIN = 4.0       # mm: the least skin a vise holds a bar piece by; a thinner bar has to be bought bigger


def rot(up, p):
    r = ROT[up]
    return tuple(sum(r[i][k] * p[k] for k in range(3)) for i in range(3))


def setup_box(up, b):
    x0, x1, y0, y1, z0, z1 = b
    pts = [rot(up, (x, y, z)) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    lo = [min(p[i] for p in pts) for i in range(3)]
    hi = [max(p[i] for p in pts) for i in range(3)]
    return lo[0], lo[1], lo[2], hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]


# ------------------------------------------------------------------------------------------- orientation and features
def axis_index(v, tol=1e-4):
    a = [abs(v.x), abs(v.y), abs(v.z)]
    k = max(range(3), key=lambda i: a[i])
    return k if a[k] > 1 - tol else None


def concave(f):
    s = f.Surface
    u0, u1, v0, v1 = f.ParameterRange
    um, vm = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
    p = f.valueAt(um, vm)
    n = f.normalAt(um, vm)
    c = s.Center
    ax = s.Axis
    d = p - c
    radial = d - ax * d.dot(ax)
    return n.dot(radial) < 0


def frame_of(shape, turned):
    """3 x 3 rows (new X, Y, Z in the model's frame) for the piece's machining frame"""
    import FreeCAD
    planes, cyls = [], []          # [vector, area] and [vector, area, concave area]

    def cluster(lst, v, *vals):
        for c in lst:
            if abs(c[0].dot(v)) > 0.9999:
                for j, x in enumerate(vals):
                    c[1 + j] += x
                return
        lst.append([FreeCAD.Vector(v)] + list(vals))

    for f in shape.Faces:
        tn = type(f.Surface).__name__
        if tn == "Plane":
            cluster(planes, f.Surface.Axis, f.Area)
        elif tn == "Cylinder":
            cluster(cyls, f.Surface.Axis, f.Area, f.Area if concave(f) else 0.0)
    if turned:
        z = max(cyls, key=lambda c: c[1])[0]
        cand = [c for c in planes if abs(c[0].dot(z)) < 1e-4]
        x = max(cand, key=lambda c: c[1])[0] if cand else (FreeCAD.Vector(1, 0, 0) if abs(z.x) < 0.9
                                                           else FreeCAD.Vector(0, 1, 0))
        x = FreeCAD.Vector(x - z * x.dot(z)).normalize()
        y = z.cross(x)
        return (x, y, z)
    axes = [c[0] for c in sorted(planes, key=lambda c: -c[1])] or [c[0] for c in sorted(cyls, key=lambda c: -c[1])]
    a1 = axes[0]
    rest = [c for c in planes + cyls if abs(c[0].dot(a1)) < 1e-4]
    a2 = max(rest, key=lambda c: c[1])[0] if rest else (
        FreeCAD.Vector(1, 0, 0) if abs(a1.x) < 0.9 else FreeCAD.Vector(0, 1, 0))
    a2 = FreeCAD.Vector(a2 - a1 * a2.dot(a1)).normalize()
    a3 = a1.cross(a2)

    def score(ax):
        s = sum(c[1] for c in planes if abs(c[0].dot(ax)) > 0.9999)
        s += sum(2.0 * c[2] for c in cyls if abs(c[0].dot(ax)) > 0.9999)
        return s

    def extent(ax):
        vs = [v.Point.dot(ax) for v in shape.Vertexes]
        return max(vs) - min(vs) if vs else 0.0

    trio = [a1, a2, a3]
    zi = max(range(3), key=lambda i: (round(score(trio[i]), 1), -extent(trio[i])))
    z = trio[zi]
    others = [trio[i] for i in range(3) if i != zi]
    x = max(others, key=extent)
    y = z.cross(x)
    return (x, y, z)


def orient(shape, turned):
    import FreeCAD
    x, y, z = frame_of(shape, turned)
    m = FreeCAD.Matrix(x.x, x.y, x.z, 0, y.x, y.y, y.z, 0, z.x, z.y, z.z, 0, 0, 0, 0, 1)
    s = shape.copy()
    s.transformShape(m)
    bb = s.BoundBox
    if turned:     # axis on x = y = 0 (the largest coaxial cylinder's center line), front face at the top
        cyl = [f for f in s.Faces if type(f.Surface).__name__ == "Cylinder" and abs(abs(f.Surface.Axis.z) - 1) < 1e-6]
        big = max(cyl, key=lambda f: f.Surface.Radius * f.Area) if cyl else None
        cx, cy = (big.Surface.Center.x, big.Surface.Center.y) if big else (0.5 * (bb.XMin + bb.XMax),
                                                                           0.5 * (bb.YMin + bb.YMax))
        s.translate(FreeCAD.Vector(-cx, -cy, -bb.ZMin))
    else:
        s.translate(FreeCAD.Vector(-bb.XMin, -bb.YMin, -bb.ZMin))
    return s, [[x.x, x.y, x.z], [y.x, y.y, y.z], [z.x, z.y, z.z]]


def hole_groups(S):
    """full concave cylinders, grouped by (axis, axis line, radius): the holes and bores"""
    groups = {}
    for i, f in enumerate(S.Faces):
        s = f.Surface
        if type(s).__name__ != "Cylinder":
            continue
        k = axis_index(s.Axis)
        if k is None or not concave(f):
            continue
        o = [j for j in range(3) if j != k]
        c = s.Center
        line = (round(c[o[0]], 2), round(c[o[1]], 2))
        r = round(s.Radius, 3)
        u0, u1, v0, v1 = f.ParameterRange
        bb = f.BoundBox
        lo, hi = (bb.XMin, bb.XMax) if k == 0 else (bb.YMin, bb.YMax) if k == 1 else (bb.ZMin, bb.ZMax)
        g = groups.setdefault((k, line, r), dict(k=k, line=line, r=r, span=0.0, lo=1e9, hi=-1e9, faces=[]))
        g["span"] += (u1 - u0)
        g["lo"], g["hi"] = min(g["lo"], lo), max(g["hi"], hi)
        g["faces"].append(i)
    return [g for g in groups.values() if g["span"] >= 2 * math.pi - 0.05]


def axis_point(g, t):
    p = [0.0, 0.0, 0.0]
    o = [j for j in range(3) if j != g["k"]]
    p[o[0]], p[o[1]] = g["line"]
    p[g["k"]] = t
    return p


def open_end(S, g, sign):
    """True if the hole opens toward +axis (sign 1) or -axis (sign -1): points just past that end, on a circle of
    0.85 r around the axis, are outside the piece (at least 3 of 4). A point on the axis alone is not enough: under
    a counterbore it falls in the smaller hole, and the counterbore was then cut from the wrong side."""
    import FreeCAD
    t = g["hi"] + 0.3 if sign > 0 else g["lo"] - 0.3
    c = axis_point(g, t)
    o = [j for j in range(3) if j != g["k"]]
    import Part
    out = 0
    ray = [0.0, 0.0, 0.0]
    ray[g["k"]] = 2000.0 * sign
    for a in (0.0, 0.5 * math.pi, math.pi, 1.5 * math.pi):
        p = list(c)
        p[o[0]] += 0.85 * g["r"] * math.cos(a)
        p[o[1]] += 0.85 * g["r"] * math.sin(a)
        if S.isInside(FreeCAD.Vector(*p), 1e-4, True):
            continue
        # and the tool's way in is clear: no metal on the line from there out of the piece (FP-40's holes open
        # into a closed cavity, which the point test alone took for an opening)
        q = FreeCAD.Vector(*p)
        try:
            if S.common(Part.makeLine(q, q + FreeCAD.Vector(*ray))).Length > 1e-3:
                continue
        except Exception:
            pass
        out += 1
    return out >= 3


def seen_from_z(S, q):
    """True if a point has a clear line to +Z or -Z: the top (A) or bottom (B) setup removes the metal there"""
    import FreeCAD
    import Part
    for sz in (1, -1):
        seg = Part.makeLine(q, q + FreeCAD.Vector(0, 0, sz * 2000.0))
        try:
            if S.common(seg).Length < 1e-3:
                return True
        except Exception:
            pass
    return False


def floors(S, k, sign, top, hole_lines):
    """flat faces looking toward the spindle (axis k, sign) below the top, that are not a counterbore's or a
    flat-bottomed hole's floor: [(index, level, closed, (wmin, wlen), face)]"""
    import FreeCAD
    import Part
    out = []
    for i, f in enumerate(S.Faces):
        if type(f.Surface).__name__ != "Plane":
            continue
        n = f.normalAt(0, 0)
        if n[k] * sign < 0.9999:
            continue
        bb = f.BoundBox
        lvl = (bb.XMax, bb.YMax, bb.ZMax)[k] if sign > 0 else (bb.XMin, bb.YMin, bb.ZMin)[k]
        if sign * lvl >= sign * top - 0.02:
            continue
        # a floor bounded only by circles coaxial with a hole is that hole's (counterbore or flat bottom)
        edges = f.OuterWire.Edges
        if all(type(e.Curve).__name__ == "Circle" for e in edges):
            o = [j for j in range(3) if j != k]
            c = edges[0].Curve.Center
            if (round(c[o[0]], 2), round(c[o[1]], 2)) in hole_lines.get(k, set()):
                continue
        # closed or open: just past each outer edge, a little above the floor, is it metal (a wall) or air?
        closed = True
        for e in edges:
            m = e.valueAt(0.5 * (e.FirstParameter + e.LastParameter))
            try:
                t = e.tangentAt(0.5 * (e.FirstParameter + e.LastParameter))
            except Exception:
                continue
            nn = FreeCAD.Vector(0, 0, 0)
            nn[k] = sign
            side = t.cross(nn)
            if side.Length < 1e-9:
                continue
            side.normalize()
            for s_ in (1, -1):
                q = m + side * (0.4 * s_)
                if f.isInside(q, 1e-3, True):
                    continue
                probe = q + nn * 0.4
                if not S.isInside(probe, 1e-4, True):
                    closed = False
                break
            if not closed:
                break
        # line of sight: from points on the floor, straight up toward the spindle, the tool must meet no metal
        nn = FreeCAD.Vector(0, 0, 0)
        nn[k] = sign
        pts = [f.CenterOfMass]
        u0, u1, v0, v1 = f.ParameterRange
        for a_, b_ in ((0.25, 0.25), (0.75, 0.25), (0.25, 0.75), (0.75, 0.75), (0.5, 0.5)):
            pts.append(f.valueAt(u0 + a_ * (u1 - u0), v0 + b_ * (v1 - v0)))
        seen = False
        for q in pts:
            if not f.isInside(q, 1e-3, True):
                continue
            seg = Part.makeLine(q + nn * 0.05, q + nn * 2000.0)
            try:
                hit = S.common(seg).Length
            except Exception:
                hit = 1.0
            if hit < 1e-3:
                seen = True
                break
        if not seen:
            continue
        if k != 2:
            # a side floor whose air is reachable from +Z or -Z was already cleared by setup A or B
            front = [q + nn * 0.5 for q in pts if f.isInside(q, 1e-3, True)]
            if front and all(seen_from_z(S, q) for q in front):
                continue
        dims = sorted([bb.XLength, bb.YLength, bb.ZLength])
        out.append((i, lvl, closed, (dims[1], dims[2]), f))
    return out


def corner_radius(S, fi, k, hole_faces=()):
    """smallest concave partial-cylinder radius standing on floor fi (the tool must be no wider than 2 r); the
    cylinders of holes drilled through the floor are not corners"""
    f = S.Faces[fi]
    rs = []
    for e in f.Edges:
        for j, g in enumerate(S.Faces):
            if j == fi or j in hole_faces or type(g.Surface).__name__ != "Cylinder":
                continue
            if axis_index(g.Surface.Axis) != k or not concave(g):
                continue
            for e2 in g.Edges:
                if e2.isSame(e):
                    rs.append(g.Surface.Radius)
    return min(rs) if rs else None


def pick_endmill(width, corner_r, depth):
    """the largest end mill that fits the floor's width and its corners and reaches its depth (a 1/2 in. long-flute
    mill past 32 mm); a corner tighter than the roughing tool's radius is left to a finishing pass (noted)"""
    for t in T.ENDMILLS:
        d = T.TOOLS[t]["d"]
        if d > 0.8 * width + 1e-6:
            continue
        if corner_r is not None and d > 2 * corner_r + 1e-6:
            continue
        if depth > T.TOOLS[t]["edge"]:
            for tl in (8, 9, 10):        # long-flute tools for deep floors, if the floor is wide enough
                if T.TOOLS[tl]["d"] <= 0.8 * width + 1e-6 and depth <= T.TOOLS[tl]["edge"] and \
                        (corner_r is None or T.TOOLS[tl]["d"] <= 2 * corner_r + 1e-6):
                    return tl
            continue
        return t
    return 5


# ------------------------------------------------------------------------------------------------- lathe profile
def lathe_profile(S, dz=0.25):
    """the turned envelope of a piece whose axis is Z (x = y = 0): per z, the outer radius (the most material out from
    the axis) and the bore radius (the least, 0 if solid on the axis), from plane sections"""
    import FreeCAD
    bb = S.BoundBox
    zs, ro, ri = [], [], []
    n = max(2, int(math.ceil((bb.ZMax - bb.ZMin) / dz)))
    for i in range(n + 1):
        z = bb.ZMin + (bb.ZMax - bb.ZMin) * (i + 0.5 * (i == 0) - 0.5 * (i == n)) / n
        try:
            wires = S.slice(FreeCAD.Vector(0, 0, 1), z)
        except Exception:
            wires = []
        pts = []
        for w in wires:
            pts += [p for p in w.discretize(Deflection=0.02)]
        if not pts:
            continue
        rad = [math.hypot(p.x, p.y) for p in pts]
        r_out = max(rad)
        on_axis = S.isInside(FreeCAD.Vector(0, 0, z), 1e-4, True)
        r_in = 0.0 if on_axis else min(rad)
        zs.append(round(z, 4))
        ro.append(round(r_out, 4))
        ri.append(round(r_in, 4))
    return dict(z=zs, r_out=ro, r_in=ri, zmin=bb.ZMin, zmax=bb.ZMax)


def revolve_envelope(prof):
    """a solid of revolution from the lathe profile (the mill's start shape for a turned and milled piece)"""
    import FreeCAD
    import Part
    zs, ro, ri = prof["z"], prof["r_out"], prof["r_in"]
    outer = [FreeCAD.Vector(r, 0, z) for r, z in zip(ro, zs)]
    inner = [FreeCAD.Vector(max(r, 0.0), 0, z) for r, z in zip(ri, zs)]
    poly = outer + inner[::-1] + [outer[0]]
    clean = [poly[0]]
    for p in poly[1:]:
        if (p - clean[-1]).Length > 1e-6:
            clean.append(p)
    face = Part.Face(Part.makePolygon(clean))
    return face.revolve(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), 360)


# ---------------------------------------------------------------------------------------------------- the CAM run
def run():
    import FreeCAD
    import Mesh
    import Part
    import Path
    import Path.Main.Job as PathJob
    import Path.Main.Stock as PathStock
    import Path.Op.Adaptive
    import Path.Op.Drilling
    import Path.Op.Helix
    import Path.Op.MillFace
    import Path.Op.Pocket
    import Path.Op.Profile
    import Path.Tool.Bit as PathToolBit
    import Path.Tool.Controller as PathToolController
    from Path.Post.scripts import linuxcnc_post

    import PathScripts.PathUtils as PathUtils
    CURRENT_TC = [None]
    _find = PathUtils.findToolController

    def _find_tc(obj, proxy, name=None):
        if CURRENT_TC[0] is not None:
            return CURRENT_TC[0]
        return _find(obj, proxy, name)
    PathUtils.findToolController = _find_tc

    os.makedirs(GDIR, exist_ok=True)
    os.makedirs(PCS, exist_ok=True)
    only = [p for p in os.environ.get("CNT_CAM_ONLY", "").split(",") if p]
    results = []
    for pc in P.machined():
        if only and pc["pid"] not in only:
            continue
        doc = FreeCAD.newDocument("cam_" + pc["pid"].replace("-", "_"))
        raw = Part.Shape()
        raw.read(os.path.join(RAW, pc["raw"] + ".brep"))
        turned = pc["process"].startswith("lathe")
        S0, R0 = orient(raw, turned)
        S0.exportBrep(os.path.join(PCS, pc["pid"] + ".brep"))
        mesh = Mesh.Mesh(S0.tessellate(0.05))
        mesh.write(os.path.join(PCS, pc["pid"] + ".stl"))
        mat = pc["mat"] if pc["mat"] in T.MAT else "6061"
        info = dict(pid=pc["pid"], name=pc["name"], process=pc["process"], mat=mat, frame=R0,
                    bbox=[round(v, 3) for v in (S0.BoundBox.XMin, S0.BoundBox.XMax, S0.BoundBox.YMin,
                                                S0.BoundBox.YMax, S0.BoundBox.ZMin, S0.BoundBox.ZMax)],
                    volume=round(S0.Volume, 2), setups=[], holes=[], notes=[])
        start = None
        if turned:
            prof = lathe_profile(S0)
            json.dump(prof, open(os.path.join(PCS, pc["pid"] + "_profile.json"), "w"))
            if pc["process"] == "lathe+mill":
                start = revolve_envelope(prof)
                start.exportBrep(os.path.join(PCS, pc["pid"] + "_start.brep"))
                Mesh.Mesh(start.tessellate(0.05)).write(os.path.join(PCS, pc["pid"] + "_start.stl"))
        S = S0
        bb = S.BoundBox
        groups = hole_groups(S)
        hole_lines = {}
        hole_faces = set()
        for g in groups:
            hole_lines.setdefault(g["k"], set()).add(g["line"])
            hole_faces.update(g["faces"])
        # threads: drawn diameter -> thread by the model's convention
        for g in groups:
            g["thread"] = T.thread_of(2 * g["r"], pc.get("conv", "major"))
            for dd_, th_ in pc.get("threads", {}).items():
                if abs(2 * g["r"] - dd_) < 0.05:
                    g["thread"] = th_
        # which setups: a turned piece's axial holes are the lathe's; everything else goes to the first setup it
        # opens toward, in the order +Z, -Z, +X, -X, +Y, -Y
        order = ["+Z", "-Z", "+X", "-X", "+Y", "-Y"]
        tops = {}
        for name in ["+Z", "-Z", "+X", "-X", "+Y", "-Y"]:
            k, sg = DIRS[name]
            tops[name] = (bb.XMax, bb.YMax, bb.ZMax)[k] if sg > 0 else -(bb.XMin, bb.YMin, bb.ZMin)[k]
        assign = {n: dict(holes=[], floors=[]) for n in order}
        lathe_holes = []
        for g in groups:
            if turned and g["k"] == 2 and abs(g["line"][0]) < 0.05 and abs(g["line"][1]) < 0.05:
                lathe_holes.append(g)
                continue
            done = False
            for n in order:
                k, sg = DIRS[n]
                if k != g["k"]:
                    continue
                if open_end(S, g, sg):
                    assign[n]["holes"].append(g)
                    done = True
                    break
            if not done:
                info["notes"].append("hole Ø%.2f on axis %s at %s opens to no setup" % (2 * g["r"], "XYZ"[g["k"]],
                                                                                       g["line"]))
        for n in order:
            k, sg = DIRS[n]
            top = (bb.XMax, bb.YMax, bb.ZMax)[k] if sg > 0 else (bb.XMin, bb.YMin, bb.ZMin)[k]
            if turned and k == 2:
                continue        # the lathe faces and shoulders everything that looks along the axis
            fl = floors(S, k, sg, top, hole_lines)
            if turned:
                # a turned piece's flats: only those the turning left (the envelope is the start shape)
                fl = [f for f in fl if not start or start.isInside(f[4].CenterOfMass + FreeCAD.Vector(
                    *[0.3 * sg if j == k else 0 for j in range(3)]), 1e-4, True)]
            assign[n]["floors"] = fl
        if not turned:
            # setup A is the side (+Z or -Z) with more to do; B the other; sides only if they have work
            a_n = "+Z" if (len(assign["+Z"]["holes"]) + len(assign["+Z"]["floors"]) >=
                           len(assign["-Z"]["holes"]) + len(assign["-Z"]["floors"])) else "-Z"
            b_n = "-Z" if a_n == "+Z" else "+Z"
            if a_n == "-Z":     # holes open both ways stay with A
                for g in list(assign["+Z"]["holes"]):
                    if open_end(S, g, -1):
                        assign["+Z"]["holes"].remove(g)
                        assign["-Z"]["holes"].append(g)
            plate_like = pc["stock"][0] in ("plate", "sheet") and abs(pc["stock"][1] - bb.ZLength) < 0.3
            need_b = (not plate_like) or assign[b_n]["holes"] or assign[b_n]["floors"]
            seq = [a_n] + ([b_n] if need_b else []) + [n for n in order[2:] if assign[n]["holes"] or assign[n]["floors"]]
        else:
            seq = [n for n in order if assign[n]["holes"] or assign[n]["floors"]]
            sil = None
            for f in S.Faces:
                if type(f.Surface).__name__ == "Plane" and abs(abs(f.normalAt(0, 0).z) - 1) < 1e-3:
                    try:
                        a_ = Part.Face(f.OuterWire).Area
                    except Exception:
                        continue
                    sil = max(sil or 0.0, a_)
            disc = math.pi * max(prof["r_out"]) ** 2
            info["silhouette_vs_disc"] = [round(sil or 0.0, 1), round(disc, 1)]
            if pc["process"] == "lathe+mill" and sil and sil < 0.97 * disc:
                if "+Z" not in seq:
                    seq.insert(0, "+Z")
                info["mill_outline_on"] = "+Z"
            if pc["process"] == "lathe":
                for n in seq:
                    info["notes"].append("a lathe-only piece has mill work on %s: %d holes, %d floors (added as a "
                                         "mill setup)" % (n, len(assign[n]["holes"]), len(assign[n]["floors"])))
        # stock in the piece frame
        kind, dims, stock_src = pc["stock"]
        plate = kind in ("plate", "sheet") and abs(dims - bb.ZLength) < 0.3
        if turned:
            sb = start.BoundBox if start else bb
            stock_part = (sb.XMin, sb.XMax, sb.YMin, sb.YMax, sb.ZMin, sb.ZMax)
        elif plate:
            stock_part = (bb.XMin - 5.0, bb.XMax + 5.0, bb.YMin - 5.0, bb.YMax + 5.0, bb.ZMin, bb.ZMax)
        else:
            ext = [bb.XLength, bb.YLength, bb.ZLength]
            want = [e + 3.0 for e in ext]                      # 1.5 mm a side to clean up
            z_fixed = False                                    # the bar's or plate's own size sets the stock's height
            if kind == "bar":
                order_ = sorted(range(3), key=lambda i: ext[i])  # the two smaller sides take the bar's section
                sec = sorted(dims)
                if sec[0] >= ext[order_[0]] - 0.05 and sec[1] >= ext[order_[1]] - 0.05:
                    want[order_[0]], want[order_[1]] = sec[0], sec[1]
                    want[order_[2]] = ext[order_[2]] + 3.0       # saw-cut length
                    z_fixed = order_[2] != 2
                else:
                    info["notes"].append("bar %.1f x %.1f is smaller than the piece's %.1f x %.1f: stock taken as "
                                         "the piece + 3 mm" % (sec[0], sec[1], ext[order_[0]], ext[order_[1]]))
            elif kind == "plate":
                want[2] = max(dims, ext[2] + 1.0)
                z_fixed = dims >= ext[2] + 1.0
            extra_z = want[2] - ext[2]
            if z_fixed and extra_z - 1.0 < SKIN:
                # The stock's height is the bar's: the skin under the piece is what the bar leaves after 1 mm on top.
                # Before this, the skin was always 6 mm, so 13 pieces were programmed on stock thicker than the bar
                # named for them (FP-34: a 16 mm box from a 1/2 in. bar)
                below = extra_z - 1.0
                if below < MIN_SKIN:
                    info["notes"].append("the %s leaves %.1f mm under the piece, less than the %.0f mm needed to hold "
                                         "it: programmed on a %.1f mm skin, so the stock must be %.1f mm, thicker "
                                         "than named" % (kind, below, MIN_SKIN, SKIN, ext[2] + SKIN + 1.0))
                    below = SKIN
                elif below < SKIN - 0.05:
                    info["notes"].append("held on a %.1f mm skin: the %s leaves no room for %.0f mm" % (
                        below, kind, SKIN))
            else:
                below = max(SKIN, 0.5 * extra_z)
            above = max(1.0, want[2] - ext[2] - below)
            stock_part = (bb.XMin - 0.5 * (want[0] - ext[0]), bb.XMax + 0.5 * (want[0] - ext[0]),
                          bb.YMin - 0.5 * (want[1] - ext[1]), bb.YMax + 0.5 * (want[1] - ext[1]),
                          bb.ZMin - below, bb.ZMax + above)
        info.update(stock_part=[round(v, 3) for v in stock_part], plate=plate, stock=stock_src,
                    lathe_holes=[dict(d=round(2 * g["r"], 3), depth=round(g["hi"] - g["lo"], 3), z=(g["lo"], g["hi"]),
                                      thread=g["thread"]) for g in lathe_holes])
        for g in groups:
            info["holes"].append(dict(d=round(2 * g["r"], 3), axis="XYZ"[g["k"]], line=g["line"],
                                      depth=round(g["hi"] - g["lo"], 3), thread=g["thread"]))
        letters = "ABCDEFGH"
        for si, up in enumerate(seq):
            name = "%s_%s" % (pc["pid"], letters[si + (1 if turned else 0)])
            R = ROT[up]
            shp = S.copy()
            shp.transformShape(FreeCAD.Matrix(R[0][0], R[0][1], R[0][2], 0, R[1][0], R[1][1], R[1][2], 0,
                                              R[2][0], R[2][1], R[2][2], 0, 0, 0, 0, 1))
            model = doc.addObject("Part::Feature", name.replace("-", "_") + "_model")
            model.Shape = shp
            doc.recompute()
            job = PathJob.Create("Job_" + name.replace("-", "_"), [model])
            job.PostProcessor = "linuxcnc"
            job.PostProcessorArgs = "--no-show-editor --precision 3"
            for tc in list(job.Tools.Group):
                job.Tools.removeObject(tc)
            # the stock this setup starts from: the blank (first setup), or the blank with the earlier setups' work
            # (taken as the blank: FreeCAD only needs its box)
            sx0, sy0, sz0, sL, sW, sH = setup_box(up, stock_part)
            old = job.Stock
            job.Stock = PathStock.CreateBox(job, FreeCAD.Vector(sL, sW, sH),
                                            FreeCAD.Placement(FreeCAD.Vector(sx0, sy0, sz0), FreeCAD.Rotation()))
            doc.removeObject(old.Name)
            base = job.Model.Group[0]
            doc.recompute()
            SS = base.Shape
            sbb = SS.BoundBox
            stock_top = sz0 + sH
            top_z = sbb.ZMax
            tcs = {}
            ops = []
            errors = []

            def tc_for(t):
                if t in tcs:
                    CURRENT_TC[0] = tcs[t]
                    return tcs[t]
                v = T.TOOLS[t]
                shape_file = {"endmill": "endmill.fcstd", "drill": "drill.fcstd", "chamfer": "chamfer.fcstd"}[v["shape"]]
                bit = PathToolBit.Factory.Create("T%d" % t, shape_file)
                bit.Diameter = v["d"]
                if hasattr(bit, "Length"):
                    bit.Length = v["length"]
                if v["shape"] == "endmill" and hasattr(bit, "CuttingEdgeHeight"):
                    bit.CuttingEdgeHeight = v["edge"]
                tc = PathToolController.Create("TC%d_%s" % (t, job.Name), bit, t)
                f = T.feed_mm_min(t, mat)
                tc.HorizFeed = "%f mm/min" % f
                tc.VertFeed = "%f mm/min" % (f if v["shape"] in ("drill", "chamfer") else 0.5 * f)
                tc.HorizRapid = "%f mm/min" % T.RAPID_MM_MIN
                tc.VertRapid = "%f mm/min" % T.RAPID_MM_MIN
                tc.SpindleSpeed = T.rpm(t, mat)
                tc.SpindleDir = "Forward"
                job.Proxy.addToolController(tc)
                tcs[t] = tc
                CURRENT_TC[0] = tc
                return tc

            def set_depths(op, start_=None, final=None, step=None):
                for prop, val in (("StartDepth", start_), ("FinalDepth", final), ("StepDown", step)):
                    if val is not None and hasattr(op, prop):
                        op.setExpression(prop, None)
                        setattr(op, prop, val)

            def finish(op, label, t, meta):
                op.Label = GU.clean_label(label)
                op.ToolController = tc_for(t)
                if hasattr(op, "CoolantMode"):
                    op.CoolantMode = "Flood"
                ops.append((op, dict(label=op.Label, tool=t, tool_name=T.TOOLS[t]["name"],
                                     rpm=round(T.rpm(t, mat)), feed_mm_min=round(T.feed_mm_min(t, mat), 1), **meta)))

            def attempt(label, fn):
                try:
                    fn()
                except Exception as e:
                    import traceback
                    tb = traceback.extract_tb(e.__traceback__)[-1]
                    errors.append(dict(label=label, error="%s: %s (%s:%d)" % (type(e).__name__, e,
                                                                              os.path.basename(tb.filename), tb.lineno)))

            def face_name(fs):
                for i, f in enumerate(SS.Faces):
                    if f.isSame(fs):
                        return "Face%d" % (i + 1)
                # transformed copies are not the same TShape: match by center and area
                c = fs.CenterOfMass
                for i, f in enumerate(SS.Faces):
                    if abs(f.Area - fs.Area) < 1e-6 * max(1.0, fs.Area) and (f.CenterOfMass - c).Length < 1e-4:
                        return "Face%d" % (i + 1)
                return None

            def moved(face):
                g = face.copy()
                g.transformShape(FreeCAD.Matrix(R[0][0], R[0][1], R[0][2], 0, R[1][0], R[1][1], R[1][2], 0,
                                                R[2][0], R[2][1], R[2][2], 0, 0, 0, 0, 1))
                return g

            big = max(sbb.XLength, sbb.YLength)
            small_side = min(sbb.XLength, sbb.YLength)
            first = ((si == 0) and not turned) or (turned and info.get("mill_outline_on") == up)
            # 1. face the top
            if stock_top - top_z > 0.02:
                def _face():
                    t = 1 if big > 40 else (2 if small_side > 10 else 3)
                    tc_for(t)
                    cand = [(i, f) for i, f in enumerate(SS.Faces) if type(f.Surface).__name__ == "Plane"
                            and f.normalAt(0, 0).z > 0.999 and abs(f.BoundBox.ZMax - top_z) < 0.01]
                    if not cand:
                        return
                    i, f = max(cand, key=lambda c: c[1].Area)
                    op = Path.Op.MillFace.Create("Face", parentJob=job)
                    op.Base = [(base, ["Face%d" % (i + 1)])]
                    op.BoundaryShape = "Stock"
                    op.StepOver = 70
                    op.ClearEdges = True
                    op.ZigZagAngle = 0.0
                    set_depths(op, stock_top, top_z, max(0.5, min(STEP.get(t, 2.0) * (0.5 if mat == "304" else 1),
                                                                   stock_top - top_z)))
                    finish(op, "Face top %.2f to z %.2f" % (stock_top, top_z), t, dict(kind="face"))
                attempt("face", _face)
            # 2. the outside (first setup of a milled piece)
            if first:
                def _outline():
                    # every horizontal face: Adaptive fuses their outer wires into one region, the piece's
                    # silhouette. The largest face's outline alone was smaller than the silhouette wherever another
                    # level reached further out, and the voxel check found the outside pass cutting there.
                    flat = []
                    for i, f in enumerate(SS.Faces):
                        if type(f.Surface).__name__ != "Plane" or abs(abs(f.normalAt(0, 0).z) - 1) > 1e-3:
                            continue
                        try:
                            a_ = Part.Face(f.OuterWire).Area
                        except Exception:
                            continue
                        if a_ > 0.5:
                            flat.append((i, a_))
                    if not flat:
                        raise ValueError("no horizontal face to take the outline from")
                    t = 2 if small_side >= 30 else (3 if small_side >= 8 else 4)
                    depth = top_z - sbb.ZMin
                    if depth > T.TOOLS[t]["edge"] and t == 2:
                        t = 8
                    tc_for(t)
                    op = Path.Op.Adaptive.Create("Adaptive", parentJob=job)
                    op.Base = [(base, ["Face%d" % (i + 1) for i, _ in sorted(flat, key=lambda c: -c[1])])]
                    op.Side = "Outside"
                    op.OperationType = "Clearing"
                    op.UseOutline = True
                    op.StepOver = 12
                    op.Tolerance = 0.1
                    z_to = sbb.ZMin - (0.3 if plate else 0.0)
                    set_depths(op, top_z, z_to, ADAPT_STEP.get(t, 6.0) * (0.5 if mat in ("304", "ceramic") else 1))
                    finish(op, "Outside, adaptive, z %.2f to %.2f" % (top_z, z_to), t,
                           dict(kind="outline", safe_z="adaptive"))
                attempt("outline", _outline)
            # 3. floors (pockets and steps), deepest last
            for (fi, lvl, closed, (wmin, wlen), f0) in sorted(assign[up]["floors"], key=lambda c: -abs(c[1])):
                def _floor(fi=fi, closed=closed, wmin=wmin, f0=f0):
                    fm = moved(f0)
                    n = face_name(fm)
                    if n is None:
                        raise ValueError("floor face not found after the setup's turn")
                    z_floor = fm.BoundBox.ZMax
                    cr = corner_radius(S, fi, DIRS[up][0], hole_faces)
                    # the walls standing on this floor end at z_wall: no metal above it over this floor
                    z_wall = z_floor
                    for e in f0.Edges:
                        for j, g in enumerate(S.Faces):
                            if j == fi:
                                continue
                            if any(e2.isSame(e) for e2 in g.Edges):
                                z_wall = max(z_wall, moved(g).BoundBox.ZMax)
                    z_start = min(top_z, z_wall) if z_wall > z_floor + 0.05 else top_z
                    depth = z_start - z_floor
                    # metal over the floor inside its own outline (a lintel, a collar): a 2.5-D floor program from
                    # this side would cut it, as the voxel check found on FP-21, FP-35 and FP-52. Not programmed here;
                    # a side setup or a design change has to make it.
                    try:
                        over = SS.common(fm.extrude(FreeCAD.Vector(0, 0, top_z - z_floor + 1.0))).Volume
                    except Exception:
                        over = 0.0
                    if over > 1.0:
                        info["notes"].append("%s: the floor at z %.2f (%.0f x %.0f mm) has %.0f mm3 of the piece over it "
                                             "(an overhang): not programmed from this side; a side setup or a design "
                                             "change has to make it" % (name, z_floor, wmin, wlen, over))
                        info.setdefault("unprogrammed", []).append(dict(setup=name, z=round(z_floor, 2),
                                                                        size=[round(wmin, 1), round(wlen, 1)],
                                                                        overhang_mm3=round(over, 1), tool=None))
                        return
                    t = pick_endmill(wmin, cr, depth)
                    t_rough = pick_endmill(wmin, None, depth)
                    if t_rough != t and T.TOOLS[t_rough]["d"] >= 2.5 * T.TOOLS[t]["d"]:
                        # rough with the tool the floor's width allows; the tight corners need a finishing pass
                        info["notes"].append("%s: corners R%.2f on the floor at z %.2f are left for a Ø%.1f "
                                             "finishing pass (roughed with Ø%.2f)" % (
                                                 name, cr, z_floor, 2 * cr, T.TOOLS[t_rough]["d"]))
                        t = t_rough
                    if depth > T.TOOLS[t]["edge"] + 0.01:
                        info["notes"].append("%s: the floor at z %.2f (%.0f x %.0f mm) sits %.1f mm under its walls' top, "
                                             "past the Ø%.2f end mill's %.0f mm flutes: not programmed; check the piece: "
                                             "a recognition artifact, or a feature that needs a design change" % (
                                                 name, z_floor, wmin, wlen, depth, T.TOOLS[t]["d"],
                                                 T.TOOLS[t]["edge"]))
                        info.setdefault("unprogrammed", []).append(dict(setup=name, z=round(z_floor, 2),
                                                                        size=[round(wmin, 1), round(wlen, 1)],
                                                                        depth=round(depth, 1), tool=t))
                        return
                    tc_for(t)
                    # an island standing on the floor (FP-52's posts): MillFace's face region ignores it and mills
                    # it away, and its ExcludeRaisedAreas gives no path at all in FreeCAD 1.0.2; Pocket keeps it
                    # The test is the metal standing inside the inner wire just above the floor, not its center:
                    # FP-34's pad has its M6 hole at the center, so a center test called it a hole and the step pass
                    # milled the pad away (voxel check, 0.06 cm3)
                    islands = False
                    for w in fm.Wires[1:]:
                        try:
                            f_ = Part.Face(w)
                            f_.translate(FreeCAD.Vector(0, 0, z_floor + 0.05 - f_.BoundBox.ZMin))
                            v_ = SS.common(f_.extrude(FreeCAD.Vector(0, 0, 0.5))).Volume
                        except Exception:
                            continue
                        if v_ > max(0.5, 0.02 * f_.Area * 0.5):
                            islands = True
                    if closed or islands:
                        op = Path.Op.Pocket.Create("Pocket", parentJob=job)
                        op.Base = [(base, [n])]
                        op.OffsetPattern = "Offset"
                        op.StepOver = 45
                        kind_ = "pocket" if closed else "step"
                    else:
                        op = Path.Op.MillFace.Create("Face", parentJob=job)
                        op.Base = [(base, [n])]
                        op.BoundaryShape = "Face Region"
                        op.StepOver = 40
                        # ClearEdges would push the tool 0.51 D past every edge of the face, walls included (FreeCAD
                        # 1.0.2 MillFace): the voxel check found it cutting up to 8.7 mm into the walls beside steps.
                        # As in digital-alloy-lab, keep the tool inside the face; the strip it leaves along an open
                        # edge is reported by sim.py as material left.
                        op.ClearEdges = False
                        kind_ = "step"
                    set_depths(op, z_start, z_floor, STEP.get(t, 1.0) * (0.5 if mat in ("304", "ceramic") else 1))
                    # rapids between regions at the stock's top, not just over the floor's own walls (the voxel
                    # check found Pocket's default safe height taking the tool through FP-52's posts)
                    for prop, val in (("SafeHeight", stock_top + 2.0), ("ClearanceHeight", stock_top + 5.0)):
                        if hasattr(op, prop):
                            op.setExpression(prop, None)
                            setattr(op, prop, val)
                    finish(op, "%s floor at z %.2f from %.2f, %.0f x %.0f mm" % (
                        "Pocket" if closed else "Step", z_floor, z_start, wmin, wlen), t,
                        dict(kind=kind_, corner_r=round(cr, 2) if cr else None))
                attempt("floor %d" % fi, _floor)
            # 4. holes: bores and counterbores (helix), then drills, biggest first within a depth
            hs = sorted(assign[up]["holes"], key=lambda g: -g["r"])
            for g in hs:
                def _hole(g=g):
                    pts = [axis_point(g, g["lo"]), axis_point(g, g["hi"])]
                    a = [rot(up, p) for p in pts]
                    z_hi, z_lo = max(a[0][2], a[1][2]), min(a[0][2], a[1][2])
                    x, y = a[0][0], a[0][1]
                    through = z_lo <= sbb.ZMin + 0.01
                    names = []
                    for i, f in enumerate(SS.Faces):
                        s_ = f.Surface
                        if type(s_).__name__ != "Cylinder" or abs(abs(s_.Axis.z) - 1) > 1e-6:
                            continue
                        if abs(s_.Radius - g["r"]) > 1e-3 or math.hypot(s_.Center.x - x, s_.Center.y - y) > 0.02:
                            continue
                        names.append("Face%d" % (i + 1))
                    if not names:
                        raise ValueError("hole Ø%.2f faces not found in the turned model" % (2 * g["r"]))
                    d_draw = 2 * g["r"]
                    # a blind hole whose bottom is flat (a counterbore's floor, a flat-bottomed hole): a drill's
                    # point would cut below it, so it is milled with an end mill on a helix when one fits
                    flat_bottom = False
                    if not through:
                        for nm in names:
                            cf = SS.getElement(nm)
                            for e in cf.Edges:
                                if abs(e.BoundBox.ZMax - z_lo) > 0.02 or abs(e.BoundBox.ZMin - z_lo) > 0.02:
                                    continue
                                for fa in SS.ancestorsOfType(e, Part.Face):
                                    if (not fa.isSame(cf) and type(fa.Surface).__name__ == "Plane"
                                            and fa.normalAt(0, 0).z > 0.999):
                                        flat_bottom = True
                    fits = [t_ for t_ in (2, 3, 4, 5) if T.TOOLS[t_]["d"] <= 0.75 * d_draw
                            and T.TOOLS[t_]["edge"] >= z_hi - z_lo + 0.5]
                    helix_small = flat_bottom and not g["thread"] and d_draw <= DRILL_MAX_D and bool(fits)
                    if flat_bottom and not g["thread"] and d_draw <= DRILL_MAX_D and not fits:
                        info["notes"].append("%s: the flat-bottomed hole Ø%.2f at %.1f %.1f is drilled; no end mill "
                                             "fits it, so its floor needs a flat-bottom drill or a counterbore tool"
                                             % (name, d_draw, x, y))
                    if d_draw > DRILL_MAX_D or helix_small:
                        t = (2 if d_draw >= 20 else (3 if d_draw >= 9 else 4)) if not helix_small else fits[0]
                        tc_for(t)
                        op = doc.addObject("Path::FeaturePython", "Helix")
                        op.Proxy = Path.Op.Helix.ObjectHelix(op, "Helix", job)
                        op.Base = [(base, names[:1])]
                        op.StartRadius = 0.0
                        op.StepOver = 40
                        op.Direction = "CCW"
                        op.StartSide = "Inside"
                        z_end = z_lo - (0.5 if through else 0.0)
                        set_depths(op, z_hi + 1.0, z_end, 1.0 if mat != "304" else 0.5)
                        finish(op, "Bore Ø%.2f%s, helix z %.2f to %.2f" % (
                            d_draw, " (flat bottom)" if helix_small else "", z_hi, z_end), t,
                               dict(kind="bore", holes=1))
                        return
                    thr = g["thread"]
                    dd = T.TAP_DRILL[thr] if thr else T.std_drill(d_draw)
                    t = T.drill_tool(round(dd, 2))
                    tc_for(t)
                    op = doc.addObject("Path::FeaturePython", "Drill")
                    op.Proxy = Path.Op.Drilling.ObjectDrilling(op, "Drill", job)
                    op.Base = [(base, names[:1])]
                    op.RetractMode = "G98"
                    op.PeckEnabled = True
                    op.setExpression("PeckDepth", None)
                    op.PeckDepth = max(0.5, dd * (1.0 if (z_hi - z_lo) < 4 * dd or through else 0.5))
                    final = (z_lo - 0.3 * dd - 0.5) if through else (z_lo - 0.3 * dd)
                    set_depths(op, z_hi, final)
                    op.setExpression("RetractHeight", None)
                    op.RetractHeight = z_hi + 2.0
                    finish(op, "Drill Ø%.2f%s at %.1f %.1f, z %.2f to %.2f" % (
                        dd, (" for %s tap" % thr) if thr else "", x, y, z_hi, final), t,
                        dict(kind="drill", holes=1, thread=thr, tap_depth=round(z_hi - z_lo, 2) if thr else None))
                attempt("hole Ø%.2f" % (2 * g["r"]), _hole)

            doc.recompute()
            posted, cur, metas = [], None, []
            for op, meta in ops:
                if meta.get("safe_z") == "adaptive":
                    try:
                        meta["safe_z"] = float(op.SafeHeight.Value)
                    except Exception:
                        meta["safe_z"] = stock_top + 1.0
                meta["freecad_cycle_time"] = getattr(op, "CycleTime", None)
                meta["commands"] = len(op.Path.Commands)
                if meta["commands"] == 0:
                    meta["error"] = "operation produced no path"
                    metas.append(meta)
                    continue
                if op.ToolController.ToolNumber != cur:
                    posted.append(op.ToolController)
                    cur = op.ToolController.ToolNumber
                posted.append(op)
                metas.append(meta)
            job.recompute()
            gpath = os.path.join(GDIR, name + ".ngc")
            text = ""
            if posted:
                text = linuxcnc_post.export(posted, gpath, "--no-show-editor --precision 3") or open(gpath).read()
                with open(gpath, "w") as fh:
                    fh.write(text)
            times, ntc = GU.gcode_times(text) if text else ({}, 0)
            tot = dict(feed_s=0.0, rapid_s=0.0)
            for m in metas:
                g_ = times.get(m["label"])
                if g_:
                    m["cut_min"] = round(g_["feed_s"] / 60, 2)
                    m["rapid_min"] = round(g_["rapid_s"] / 60, 2)
                    tot["feed_s"] += g_["feed_s"]
                    tot["rapid_s"] += g_["rapid_s"]
            taps = sum(1 for m in metas if m.get("thread"))
            info["setups"].append(dict(
                setup=name, up=up, rotation=[list(r) for r in R],
                stock_box_setup=[round(v, 3) for v in (sx0, sy0, sz0, sL, sW, sH)],
                gcode=os.path.relpath(gpath, HERE) if posted else None, ops=metas, errors=errors, tool_changes=ntc,
                taps=taps, cut_min=round(tot["feed_s"] / 60, 2), rapid_min=round(tot["rapid_s"] / 60, 2),
                total_min=round((tot["feed_s"] + tot["rapid_s"]) / 60, 2)))
            print("%-8s %-3s ops %2d errors %d empty %d  %.1f min" % (
                name, up, len(metas), len(errors), sum(1 for m in metas if m.get("error")),
                (tot["feed_s"] + tot["rapid_s"]) / 60), flush=True)
            for e in errors:
                print("     ERROR", e["label"], e["error"][:200], flush=True)
            for m in metas:
                if m.get("error"):
                    print("     EMPTY", m["label"], flush=True)
        for nn in info["notes"]:
            print("     NOTE", nn, flush=True)
        results.append(info)
        FreeCAD.closeDocument(doc.Name)
    return FreeCAD.Version(), results


def main():
    version, results = run()
    d = os.path.join(HERE, "out", "cam")
    os.makedirs(d, exist_ok=True)
    for r in results:
        r["freecad"] = ".".join(version[:3]) + " (" + version[3] + ")"
        r["tools"] = {("T%d" % t): dict(v) for t, v in sorted(T.TOOLS.items())
                      if any(m["tool"] == t for s_ in r["setups"] for m in s_["ops"])}
        json.dump(r, open(os.path.join(d, r["pid"] + ".json"), "w"), indent=1)
        print("wrote", r["pid"])


if __name__ == "__main__":
    main()
