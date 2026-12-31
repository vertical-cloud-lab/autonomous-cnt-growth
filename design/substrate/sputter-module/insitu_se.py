#!/usr/bin/env python3
"""One angle, a few wavelengths: how well would metallic iron be measured in the sputter chamber? (SIMULATED, draft)

Base case: a Film Sense head (its real LED wavelengths, film-sense.com table read 2026-12-30) at one fixed angle, on
50 nm of alumina on silicon with native oxide only. Optical model and assumed noise from
metrology/analysis/thin_film_optics.py. Linear error propagation. Unknowns: alumina and native oxide thickness, and the
iron at each reading, with the iron's constants either known or fitted at every wavelength (assumed the same at every
thickness, which very thin films may not obey). Compared with Allen et al. 2026 (10.1116/6.0005371).

    python design/substrate/sputter-module/insitu_se.py      # writes out/insitu_se.{json,md}
"""
from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "metrology/analysis"))
import thin_film_optics as t  # noqa: E402

FS8 = np.array([370.0, 450, 525, 595, 660, 735, 850, 950])   # Film Sense FS-8 (generation 4)
FS4 = np.array([450.0, 525, 595, 660])                       # Film Sense FS-4 (generation 4)
FULL = np.arange(400.0, 1001.0, 10.0)                        # a full-spectrum head, for comparison
HEADS = {"FS-4 (4 wavelengths, 450 to 660 nm)": FS4, "FS-8 (8 wavelengths, 370 to 950 nm)": FS8,
         "Full spectrum, 400 to 1000 nm": FULL}
AL, READS, OX = 50.0, 10, 350.0


def meas(w, aoi, d_al, d_ox, d_fe, nk):
    t.NK["FeFit"] = lambda _: nk
    layers = ([("FeFit", d_fe)] if d_fe > 0 else []) + [("Al2O3", d_al), ("SiO2", d_ox)]
    return np.concatenate(t.psi_delta(layers, "Si", w, aoi))


def wrap(d):
    return (d + 180) % 360 - 180


def sigma(w, d_ox, final, free_nk, aoi=70.0):
    """1-sigma error of the last reading: one bare reading, then READS readings of the growing film."""
    m, fe0 = len(w), t.NK["Fe"](w)
    sw = np.concatenate([np.full(m, 1 / t.SIGMA_PSI_DEG), np.full(m, 1 / t.SIGMA_DELTA_DEG)])
    x0 = np.concatenate([[AL, d_ox], np.linspace(final / READS, final, READS), np.zeros(2 * m if free_nk else 0)])

    def model(x):
        nk = fe0 + (x[2 + READS:2 + READS + m] + 1j * x[2 + READS + m:] if free_nk else 0)
        return [meas(w, aoi, x[0], x[1], f, nk) for f in [0.0, *x[2:2 + READS]]]
    J = []
    for i in range(len(x0)):
        h = np.zeros(len(x0))
        h[i] = 1e-4
        J.append(np.concatenate([wrap(p - q) / 2e-4 * sw for p, q in zip(model(x0 + h), model(x0 - h))]))
    J = np.array(J).T
    prior = np.zeros(len(x0))
    prior[2 + READS:] = 1.0                   # n and k known only to about +-1
    C = np.linalg.inv(J.T @ J + np.diag(prior ** 2))
    return float(np.sqrt(C[1 + READS, 1 + READS]))


def slope(w, aoi, d_ox, fe, nk, state_ratio=1.0):
    """Change of (Psi, Delta) in degrees per nm of iron."""
    f = lambda d: meas(w, aoi, AL, d_ox, d * state_ratio, nk)  # noqa: E731
    return wrap(f(fe + 1e-3) - f(fe - 1e-3)) / 2e-3


def alumina_error(w, aois, d_ox, fe, state):
    """Shift of the fitted iron (nm) per nm the alumina is assumed too thick (linearized, thicknesses only)."""
    r = t.FE_TO_FE2O3 if state == "Fe2O3" else 1.0
    nk = t.NK[state](w)
    gf = np.concatenate([slope(w, a, d_ox, fe, nk, r) for a in aois])
    ga = np.concatenate([wrap(meas(w, a, AL + 1e-3, d_ox, fe * r, nk) - meas(w, a, AL - 1e-3, d_ox, fe * r, nk)) / 2e-3
                         for a in aois])
    return float(-(gf @ ga) / (gf @ gf))


def constants_error(w, aoi, d_ox, fe, frac=0.05):
    """Largest shift of the fitted iron (nm) when n and k are each wrong by +-frac at every wavelength."""
    fe0, sw = t.NK["Fe"](w), 1.0
    g = slope(w, aoi, d_ox, fe, fe0) * sw
    out = []
    for a, b in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        true = fe0.real * (1 + a * frac) + 1j * fe0.imag * (1 + b * frac)
        d = wrap(meas(w, aoi, AL, d_ox, fe, true) - meas(w, aoi, AL, d_ox, fe, fe0))
        out.append(abs(float((g @ d) / (g @ g))))
    return max(out)


NAT = t.NATIVE_SIO2_NM
FE = (1.0, 4.0, 8.0)


def row(w, a, f, d_ox=NAT):
    s, m = np.abs(slope(w, a, d_ox, f, t.NK["Fe"](w))), len(w)
    return dict(aoi=a, fe_nm=f, psi=float(s[:m].max()), delta=float(s[m:].max()),
                known=sigma(w, d_ox, f, False, a), fitted=sigma(w, d_ox, f, True, a),
                alumina=alumina_error(w, (a,), d_ox, f, "Fe"), constants=constants_error(w, a, d_ox, f))


heads = [dict(head=k, **row(w, 70.0, f)) for k, w in HEADS.items() for f in FE]
angles = [dict(head=k, **row(w, a, f)) for k, w in list(HEADS.items())[:2] for a in (55.0, 60.0, 65.0, 70.0, 75.0, 80.0)
          for f in FE]
silica = [dict(head=k, silica_nm=ox, fe_nm=f, known=sigma(w, ox, f, False), fitted=sigma(w, ox, f, True))
          for k, w in list(HEADS.items())[:2] for ox in (NAT, OX) for f in FE]
lines = []
for i, wl in enumerate(FS8):
    r = [slope(FS8, 70.0, NAT, f, t.NK["Fe"](FS8)) for f in FE]
    lines.append(dict(nm=wl, psi=[float(x[i]) for x in r], delta=[float(x[i + 8]) for x in r]))
subsets = []
for n in (1, 2, 3, 4):
    c = [(max(sigma(np.array(s), NAT, f, True) for f in FE), s) for s in itertools.combinations(FS8, n)]
    for tag, (e, s) in (("best", min(c)), ("worst", max(c))):
        subsets.append(dict(n=n, which=tag, nm=list(s), worst_fitted=e, known=max(sigma(np.array(s), NAT, f, False) for f in FE)))
thin = [dict(head=k, **row(w, 70.0, f)) for k, w in list(HEADS.items())[:2] for f in (0.3, 0.5, 2.0, 10.0)]   # rest of the asked range
AL = 0.0                      # a bare pad: iron on silicon with native oxide only (no alumina)
bare = [dict(head=k, **row(w, 70.0, f)) for k, w in list(HEADS.items())[:2] for f in FE]
AL = 50.0
paper = [dict(fe_nm=f, shift=alumina_error(FULL, (65, 75), OX, f, "Fe2O3")) for f in (1.0, 4.0)]
(HERE / "out/insitu_se.json").write_text(json.dumps(dict(heads_70=heads, angles=angles, silica=silica, lines_70=lines,
                                                         subsets_70=subsets, bare_pad_70=bare, range_ends_70=thin, oxidized_check=paper), indent=1) + "\n")
HDR = ["Largest change in Psi (deg/nm)", "in Delta (deg/nm)", "Random error, constants known (nm)",
       "constants fitted from one growing film (nm)", "Shift per 1 nm of alumina error (nm)", "Shift if n and k are 5 % off (nm)"]


def table(head, rows):
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(r) + " |" for r in rows] + [""]


def cells(r):
    return [f"{r['psi']:.2f}", f"{r['delta']:.2f}", f"{r['known']:.4f}", f"{r['fitted']:.3f}", f"{r['alumina']:+.2f}",
            f"{r['constants']:.2f}"]


L = ["# In-chamber ellipsometry of metallic iron on 50 nm alumina (SIMULATED)", "",
     "Generated by `insitu_se.py`. Bulk constants and assumed instrument noise, so a scale, not a specification.", "",
     "## Base case: one angle (70 degrees), alumina on silicon with native oxide only", ""]
L += table(["Head", "Iron (nm)", *HDR], [[r["head"], f"{r['fe_nm']:g}", *cells(r)] for r in heads])
L += ["## The rest of the iron range (70 degrees)", "",
      "Below about 1 nm the film may not be continuous, and bulk constants then do not describe it.", ""]
L += table(["Head", "Iron (nm)", *HDR], [[r["head"].split(" (")[0], f"{r['fe_nm']:g}", *cells(r)] for r in thin])
L += ["## Which angle", ""]
L += table(["Head", "Angle", "Iron (nm)", *HDR], [[r["head"].split(" (")[0], f"{r['aoi']:g}", f"{r['fe_nm']:g}", *cells(r)] for r in angles])
L += ["## Which wavelengths (70 degrees): change per nm of iron at 1, 4 and 8 nm", ""]
L += table(["Wavelength (nm)", "Psi (deg/nm)", "Delta (deg/nm)"],
           [[f"{r['nm']:g}", " / ".join(f"{x:+.2f}" for x in r["psi"]), " / ".join(f"{x:+.2f}" for x in r["delta"])] for r in lines])
L += ["Best and worst choices from the FS-8's eight, by the largest fitted-constants error over 1, 4 and 8 nm:", ""]
L += table(["Number", "", "Wavelengths (nm)", "Fitted (nm)", "Known (nm)"],
           [[str(r["n"]), r["which"], ", ".join(f"{x:g}" for x in r["nm"]), f"{r['worst_fitted']:.3f}", f"{r['known']:.4f}"] for r in subsets])
L += ["## Reading the iron on a bare pad: no alumina, silicon with native oxide (70 degrees)", ""]
L += table(["Head", "Iron (nm)", "Psi (deg/nm)", "Delta (deg/nm)", "Known (nm)", "Fitted (nm)", "Shift if n and k are 5 % off (nm)"],
           [[r["head"].split(" (")[0], f"{r['fe_nm']:g}", *cells(r)[:4], cells(r)[5]] for r in bare])
L += ["## Native oxide against 350 nm of silica (70 degrees)", ""]
L += table(["Head", "Silica (nm)", "Iron (nm)", "Known (nm)", "Fitted (nm)"],
           [[r["head"].split(" (")[0], f"{r['silica_nm']:g}", f"{r['fe_nm']:g}", f"{r['known']:.4f}", f"{r['fitted']:.3f}"] for r in silica])
L += ["Check against Allen et al. 2026 (oxidized film, 350 nm silica, 65 and 75 degrees; paper about 0.2 nm): "
      + ", ".join(f"{b['shift']:+.2f} nm at {b['fe_nm']:g} nm of iron" for b in paper) + " per 1 nm of alumina error."]
(HERE / "out/insitu_se.md").write_text("\n".join(L) + "\n")
print("\n".join(L))
