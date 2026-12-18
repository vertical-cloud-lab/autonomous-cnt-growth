"""Temperature cut through the growth cell at a 950 °C set point, 60/40 H2/Ar (thermal FEA, run 1, h2ar60_950_bare).

Replots simulation/thermal-fea/out/figures/cut_h2ar60_950_bare.png (scene 9) as a flat cut through the cell's
center plane (x = 0, the plane viz/render.py cuts): a gray locator of the cell (viewport, stage flange) and a
magnified, temperature-colored view of the stage. Its one message is where the
coupon's offset from the thermocouple comes from: the 1.35 mm gas gap between the heater's recess floor and the quartz
carrier (README row T1a: "Most of the drop is across the 1.35 mm gas gap of the button's recess").

The field files (*.frd, *_T.npz, vizmesh_*.npz) are gitignored, so the case was re-run on the runner from 299882d
with README section 10's toolchain (CalculiX 2.21; gmsh 4.14.0 from apt, OpenCASCADE 7.9.2; trimesh 5.2.4 and
embreex 4.4.0.post1 for the view factors):

    git archive 299882d simulation/thermal-fea | tar -x -C <dir> && cd <dir>
    RUN1_PY312=<py3.12 venv with trimesh, embreex>/bin/python /usr/bin/python3 simulation/thermal-fea/cell/run.py \\
        --level coarse --cases baseline --only h2ar60_950_bare --threads 4
    /usr/bin/python3 simulation/thermal-fea/viz/export_mesh.py --level coarse

It reproduced the committed case exactly: mesh hash 72bb4f7991a2 with 60,271 nodes, a byte-identical .dat
(heater 124.0258 W) and every part's max, min and mean equal to the committed JSON at its 0.1 °C rounding. The cut
(each linear tet intersected with x = 0, T linear along the cut edges) is stored in data/thermal_cut_950_points.csv
and data/thermal_cut_950_triangles.csv; to rebuild them from the re-run's field:

    python figs/thermal_cut_950.py --recut <vizmesh_72bb4f7991a2.npz> <h2ar60_950_bare_T.npz>

then plot with

    python figs/thermal_cut_950.py
"""
import csv
import json
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.tri as mtri
import numpy as np
from matplotlib.collections import LineCollection, PolyCollection
from matplotlib.patches import ConnectionPatch, Rectangle

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import style as S  # noqa: E402
from sources import SIM  # noqa: E402

CASE = "simulation/thermal-fea/out/cell/coarse/h2ar60_950_bare.json"
README = "simulation/thermal-fea/README.md"
DATA = Path(__file__).resolve().parents[1] / "data"
PTS = DATA / "thermal_cut_950_points.csv"
TRIS = DATA / "thermal_cut_950_triangles.csv"
CMAP, VMIN, VMAX = "inferno", 600.0, 960.0                # magnified view only; nothing in it is below 600 C
# stage stack on the cut, mm (cell/geometry.py at 299882d via the cut's part boxes)
Z_FLOOR, Z_CARRIER, Z_COUPON_MID = -13.35, -12.0, -10.15   # recess floor, carrier underside, coupon mid-thickness
R_RECESS = 9.15
ZOOM = (-17.0, 17.0, -21.0, -7.5)                            # y0, y1, z0, z1 of the magnified view


def recut(vizmesh: str, field: str):
    """Cut the 3-D field at x = 0 and write the two data CSVs (points with T, triangles with their part)."""
    z = np.load(vizmesh)
    ids, xyz, tets, pid, parts = z["ids"], z["xyz"], z["tets"], z["pid"], [str(p) for p in z["parts"]]
    f = np.load(field)
    pos = {int(n): i for i, n in enumerate(ids)}
    T = np.full(len(ids), np.nan)
    T[[pos[int(n)] for n in f["ids"]]] = f["T"] - 273.15
    x = xyz[:, 0].copy()
    x[np.abs(x) < 1e-6] = 0.0          # corner nodes on the plane to within rounding: put them on it (no slivers)
    s = x > 0.0
    npos = s[tets].sum(axis=1)
    cut = (npos > 0) & (npos < 4)
    tt, tp, nn, sp = tets[cut], pid[cut], npos[cut], s[tets[cut]]
    edges, tri_e, tri_p = [], [], []
    for want in (1, 3):                # one vertex alone on its side: a triangle on its three edges
        m = nn == want
        t4, s4 = tt[m], sp[m]
        lone = np.argmax(s4 if want == 1 else ~s4, axis=1)
        others = np.array([[j for j in range(4) if j != k] for k in range(4)])[lone]
        L = t4[np.arange(len(t4)), lone]
        E = np.stack([np.stack([L, t4[np.arange(len(t4)), others[:, k]]], axis=1) for k in range(3)], axis=1)
        b = len(edges)
        edges.extend(E.reshape(-1, 2))
        tri_e.append(b + np.arange(len(t4) * 3).reshape(-1, 3))
        tri_p.append(tp[m])
    m = nn == 2                        # two and two: a quadrilateral, split in two triangles
    t4, s4 = tt[m], sp[m]
    order = np.argsort(~s4, axis=1, kind="stable")
    a_, b_, c_, d_ = (t4[np.arange(len(t4)), order[:, k]] for k in range(4))
    E = np.stack([np.stack(p, axis=1) for p in ((a_, c_), (a_, d_), (b_, d_), (b_, c_))], axis=1)
    b = len(edges)
    edges.extend(E.reshape(-1, 2))
    q = b + np.arange(len(t4) * 4).reshape(-1, 4)
    tri_e.append(np.vstack([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]))
    tri_p.append(np.concatenate([tp[m], tp[m]]))
    edges, tri_e, tri_p = np.asarray(edges), np.vstack(tri_e), np.concatenate(tri_p)
    uk, inv = np.unique(np.sort(edges, axis=1), axis=0, return_inverse=True)
    i, j = uk[:, 0], uk[:, 1]
    t = (0.0 - x[i]) / (x[j] - x[i])
    P = xyz[i] + t[:, None] * (xyz[j] - xyz[i])
    TP = T[i] + t * (T[j] - T[i])
    uyz, inv2, cnt = np.unique(np.round(P[:, 1:], 6), axis=0, return_inverse=True, return_counts=True)
    inv2 = inv2.ravel()
    Tm = np.bincount(inv2, weights=TP) / cnt
    tri = inv2[inv.ravel()[tri_e]]
    p0, p1, p2 = uyz[tri[:, 0]], uyz[tri[:, 1]], uyz[tri[:, 2]]
    sa = 0.5 * ((p1[:, 0] - p0[:, 0]) * (p2[:, 1] - p0[:, 1]) - (p1[:, 1] - p0[:, 1]) * (p2[:, 0] - p0[:, 0]))
    keep = (tri[:, 0] != tri[:, 1]) & (tri[:, 1] != tri[:, 2]) & (tri[:, 0] != tri[:, 2]) & (np.abs(sa) > 1e-12)
    tri, tri_p, sa = tri[keep], tri_p[keep], sa[keep]
    tri[sa < 0] = tri[sa < 0][:, [0, 2, 1]]
    used = np.unique(tri)
    remap = np.full(len(uyz), -1)
    remap[used] = np.arange(len(used))
    DATA.mkdir(exist_ok=True)
    with PTS.open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["point", "y_mm", "z_mm", "temperature_C"])
        for k, u in enumerate(used):
            w.writerow([k, f"{uyz[u, 0]:.6f}", f"{uyz[u, 1]:.6f}", f"{Tm[u]:.2f}"])
    with TRIS.open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["point_a", "point_b", "point_c", "part"])
        for (a, b, c), p in zip(remap[tri], tri_p):
            w.writerow([a, b, c, parts[p]])
    print(f"cut: {len(used)} points, {len(tri)} triangles -> {PTS.name}, {TRIS.name}")


def load():
    with PTS.open() as fh:
        r = list(csv.DictReader(fh))
    yz = np.array([[float(d["y_mm"]), float(d["z_mm"])] for d in r])
    T = np.array([float(d["temperature_C"]) for d in r])
    with TRIS.open() as fh:
        r = list(csv.DictReader(fh))
    tri = np.array([[int(d["point_a"]), int(d["point_b"]), int(d["point_c"])] for d in r])
    part = np.array([d["part"] for d in r])
    return yz, T, tri, part


def outlines(yz, tri, part):
    """Segments where the part changes, plus the cut's outer edge."""
    e = np.vstack([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]])
    p = np.concatenate([part, part, part])
    e = np.sort(e, axis=1)
    order = np.lexsort((e[:, 1], e[:, 0]))
    e, p = e[order], p[order]
    same = np.all(e[1:] == e[:-1], axis=1)
    segs = []
    k = 0
    while k < len(e):
        if k + 1 < len(e) and same[k]:
            if p[k] != p[k + 1]:
                segs.append(yz[e[k]])
            k += 2
        else:
            segs.append(yz[e[k]])
            k += 1
    return np.array(segs)


def main():
    yz, T, tri, part = load()
    trg = mtri.Triangulation(yz[:, 0], yz[:, 1], tri)
    at = mtri.LinearTriInterpolator(trg, T)
    case = json.loads(S.git_show(SIM, CASE))
    res = case["result"]
    assert case["mesh_hash"] == "72bb4f7991a2" and case["nodes"] == 60271 and case["inputs"]["T_set_C"] == 950.0
    assert abs(res["energy_W"]["heater"] - 124.03) < 0.005
    # the cut is a subset of the committed field: every part's range on it lies inside the committed range
    for name in np.unique(part):
        if name == "GAS":
            continue
        v = np.unique(tri[part == name])
        assert res[name]["min"] - 0.06 <= T[v].min() and T[v].max() <= res[name]["max"] + 0.06, name
    t_set = res["ELEMENT"]["max"]
    assert t_set == res["ELEMENT"]["min"] == 950.0
    assert np.allclose(T[np.unique(tri[part == "ELEMENT"])], t_set)
    coupon = float(at(0.0, -9.9))                  # the case JSON reads substrate.center at (0, 0, -9.9)
    assert abs(coupon - res["substrate"]["center"]) < 0.1, coupon
    floor, under = float(at(0.0, Z_FLOOR)), float(at(0.0, Z_CARRIER))
    readme = S.git_show(SIM, README).decode()
    assert "**171 K at 950 C** (779 C at the coupon center)" in readme
    assert "Most of the drop is across the 1.35 mm gas gap of the button's recess" in readme
    assert "The recess floor is at 945 C; the carrier's underside above it is at 809 C" in readme
    total, gap = t_set - coupon, floor - under
    assert round(total) == 171 and round(floor) == 945
    glass, flange = res["VP_GLASS"]["max"], res["STAGE_FLANGE"]["max"]

    # the title's drop is the difference of the two labeled values, so the figure adds up as read
    title = (f"Of the {round(t_set) - round(coupon)}\u00a0°C between thermocouple and coupon, "
             f"{round(floor) - round(under)}\u00a0°C falls "
             f"across a 1.35\u00a0mm gas gap")
    tag = "SIMULATED, CalculiX thermal model of the cell (run 1), not validated"
    # locator (left): the cut's solid parts in gray, cropped to the cross body, the viewport and the stage arm
    PX_MM = 2.2                                    # overview scale, px per mm
    OV = (-75.0, 205.0, -148.0, 125.0)             # y0, y1, z0, z1 (white space right of the viewport for its label)
    ow, oh = (OV[1] - OV[0]) * PX_MM / 1920, (OV[3] - OV[2]) * PX_MM / 1080
    ob = 0.135
    fig, ax = S.frame(title, tag, rect=(0.02, ob, ow, oh))
    y0, y1, z0, z1 = ZOOM
    zs = 700.0 / (y1 - y0)                         # magnified scale, px per mm
    zb = ob + (-14.25 - OV[2]) * PX_MM / 1080 - (z1 - z0) * zs / 2160    # centered on the overview's stage
    zx = fig.add_axes((690 / 1920, zb, 700 / 1920, (z1 - z0) * zs / 1080))
    kw = dict(cmap=CMAP, vmin=VMIN, vmax=VMAX, shading="gouraud", rasterized=True)
    solid = part != "GAS"
    ax.add_collection(PolyCollection(yz[tri[solid]], facecolors=S.LIGHT, edgecolors="none"))
    ax.add_collection(LineCollection(outlines(yz, tri[solid], part[solid]), colors=S.GRAY, linewidths=0.8))
    ax.set_xlim(OV[0], OV[1])
    ax.set_ylim(OV[2], OV[3])
    ax.axis("off")
    ax.add_patch(Rectangle((y0, z0), y1 - y0, z1 - z0, fill=False, ec=S.INK, lw=2.0, zorder=5))
    for (xa, ya), (xb, yb) in (((y1, z1), (y0, z1)), ((y1, z0), (y0, z0))):
        fig.add_artist(ConnectionPatch((xa, ya), (xb, yb), coordsA=ax.transData, coordsB=zx.transData,
                                       color=S.GRAY, lw=1.5))
    lab = dict(fontsize=S.TEXT, color=S.DARK, va="center")
    ax.annotate("viewport", xy=(113.5, 28.0), xytext=(128.0, 84.0), ha="left",
                arrowprops=dict(arrowstyle="-", color=S.DARK, lw=1.5, shrinkA=4, shrinkB=0), **lab)
    ax.text(0.0, -136.0, "stage flange", ha="center", **lab)

    # magnified stage (right): the solids, and the gas only inside the recess (the gap)
    cen = yz[tri].mean(axis=1)
    in_gap = (part == "GAS") & (np.abs(cen[:, 0]) < R_RECESS + 0.05) & (cen[:, 1] > Z_FLOOR - 0.05) \
        & (cen[:, 1] < Z_CARRIER + 0.05)
    keep = (part != "GAS") | in_gap
    sub = mtri.Triangulation(yz[:, 0], yz[:, 1], tri[keep])
    zx.tripcolor(sub, T, **kw)
    zx.add_collection(LineCollection(outlines(yz, tri[keep], part[keep]), colors=S.DARK, linewidths=1.0))
    zx.set_xlim(y0, y1)
    zx.set_ylim(z0, z1)
    zx.axis("off")
    step = 58.0 / zs                               # one 48 px text line, in mm of the magnified view
    zmid = (z0 + z1) / 2
    col = y1 + 20.0 / zs                           # label column, 20 px right of the view
    rows = [("forest", S.GRAY, (8.0, -9.4), 1),
            (f"coupon: {coupon:.0f}\u00a0°C", S.INK, (9.6, -10.15), 1),
            ("quartz carrier", S.DARK, (16.0, -11.2), 1),
            (f"gas gap, 1.35\u00a0mm:\n{floor:.0f} to {under:.0f}\u00a0°C", S.EMPH, (8.6, (Z_FLOOR + Z_CARRIER) / 2), 2),
            (f"heater, at its\nthermocouple: {t_set:.0f}\u00a0°C", S.INK, (8.0, -14.6), 2)]
    height = sum(n for *_, n in rows) * step + (len(rows) - 1) * 0.35 * step
    zt = zmid + height / 2
    for text, color, xy, n in rows:
        zc = zt - n * step / 2
        zx.annotate(text, xy=xy, xytext=(col, zc), ha="left", va="center", fontsize=S.TEXT, color=color,
                    annotation_clip=False, arrowprops=dict(arrowstyle="-", color=color, lw=1.5, shrinkA=6, shrinkB=0))
        zt -= n * step + 0.35 * step

    numbers = dict(set_point_C=t_set, coupon_center_C=round(coupon, 1), offset_C=round(total, 1),
                   recess_floor_center_C=round(floor, 1), carrier_underside_center_C=round(under, 1),
                   drop_across_gap_C=round(gap, 1), share_across_gap=round(gap / total, 3), gap_mm=1.35,
                   title_offset_C=round(t_set) - round(coupon), title_gap_drop_C=round(floor) - round(under),
                   glass_max_C=glass, stage_flange_max_C=flange,
                   heater_W=res["energy_W"]["heater"], mesh_hash=case["mesh_hash"], nodes=case["nodes"],
                   cut_points=len(yz), cut_triangles=len(tri))
    S.save(fig, "thermal_cut_950",
           sources=[dict(commit=SIM, path=CASE, what="mesh hash, set point, substrate.center 778.6 C, every part's "
                         "max/min (the cut is checked inside them), VP_GLASS max 90.0, STAGE_FLANGE max 74.4"),
                    dict(commit=SIM, path=README, what="row T1a: 171 K at 950 C, 779 C at the coupon center, most of "
                         "the drop across the 1.35 mm gas gap; recess floor 945 C, carrier underside 809 C"),
                    dict(commit=SIM, path="simulation/thermal-fea/cell/run.py", what="re-run of h2ar60_950_bare, "
                         "coarse (field files are gitignored); reproduced exactly"),
                    dict(commit="file", path="data/thermal_cut_950_points.csv and data/thermal_cut_950_triangles.csv",
                         what="the x = 0 cut of the re-run's field (y, z in mm; T in C; part per triangle)")],
           numbers=numbers,
           notes=("Field re-run from 299882d: mesh 72bb4f7991a2 (60,271 nodes), .dat byte-identical (heater "
                  "124.0258 W), every part's max/min/mean equal to the committed JSON. Values at the cut's center line "
                  f"(y = 0): recess floor {floor:.1f} C, carrier underside {under:.1f} C, coupon {coupon:.1f} C; the "
                  "title's 171 and 139 are differences of the labeled, rounded values. The "
                  "README states 809 C for the carrier underside; this coarse-mesh field gives 805.5 C there (the "
                  "nearest 3-D node, 0.97 mm off the axis, is 805.4 C), so the gap's drop is 139 to 140 K against the "
                  "README's 136 K. The offset rests on two unmeasured assumptions (README section 8): the heating "
                  "layer spans only the recess radius (9.15 mm) and contacts are perfect. Filling the recess brings "
                  "the coupon to 869.5 C (medium mesh), 888.7 C with a Mo carrier; a Mo carrier alone, 811.5 C (not "
                  "on the figure). Left: the cut's solid parts in gray, to locate the stage (no temperatures). Right: "
                  "inferno over 600 to 960 C (the lowest value in view is 613 C, the carrier's ends), solids plus the "
                  "gas inside the recess only; temperatures are labeled, so there is no color bar. The old figure's "
                  "20 to 150 C panel (walls, glass, seals) is dropped: glass 90.0 C max, stage flange 74.4 C max, PEEK "
                  "connector 109.9 C (README T2)."),
           replaces=f"{SIM}:simulation/thermal-fea/out/figures/cut_h2ar60_950_bare.png", scene="9")


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "--recut":
        recut(sys.argv[2], sys.argv[3])
    else:
        main()
