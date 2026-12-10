"""3-D feature points of the G200X reconstruction as functions of its parameters (mm, instrument frame:
origin on the floor at the center of the lower cabinet's front face, +x to the operator's right, +y into the
cabinet, +z up). Used by fit_views.py to fit the parameters and every camera to annotated image points.

Only the parameters a view can see are fitted; W (32 in, the G200 site guide) fixes the scale."""
from __future__ import annotations

import numpy as np

W = 813.0

# start values (build.py before this fit) and the parameters the fit may move
START = dict(
    D=915.0, feet_h=44.0, zc=852.0,                 # depth, plinth top (body bottom), enclosure floor (cabinet top)
    fy=22.0, lip_z=1227.0, slant_y=330.0, tz=1559.0, hy=795.0, sz=1385.0, y6=180.0,   # lid hexagon
    sv=60.0, t_wall=50.0,                           # fixed wall: front edge height, wall thickness
    w_in=12.0,                                      # fixed wall: top face's outer edge inside the cabinet's side
    wy0=30.0, wy1=60.0,                             # fixed wall front edge: y at the floor and at its top (zc + sv)
    wsz=1385.0,                                     # fixed wall: z of the split line's top at y = hy (the lid's skirt laps it)
    tile_b=22.0,                                    # white border around the purple panels (lid and fixed wall)
    hdy=0.0, hdz=0.0,                               # hinge axis offset from the lid's top-rear corner
    win_x0=-187.0, win_x1=163.0, win_z0=1055.0, win_z1=1175.0,
    latch_x=345.0, latch_z=410.0,                   # door latch center (front face)
    iso_w=457.0, iso_yf=146.0, iso_h=117.0, iso_tp=25.0, iso_x=0.0,   # isolator width, front y, height, top plate, x offset
    fr_w=600.0, fr_yf=230.0, fr_d=360.0, fr_wall=400.0, fr_dome=45.0,   # frame
    arch_w=500.0, arch_top=1237.0,
)


def _lid_hex(p):
    return {"L1": (p["fy"], p["zc"]), "L2": (p["fy"], p["lip_z"]), "L3": (p["slant_y"], p["tz"]),
            "L4": (p["hy"], p["tz"]), "L5": (p["hy"], p["sz"]), "L6": (p["y6"], p["zc"])}


def inset(poly, d):
    """Offset a polygon [(y, z), ...] inward by d (mitered corners; works at reflex vertices too)."""
    pts = np.array(poly, float); n = len(pts)
    area = 0.5 * sum(pts[i, 0] * pts[(i + 1) % n, 1] - pts[(i + 1) % n, 0] * pts[i, 1] for i in range(n))
    sgn = 1.0 if area > 0 else -1.0
    lines = []
    for i in range(n):
        e = pts[(i + 1) % n] - pts[i]; e = e / np.linalg.norm(e)
        lines.append((pts[i] + d * sgn * np.array([-e[1], e[0]]), e))
    out = []
    for i in range(n):
        (p1, e1), (p2, e2) = lines[i - 1], lines[i]
        t_, _ = np.linalg.solve(np.array([e1, -e2]).T, p2 - p1)
        out.append(tuple(p1 + t_ * e1))
    return out


def fixed_wall(p):
    """Fixed side wall (seen whole only with the lid up): a low front edge from (wy0, zc) to (wy1, zc + sv), then
    the split line up to the foot of the lid's rear edge (hy, sz), the strip behind the hinge line, the rear edge."""
    return [(p["wy0"], p["zc"]), (p["D"], p["zc"]), (p["D"], p["tz"]), (p["hy"], p["tz"]), (p["hy"], p["wsz"]),
            (p["wy1"], p["zc"] + p["sv"])]


def rot_lid(p, yz, deg):
    """Open the lid by deg about the hinge axis (parallel to x), lifting the front edge."""
    if deg == 0:
        return yz
    th = np.radians(deg)
    hy, hz = p["hy"] + p["hdy"], p["tz"] + p["hdz"]
    dy, dz = yz[0] - hy, yz[1] - hz
    return (hy + dy * np.cos(th) + dz * np.sin(th), hz - dy * np.sin(th) + dz * np.cos(th))


def points(p: dict, lid_deg: float = 0.0) -> dict:
    """Named 3-D points for parameter dict p (missing keys from START) with the lid at lid_deg."""
    q = dict(START); q.update(p); p = q
    hx = W / 2
    P = {}
    D, fh, zc = p["D"], p["feet_h"], p["zc"]
    # lower cabinet (front face y = 0; the side faces continue up the enclosure walls)
    for s, n in ((-1, "L"), (1, "R")):
        P[f"cF{n}b"] = (s * hx, 0.0, fh)            # front corner at the body bottom (top of the recessed plinth)
        P[f"cF{n}t"] = (s * hx, 0.0, zc)            # front corner at the cabinet top (enclosure floor level)
        P[f"cR{n}b"] = (s * hx, D, fh)              # rear corner at the body bottom
        P[f"cR{n}t"] = (s * hx, D, zc)              # rear corner at the cabinet top (side face, cabinet/wall line)
        P[f"eF{n}b"] = (s * hx, p["fy"], zc)        # enclosure front-bottom corner (lid lip foot when closed)
        # fixed side wall below the split line
        P[f"w{n}6"] = (s * hx, p["wy0"], zc)         # foot of the fixed wall's front edge
        P[f"w{n}5"] = (s * hx, p["hy"], p["wsz"])    # upper end of the fixed wall's split edge
        P[f"w{n}4"] = (s * hx, p["hy"], p["tz"])     # top of the fixed wall at the hinge line
        P[f"w{n}6b"] = (s * hx, p["wy1"], zc + p["sv"])  # top of the fixed wall's short front edge (start of its split edge)
        xi = s * (hx - p["t_wall"])                  # inner face of the fixed wall
        P[f"w{n}5i"] = (xi, p["hy"], p["wsz"])
        P[f"w{n}6bi"] = (xi, p["wy1"], zc + p["sv"])
        xo = s * (hx - p["w_in"])                    # the fixed enclosure's outer face (under the closed lid's skirt)
        P[f"w{n}5o"] = (xo, p["hy"], p["wsz"])
        P[f"w{n}6bo"] = (xo, p["wy1"], zc + p["sv"])
        P[f"eR{n}t"] = (xo, D, p["tz"])              # fixed enclosure's rear-top corner
        P[f"eR{n}b"] = (xo, D, zc)                   # and its rear-bottom corner, on the cabinet's top
        # lid hexagon, rotated
        for k, yz in _lid_hex(p).items():
            y, z = rot_lid(p, yz, lid_deg)
            P[f"{k}{n}"] = (s * hx, y, z)
        # purple panel (tile area) corners: lid T1..T6 (inset of L1..L6), fixed wall F6, F2, F3, F4, F5
        for k, yz in zip(("T1", "T2", "T3", "T4", "T5", "T6"), inset(list(_lid_hex(p).values()), p["tile_b"])):
            y, z = rot_lid(p, yz, lid_deg)
            P[f"{k}{n}"] = (s * hx, y, z)
        for k, yz in zip(("Fa", "F2", "F3", "F4", "F5", "Fb"), inset(fixed_wall(p), p["tile_b"])):
            P[f"{k}{n}"] = (xo, yz[0], yz[1])        # on the wall's outer face, w_in inside the cabinet's side
    # window on the lip (closed: plane y = fy)
    for nm, x, z in (("winTL", p["win_x0"], p["win_z1"]), ("winTR", p["win_x1"], p["win_z1"]),
                     ("winBL", p["win_x0"], p["win_z0"]), ("winBR", p["win_x1"], p["win_z0"])):
        y, z2 = rot_lid(p, (p["fy"], z), lid_deg)
        P[nm] = (x, y, z2)
    P["latch"] = (p["latch_x"], 0.0, p["latch_z"])
    # isolator (front face)
    iw, iy, ih, tp = p["iso_w"], p["iso_yf"], p["iso_h"], p["iso_tp"]
    for s, n in ((-1, "L"), (1, "R")):
        xx = p["iso_x"] + s * iw / 2
        P[f"iF{n}t"] = (xx, iy, zc + ih)                 # top front corner (top of the platform)
        P[f"iF{n}m"] = (xx, iy, zc + ih - tp)            # platform's lower front corner
        P[f"iF{n}b"] = (xx, iy, zc)                      # bottom front corner
    # frame: arch corners at the inner floor on the front face, arch top at the center of the front face
    ftop = zc + ih
    P["archTC"] = (0.0, p["fr_yf"], p["arch_top"])
    P["frTopC"] = (0.0, p["fr_yf"] + p["fr_d"] / 2, ftop + p["fr_wall"] + p["fr_dome"])
    return {k: np.asarray(v, float) for k, v in P.items()}
