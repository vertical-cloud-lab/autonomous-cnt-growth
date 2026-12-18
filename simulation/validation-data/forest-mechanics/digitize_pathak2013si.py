#!/usr/bin/env python3
"""Vector-extract Figs. S4, S5 and S9 of the Supporting Information of Pathak et al.,
ACS Nano 7, 8593 (2013), doi:10.1021/nn402710j (SI file nn402710j_si_001.pdf, open on CaltechAUTHORS).

    python3 -I digitize_pathak2013si.py /tmp/.../nn402710j_si_001.pdf

Writes, next to this script:
  pathak2013si_figS9_micropillar_cycles.csv   (engineering stress-strain, three micropillars)
  and prints the Fig. S4/S5 tube-count points used in forest_mechanics_density_gradient.csv.
PDF page indices (0-based): Fig. S4/S5 on index 7 (SI p. 8), Fig. S9 on index 14 (SI p. 15).
Run 10 forest-mechanics helper, 2026-12-11.
"""
import sys
sys.dont_write_bytecode = True
import csv, importlib.util, sys
from pathlib import Path
import numpy as np
import pymupdf

HERE = Path(__file__).resolve().parent
HEADER = """\
# dataset: pathak2013si_figS9_micropillar_cycles
# title: Engineering stress against engineering strain, in situ flat-punch compression of three VACNT micropillars with unloading (S9b square pillar at the substrate edge; S9c square pillar in the substrate interior, five load-unload cycles to increasing strain; S9d circular pillar in the substrate interior)
# serves: Run 6 (forest mechanics FEA: micropillar/flat-punch compression, cyclic loading, hysteresis, unloading modulus); Run 9 (mesoscale: buckling plateau, densification, recovery)
# source: S. Pathak, N. Mohan, E. Decolvenaere, A. Needleman, M. Bedewy, A. J. Hart, J. R. Greer, "Local relative density modulates failure and strength in vertically aligned carbon nanotubes", ACS Nano 7, 8593-8604 (2013), Supporting Information
# doi: 10.1021/nn402710j
# location: Supporting Information Fig. S9b, S9c, S9d, SI p. 15 (PDF page index 14); text SI pp. 11-12
# access: oa (Supporting Information PDF nn402710j_si_001.pdf, CaltechAUTHORS record https://resolver.caltech.edu/CaltechAUTHORS:20131204-145203712); the main article is closed and was not read
# extraction: vector-extracted (PyMuPDF drawing paths; marker bounding-box centers kept in drawing order, which follows the test history; each axis calibrated by least squares on 6 x ticks and 4-8 y ticks; max calibration residual 0.0011 strain and 0.0006 MPa); thinned to points at least 0.4 % of the axis span apart; script digitize_pathak2013si.py
# uncertainty: plotted markers are 2-3 pt wide (about +/-0.01 strain and +/-0.01 MPa at half a marker); calibration residual below 0.0011 strain and 0.0006 MPa; data above the plotted stress range (0.6 MPa in S9c and S9d, 1.3 MPa in S9b) are clipped in the source figure and absent here (S9c load5 jumps from strain 0.779 to 0.886 at the 0.6 MPa clip); the segment labels (loadN/unloadN) are agent-derived from strain reversals larger than 0.01, with the near-vertical stress drop after the maximum strain assigned to unloading; the source gives no error bars
# verified: Run 10 forest-mechanics helper, 2026-12-11: SI read in full (17 pp.). Cross-checks: interior-pillar plateau 0.15-0.25 MPa in S9c/S9d against "0.15 - 0.3 MPa" (SI p. 12); agent-derived upper-half unloading slopes of the four pre-densification S9c cycles are 13.7, 8.8, 6.3 and 9.1 MPa (mean 9.5) against the SI's interior-pillar unloading modulus 9.11 +/- 2.7 MPa (SI p. 12); the edge pillar unloaded from 0.87 strain gives about 108 MPa (post-densification)
# conditions: VACNT micropillars (Hart group growth, Bedewy and Hart co-authors; growth recipe, CNT diameter and density are in the closed main text and are not given here); square pillars about 25 um wide (SI Fig. S5 width axis) and a pillar-height axis to about 42 um (SI Fig. S4), both agent-read from SI axes; tests at 10, 100 and 1000 nm/s (SI Fig. S8 caption; the rate of each S9 curve is not stated); in situ in an SEM (room temperature, vacuum); SEM insets show about 65-70 % and 90 % strain states
# notes: curve S9b: square pillars in the three rows at the substrate edge buckle bottom-to-top with a positively sloped plateau; S9c and S9d: interior pillars buckle with the bottom fold last and a nearly flat plateau (SI pp. 11-12). The SI reports recovery R = 39.8 +/- 3.9 % (edge) and 57.9 +/- 0.9 % (interior) after post-densification unloading (SI p. 12, Fig. S8b); the strain at the end of each plotted unloading branch (S9b 0.502 from 0.873; S9d 0.254 from 0.894) is not the same quantity and should not be read as R
# use: Shape targets for a homogenized hardening-softening-hardening (foam-like) model: elastic slope, plateau level and slope, onset of densification near 0.7-0.8 strain, unloading slope growing with prior strain, hysteresis loop area per cycle; pair with forest_mechanics_density_gradient.csv for the edge vs interior difference. Not a modulus-vs-density point: the density is not given in the SI
# units: curve=-; segment=-; marker_index=-; strain=-; stress_MPa=MPa
"""
spec = importlib.util.spec_from_file_location("vector_digitize", HERE / "vector_digitize.py")
vd = importlib.util.module_from_spec(spec); spec.loader.exec_module(vd)


def extract(page, box, color):
    cal = vd.axis_calibration(page, box)
    pts = vd.markers(page, cal["frame"], color)
    x = np.array([cal["cx"][0] * a + cal["cx"][1] for a, _ in pts])
    y = np.array([cal["cy"][0] * b + cal["cy"][1] for _, b in pts])
    return x, y, cal


def segments(x, thr=0.01):
    """Label points load1, unload1, load2, ... from reversals of strain larger than thr."""
    lab, k, loading, ext = [], 1, True, x[0]
    for v in x:
        if loading:
            if v < ext - thr:
                loading = False; ext = v
            else:
                ext = max(ext, v)
        else:
            if v > ext + thr:
                loading = True; k += 1; ext = v
            else:
                ext = min(ext, v)
        lab.append(f"{'load' if loading else 'unload'}{k}")
    return lab


def move_drop_to_unload(x, labels):
    """Points after the maximum strain of a loading segment (the near-vertical stress drop at
    the start of unloading) belong to the following unloading segment."""
    labels = list(labels)
    for seg in sorted(set(labels), key=labels.index):
        if not seg.startswith("load"):
            continue
        idx = [i for i, l in enumerate(labels) if l == seg]
        imax = max(idx, key=lambda i: (x[i], -i))
        for i in idx:
            if i > imax:
                labels[i] = "un" + seg
    return labels


def thin(x, y, labels, yspan, tol=0.004):
    keep, last = [], None
    for i in range(len(x)):
        new_seg = i == 0 or labels[i] != labels[i - 1]
        if last is None or new_seg or i == len(x) - 1 or \
                np.hypot(x[i] - x[last], (y[i] - y[last]) / yspan) > tol:
            keep.append(i); last = i
    return keep


def main():
    doc = pymupdf.open(sys.argv[1])
    p14, p7 = doc[14], doc[7]
    panels = [("S9b_square_pillar_substrate_edge", (300, 140, 445, 345), (1, 0, 0), 1.4),
              ("S9c_square_pillar_substrate_interior_cyclic", (300, 360, 445, 470), (0, 0, 1), 0.7),
              ("S9d_circular_pillar_substrate_interior", (300, 480, 445, 595), (0, 0.5, 0), 0.7)]
    rows = []
    for name, box, col, yspan in panels:
        x, y, cal = extract(p14, box, col)
        lab = move_drop_to_unload(x, segments(x))
        keep = thin(x, y, lab, yspan)
        print(f"{name}: {len(x)} markers, kept {len(keep)}; x residual {cal['resx']:.1e}, "
              f"y residual {cal['resy']:.1e} MPa; segments {sorted(set(lab), key=lab.index)}")
        for i in keep:
            rows.append([name, lab[i], i, f"{x[i]:.4f}", f"{y[i]:.4f}"])
    out = HERE / "pathak2013si_figS9_micropillar_cycles.csv"
    with open(out, "w", newline="") as fh:
        fh.write(HEADER)
        w = csv.writer(fh); w.writerow(["curve", "segment", "marker_index", "strain", "stress_MPa"]); w.writerows(rows)
    print("wrote", out, len(rows), "rows")
    for name, box, col in [("S4_session_2012-04-13", (290, 70, 445, 270), (0.199, 0.398, 1.0)),
                           ("S4_session_2012-04-08", (290, 70, 445, 270), (1.0, 0.602, 0.0)),
                           ("S5_across_width", (360, 500, 545, 660), (0.801, 0.602, 1.0))]:
        x, y, cal = extract(p7, box, col)
        print(name, f"x residual {cal['resx']:.2e}, y residual {cal['resy']:.2e}")
        for a, b in zip(x, y):
            print(f"   {a:.3f}, {b:.3f}")


if __name__ == "__main__":
    main()
