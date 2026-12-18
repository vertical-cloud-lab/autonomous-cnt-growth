#!/usr/bin/env python3
"""The charging spot as MiR documents it (PR 70, ping G: Sterling's "13 mm short? Why not fix this?").

What the 13 mm was: the plan's stop point, not a shortfall MiR would see. `design/robotics/cad/model.py` parked the
MiR250's front bumper a fixed 13 mm from the MiR Charge 48V's face, and the old check only asked that the station's
contact strips lie somewhere under the robot's footprint (true for any stop point within about 80 mm). The cell also
drew the station as a box with its charging plate centered, while MiR's station has the plate 192 mm right of center,
beside the VL-marker's V recess (operating guide Fig. 4.1; `cad/library/mobile-industrial-robots/mir-charge-48v`).

MiR defines docking by the contacts: the robot finds the VL-marker from about 1 m out, drives onto the charging plate
until the pads under its front sit on the plate's contacts, and charging starts only after a handshake over the two
inner (CAN) contacts (MiRCharge 48V operating guide v1.3, pp. 14, 17 to 19). The bumper gap is whatever that leaves.

So the docked pose here comes from that rule (each of the robot's four pads centered along the short CAN strips), and
`check()` tests it against MiR's published numbers (MiR250 Specifications, 2023):
- every pad wholly on its strip at MiR's VL-marker docking accuracy, +/-3 mm in x and in y (p. 4);
- the bumper clear of the station's face at the worst docking error (the cell's 1.5 mm collision threshold);
- the free space MiR asks for: 2,800 mm in front of a charger (p. 5, default footprint and SICK safety
  configuration) and 550 mm to each side of a MiR Charge 48V (p. 8), and 700 mm to the right and 350 mm to the left
  of the marker to an adjacent wall (p. 7);
- MiR's docking and undocking times, up to 44 s and 8 s (p. 5), used by plan.py for S4 and for S1's undock;
- the plate (and its contacts) lower than the robot's 25 to 28 mm ground clearance (p. 1). The robot drives over the
  plate by design, so the collision check leaves the plate out (the robot's collision shape is its convex hull, which
  reaches the floor between the wheels) and this rule stands in for it.

Units mm, s and degrees; world frame as in design/robotics/cad/model.py (x east, y north). The station hangs on the
east wall facing west, so its local +x (out of the wall) is world -x and its local +y (right when facing it) is
world -y.
"""
from __future__ import annotations

import math
from pathlib import Path

MIR = dict(   # MiR's published numbers; page numbers in the MiR250 Specifications PDF (2023) unless noted
    dock_acc_x=(3.0, "MiR250 Specifications p. 4: docking to a VL-marker, +/-3 mm on the x-axis"),
    dock_acc_y=(3.0, "MiR250 Specifications p. 4: docking to a VL-marker, +/-3 mm on the y-axis"),
    front_space=(2800.0, "MiR250 Specifications p. 5: minimum space required in front of chargers, default "
                         "footprint and SICK safety configuration"),
    side_space=(550.0, "MiR250 Specifications p. 8: minimum space around MiR Charge 48V charging stations, 550 mm "
                       "to the sides of the charger (MiR250)"),
    wall_right=(700.0, "MiR250 Specifications p. 7: minimum space to adjacent wall for a charging station, 700 mm "
                       "to the right of the marker"),
    wall_left=(350.0, "MiR250 Specifications p. 7: 350 mm to the left of the marker"),
    dock_time=(44.0, "MiR250 Specifications p. 5: docking to a charging station, up to 44 s"),
    undock_time=(8.0, "MiR250 Specifications p. 5: undocking from a charging station, up to 8 s"),
    entry=(1000.0, "MiRCharge 48V operating guide v1.3 p. 14: the entry position is about 1 m from the marker"),
    ground_clearance=(25.0, "MiR250 Specifications p. 1: ground clearance 25 to 28 mm (the low end)"),
)
V = {k: v[0] for k, v in MIR.items()}
SOURCES = {
    "spec": "MiR250 Specifications (2023), https://www.hartfiel.com/wp-content/uploads/2024/04/MiR250-Specs.pdf "
            "(distributor copy of MiR's PDF)",
    "og13": "MiRCharge 48V Operating guide v1.3 (11/2019), pp. 14 to 19, distributor copy linked in "
            "cad/library/mobile-industrial-robots/recon/SOURCES.md",
    "ug21": "MiR250 User Guide 2.1 (09/2023) p. 21 Fig. 2.7 (charging pads and broom under the front compartment) and "
            "p. 110 (each pad moves up and down)",
}
STRIP_NAMES = ("+", "CAN H", "CAN L", "-")   # Fig. 4.1 order, left to right in the library frame


def unit_y(rob) -> float:
    """World y of the station's center: the plate (and the docked robot's centerline) is K["plate_y"] to its right,
    which is world -y on the east wall. rob: design/robotics/cad/model.py (cell.rob)."""
    return getattr(rob, "CHARGER_UNIT_Y", rob.CHARGER_Y + rob.CHG.K["plate_y"])


def charger_meshes(rob, cache: Path | None = None) -> dict:
    """The library's MiR Charge 48V (V recess, end vents, wall brackets, base, charging plate with its ramp, the four
    copper contacts) as trimeshes in world mm at the station's pose: name -> (mesh, rgb). Tessellated once and cached
    in build/charger_parts.pkl, keyed by the library build.py's text."""
    import hashlib
    import pickle
    import numpy as np
    import trimesh
    src = Path(rob.CHG.__file__).read_text() if hasattr(rob.CHG, "__file__") else ""
    key = hashlib.sha256(src.encode()).hexdigest()[:16]
    cache = cache or Path(__file__).resolve().parent / "build" / "charger_parts.pkl"
    local = None
    if cache.exists():
        try:
            d = pickle.loads(cache.read_bytes())
            if d.get("key") == key:
                local = d["parts"]
        except Exception:
            local = None
    if local is None:
        local = {}
        for n, (shape, color) in rob.CHG.parts().items():
            vs, fs = shape.val().tessellate(0.3, 0.3)
            local[n] = (np.array([(v.x, v.y, v.z) for v in vs]), np.array(fs), color)
        cache.parent.mkdir(parents=True, exist_ok=True)
        cache.write_bytes(pickle.dumps(dict(key=key, parts=local)))
    c, s = -1.0, 0.0                                     # turned 180 deg about z: local +x is world -x
    M = np.array([[c, -s, 0, rob.P["room_x"]], [s, c, 0, unit_y(rob)], [0, 0, 1, 0], [0, 0, 0, 1.0]])
    out = {}
    for n, (v, f, color) in local.items():
        m = trimesh.Trimesh(v, f, process=False)
        m.apply_transform(M)
        h = color.lstrip("#")
        out[n] = (m, tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)))
    return out


def strips_world(rob) -> list:
    """The four contact strips as (name, x0, x1, y0, y1) in world mm."""
    K = rob.CHG.K
    rx, uy = rob.P["room_x"], unit_y(rob)
    out = []
    for nm, (yr, ln, wd) in zip(STRIP_NAMES, K["contacts"]):
        xf = K["contacts_front_x"]                      # front ends at the top of the plate's ramp
        yw = uy - (K["plate_y"] + yr)
        out.append((nm, rx - xf, rx - xf + ln, yw - wd / 2, yw + wd / 2))
    return out


def pads_world(base, rob) -> list:
    """The robot's four charging pads as shapely polygons in world mm for a base pose (x, y, heading deg)."""
    from shapely.geometry import Polygon
    cp = rob.MIR.F["charge_pads"]
    h = math.radians(base[2])
    c, s = math.cos(h), math.sin(h)
    out = []
    for y in cp["ys"]:
        pts = [(cp["x0"], y - cp["w"] / 2), (cp["x1"], y - cp["w"] / 2), (cp["x1"], y + cp["w"] / 2),
               (cp["x0"], y + cp["w"] / 2)]
        out.append(Polygon([(base[0] + x * c - yy * s, base[1] + x * s + yy * c) for x, yy in pts]))
    return out


def docked_pose(rob) -> tuple:
    """The docked MiR250 pose: heading 0 (into the east wall), centerline on the plate's, and the pads' center on the
    short (CAN) strips' center along x, the binding pair (70.8 mm long against the long strips' 159.7)."""
    K, F = rob.CHG.K, rob.MIR.F
    cp = F["charge_pads"]
    pad_c = (cp["x0"] + cp["x1"]) / 2
    short = min(c[1] for c in K["contacts"])
    strip_c = rob.P["room_x"] - K["contacts_front_x"] + short / 2
    return (strip_c - pad_c, rob.CHARGER_Y, 0.0)


def pad_margins(base, rob) -> list:
    """For each pad: (strip name, margin mm). The margin is how far the pad's edge stays inside its strip's edge
    (negative: the pad hangs off the strip by that much)."""
    from shapely.geometry import box as sbox
    strips = strips_world(rob)
    out = []
    for pad in pads_world(base, rob):
        cy = pad.centroid.y
        nm, x0, x1, y0, y1 = min(strips, key=lambda s: abs((s[3] + s[4]) / 2 - cy))
        st = sbox(x0, y0, x1, y1)
        if st.contains(pad):
            m = st.exterior.distance(pad)
        else:
            b = pad.bounds
            m = -max(x0 - b[0], b[2] - x1, y0 - b[1], b[3] - y1)
        out.append((nm, float(m)))
    return out


def check(rob, base=None, footprints=None, thr: float = 1.5) -> dict:
    """MiR's docking rules on the cell: pads on strips at the nominal pose and at MiR's +/-3 mm docking error, the
    bumper clear of the face, MiR's free spaces, the marker's wall distances. footprints: name -> shapely polygon of
    everything in the room (routes.footprints), without the charger itself."""
    from shapely.geometry import box as sbox
    K = rob.CHG.K
    base = base or rob.CHARGER_DOCK
    rx, ry = rob.P["room_x"], rob.P["room_y"]
    uy = unit_y(rob)
    face = rx - K["body_depth"]
    L, W = rob.P["mir_length"], rob.P["mir_width"]
    ax, ay = V["dock_acc_x"], V["dock_acc_y"]
    # pads at the nominal pose and the four corners of MiR's docking error
    poses = {"nominal": base}
    for sx in (-1, 1):
        for sy in (-1, 1):
            poses[f"x{sx * ax:+.0f} y{sy * ay:+.0f}"] = (base[0] + sx * ax, base[1] + sy * ay, base[2])
    margins = {k: pad_margins(p, rob) for k, p in poses.items()}
    worst_pad = min(m for v in margins.values() for _, m in v)
    nominal_x = min(m for _, m in margins["nominal"])
    # bumper: the robot's front (its 800 mm box) against the station's face, nominal and at +3 mm
    front = base[0] + L / 2
    gap = face - front
    gap_worst = gap - ax
    # MiR's free spaces (footprints of everything else in the room)
    zones = {
        "front": sbox(face - V["front_space"], uy - K["width"] / 2 - V["side_space"], face,
                      uy + K["width"] / 2 + V["side_space"]),
        "side_right": sbox(rx - K["plate_total"], uy - K["width"] / 2 - V["side_space"], rx, uy - K["width"] / 2),
        "side_left": sbox(rx - K["plate_total"], uy + K["width"] / 2, rx, uy + K["width"] / 2 + V["side_space"]),
    }
    blocked = {}
    if footprints is not None:
        for zn, z in zones.items():
            blocked[zn] = sorted(n for n, p in footprints.items() if p.intersects(z) and p.intersection(z).area > 1.0)
    marker_y = uy - K["v_apex_y"]           # the V's apex: local y -125 (left of center) is world +y
    wall_right = marker_y - 0.0             # the south wall (y = 0) is to the right when facing the station
    wall_left = ry - marker_y
    plate_top = K["plate_t"] + 1.0          # the contacts stand 1 mm proud of the plate (library build.py)
    under = V["ground_clearance"] - plate_top
    ok = (worst_pad > 0.0 and gap_worst > thr and under > 0.0 and wall_right >= V["wall_right"]
          and wall_left >= V["wall_left"] and all(not v for v in blocked.values()))
    return dict(
        ok=bool(ok), pose=[round(float(v), 1) for v in base], unit_y=round(float(uy), 1),
        pads={k: [(n, round(m, 2)) for n, m in v] for k, v in margins.items()},
        pad_margin_nominal_mm=round(float(nominal_x), 2), pad_margin_worst_mm=round(float(worst_pad), 2),
        bumper_gap_mm=round(float(gap), 2), bumper_gap_worst_mm=round(float(gap_worst), 2),
        plate_top_mm=round(float(plate_top), 1), underside_over_plate_mm=round(float(under), 1),
        front_space=[round(float(v)) for v in zones["front"].bounds], blocked=blocked,
        marker_to_wall_right_mm=round(float(wall_right)), marker_to_wall_left_mm=round(float(wall_left)),
        limits={k: v for k, v in V.items()}, sources={k: MIR[k][1] for k in MIR},
    )


if __name__ == "__main__":
    import json
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "cad"))
    import model as rob                     # design/robotics/cad/model.py (no room footprints: geometry only)
    print(json.dumps(check(rob, docked_pose(rob)), indent=1)[:3000])


def detail_scene(rob, dk: dict, size=(1920, 830), font_b=None, font=None):
    """The docked pose from above with the robot's body hidden, in two panels: left, the whole robot outline on the
    station; right, close up, its four pads (blue) resting on the station's four copper contacts, with the bumper gap
    and the pad margin. Labels at 48 px. Returns an RGB array of `size` (the cell clips' scene area). The pads are
    drawn pressed onto the contacts, as they sit when docked (each pad moves up and down freely: MiR250 User Guide
    2.1 p. 110)."""
    import numpy as np
    import pyvista as pv
    from PIL import Image, ImageDraw, ImageFont
    Wd, Hd = size
    K = rob.CHG.K
    base = rob.CHARGER_DOCK
    rx, uy = rob.P["room_x"], unit_y(rob)
    face = rx - K["body_depth"]
    L, Wr = rob.P["mir_length"], rob.P["mir_width"]
    fb = font_b or ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 48)
    fx = font or ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 48)
    chg = charger_meshes(rob)
    gray = {"body": (0.80, 0.81, 0.82), "charging_plate": (0.90, 0.91, 0.92), "contacts": (0.78, 0.46, 0.20)}
    r = rob.MIR.F.get("corner_r", 52.0)
    th = np.linspace(0, np.pi / 2, 10)
    corners = [(L / 2 - r, Wr / 2 - r, 0), (-L / 2 + r, Wr / 2 - r, np.pi / 2), (-L / 2 + r, -Wr / 2 + r, np.pi),
               (L / 2 - r, -Wr / 2 + r, 1.5 * np.pi)]
    pts = []
    for cx, cy, a0 in corners:
        pts += [(cx + r * np.cos(a0 + t), cy + r * np.sin(a0 + t)) for t in th]
    pts.append(pts[0])
    outline = np.array([(base[0] + x, base[1] + y, 60.0) for x, y in pts])
    pads = pads_world(base, rob)
    strips = strips_world(rob)
    front = base[0] + L / 2

    def panel(x_lo, x_hi, y_c, w, h, lw):
        pl = pv.Plotter(off_screen=True, window_size=(w, h))
        pl.set_background("white")
        pl.enable_anti_aliasing("ssaa")
        for n, (m, rgb) in chg.items():
            pl.add_mesh(pv.wrap(m), color=gray.get(n, (0.72, 0.73, 0.75)), ambient=0.5, diffuse=0.6)
        pl.add_mesh(pv.lines_from_points(outline), color=(0.15, 0.15, 0.15), line_width=lw)
        for pad in pads:
            x0, y0, x1, y1 = pad.bounds
            pl.add_mesh(pv.Box(bounds=(x0, x1, y0, y1, K["plate_t"] + 1.0, 40.0)), color=(0.0, 0.447, 0.698))
        half_h = (x_hi - x_lo) * h / w / 2
        pl.camera.position = ((x_lo + x_hi) / 2, y_c, 5000.0)
        pl.camera.focal_point = ((x_lo + x_hi) / 2, y_c, 0.0)
        pl.camera.up = (0.0, 1.0, 0.0)
        pl.enable_parallel_projection()
        pl.camera.parallel_scale = half_h
        img = pl.screenshot(return_img=True)[:, :, :3]
        pl.close()

        def px(x, y):
            return (w / 2 + (x - (x_lo + x_hi) / 2) * (h / 2) / half_h, h / 2 - (y - y_c) * (h / 2) / half_h)
        return Image.fromarray(img), px

    def label(d, px, xy, text, box_xy, w, f=fb, color=(15, 15, 15)):
        u, v = px(*xy)
        tw = d.textlength(text, font=f)
        bx = min(max(box_xy[0], 12), w - tw - 40)
        by = box_xy[1]
        ex = bx + tw + 28 if u > bx + tw + 28 else (bx if u < bx else u)
        ey = by + 64 if v > by + 64 else by
        d.line((u, v, ex, ey), fill=(25, 25, 25), width=4)
        d.ellipse((u - 8, v - 8, u + 8, v + 8), fill=(214, 84, 0), outline=(255, 255, 255), width=2)
        d.rounded_rectangle((bx, by, bx + tw + 28, by + 64), 8, fill=(255, 255, 255), outline=(40, 40, 40), width=2)
        d.text((bx + 14, by + 7), text, font=f, fill=color)

    half = Wd // 2
    # left: the whole robot outline on the station
    xl0, xl1 = front - L - 140.0, rx + 60.0
    left, pxl = panel(xl0, xl1, rob.CHARGER_Y + 60.0, half, Hd, 5)
    # right: close up on the pads and contacts, from the contacts' front to past the station's face
    xf = rx - K["contacts_front_x"]
    xr0, xr1 = xf - 70.0, face + 45.0
    # the close-up is an inset: a 20 px white margin around it (40 px at the frame's right edge), so the station
    # body it cuts off ends at the inset's border, never at the frame's edge
    wr, hr = Wd - half - 60, Hd - 40
    right, pxr = panel(xr0, xr1, rob.CHARGER_Y, wr, hr, 7)
    dl, dr = ImageDraw.Draw(left), ImageDraw.Draw(right)
    # zoom box on the left panel
    (a0, b0), (a1, b1) = pxl(xr0, rob.CHARGER_Y + 0.5 * (xr1 - xr0) * hr / wr), \
        pxl(xr1, rob.CHARGER_Y - 0.5 * (xr1 - xr0) * hr / wr)
    dl.rectangle((a0, b0, a1, b1), outline=(214, 84, 0), width=4)
    label(dl, pxl, (base[0] - 150, base[1] + Wr / 2), "MiR250 outline, body hidden", (40, 40), half)
    label(dl, pxl, (rx - 40, uy + 250), "MiR Charge 48V", (half - 470, Hd - 110), half)
    # right panel labels
    p_top = max(pads, key=lambda p: p.centroid.y)
    label(dr, pxr, (p_top.centroid.x, p_top.bounds[3]), "Pads under the robot (4)", (30, 30), wr,
          color=(0, 114, 178))
    s_low = min(strips, key=lambda s_: s_[3])
    label(dr, pxr, ((s_low[1] + s_low[2]) / 2 + 40, s_low[3]), "Contacts: +, CAN H, CAN L, -", (30, hr - 100),
          wr)
    # bumper gap and pad margin
    y_dim = rob.CHARGER_Y + 0.335 * (xr1 - xr0) * hr / wr
    u0, v0 = pxr(front, y_dim)
    u1, _ = pxr(face, y_dim)
    dr.line((u0, v0, u1, v0), fill=(214, 84, 0), width=6)
    for u in (u0, u1):
        dr.line((u, v0 - 26, u, v0 + 26), fill=(214, 84, 0), width=6)
    t1 = f"bumper {dk.get('gap_mm', 0):.1f} mm"
    tw = dr.textlength(t1, font=fx)
    bx = u1 - tw - 50
    dr.rounded_rectangle((bx - 12, v0 - 32, bx + tw + 14, v0 + 32), 8, fill=(255, 255, 255), outline=(40, 40, 40),
                         width=2)
    dr.text((bx, v0 - 26), t1, font=fx, fill=(15, 15, 15))
    s_short = min(strips, key=lambda s_: s_[2] - s_[1])
    pd = min(pads, key=lambda p: abs(p.centroid.y - (s_short[3] + s_short[4]) / 2))
    ua, va = pxr(pd.bounds[2], pd.centroid.y)
    ub, _ = pxr(s_short[2], pd.centroid.y)
    dr.line((ua, va, ub, va), fill=(214, 84, 0), width=6)
    t2 = f"{dk.get('pad_margin_mm', 0):.1f} mm to spare"
    tw = dr.textlength(t2, font=fx)
    bx = ub + 34
    dr.rounded_rectangle((bx - 12, va - 32, bx + tw + 14, va + 32), 8, fill=(255, 255, 255), outline=(40, 40, 40),
                         width=2)
    dr.text((bx, va - 26), t2, font=fx, fill=(15, 15, 15))
    im = Image.new("RGB", (Wd, Hd), "white")
    im.paste(left, (0, 0))
    im.paste(right, (half + 20, 20))
    di = ImageDraw.Draw(im)
    di.rectangle((half + 20, 20, half + 20 + wr - 1, 20 + hr - 1), outline=(120, 120, 120), width=3)
    di.line((half, 0, half, Hd), fill=(200, 200, 200), width=3)
    return np.asarray(im)
