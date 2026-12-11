#!/usr/bin/env python3
"""Vector-extract Fig. 2b (force against displacement, uncoated CNT micropillars, flat punch) of
Poelma et al., Adv. Funct. Mater. 24, 5737 (2014), doi:10.1002/adfm.201400693, from the TU Delft
repository accepted manuscript (PDF page index 6, manuscript p. 7).

    python3 -I digitize_poelma2014.py /tmp/.../poelma2014.pdf

Writes poelma2014_fig2b_pillar_force_displacement.csv next to this script.
Run 10 forest-mechanics helper, 2026-12-11.
"""
import sys
sys.dont_write_bytecode = True
import csv, importlib.util, math, sys
from pathlib import Path
import numpy as np
import pymupdf

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("vector_digitize", HERE / "vector_digitize.py")
vd = importlib.util.module_from_spec(spec); spec.loader.exec_module(vd)

BOX = (85, 315, 285, 490)
# (curve label, pillar diameter um, marker color, item kinds filter); legend order of the source
SERIES = [("D60um", 60, (0, 0, 0), "cccc"), ("D80um", 80, (1, 0.212, 0.212), None),
          ("D100um_a", 100, (0, 0.596, 1.0), None), ("D100um_b", 100, (0, 0.666, 0.11), None),
          ("D100um_c", 100, (0, 0.937, 0.937), None), ("D150um", 150, (1, 0, 1), None)]
LEGEND_X = 19.695   # the legend markers sit at this displacement (um); drop them

HEADER = """\
# dataset: poelma2014_fig2b_pillar_force_displacement
# title: Force against displacement, flat-punch compression of uncoated as-grown CNT micropillars (100 um tall, 60-150 um diameter) to collapse and unloading
# serves: Run 6 (forest mechanics FEA: flat-punch load-depth response, collapse load, load-cell and stage sizing); Run 9 (mesoscale: critical buckling strain about 5 %)
# source: R. H. Poelma, B. Morana, S. Vollebregt, E. Schlangen, H. W. van Zeijl, X. Fan, G. Q. Zhang, "Tailoring the mechanical properties of high-aspect-ratio carbon nanotube arrays using amorphous silicon carbide coatings", Adv. Funct. Mater. 24, 5737-5744 (2014)
# doi: 10.1002/adfm.201400693
# location: Fig. 2b, accepted manuscript p. 7 (PDF page index 6); text lines 104-133 (manuscript pp. 5-6); Supplementary A1 and A5
# access: oa (TU Delft repository accepted manuscript, https://resolver.tudelft.nl/31981176-3bad-4c13-b2f8-ce06f53d9818)
# extraction: vector-extracted (PyMuPDF drawing paths: marker centers by color, in drawing order; axes calibrated on 6 x ticks and 9 y ticks; max calibration residual 0.0006 um and 0.023 mN); legend markers removed; script digitize_poelma2014.py
# uncertainty: markers are 1.7-2.5 pt wide (about +/-0.25 um and +/-0.2 mN at half a marker); the source notes the indenter overshoots during collapse (strain bursts), so points are sparse there; three 100 um pillars show the repeatability; no error bars
# verified: Run 10 forest-mechanics helper, 2026-12-11: full manuscript text read; cross-checks: the D60um peak force 2.34 mN at 4.5 um displacement gives 0.83 MPa at 4.5 % strain against the text's "about 0.85 MPa at a critical compressive strain of about 4.8 %" (manuscript p. 6); the three 100 um pillars peak at 0.89-0.93 MPa; D60um recovers 0.85 um at the end of unloading (0.9 % of the height) against the text's r <= 2 %
# conditions: as-grown MWCNT pillars, LPCVD 600 C, 80 mbar, H2/C2H2 700/50 sccm, 5 min, on Fe 2 nm / Al2O3 15 nm; height 100 +/- 2 um; areal density roughly 1e10 /cm2; Agilent G200 with a 150 um diameter diamond flat punch (larger than every pillar except D150); CSM, 2 nm at 45 Hz, strain-rate setting 0.01 /s; room temperature in air
# notes: curve labels give the pillar diameter; D100um_a, _b, _c are three different 100 um pillars (legend order: blue, green, cyan); stress = force / (pi D^2 / 4) and strain = displacement / 100 um reproduce Fig. 2c; segment loadN/unloadN is agent-derived (reversal of displacement larger than 0.3 um)
# use: Flat-punch force-displacement targets for a micropillar model: initial stiffness, peak (collapse) load near 5 % strain scaling with area, post-collapse plateau, nearly vertical unloading with almost no recovery. These are pillars on a rigid Si substrate, not a continuous film
# units: curve=-; pillar_diameter_um=um; segment=-; marker_index=-; displacement_um=um; force_mN=mN
"""


def label(x, thr=0.3):
    lab, k, loading, ext = [], 1, True, x[0]
    for v in x:
        if loading:
            if v < ext - thr: loading = False; ext = v
            else: ext = max(ext, v)
        else:
            if v > ext + thr: loading = True; k += 1; ext = v
            else: ext = min(ext, v)
        lab.append(f"{'load' if loading else 'unload'}{k}")
    # points after the maximum displacement of a loading segment belong to the unloading
    for seg in sorted(set(lab), key=lab.index):
        if seg.startswith("load"):
            idx = [i for i, l in enumerate(lab) if l == seg]
            imax = max(idx, key=lambda i: (x[i], -i))
            for i in idx:
                if i > imax: lab[i] = "un" + seg
    return lab


def main():
    page = pymupdf.open(sys.argv[1])[6]
    cal = vd.axis_calibration(page, BOX)
    print(f"x residual {cal['resx']:.1e} um, y residual {cal['resy']:.1e} mN")
    rows = []
    for name, D, col, kinds in SERIES:
        pts = vd.markers(page, cal["frame"], col, kinds=kinds)
        x = [cal["cx"][0] * a + cal["cx"][1] for a, _ in pts]
        y = [cal["cy"][0] * b + cal["cy"][1] for _, b in pts]
        keep = [i for i in range(len(x)) if not (abs(x[i] - LEGEND_X) < 0.05 and y[i] > 9)]
        x = [x[i] for i in keep]; y = [y[i] for i in keep]
        lab = label(x)
        area = math.pi * (D * 1e-3) ** 2 / 4          # mm2
        j = int(np.argmax(y[: max(1, int(np.argmax(x)))] or [0]))
        print(f"{name}: {len(x)} points; max displacement {max(x):.2f} um; peak force before max displacement "
              f"{max(y[:int(np.argmax(x))+1]):.3f} mN at {x[int(np.argmax(y[:int(np.argmax(x))+1]))]:.2f} um "
              f"-> {max(y[:int(np.argmax(x))+1]) / area / 1000:.3f} MPa; last point {x[-1]:.2f} um, {y[-1]:.3f} mN")
        for i, (a, b) in enumerate(zip(x, y)):
            rows.append([name, D, lab[i], i, f"{a:.3f}", f"{b:.4f}"])
    out = HERE / "poelma2014_fig2b_pillar_force_displacement.csv"
    with open(out, "w", newline="") as fh:
        fh.write(HEADER)
        w = csv.writer(fh)
        w.writerow(["curve", "pillar_diameter_um", "segment", "marker_index", "displacement_um", "force_mN"])
        w.writerows(rows)
    print("wrote", out, len(rows), "rows")


if __name__ == "__main__":
    main()
