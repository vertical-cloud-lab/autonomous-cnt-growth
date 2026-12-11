"""Digitize the SWNT-forest curves of Mizuno et al. 2009 (PNAS 106, 6044): Fig. 1 (normal spectral emissivity,
red line, 5-12 um, 373 K) and Fig. 4A/4B (hemispherical reflectance, red lines, 0.2-2 um and 2-20 um), from the PMC
figure images (raster; Fig. 1 is 499 x 364 px, Fig. 4 is 405 x 885 px). The images stay in /tmp/dl-forest/ and are
never committed.

    /tmp/vd/bin/python -I digitize_mizuno2009_fig1_fig4.py <fig1.jpg> <fig4.jpg>

Calibration: each tick mark's position is the darkness-weighted centroid of the short inward tick next to the frame
(left frame for y ticks, bottom frame for x ticks) inside a small search window; a straight line is fitted through
the interior ticks, and the frame corners (the end labels) are printed as a check. The curve: in each pixel column
the first (topmost) run of red pixels (R > 150, G < 130, B < 130, R - G > 70) within the panel's search band, its
row centroid converted with the fit. Values at listed wavelengths are means over +/-3 columns; band statistics are
over every column with a red run. Also prints the Planck-weighted normal total emissivity, 1 - integral(R E_b) /
integral(E_b) over 0.2-20 um, at several temperatures (agent-derived; assumes the room-temperature spectrum holds).
"""
import sys
import numpy as np
from PIL import Image

C2 = 14387.77  # um K, second radiation constant


def load(path):
    a = np.asarray(Image.open(path).convert("RGB")).astype(float)
    return a, 255.0 - a.mean(axis=2)


def centroid(profile, lo, hi):
    hi = min(hi, len(profile) - 1)
    idx = np.arange(lo, hi + 1)
    w = profile[lo:hi + 1]
    w = np.where(w > 0.35 * w.max(), w, 0.0)
    return float((idx * w).sum() / w.sum())


def calib(dark, left, bottom, yticks, xticks, label):
    yprof = dark[:, int(round(left)) + 2:int(round(left)) + 5].mean(axis=1)
    xprof = dark[int(round(bottom)) - 4:int(round(bottom)) - 1, :].mean(axis=0)
    yp = {v: centroid(yprof, a, b) for v, (a, b) in yticks.items()}
    xp = {v: centroid(xprof, a, b) for v, (a, b) in xticks.items()}
    fy = np.polyfit(list(yp.values()), list(yp.keys()), 1)
    fx = np.polyfit(list(xp.values()), list(xp.keys()), 1)
    ry = np.abs(np.polyval(fy, list(yp.values())) - np.array(list(yp.keys()))).max()
    rx = np.abs(np.polyval(fx, list(xp.values())) - np.array(list(xp.keys()))).max()
    print(f"[{label}] y ticks px {dict((k, round(v, 2)) for k, v in yp.items())}; x ticks px {dict((k, round(v, 2)) for k, v in xp.items())}")
    print(f"[{label}] y per px {fy[0]:.3e} (max tick residual {ry:.1e}); x per px {fx[0]:.4e} (max tick residual {rx:.1e})")
    return fy, fx, abs(fy[0]), ry


def red_curve(img, y_lo, y_hi, x_lo, x_hi):
    R, G, B = img[..., 0], img[..., 1], img[..., 2]
    red = (R > 150) & (G < 130) & (B < 130) & (R - G > 70)
    out = {}
    for x in range(x_lo, x_hi + 1):
        ys = np.nonzero(red[y_lo:y_hi + 1, x])[0] + y_lo
        if len(ys) == 0:
            continue
        run = [ys[0]]
        for y in ys[1:]:
            if y == run[-1] + 1:
                run.append(y)
            else:
                break
        w = (R[run, x] - G[run, x])  # redness as weight
        out[x] = float((np.array(run) * w).sum() / w.sum())
    return out


def sample(curve, fy, fx, wl_list, half=3):
    xs = np.array(sorted(curve)); lam = np.polyval(fx, xs); val = np.polyval(fy, np.array([curve[x] for x in xs]))
    res = []
    for wl in wl_list:
        sel = np.abs(lam - wl) <= half * abs(fx[0]) + 1e-9
        if sel.sum() == 0:
            res.append((wl, None, 0)); continue
        res.append((wl, float(val[sel].mean()), int(sel.sum())))
    return lam, val, res


def planck(lam_um, T):
    return 1.0 / (lam_um ** 5 * (np.exp(C2 / (lam_um * T)) - 1.0))


fig1, d1 = load(sys.argv[1])
fig4, d4 = load(sys.argv[2])

# ---- Fig. 1: frame x 87..487, y 10..304; y labels 1.00 (top) 0.96 0.92 0.88 0.84 0.80 (then axis break, 0.0)
fy, fx, ystep, yres = calib(d1, 87, 304,
                            {0.96: (58, 64), 0.92: (109, 115), 0.88: (160, 166), 0.84: (210, 216), 0.80: (261, 267)},
                            {6: (141, 147), 7: (198, 204), 8: (255, 261), 9: (312, 318), 10: (369, 375), 11: (426, 432)}, "Fig1")
print(f"[Fig1] frame top y=10.5 reads {np.polyval(fy, 10.5):.4f} (label 1.00); left x=87.5 reads {np.polyval(fx, 87.5):.3f} um (label 5); right x=486.5 reads {np.polyval(fx, 486.5):.3f} um (label 12)")
c1 = red_curve(fig1, 12, 31, 89, 485)
lam, val, res = sample(c1, fy, fx, [5.05, 6, 7, 8, 9, 10, 11, 11.95])
print(f"[Fig1] SWNT forest emissivity 5-12 um: mean {val.mean():.4f}, min {val.min():.4f} at {lam[val.argmin()]:.2f} um, max {val.max():.4f} at {lam[val.argmax()]:.2f} um, n_columns {len(val)}")
for wl, v, n in res:
    print(f"   Fig1 wl {wl:.2f} um emissivity {v:.4f} (n_col {n}; reading +/-{2*ystep + yres:.4f})")

# ---- Fig. 4A: frame x 72.5..385.5, y 7.5..217.5; y labels 0.20 (top) 0.15 0.10 0.05 0.00 (bottom); x 0.2 (left) 0.5 1.0 1.5 2.0 (right)
fyA, fxA, ystepA, yresA = calib(d4, 72.5, 217.5, {0.15: (57, 63), 0.10: (109, 115), 0.05: (161, 167)},
                                {0.5: (121, 128), 1.0: (208, 215), 1.5: (295, 302)}, "Fig4A")
print(f"[Fig4A] top y=7.5 reads {np.polyval(fyA, 7.5):.4f} (0.20); bottom y=217.5 reads {np.polyval(fyA, 217.5):.4f} (0.00); left x=72.5 reads {np.polyval(fxA, 72.5):.3f} (0.2); right x=385.5 reads {np.polyval(fxA, 385.5):.3f} (2.0)")
cA = red_curve(fig4, 150, 216, 74, 384)
lamA, valA, resA = sample(cA, fyA, fxA, [0.25, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 1.0, 1.2, 1.4, 1.6, 1.8, 1.97])
print(f"[Fig4A] reflectance 0.2-2 um: mean {valA.mean():.4f}, min {valA.min():.4f} at {lamA[valA.argmin()]:.2f} um, max {valA.max():.4f} at {lamA[valA.argmax()]:.2f} um, n_columns {len(valA)}")
for wl, v, n in resA:
    print(f"   Fig4A wl {wl:.2f} um reflectance {v:.4f} (n_col {n}; reading +/-{2*ystepA + yresA:.4f})")

# ---- Fig. 4B: frame y 304.5..514.5; x 2 (left) 5 10 15 20 (right)
fyB, fxB, ystepB, yresB = calib(d4, 72.5, 514.5, {0.15: (354, 360), 0.10: (406, 412), 0.05: (458, 465)},
                                {5: (121, 128), 10: (208, 215), 15: (295, 302)}, "Fig4B")
print(f"[Fig4B] top y=304.5 reads {np.polyval(fyB, 304.5):.4f} (0.20); bottom y=514.5 reads {np.polyval(fyB, 514.5):.4f} (0.00); left x=72.5 reads {np.polyval(fxB, 72.5):.3f} (2); right x=385.5 reads {np.polyval(fxB, 385.5):.3f} (20)")
cB = red_curve(fig4, 450, 513, 74, 384)
lamB, valB, resB = sample(cB, fyB, fxB, [2.2, 2.5, 3, 4, 5, 6, 8, 10, 12, 14, 16, 18, 19.7])
print(f"[Fig4B] reflectance 2-20 um: mean {valB.mean():.4f}, min {valB.min():.4f} at {lamB[valB.argmin()]:.2f} um, max {valB.max():.4f} at {lamB[valB.argmax()]:.2f} um, n_columns {len(valB)}")
for wl, v, n in resB:
    print(f"   Fig4B wl {wl:.2f} um reflectance {v:.4f} (n_col {n}; reading +/-{2*ystepB + yresB:.4f})")

# ---- Planck-weighted normal total emissivity over 0.2-20 um (agent-derived)
lam_all = np.concatenate([lamA, lamB]); R_all = np.concatenate([valA, valB])
o = np.argsort(lam_all); lam_all, R_all = lam_all[o], R_all[o]
grid = np.linspace(0.2, 20.0, 20000)
Rg = np.interp(grid, lam_all, R_all)
for T in (300, 373, 773, 1023, 1073, 1173):
    eb = planck(grid, T)
    eps = 1.0 - np.trapezoid(Rg * eb, grid) / np.trapezoid(eb, grid)
    fine = np.linspace(0.05, 2000.0, 400000)
    frac = np.trapezoid(planck(grid, T), grid) / np.trapezoid(planck(fine, T), fine)
    # sensitivity: reading error of +/-2 px on every point shifts R by +/-2*ystep
    print(f"[Planck] T {T} K: normal total emissivity (0.2-20 um) {eps:.4f}; band holds {frac*100:.1f} % of blackbody emission; "
          f"+/-{2*max(ystepA, ystepB):.4f} from reading")
