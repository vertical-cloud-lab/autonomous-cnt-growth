#!/usr/bin/env python3
"""Vector-extract Fig. S1 (storage modulus, loss modulus and tan delta against frequency, with error
bars) of the Supporting Information of Pathak et al., ACS Nano 6, 2189 (2012), doi:10.1021/nn300376j
(SI file nn300376j_si_002.pdf, open on CaltechAUTHORS).

    python3 -I digitize_pathak2012si.py /tmp/.../nn300376j_si_002.pdf

Writes pathak2012si_figS1_viscoelastic.csv next to this script. Marker centers come from the circle
paths; the +/- values from the blue error-bar segments that end or pass at the marker center.
Run 10 forest-mechanics helper, 2026-12-11.
"""
import sys
sys.dont_write_bytecode = True
import csv, importlib.util
from pathlib import Path
import pymupdf

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("vector_digitize", HERE / "vector_digitize.py")
vd = importlib.util.module_from_spec(spec); spec.loader.exec_module(vd)

PANELS = [("storage_modulus_MPa", (140, 15, 460, 228)), ("loss_modulus_MPa", (140, 230, 460, 442)),
          ("tan_delta", (140, 444, 460, 660))]
BLUE = (0.2, 0.396, 1.0)

HEADER = """\
# dataset: pathak2012si_figS1_viscoelastic
# title: Storage modulus, loss modulus and tan delta against oscillation frequency (1-50 Hz) of VACNT micropillars under flat-punch dynamic indentation, before and after densification
# serves: Run 6 (forest mechanics FEA: viscoelastic damping for cyclic loading, dynamic stiffness of the forest; compare with the temperature-invariant viscoelasticity data); Run 9 (mesoscale: dissipation targets)
# source: S. Pathak, E. J. Lim, P. Pour Shahid Saeed Abadi, S. Graham, B. A. Cola, J. R. Greer, "Higher recovery and better energy dissipation at faster strain rates in carbon nanotube bundles: an in-situ study", ACS Nano 6, 2189-2197 (2012), Supporting Information
# doi: 10.1021/nn300376j
# location: Supporting Information Fig. S1a-c (file nn300376j_si_002.pdf, p. 1); method in nn300376j_si_001.pdf pp. 2-3 (Eq. 1)
# access: oa (Supporting Information PDFs on CaltechAUTHORS, record ameq3-fts69); the main article is closed and was not read
# extraction: vector-extracted (PyMuPDF: circle-marker centers and blue error-bar segments; each panel calibrated on its own x and y tick labels by least squares); script digitize_pathak2012si.py
# uncertainty: calibration residual printed by the script (below 0.5 % of each axis span); the source plots average +/- standard deviation; error bars hidden behind a marker (smaller than the marker radius, about 4 pt) are reported empty; value_sd is the longer half of the bar; frequency_Hz is the nominal test frequency nearest to the marker (frequency_read_Hz is the calibrated reading, within 0.15 Hz)
# verified: Run 10 forest-mechanics helper, 2026-12-11: SI text read (si_001 pp. 1-4); method: indenter loaded at 10 nm/s to strains 0.18, 0.4, 0.62 and 0.84, then oscillated at about 8 nm from 1 to 50 Hz (si_001 p. 2); the text states E' and E'' rise about 2-3x after densification while tan delta does not change, and E' is frequency independent (si_001 p. 3), which the extracted values reproduce
# conditions: VACNT micropillars 30 um diameter x 30 um tall (as cited in Pathak et al. 2013 SI, Fig. S1 caption); flat punch; 10 nm/s loading; room temperature in an SEM (in situ instrument); pre-densification means strain at most 0.65, post-densification at least 0.65
# notes: the legend of panel (c) in the source labels open circles post-densification and filled circles pre-densification, the reverse of panels (a) and (b); this table follows panels (a) and (b): filled = post-densification, open = pre-densification. The source text says tan delta is the same in both regimes, so the swap does not change any tan delta conclusion
# use: Room-temperature dynamic modulus (about 130-150 MPa pre-densification, 330-430 MPa post) and tan delta about 0.06-0.12 over 1-50 Hz for a viscoelastic (Prony or fractional) forest model; loss coefficient eta is about tan delta for small amplitudes
# units: quantity=-; regime=-; frequency_Hz=Hz; value=-; value_sd=-; frequency_read_Hz=Hz
"""


def main():
    page = pymupdf.open(sys.argv[1])[0]
    rows = []
    segs = []
    for d in page.get_drawings():
        c = d.get("color")
        if c and all(abs(c[i] - BLUE[i]) < 0.02 for i in range(3)) and not d.get("fill"):
            for it in d["items"]:
                if it[0] == "l" and abs(it[1].x - it[2].x) < 0.01 and abs(it[1].y - it[2].y) > 0.3:
                    segs.append((it[1].x, min(it[1].y, it[2].y), max(it[1].y, it[2].y)))
    xcal = vd.axis_calibration(page, PANELS[-1][1])     # only panel (c) labels the shared frequency axis
    for name, box in PANELS:
        cal = vd.axis_calibration(page, box)
        if cal["cx"] is None:
            cal["cx"], cal["resx"] = xcal["cx"], xcal["resx"]
        print(name, f"x residual {cal['resx']:.2e}, y residual {cal['resy']:.2e}", file=sys.stderr)
        left, top, right, bottom = cal["frame"]
        marks = []
        for d in page.get_drawings():
            kinds = "".join(it[0] for it in d["items"])
            if kinds != "cccc":
                continue
            r = d["rect"]; cx, cy = (r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2
            if not (left < cx < right and top < cy < bottom):
                continue
            regime = "post-densification (filled)" if d.get("fill") else "pre-densification (open)"
            marks.append((cx, cy, regime, (r.y1 - r.y0) / 2))
        # drop legend markers: they sit away from the frequency ticks 1,5,10,...,50 Hz
        NOM = (1, 5, 10, 20, 30, 40, 50)
        keep = []
        for cx, cy, regime, rad in marks:
            f = cal["cx"][0] * cx + cal["cx"][1]
            if min(abs(f - t) for t in NOM) <= 0.6:
                keep.append((cx, cy, regime, rad, min(NOM, key=lambda t: abs(f - t)), f))
        # assign each error-bar segment to the nearest marker at the same x (distance from the marker center)
        bars = {i: [] for i in range(len(keep))}
        for sx, y0, y1 in segs:
            best, bi = None, None
            for i, (cx, cy, regime, rad, fn, f) in enumerate(keep):
                if abs(sx - cx) > 0.7:
                    continue
                dist = 0.0 if y0 <= cy <= y1 else min(abs(y0 - cy), abs(y1 - cy))
                if dist < rad + 1.5 and (best is None or dist < best):
                    best, bi = dist, i
            if bi is not None:
                bars[bi].append((y0, y1))
        for i, (cx, cy, regime, rad, fn, f) in enumerate(keep):
            y = cal["cy"][0] * cy + cal["cy"][1]
            sd = ""
            if bars[i]:
                ext = max(max(abs(y0 - cy), abs(y1 - cy)) for y0, y1 in bars[i])
                if ext > rad * 0.9:
                    sd = f"{abs(cal['cy'][0]) * ext:.4g}"
            rows.append([name, regime, str(fn), f"{y:.4g}", sd, f"{f:.2f}"])
    rows.sort(key=lambda r: (r[0], r[1], float(r[2])))
    out = HERE / "pathak2012si_figS1_viscoelastic.csv"
    with open(out, "w", newline="") as fh:
        fh.write(HEADER)
        w = csv.writer(fh); w.writerow(["quantity", "regime", "frequency_Hz", "value", "value_sd", "frequency_read_Hz"]); w.writerows(rows)
    for r in rows: print(r)
    print("wrote", out, len(rows), "rows")


if __name__ == "__main__":
    main()
