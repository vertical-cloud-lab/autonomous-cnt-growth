#!/usr/bin/env python3
"""Digitize Norinaga, Janardhanan & Deutschmann, Int. J. Chem. Kinet. 40, 199-208 (2008), Fig. 5
(ethylene pyrolysis, 8 kPa, major products vs quasi-isothermal-zone temperature) and Fig. 2
(measured axial temperature profiles), from the raster images embedded in the PDF.

    python3 -I digitize_Norinaga2008.py /path/to/norinaga2008.pdf [outdir]

The PDF stays outside the repo. Fig. 5 is the 2nd image on PDF page 6 (338 x 407 px, about 120 dpi);
Fig. 2 is the image on PDF page 4 (509 x 343 px). Axis calibration (pixel -> data) uses the plot
frame and the dashed gridlines; marker centers are bounding-box centers of color masks inside
windows chosen by inspection (listed below), so the run is reproducible.
"""
import sys, csv, os
import numpy as np
import pymupdf
from scipy import ndimage as ndi

pdf = sys.argv[1]
outdir = sys.argv[2] if len(sys.argv) > 2 else "."
doc = pymupdf.open(pdf)

def page_image(pno, idx):
    p = doc[pno - 1]
    xref = p.get_images(full=True)[idx][0]
    pix = pymupdf.Pixmap(doc, xref)
    if pix.n - pix.alpha > 3:
        pix = pymupdf.Pixmap(pymupdf.csRGB, pix)
    a = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)[..., :3]
    return a.astype(float)

def hsv(a):
    r, g, b = a[..., 0] / 255, a[..., 1] / 255, a[..., 2] / 255
    mx = np.max(a / 255, axis=2); mn = np.min(a / 255, axis=2); d = mx - mn + 1e-9
    h = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
    s = np.where(mx > 0, d / (mx + 1e-9), 0)
    return h, s, mx

# ---------------- Fig. 5 ----------------
im = page_image(6, 1)
H, S, V = hsv(im)
# frame: x 68 px = 1000 K, x 325 px = 1400 K; y 5 px = 1e0, y 360 px = 1e-3 (log axis)
FX0, FX1, FY0, FY1 = 68.0, 325.0, 5.0, 360.0
def x2T(x): return 1000.0 + (x - FX0) / (FX1 - FX0) * 400.0
def y2X(y): return 10 ** (0.0 - (y - FY0) / (FY1 - FY0) * 3.0)
# calibration check on the dashed gridlines (found as the darkest long rows)
g = (im.sum(axis=2) / 3) < 160
rows = g[:, 70:320].sum(axis=1)
grid = sorted(np.argsort(rows)[-6:])
masks = {
    "cyan": (H >= 180) & (H < 212) & (S > 0.3) & (V > 0.2),
    "navy": (H >= 215) & (H < 245) & (S > 0.3) & (V > 0.2),
    "magenta": (H >= 315) & (H < 348) & (S > 0.3) & (V > 0.2),
    "olive": (H >= 40) & (H < 80) & (S > 0.15) & (V > 0.2),
    "red": ((H >= 345) | (H < 15)) & (S > 0.25) & (V > 0.3),
    "purple": (H >= 270) & (H < 314) & (S > 0.15) & (V > 0.2),
    "black": (V < 0.5) & (S < 0.3),
}
cols = {1073: 114.5, 1123: 146.8, 1173: 178.5, 1223: 211.0, 1273: 243.0, 1323: 275.2, 1373: 307.5}
# (species, T, mask, y-window) chosen by inspection of zoomed crops; x-window = column +/- 5 px
win = {
    "C2H4": ("cyan", {1073: (5, 14), 1123: (8, 19), 1173: (18, 28), 1223: (40, 52), 1273: (69, 80), 1323: (112, 124), 1373: (148, 160)}),
    "H2": ("navy", {1073: (170, 181), 1123: (122, 134), 1173: (84, 96), 1223: (54, 66), 1273: (31, 43), 1323: (19, 30), 1373: (19, 30)}),
    "CH4": ("magenta", {1073: (276, 287), 1173: (196, 207), 1223: (151, 162), 1273: (132, 143), 1323: (126, 137), 1373: (129, 140)}),
    "C2H2": ("olive", {1123: (240, 249), 1173: (180, 189), 1223: (134, 143), 1273: (115, 123), 1323: (104, 112), 1373: (103, 112)}),
    "1,3-C4H6": ("red", {1073: (248, 256), 1123: (209, 217), 1173: (202, 209), 1223: (230, 238), 1273: (272, 282)}),
    "C4H4": ("purple", {1123: (285, 293), 1173: (274, 282), 1223: (271, 279), 1273: (268, 277), 1323: (279, 287)}),
    "C6H6": ("black", {1123: (249, 258), 1173: (238, 247), 1223: (197, 205), 1273: (162, 170), 1323: (164, 171), 1373: (170, 177)}),
}
notes = {("CH4", 1123): "marker hidden behind the C6H6 circle; center inferred from the visible lower tip (y 258.5 px) minus half a marker height",
         ("1,3-C4H6", 1273): "cross overlaps the C4H4 triangle; reading less certain",
         ("C4H4", 1273): "triangle overlaps the 1,3-C4H6 cross; reading less certain",
         ("C2H4", 1073): "marker touches the top frame (mole fraction near 1); top edge clipped"}
rows_out = []
for sp, (mk, d) in win.items():
    m = masks[mk]
    for T, (ya, yb) in d.items():
        xc = cols[T]
        xa, xb = int(round(xc - 5)), int(round(xc + 5))
        sub = m[ya:yb + 1, xa:xb + 1]
        ys, xs = np.nonzero(sub)
        if len(ys) == 0:
            continue
        ymin, ymax = ys.min() + ya, ys.max() + ya
        xmin, xmax = xs.min() + xa, xs.max() + xa
        yc = (ymin + ymax) / 2
        if sp == "C2H4" and T == 1073:
            yc = ymax - 4.0   # 9-px marker clipped by the frame: center = bottom edge - 4 px
        xcen = (xmin + xmax) / 2
        rows_out.append([sp, T, round(x2T(xcen), 1), float("%.3g" % y2X(yc)), round(yc, 1), notes.get((sp, T), "")])
# CH4 at 1123 K: only the lower tip of the diamond is visible below the C6H6 circle
yc = 258.5 - 4.5
rows_out.append(["CH4", 1123, round(x2T(146.8), 1), float("%.3g" % y2X(yc)), yc, notes[("CH4", 1123)]])
rows_out.sort(key=lambda r: (r[0], r[1]))
with open(os.path.join(outdir, "norinaga2008_fig5_raw.csv"), "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["species", "T_nominal_K", "T_from_pixels_K", "mole_fraction", "y_px", "note"])
    w.writerows(rows_out)
print("Fig. 5 gridline rows (expected 123.3 for 1e-1 and 241.7 for 1e-2):", grid)
print("Fig. 5 points:", len(rows_out))
for r in rows_out:
    print(r)

# ---------------- Fig. 2 ----------------
im2 = page_image(4, 0)
H2_, S2, V2 = hsv(im2)
g2 = (im2.sum(axis=2) / 3) < 160
print("Fig. 2 size", im2.shape[1], im2.shape[0])
rs = g2.sum(axis=1); cs = g2.sum(axis=0)
print("Fig. 2 frame candidates rows", sorted(np.argsort(rs)[-4:]), "cols", sorted(np.argsort(cs)[-4:]))

# ---------- Fig. 2 marker detection ----------
# axis calibration: x ticks 0.00/0.10/0.20/0.30/0.40 m at 63/162.5/262/362/462 px (fit 997.5 px/m,
# residual <= 0.5 px = 0.5 mm); y: frame 294 px = 200 K, 4 px = 1400 K, ticks at 52/101/149/197 px
# for 1200/1000/800/600 K (residual <= 0.4 px = 1.7 K)
def zf(x): return (x - 63) / 997.5
def Tf(y): return 200 + (294 - y) / 48.333 * 200
def yf(T): return 294 - (T - 200) / 200 * 48.333
Hh, Ss, Vv = H2_, S2, V2
inside = np.zeros(Hh.shape, bool); inside[5:293, 64:501] = True
inside[140:292, 175:262] = False          # legend block
ser = {
    1073: ("filled", (Hh >= 220) & (Hh < 248) & (Ss > 0.3) & (Vv > 0.2)),
    1173: ("filled", (Hh >= 55) & (Hh < 85) & (Ss > 0.3) & (Vv < 0.47) & (Vv > 0.12)),
    1323: ("filled", ((Hh >= 355) | (Hh < 15)) & (Ss > 0.35) & (Vv > 0.3) & (Vv < 0.7)),
    1273: ("open", ((Hh >= 345) | (Hh < 12)) & (Ss > 0.25) & (Vv >= 0.72)),
    1373: ("open", (Hh >= 135) & (Hh < 192) & (Ss > 0.2) & (Vv > 0.3)),
}
# z comes from this common list of hand-set pixel columns, not from each marker's own center (+/-2 mm; batch 4 recheck)
pos = [64.5, 72, 105, 147, 180, 196, 213, 221, 238, 260, 283, 306, 329, 345, 353, 371, 387, 420, 461, 494, 501]
prof = {}
for Ti, (kind, m) in ser.items():
    m = m & inside
    found = {}
    if kind == "filled":
        o = ndi.binary_opening(m, structure=np.ones((4, 4)))
        lab, n = ndi.label(o)
        for i in range(1, n + 1):
            ys, xs = np.nonzero(lab == i)
            if len(ys) < 12:
                continue
            cands = [p for p in pos if xs.min() - 3 <= p <= xs.max() + 3]
            if len(cands) == 1 and xs.max() - xs.min() + 1 <= 12:
                found[cands[0]] = ((ys.min() + ys.max()) / 2, "filled marker, bounding-box center")
            elif len(cands) >= 2:
                for p in cands:
                    sel = np.abs(xs - p) <= 3
                    if sel.sum() >= 6:
                        yy = ys[sel]
                        found[p] = ((yy.min() + yy.max()) / 2, "filled marker merged with its neighbor, split by column")
    else:
        cl = ndi.binary_closing(m, structure=np.ones((2, 2)))
        holes = ndi.binary_fill_holes(cl) & ~cl
        lab, n = ndi.label(holes)
        hl = []
        for i in range(1, n + 1):
            ys, xs = np.nonzero(lab == i)
            if len(ys) >= 4:
                hl.append(((xs.min() + xs.max()) / 2, ys.min(), ys.max()))
        for p in pos:
            near = [t for t in hl if abs(t[0] - p) <= 4]
            if len(near) >= 2:
                near = sorted(near, key=lambda t: t[1])[:2]
                found[p] = ((min(t[1] for t in near) + max(t[2] for t in near)) / 2,
                            "open marker split by the line into two holes, center of their joint extent")
            elif len(near) == 1:
                t = near[0]
                xc = int(round(t[0]))
                below = m[t[2] + 1:t[2] + 3, xc - 1:xc + 2].any()
                above = m[t[1] - 2:t[1], xc - 1:xc + 2].any()
                if below and not above:
                    yc = t[2] + 1.5; how = "open marker, one hole above the line; center = line row"
                elif above and not below:
                    yc = t[1] - 1.5; how = "open marker, one hole below the line; center = line row"
                else:
                    yc = (t[1] + t[2]) / 2; how = "open marker, single hole center"
                found[p] = (yc, how)
    prof[Ti] = {round(zf(p), 4): (round(Tf(yc)), how) for p, (yc, how) in found.items()}
# 1123 K (open squares) and 1223 K (crosses): vertical extent of the color mask inside a
# +/-9 px window centered between the two neighboring profiles
ext = {1123: ((Hh >= 315) & (Hh < 350) & (Ss > 0.15) & (Vv > 0.45), 1073, 1173),
       1223: ((Hh >= 55) & (Hh < 105) & (Ss > 0.25) & (Vv >= 0.6), 1173, 1273)}
for Ti, (m, lo, hi) in ext.items():
    prof[Ti] = {}
    for p in pos:
        z = round(zf(p), 4)
        if z not in prof[lo] or z not in prof[hi]:
            continue
        ye = yf((prof[lo][z][0] + prof[hi][z][0]) / 2)
        ya = int(ye - 9)
        cnt = m[ya:ya + 19, int(p - 4):int(p + 5)].sum(axis=1)
        need = 2 if Ti == 1223 else 1
        rr = [ya + i for i, c in enumerate(cnt) if c >= need]
        if not rr:
            continue
        grp = np.split(np.array(rr), np.where(np.diff(rr) > 2)[0] + 1)
        gb = max(grp, key=len)
        prof[Ti][z] = (round(Tf((gb.min() + gb.max()) / 2)),
                       "marker vertical extent in a window between the neighboring profiles (+/-10 K)")
# ends: visual readings of overlapping markers on 7x crops (z <= 0.042 m and z >= 0.358 m)
visual = {0.0015: {Ti: 372 for Ti in ser.keys() | {1123, 1223}},
          0.009: {1073: 410, 1373: 455},
          0.0421: {1073: 506, 1123: 522, 1173: 540, 1373: 618},
          0.0842: {1123: 750, 1223: 828, 1273: 865, 1373: 945},
          0.3579: {1073: 723, 1123: 733, 1223: 790, 1273: 822, 1373: 862},
          0.399: {1073: 474, 1173: 490, 1373: 535},
          0.4331: {Ti: 360 for Ti in ser.keys() | {1123, 1223}},
          0.4401: {Ti: 302 for Ti in ser.keys() | {1123, 1223}}}
for z, dd in visual.items():
    for Ti, T in dd.items():
        if z not in prof[Ti]:
            prof[Ti][z] = (T, "visual reading of overlapping markers on a zoomed crop (+/-20 K)")
with open(os.path.join(outdir, "norinaga2008_fig2_raw.csv"), "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["T_iso_nominal_K", "z_m", "T_K", "how"])
    for Ti in sorted(prof):
        for z in sorted(prof[Ti]):
            w.writerow([Ti, z, prof[Ti][z][0], prof[Ti][z][1]])
print("Fig. 2 points:", sum(len(v) for v in prof.values()), {k: len(v) for k, v in sorted(prof.items())})

# ---------- Fig. 8 (minor products of ethylene pyrolysis, three log panels) ----------
im8 = page_image(8, 0)
H8, S8, V8 = hsv(im8)
S8 = np.where(V8 > 0, S8, 0.0)
FX0_8, FX1_8 = 74.0, 348.0        # 1000 and 1400 K
pan = {"upper": (5, 207, -1, -4), "middle": (223, 425, -2, -5), "bottom": (442, 643, -2, -6)}
# frame rows found as the darkest long rows; dashed decade lines checked at 72/140 (upper), 492/543 (bottom)
spmap = {("upper", "green"): "C4H4", ("upper", "black"): "C3H6", ("upper", "blue"): "propadiene (H2CCCH2)",
         ("upper", "pink"): "propyne (HCCCH3)", ("middle", "green"): "styrene", ("middle", "pink"): "toluene",
         ("middle", "black"): "phenylacetylene", ("bottom", "blue"): "indene", ("bottom", "pink"): "naphthalene",
         ("bottom", "green"): "acenaphthylene", ("bottom", "black"): "biphenyl"}
m8 = {"green": ("filled", (H8 >= 55) & (H8 < 110) & (S8 > 0.35) & (V8 > 0.4)),
      "black": ("filled", V8 < 0.3),
      "blue": ("filled", (H8 >= 200) & (H8 < 250) & (S8 > 0.35) & (V8 > 0.2)),
      "pink": ("open", (H8 >= 300) & (H8 < 350) & (S8 > 0.2) & (V8 > 0.5))}
nominal = [1073, 1123, 1173, 1223, 1273, 1323, 1373]
rows8 = []
for pn, (py0, py1, lt, lb) in pan.items():
    inside = np.zeros(V8.shape, bool); inside[py0 + 2:py1 - 1, int(FX0_8) + 2:int(FX1_8) - 1] = True
    for cn, (kind, m) in m8.items():
        if (pn, cn) not in spmap:
            continue
        m = m & inside
        cand = []
        if kind == "filled":
            o = ndi.binary_opening(m, structure=np.ones((4, 4)))
            lab, n = ndi.label(o)
            for i in range(1, n + 1):
                ys, xs = np.nonzero(lab == i)
                hh, ww = ys.max() - ys.min() + 1, xs.max() - xs.min() + 1
                if len(ys) >= 10 and hh <= 12 and ww <= 12:
                    cand.append(((xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2, min(hh, ww)))
        else:
            cl = ndi.binary_closing(m, structure=np.ones((2, 2)))
            holes = ndi.binary_fill_holes(cl) & ~cl
            lab, n = ndi.label(holes)
            for i in range(1, n + 1):
                ys, xs = np.nonzero(lab == i)
                hh, ww = ys.max() - ys.min() + 1, xs.max() - xs.min() + 1
                if len(ys) >= 3 and hh <= 8 and ww <= 8:     # ring holes of the structure drawings are larger
                    cand.append(((xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2, 9))
        for xc, yc, sz in cand:
            Tp = 1000 + (xc - FX0_8) / (FX1_8 - FX0_8) * 400
            Tn = min(nominal, key=lambda t: abs(t - Tp))
            if abs(Tn - Tp) > 4:
                continue                                    # labels, leaders, structure drawings
            val = 10 ** (lt - (yc - py0) / (py1 - py0) * (lt - lb))
            note = "" if sz >= 7 else "marker partly hidden; center of the visible part"
            rows8.append([spmap[(pn, cn)], Tn, round(Tp, 1), float("%.3g" % val), note])
# drop the propyne label artifact at 1321 K (the 1323 K marker is the lower one, 0.0010) and add
# markers clipped by the panel frame, read by eye on 6x crops (+/-2 px)
rows8 = [q for q in rows8 if not (q[0].startswith("propyne") and q[1] == 1323 and q[3] > 0.0015)]
for sp, Tn, yc, py0, py1, lt, lb in [("toluene", 1073, 422.0, 223, 425, -2, -5),
                                      ("naphthalene", 1373, 444.0, 442, 643, -2, -6)]:
    rows8.append([sp, Tn, float(Tn), float("%.3g" % 10 ** (lt - (yc - py0) / (py1 - py0) * (lt - lb))),
                  "marker clipped by the panel frame; center read by eye on a 6x crop (+/-2 px)"])
rows8.sort(key=lambda q: (q[0], q[1]))
with open(os.path.join(outdir, "norinaga2008_fig8_raw.csv"), "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["species", "T_nominal_K", "T_from_pixels_K", "mole_fraction", "note"])
    w.writerows(rows8)
print("Fig. 8 points:", len(rows8))
for q in rows8:
    print(q)
