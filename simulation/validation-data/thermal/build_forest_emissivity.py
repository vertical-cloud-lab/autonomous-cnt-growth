"""Build forest_emissivity_compiled.csv: emissivity, absorptance and reflectance of vertically aligned CNT forests.

    /tmp/vd/bin/python -I build_forest_emissivity.py <out.csv> <mizuno_fig1.jpg> <mizuno_fig3.jpg> <mizuno_fig4.jpg> <lenert2014.pdf>

Inputs (downloaded into their own folders under /tmp/dl-forest/, never committed):
  Mizuno et al. 2009 Figs. 1, 3, 4: PMC2669394 figure images (cdn.ncbi.nlm.nih.gov/pmc/blobs/85b5/2669394/...)
  Lenert et al. 2014 author manuscript + SI: MIT DSpace 1721.1/93174 (bitstream 764fc02c-...)
Text-transcribed rows are typed in below from the full texts (PMC HTML, NASA NTRS PDFs, MIT DSpace PDF); figure rows
come from the digitizer scripts in this folder, run as subprocesses and parsed.
"""
import csv
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
out, fig1, fig3, fig4, lenert_pdf = sys.argv[1:6]


def run(script, *args):
    r = subprocess.run([sys.executable, "-I", str(HERE / script), *args], capture_output=True, text=True, check=True)
    return r.stdout


cols = ["source_key", "doi", "location", "access", "extraction", "sample", "growth", "height_um", "height_low_um",
        "height_high_um", "density_g_cm3", "area_density_mg_cm2", "quantity", "geometry", "wavelength_um",
        "wavelength_low_um", "wavelength_high_um", "temp_c", "temp_low_c", "temp_high_c", "value", "value_min",
        "value_max", "bound", "emissivity_equiv", "uncertainty", "note"]
rows = []

# ---------------------------------------------------------------- Mizuno et al. 2009 (PNAS 106, 6044)
MZ = dict(source_key="Mizuno2009", doi="10.1073/pnas.0900155106",
          access="oa (PubMed Central PMC2669394: publisher's full text as HTML and its figure images; printed pages and the SI (Fig. S1, Table S1) from Internet Archive copies of the pnas.org PDFs, captures of 2017-05-06 and 2018-04-11, because the PMC PDF and SI PDF sit behind a browser challenge)",
          sample="SWCNT forest (super-growth), on Si",
          growth="water-assisted CVD (super-growth), ethylene, 750 C, Si substrate (Methods, p. 6047)")
MZ_UNC = "source: estimated standard relative uncertainty below 1 % for the emission measurement (Methods, p. 6047)"
MZ_SI = "integration pass, 2026-12-11 (SI read from an Internet Archive copy; own digitizing of SI Fig. S1 with verification/check_mizuno2009_si.py, y on the tick marks, 0.00035 per px)"
rows.append(dict(MZ, location="Results and Discussion, 2nd paragraph, p. 6045, and Fig. 1, p. 6044 (PMC full text)", extraction="text-transcribed",
                 height_um="460", density_g_cm3="0.07", quantity="normal spectral emissivity",
                 geometry="direct emission, home-built FT-IR (NMIJ), sample and two reference blackbodies (-20 and 100 C) in vacuum",
                 wavelength_low_um="5", wavelength_high_um="12", temp_c="100", value_min="0.98", value_max="0.99", bound="range",
                 uncertainty=MZ_UNC + "; spectral standard deviation 0.003 across 5-12 um (Results and Discussion, p. 6045)",
                 note="sample in thermal equilibrium at 373 K; 'nearly wavelength independent'"))
rows.append(dict(MZ, location="Results and Discussion, 2nd paragraph, p. 6045 (PMC full text), and SI Fig. S1 (SI p. 1)", extraction="text-transcribed",
                 height_um="2", quantity="normal emissivity (height series)", geometry="as Fig. 1 (SI Fig. S1: normal spectral emissivity; method not restated)",
                 wavelength_low_um="5", wavelength_high_um="12", value="0.97", bound="lower bound", uncertainty=MZ_UNC,
                 note="'an emissivity of >0.97 even for a 2-um-tall forest'; SI Fig. S1 plots normal spectral emissivity over 5-12 um for 2, 53, 118, 210 and 460 um forests; temperature and density of the height series are not restated (agent judgment: 373 K, as Fig. 1); the Si substrate is part of what was measured; "
                      + MZ_SI + ": the 2 um curve reads 0.968-0.987 (mean 0.974); it averages 0.970 over 10-12 um and dips to 0.968 near 10.7 um, at or just below the text's >0.97"))
rows.append(dict(MZ, location="Results and Discussion, 2nd paragraph, p. 6045 (PMC full text), and SI Fig. S1 (SI p. 1)", extraction="text-transcribed",
                 height_low_um="50", height_high_um="460", quantity="normal emissivity (height series)", geometry="as Fig. 1 (SI Fig. S1: normal spectral emissivity; method not restated)",
                 wavelength_low_um="5", wavelength_high_um="12", value="0.98", bound="lower bound", uncertainty=MZ_UNC,
                 note="'an emissivity of >0.98 for forests taller than 50 um' (heights studied 2-460 um; SI Fig. S1 shows 53, 118, 210 and 460 um); "
                      + MZ_SI + ": the 53 um curve reads 0.981-0.987 (mean 0.984), consistent with >0.98"))

# Fig. 3 (six forests): density (A) and area mass density (B) against average emissivity, matched by marker color
f3 = run("digitize_mizuno2009_fig3.py", fig3)
mk = {"A": [], "B": []}
for m in re.finditer(r"marker (A|B): rgb=\((\d+),(\d+),(\d+)\).*?=(\d+\.\d+) \(\+/-[\d.]+\) emissivity=(\d+\.\d+)", f3):
    mk[m.group(1)].append(((int(m.group(2)), int(m.group(3)), int(m.group(4))), float(m.group(5)), float(m.group(6))))
assert len(mk["A"]) == 6 and len(mk["B"]) == 6, f3
names = {}
for rgbA, dens, epsA in mk["A"]:
    rgbB, amd, epsB = min(mk["B"], key=lambda t: sum((a - b) ** 2 for a, b in zip(t[0], rgbA)))
    assert abs(epsA - epsB) < 0.0003, (rgbA, epsA, epsB)
    eps = 0.5 * (epsA + epsB)
    h = 10.0 * amd / dens  # mg/cm2 over g/cm3 -> 1e-3 cm = 10 um per unit
    rows.append(dict(MZ, location="Fig. 3A (density) and Fig. 3B (area mass density), p. 6045, PMC figure image",
                     extraction="digitized-raster (PMC image 412 x 637 px; frame and tick marks located by darkness-weighted centroids: 0.005 emissivity per 100.0 px, 0.02 g/cm3 per 92.8 px, 0.5 mg/cm2 per 73.8 px; marker centroids; digitize_mizuno2009_fig3.py)",
                     height_um=f"{h:.0f}", density_g_cm3=f"{dens:.4f}", area_density_mg_cm2=f"{amd:.3f}",
                     quantity="average normal emissivity", geometry="as Fig. 1 (direct emission, FT-IR)",
                     wavelength_low_um="5", wavelength_high_um="12", temp_c="100", value=f"{eps:.4f}", emissivity_equiv=f"{eps:.4f}",
                     uncertainty="reading +/-0.0001 in emissivity (panels A and B agree within 0.0002), +/-0.0005 g/cm3, +/-0.02 mg/cm2; " + MZ_UNC,
                     note=f"marker color rgb{rgbA}; height agent-derived = area mass density / density; band and temperature not restated for Fig. 3 (agent judgment: as Fig. 1); text: no obvious trend with density 0.029-0.084 g/cm3, emissivity rises with area mass density to 0.987 above 2.33 mg/cm2"))

# Fig. 1 and Fig. 4 curves, and the Planck-weighted totals
f14 = run("digitize_mizuno2009_fig1_fig4.py", fig1, fig4)
for wl, v in re.findall(r"Fig1 wl ([\d.]+) um emissivity ([\d.]+)", f14):
    rows.append(dict(MZ, location="Fig. 1 (red line, 'SWNT forest'), p. 6044, PMC figure image",
                     extraction="digitized-raster (PMC image 499 x 364 px; y calibrated on the 0.80-0.96 tick marks, 0.000788 per px, frame top reads 0.9998 for the 1.00 label; x 5-12 um, 0.0175 um per px; red-curve row centroid, mean over +/-3 columns; digitize_mizuno2009_fig1_fig4.py)",
                     height_um="460", density_g_cm3="0.07", quantity="normal spectral emissivity", geometry="direct emission, FT-IR (NMIJ), in vacuum",
                     wavelength_um=wl, temp_c="100", value=v, emissivity_equiv=v,
                     uncertainty="reading +/-0.002; " + MZ_UNC,
                     note="curve mean over 5-12 um 0.988 (digitized), consistent with the text's 0.98-0.99 and with this sample's Fig. 3 average (0.987)"))
for panel, refstd, angle in (("4A", "Spectralon white standard", "8"), ("4B", "gold mirror", "5")):
    for wl, v in re.findall(rf"Fig{panel} wl ([\d.]+) um reflectance (-?[\d.]+)", f14):
        rows.append(dict(MZ, location=f"Fig. {panel} (red line), p. 6046, PMC figure image",
                         extraction="digitized-raster (PMC image 405 x 885 px; y calibrated on the 0.05-0.15 tick marks, 0.00096 per px, frame reads 0.200 and -0.0006 for the 0.20 and 0.00 labels; x on the inner tick marks; red-curve row centroid, mean over +/-3 columns; digitize_mizuno2009_fig1_fig4.py)",
                         height_low_um="300", height_high_um="500", quantity="hemispherical reflectance",
                         geometry=f"near-normal incidence ({angle} deg, SI Table S1), integrating sphere (hemispherical-directional), normalized to a {refstd}",
                         wavelength_um=wl, value=v, emissivity_equiv=f"{1 - float(v):.4f}",
                         uncertainty="reading +/-0.002 (a 2 px error); the text gives no uncertainty for the reflectance spectra",
                         note="room temperature (not stated); forest density not given for these samples; emissivity_equiv = 1 - reflectance, valid because transmittance was below detection (text); panels 4A and 4B come from different instruments and references and do not join at 2 um (about 0.019 at the end of 4A, 0.008 at the start of 4B), as published"))
rows.append(dict(MZ, location="Results and Discussion, 4th paragraph, p. 6045, and Fig. 4A, B, p. 6046 (PMC full text)", extraction="text-transcribed",
                 height_low_um="300", height_high_um="500", quantity="hemispherical reflectance",
                 geometry="near-normal incidence, integrating sphere", wavelength_low_um="0.2", wavelength_high_um="20",
                 value_min="0.01", value_max="0.02", bound="range", uncertainty="not stated",
                 note="text: 'extremely low at 0.01-0.02' and wavelength independent; the digitized curves dip to 0.005 below 0.45 um and in 3-8 um; SI Table S1 gives band averages of 0.0160 (standard deviation 0.0048) over 0.2-2 um at 8 deg incidence and 0.0097 (0.0041) over 2-20 um at 5 deg"))
rows.append(dict(MZ, location="Results and Discussion, 11th paragraph, p. 6047 (Fig. 6C discussion; PMC full text)", extraction="text-transcribed",
                 quantity="hemispherical reflectance", geometry="near-normal incidence, integrating sphere", wavelength_um="5",
                 value="0.007", emissivity_equiv="0.993", uncertainty="not stated",
                 note="quoted against the specular 0.0003 at 5 um; Fig. 4B digitized gives 0.0047 at 5 um, so text and figure differ by 0.002 (about the reading uncertainty)"))
rows.append(dict(MZ, location="Results and Discussion, 11th paragraph, p. 6047 (PMC full text)", extraction="text-transcribed",
                 quantity="specular reflectance", geometry="FT-IR with a geminated ellipsoid mirror system, nonpolarized (the Fig. 6C series; the text gives no angle for this value, and Fig. 6C's 11 and 20 deg points read about 3E-4, agent reading)", wavelength_um="5", value="0.0003",
                 uncertainty="not stated", note="'the observed specular reflectance (0.03% at 5 um) is much smaller than the hemispherical reflectance (0.7% at 5 um)'"))
rows.append(dict(MZ, location="Results and Discussion, 11th paragraph, p. 6047, and Fig. 6C, p. 6046 (PMC full text)", extraction="text-transcribed",
                 quantity="specular reflectance against incidence angle 11-70 deg", geometry="FT-IR with a geminated ellipsoid mirror system, nonpolarized",
                 wavelength_low_um="2", wavelength_high_um="10", value="0.02", bound="upper bound", uncertainty="not stated",
                 note="'Although the intensity of the specular reflectance increased with incident angle, it remained considerably <2%' (Fig. 6C at about 5 um); bears on hemispherical against normal emissivity; "
                      "integration pass, 2026-12-11 (own digitizing of the PMC Fig. 6C image, log axis): the markers read about 3E-4 at 11 and 20 deg, 5E-4 at 30, 1.0E-3 at 40, 4E-3 at 50, 0.013 at 60 and 0.06 at 70 deg, so the text's <2 % holds to 60 deg and the 70 deg point, about 6 %, exceeds it"))
rows.append(dict(MZ, location="Results and Discussion, 5th paragraph, p. 6045, and Fig. 4C, p. 6046 (PMC full text)", extraction="text-transcribed",
                 height_low_um="300", height_high_um="500", quantity="specular reflectance", geometry="FT-IR, 10 deg incidence (SI Table S1), normalized to an aluminum mirror",
                 wavelength_low_um="25", wavelength_high_um="200", value="0.002", bound="upper bound", uncertainty="not stated",
                 note="only specular measured beyond 20 um; the authors note that diffuse reflectance may be much larger there; "
                      "integration pass, 2026-12-11 (own digitizing of the PMC Fig. 4C image, y on the 0.02-0.06 tick marks, about +/-0.001): the red line reads above the text's <0.002, about 0.003 in 25-100 um, 0.004 in 100-150 um and 0.006 in 150-200 um (highest about 0.008 near 165 um); SI Table S1 gives the 25-200 um average as 0.0017 with a standard deviation of 0.0027, so the text's <0.002 bounds the band average, not every point of the spectrum"))
rows.append(dict(MZ, location="Results and Discussion, 3rd paragraph, p. 6045, and Fig. 4C, p. 6046 (PMC full text)", extraction="text-transcribed",
                 quantity="transmittance of forest + Si substrate", geometry="FT-IR (incidence angle not stated)", wavelength_low_um="25", wavelength_high_um="200",
                 value="0.002", bound="upper bound", uncertainty="not stated",
                 note="'the transmittance of a Si substrate with a SWNT forest (600-um thickness) dramatically decreased <0.002 compared with that of a bare Si substrate (0.2-0.5)'; transmittance below detection in the other bands; "
                      "the Fig. 4 caption gives the colors as substrate black and forest + substrate blue, the reverse of the figure's own legend; the legend matches the text (the blue curve is the bare substrate at 0.2-0.5)"))
for samp, vmin, vmax, val in (("SWCNT roll-pressed sheet and filtrated buckypaper made from forest SWCNTs (not a forest)", "0.62", "0.76", ""),
                              ("SWCNT spray-coated film made from forest SWCNTs (not a forest)", "", "", "0.92")):
    rows.append(dict(MZ, sample=samp, location="Results and Discussion, 7th paragraph, p. 6045, and Fig. 5, p. 6046 (PMC full text)", extraction="text-transcribed",
                     quantity="normal spectral emissivity", geometry="as Fig. 1 (direct emission, FT-IR)", wavelength_low_um="5", wavelength_high_um="12",
                     value=val, value_min=vmin, value_max=vmax, bound="range" if vmin else "", emissivity_equiv=val, uncertainty=MZ_UNC,
                     note="against 0.98 for the forest: densifying or dispersing the tubes removes the forest's blackness; relevant to a forest top crushed by a flat punch (agent judgment)"))
for T, eps, frac in re.findall(r"\[Planck\] T (\d+) K: normal total emissivity \(0.2-20 um\) ([\d.]+); band holds ([\d.]+) %", f14):
    if T not in ("773", "1023", "1173"):
        continue
    rows.append(dict(MZ, location="Fig. 4A and 4B, p. 6046 (digitized spectra, as the rows above)", extraction="computed (agent-derived: 1 - Planck-weighted mean of the digitized Fig. 4A/4B hemispherical reflectance over 0.2-20 um; digitize_mizuno2009_fig1_fig4.py)",
                     height_low_um="300", height_high_um="500", quantity="normal total emissivity (computed from the room-temperature spectrum)",
                     geometry="near-normal", wavelength_low_um="0.2", wavelength_high_um="20", temp_c=f"{int(T) - 273.15:.0f}", value=eps, emissivity_equiv=eps,
                     uncertainty="+/-0.002 from the digitizing; larger unknown error from assuming the room-temperature spectrum holds at temperature (no measurement found)",
                     note=f"agent-derived, not a measurement at {int(T) - 273.15:.0f} C; the 0.2-20 um band holds {frac} % of blackbody emission at {T} K; direct emission (Fig. 1) reads about 0.005 below 1 - R in 5-12 um, so 0.985-0.993 is the defensible span; SI Table S1's band averages (0.0160 over 0.2-2 um, 0.0097 over 2-20 um) weighted flat by band give 0.990 at 500, 750 and 900 C (integration pass, verification/check_mizuno2009_si.py), inside that span"))

# ---------------------------------------------------------------- Quijada et al. 2011 (SPIE 8150, 815002; NASA NTRS copy)
QJ = dict(source_key="Quijada2011", doi="10.1117/12.894601",
          access="oa (NASA NTRS 20180001197: scanned manuscript with an OCR layer, read in full)",
          growth="thermal CVD, ethylene at 750 C in a reducing environment, aluminum/iron thin-film catalyst, alumina sticking layer (Sec. 3.1-3.2, PDF p. 7)")
rows.append(dict(QJ, location="Sec. 4.3 and Fig. 10, PDF p. 11; samples Sec. 3.1 (PDF p. 7) and Sec. 4.1 (PDF p. 8)", extraction="text-transcribed",
                 sample="MWCNT forest on Si (t=0 hydrogen pre-treat), GSFC", height_low_um="50", height_high_um="100",
                 quantity="total directional emittance (computed by the authors with their Eq. 7 from total hemispherical reflectance measured near normal incidence, 0.2-110 um; Eqs. 6-7, PDF p. 3, define it as directional, not hemispherical)",
                 geometry="integrating-sphere total hemispherical reflectance (PerkinElmer Lambda 950 with a 60 mm sphere, 0.2-2.5 um; Bruker IFS 125HR sphere at 300 K and 13 deg incidence, 2-25 um; OPASI-T cryo-sphere on a Bruker IFS 113 at 5-100 K for >15 um; Sec. 2.3-2.5, PDF pp. 4-6)",
                 temp_low_c="-253", temp_high_c="27", value_min="0.97", value_max="0.98", bound="range", uncertainty="not stated",
                 note="'The average value of e(T) stays around 97-98% over the range of temperature shown in Fig. 10' (20-300 K); tubes 30-100 nm outer diameter, spacing 100-500 nm, 'about a 1% fill factor' (p. 8), i.e. a volume fraction near Run 1's 0.01-0.03 g/cm3 (agent-derived)"))
rows.append(dict(QJ, location="Sec. 4.3 and Fig. 10, PDF p. 11", extraction="text-transcribed",
                 sample="MWCNT forests on Ti and on SiN, GSFC", height_low_um="50", height_high_um="100",
                 quantity="total directional emittance (computed by the authors with their Eq. 7 from total hemispherical reflectance; see the row above)",
                 geometry="as above", temp_low_c="-253", temp_high_c="27", value="0.95", bound="lower bound", uncertainty="not stated",
                 note="'average values over 95% for both samples' (a 20-300 K average, not a floor: Fig. 10, read by eye on a 300 dpi render, shows both curves at about 0.88 near 25 K, 0.94 at 150 K and 0.97 at 300 K; integration pass, 2026-12-11); their far-IR reflectance climbs to about 10 % (Ti) and 14 % (SiN) near 100-110 um (p. 10), which matters only at cryogenic temperature"))

# ---------------------------------------------------------------- Lenert et al. 2014 (Nature Nanotechnology 9, 126)
LN = dict(source_key="Lenert2014", doi="10.1038/nnano.2013.286",
          access="oa (MIT Open Access Articles author manuscript with SI, DSpace hdl 1721.1/93174)",
          sample="MWCNT array absorber on W-coated Si (STPV absorber)", growth="as-grown MWCNT, 10-15 nm outer diameter (main text)",
          height_low_um="80", height_high_um="100")
rows.append(dict(LN, location="main text, author manuscript p. 5 (PDF p. 6); SI 'Absorber Characterization', SI p. 2 (PDF p. 18)", extraction="text-transcribed",
                 quantity="absorptance (broad spectrum)", geometry="total reflectance 0.25-1.75 um and 30 deg specular reflectance 2.8-10 um",
                 wavelength_low_um="0.25", wavelength_high_um="10", value="0.99", bound="lower bound", uncertainty="not stated",
                 note="'The broad-spectrum absorptance of the nanotube array in this study exceeds 0.99'; SI: 'Significant variations in emittance before and after high-temperature operation and amongst samples (AR=1 to 10) were not observed' (the device ran in vacuum, below 0.5 Pa (main text, PDF p. 7), near 1000-1300 K; SI p. 3 (PDF p. 19): SEMs 'after approximately 1 hr of high-temperature operation (1000-1300 K)'; also Lenert's thesis, MIT 2014, hdl 1721.1/92164, PDF p. 49, not re-read in the integration pass)"))
fl = run("digitize_lenert2014_si_fig1.py", lenert_pdf)
LN_EXT = "vector-extracted (PyMuPDF paths of the blue curve; axes from the PDF's own tick-mark paths, max tick residual 1.6 nm / 0.009 um in x and 0.009 % in y; digitize_lenert2014_si_fig1.py)"
LN_UNC = "reading below 0.0001 (plotted coordinates step 0.019 % in reflectance); value_min and value_max are the curve's spread in the bin (data noise)"
LN_CLIP = ("; in 1.2-1.75 um the plotted curve runs below the frame bottom and is clipped there (38 of 116 plotted 5 nm columns and 42 of about 317 vertices "
           "sit on the clip line at -0.0002), so value_min is the clip level, not the data minimum, and the data's true mean is lower than this "
           "clipped-curve mean by an amount the figure cannot show (integration pass, 2026-12-11)")
for lo, hi, n, mean, vmin, vmax in re.findall(r"panel a (\d+)-(\d+) nm: n (\d+), mean (-?[\d.]+) %, min (-?[\d.]+) %, max (-?[\d.]+) %", fl):
    rows.append(dict(LN, location="SI Fig. 1a, PDF p. 18", extraction=LN_EXT, quantity="total (diffuse + specular) reflectance, band mean",
                     geometry="UV-Vis-NIR spectrophotometer with diffuse reflectance accessory, Labsphere SRS-99-010 reference",
                     wavelength_low_um=f"{int(lo)/1000:.3f}", wavelength_high_um=f"{int(hi)/1000:.3f}", value=f"{float(mean)/100:.5f}",
                     value_min=f"{float(vmin)/100:.5f}", value_max=f"{float(vmax)/100:.5f}", emissivity_equiv=f"{1-float(mean)/100:.4f}",
                     uncertainty=LN_UNC, note=f"mean of {n} plotted vertices; data near 1 um omitted by the authors (lamp/detector change); room temperature (not stated)" + (LN_CLIP if int(lo) >= 1150 else "")))
for c, mean, vmin, vmax, n in re.findall(r"a bin (\d+)\+/-25 nm: mean (-?[\d.]+) %, min (-?[\d.]+), max (-?[\d.]+), n (\d+)", fl):
    if c not in ("300", "500", "700", "800", "1250", "1450", "1650"):
        continue
    rows.append(dict(LN, location="SI Fig. 1a, PDF p. 18", extraction=LN_EXT, quantity="total (diffuse + specular) reflectance",
                     geometry="UV-Vis-NIR spectrophotometer with diffuse reflectance accessory", wavelength_um=f"{int(c)/1000:.3f}",
                     value=f"{float(mean)/100:.5f}", value_min=f"{float(vmin)/100:.5f}", value_max=f"{float(vmax)/100:.5f}",
                     emissivity_equiv=f"{1-float(mean)/100:.4f}", uncertainty=LN_UNC, note=f"bin +/-25 nm, {n} vertices; room temperature (not stated)" + (LN_CLIP if int(c) >= 1150 else "")))
m = re.search(r"panel b: .*?\n.*?\n\s+\d+ curve vertices; lambda ([\d.]+)-([\d.]+) um; reflectance mean ([\d.]+) %, median [\d.]+ %, min ([\d.]+) %, max ([\d.]+) %", fl)
rows.append(dict(LN, location="SI Fig. 1b, PDF p. 18", extraction=LN_EXT, quantity="specular reflectance at 30 deg incidence, band mean",
                 geometry="FT-IR with variable-angle specular accessory (VeeMax II)", wavelength_low_um="2.8", wavelength_high_um="10",
                 value=f"{float(m.group(3))/100:.5f}", value_min=f"{float(m.group(4))/100:.5f}", value_max=f"{float(m.group(5))/100:.5f}",
                 uncertainty=LN_UNC, note="specular only, so 1 - R is an upper bound on emissivity and is not filled in; room temperature (not stated)"))
for c, mean, vmin, vmax, n in re.findall(r"b bin ([\d.]+)\+/-0.25 um: mean (-?[\d.]+) %, min (-?[\d.]+), max (-?[\d.]+), n (\d+)", fl):
    if c not in ("3", "4", "5", "6", "7", "8", "9", "9.85"):
        continue
    rows.append(dict(LN, location="SI Fig. 1b, PDF p. 18", extraction=LN_EXT, quantity="specular reflectance at 30 deg incidence",
                     geometry="FT-IR with variable-angle specular accessory (VeeMax II)", wavelength_um=c,
                     value=f"{float(mean)/100:.5f}", value_min=f"{float(vmin)/100:.5f}", value_max=f"{float(vmax)/100:.5f}",
                     uncertainty=LN_UNC, note=f"bin +/-0.25 um, {n} vertices; specular only (see band-mean row)"))

# ---------------------------------------------------------------- Kaul and Coles, NASA Tech Briefs June 2012 (JPL NPO-47876)
KC = dict(source_key="Kaul2012", doi="https://ntrs.nasa.gov/citations/20120010442",
          access="oa (NASA NTRS 20120010442, NASA Tech Briefs PDF read in full)", location="NASA Tech Briefs, June 2012, p. 23",
          extraction="text-transcribed", sample="MWCNT arrays, JPL (the brief's own plasma-grown arrays are under 10 um tall)",
          growth="plasma-enhanced CVD (the brief contrasts water-assisted thermal CVD arrays hundreds of um tall)", height_high_um="10")
rows.append(dict(KC, quantity="total hemispherical reflectance", geometry="total hemispherical", wavelength_um="1", value="0.017", emissivity_equiv="0.983",
                 bound="approximate", uncertainty="not stated ('approximately')",
                 note="the brief does not say unambiguously whether this value is for its short plasma-grown arrays or for MWCNT arrays in general (agent reading: its own arrays); emissivity_equiv assumes an opaque array"))
rows.append(dict(KC, quantity="specular reflectance", geometry="specular", wavelength_um="7", value="0.024", bound="approximate", uncertainty="not stated ('approximately')",
                 note="same caveat as the row above"))

# ---------------------------------------------------------------- X. J. Wang, PhD thesis, Georgia Tech 2011 (hdl 1853/42871)
WG = dict(source_key="Wang2011thesis", doi="https://hdl.handle.net/1853/42871",
          access="oa (Georgia Tech repository, thesis PDF; tables read from the text layer and checked on page renders)",
          wavelength_um="0.635")
t41 = [  # sample, growth mechanism, thickness um, +/-, density g/cm3, volume fraction %, absorptance IS %, absorptance BRDF %
    (1, "base-growth", 86, 10, 0.079, 3.6, 99.3, 99.0), (2, "base-growth", 107, 18, 0.072, 3.3, 98.7, 98.5),
    (3, "base-growth", 141, 9, 0.046, 2.2, 98.7, 98.4), (4, "tip-growth", 56, 13, 0.180, 8.2, 97.8, 97.6),
    (5, "tip-growth", 54, 8, 0.330, 15, 97.6, 97.3), (6, "tip-growth", 88, 14, 0.025, 1.1, 98.3, None)]
for n, mech, d, dd, rho, f, a_is, a_brdf in t41:
    for meth, a in (("integrating sphere, center mount, sample tilted about 7 deg (printed pp. 46-47)", a_is), ("integration of the measured BRDF at normal incidence", a_brdf)):
        if a is None:
            continue
        rows.append(dict(WG, location="Table 4.1 (printed p. 44, PDF p. 64) and Table 4.2 (printed p. 52, PDF p. 72)", extraction="table-transcribed",
                         sample=f"MWCNT forest, GTRI, Ch. 4 sample {n} ({mech})",
                         growth="thermal CVD, about 10 nm Fe on Si, 820 C, CH4 + C2H4 + H2 in Ar (Sec. 4.1, printed p. 40)",
                         height_um=str(d), density_g_cm3=f"{rho:.3f}", quantity="absorptance (1 - directional-hemispherical reflectance)",
                         geometry=meth, value=f"{a/100:.3f}", emissivity_equiv=f"{a/100:.3f}",
                         uncertainty="integrating-sphere Rdh relative expanded uncertainty 15 % (printed p. 47; 0.1-0.4 % in absorptance, agent-derived); the two methods differ by 0.2-0.3 % (Table 4.2); density and volume fraction uncertain by up to 50 % (printed p. 44)",
                         note=f"thickness +/-{dd} um (SEM standard deviation); volume fraction {f} % (density / 2.2 g/cm3, Table 4.1)" +
                              ("; the thesis says this density is unreliable (surface damaged, substrate not fully covered, printed p. 45)" if n == 6 else
                               "; tip-growth densities may include catalyst and impurities (printed p. 45)" if n in (4, 5) else "") +
                              "; visible wavelength only; room temperature (not stated)"))
t51 = [  # sample, pressure kPa, C2H2:H2 sccm, time min, thickness, +/-, density, +/-, f, +/-, (Rdh %, alpha %) x 3 methods
    (1, "70", "160:100", 10, 166, 16, 0.067, 0.010, 3.0, 0.5, ((0.42, 99.58), (0.58, 99.43), (0.64, 99.36))),
    (2, "0.13", "100:700", 10, 48, 5, 0.129, 0.019, 5.9, 0.9, ((0.16, 99.84), (0.20, 99.80), (0.21, 99.79))),
    (3, "70", "160:100", 2, 34, 3, 0.190, 0.028, 8.6, 1.3, ((0.10, 99.90), (0.13, 99.87), (0.18, 99.82)))]
for n, pk, gas, tmin, d, dd, rho, drho, f, df, res in t51:
    for meth, (rdh, a) in zip(("integrating sphere, center mount (diode laser or monochromator, which the text says agree closely at 635 nm, printed pp. 68-69)", "integrating sphere, back mount (635 nm diode laser)",
                               "integration of the measured BRDF at normal incidence"), res):
        rows.append(dict(WG, location="Table 5.1 (printed p. 61, PDF p. 81) and Table 5.2 (printed p. 69, PDF p. 89)", extraction="table-transcribed",
                         sample=f"MWCNT forest, Cola group (Aixtron Black Magic), Ch. 5 sample {n}",
                         growth=f"thermal CVD, Ti/Al/Fe 30/10/3 nm on Si, C2H2:H2 {gas} sccm (Table 5.1 order" + ("; the Sec. 5.1 text, printed p. 59, gives C2H2 and H2 at 100 and 160 sccm, the reverse" if gas == "160:100" else "") + f"), {pk} kPa, 750 C, {tmin} min (Sec. 5.1, Table 5.1)",
                         height_um=str(d), density_g_cm3=f"{rho:.3f}", quantity="absorptance (1 - directional-hemispherical reflectance)",
                         geometry=meth, value=f"{a/100:.4f}", emissivity_equiv=f"{a/100:.4f}",
                         uncertainty=f"Rdh relative uncertainty 30 %, i.e. 0.1-0.2 % in absorptance (printed p. 69); density +/-{drho:.3f} g/cm3 (about 15 %, printed p. 61)",
                         note=f"Rdh {rdh:.2f} % (Table 5.2); thickness +/-{dd} um; volume fraction {f} +/-{df} % (density / 2.2 g/cm3); visible wavelength only; room temperature (not stated)"))

header = """# dataset: forest_emissivity_compiled
# title: Emissivity, absorptance and reflectance of vertically aligned CNT forests (SWCNT super-growth and MWCNT, 2-600 um tall, 0.025-0.33 g/cm3 where stated), 0.2-200 um, measured at room temperature and 100 C, one row per value
# serves: Run 1 (thermal FEA of the reaction cell: forest surface emissivity on the heated coupon); Run 5 (heat budget)
# source: multiple (per row)
# doi: per row
# location: per row
# access: per row
# extraction: per row
# uncertainty: per row (column uncertainty); Mizuno 2009 states below 1 % standard relative uncertainty for its emission measurement; raster digitizing of the PMC figure images adds +/-0.0001 (Fig. 3) to +/-0.002 (Figs. 1, 4) in emissivity or reflectance; the Lenert 2014 SI curves are vector paths (reading below 0.0001); Wang 2011 gives 0.1-0.3 % in absorptance between methods and 15-50 % in density; the other sources state no uncertainty
# verified: Run 10 emissivity fork, 2026-12-11: Mizuno 2009 read in full as PMC HTML (all text values, Methods and captions), Figs. 1, 3 and 4 digitized from the PMC images with tick-mark calibration (frame corners read back to 0.9998 for 1.00, 0.200 for 0.20 and 0.0200 g/cm3 for 0.02; panels 3A and 3B give the same emissivity within 0.0002 for all six forests; the Fig. 1 forest's curve mean 0.988 matches its Fig. 3 average 0.987); Quijada 2011 read in full from the NTRS scan (OCR checked against page renders); Lenert 2014 author manuscript and SI read in full, SI Fig. 1 vector-extracted (frame corners read 250 nm, 1753 nm, 2.80 um and 10.01 um); Wang 2011 thesis Tables 4.1, 4.2, 5.1 and 5.2 transcribed and checked on page renders; Kaul 2012 tech brief read in full; integration pass, 2026-12-11: every row re-read from fresh downloads, independently of the helper. Mizuno: PMC HTML, all 11 text-row values match (the 0.03 % specular row's geometry and the transmittance row's unstated 'normal incidence' corrected) (paragraph numbers count the PMC <p> elements of Results and Discussion; the PMC PDF link returns a 'Preparing to download' page and the Europe PMC render 403, so the printed pages were pinned from the PNAS PDF's Internet Archive copy, capture of 2017-05-06: every cited sentence found by text search on pp. 6044-6047, and the -20 C reference furnace and the <1 % uncertainty, which the PDF sets in a symbol font, checked on a page render; the SI, from an Internet Archive copy of 2018-04-11, read in full: Fig. S1 confirms that the height series is normal spectral emissivity over 5-12 um (the 2 um curve dips to 0.968 near 10.7 um), and Table S1's incidence angles (8, 5, 10 deg) and band averages (0.0160, 0.0097, 0.0017) are added to the reflectance rows); own re-digitizing with its own tick calibration at positions fixed before reading the CSV: Fig. 1 8 of 8 within 0.0002, Fig. 3 all six forests within 0.00001 in emissivity, 0.0001 g/cm3 and 0.001 mg/cm2, Fig. 4 26 of 26 within 0.0010 (the CSV reads 0.0004 lower on average, inside its +/-0.002); the 500, 750 and 900 C totals recomputed from the CSV's own 26 Fig. 4 rows (0.9936, 0.9928, 0.9920) and band fractions (97.1, 98.6, 99.1 %) agree; Figs. 6C and 4C read against the text (the 70 deg point and the 25-200 um reflectance exceed the text's bounds; noted on those rows). Lenert: Internet Archive copy of the DSpace PDF (DSpace answered 405), SI Fig. 1 re-extracted with a new script, 18 of 18 means within 0.00003 and all min/max identical; main-text page corrected to p. 5 and the clipped near-IR curve disclosed. Quijada: values match; the quantity is the paper's total directional emittance (Eq. 7), not hemispherical, and the instruments are completed. Wang: 86 of 86 table values and 9 of 9 page citations match (repository PDF via DSpace REST); the 7 deg tilt, the 15 % Rdh uncertainty and the Sec. 5.1 gas-order conflict added. Kaul: both values match
# conditions: Mizuno: SWCNT super-growth forests on Si (water-assisted CVD, C2H4, 750 C), heights 2-460 um, densities 0.029-0.084 g/cm3; emission measured at 373 K in vacuum; reflectance at room temperature. Quijada: MWCNT on Si, Ti, SiN, C2H4 at 750 C, 50-100 um, about 1 % fill factor; emittance computed from reflectance for 20-300 K. Lenert: MWCNT 80-100 um, 10-15 nm diameter, on W-coated Si, room temperature, before and after use near 1000-1300 K in vacuum. Wang: MWCNT forests 34-166 um, 0.025-0.33 g/cm3, at 635 nm only. Kaul: plasma-grown MWCNT under 10 um. None of the forests was measured in H2/Ar/C2H4 or at growth temperature
# notes: GAP: no open full text gives a measured emissivity of a CNT forest above 100 C (the open search covered PMC, NASA NTRS, OSTI, arXiv, J-STAGE, MIT DSpace, the Georgia Tech repository and NPL e-prints; closed candidates are in needs-full-text.md, e.g. Shimizu et al. 2014 JJAP, a VACNT-coated blackbody radiator). The rows at 500, 750 and 900 C are agent-derived: 1 - Planck-weighted mean of Mizuno's room-temperature hemispherical reflectance (0.2-20 um holds 97-99 % of the emission at those temperatures), which assumes the forest's optics do not change with temperature. Lenert's absorber showed no change in emittance after operation near 1000-1300 K in vacuum (text, no numbers). Mizuno's 5-12 um emission at 100 C reads about 0.005 below 1 - R from the reflectance spectra, a method difference to carry as uncertainty. Densified or dispersed SWCNTs (roll-pressed sheet, buckypaper, spray coat) fall to 0.62-0.92, so a forest top crushed by mechanical testing should not keep 0.98. Mizuno's thinnest forest (2 um) already exceeds 0.97, and Wang's 34 um, 2 min forest absorbs 99.9 % at 635 nm, so a forest is effectively opaque after its first few micrometers; no source covers sub-micrometer early growth or a 0.01-0.03 g/cm3 MWCNT forest that thin (agent judgment)
# use: Run 1's 0.98 is supported, near the low end of the measured span. Measured forest normal emissivity at 100 C: 0.980-0.987 (six SWCNT forests, 170-590 um, 0.029-0.084 g/cm3) and 0.984-0.991 spectral (5-12 um); 1 - hemispherical reflectance at room temperature: 0.98-0.995 (SWCNT, 0.2-20 um) and above 0.99 (MWCNT, 80-100 um); visible absorptance 0.973-0.999 (MWCNT, 34-166 um, 0.025-0.33 g/cm3); total directional emittance averaging 0.95-0.98 over 20-300 K (MWCNT, computed by the authors from near-normal reflectance; the Ti and SiN curves dip to about 0.88 near 25 K). Run 1 should keep 0.98 as the nominal total emissivity of a grown forest (taller than about 50 um) at 750 C and run its sensitivity over 0.95-0.995 (the low end covers hemispherical against normal, less ideal MWCNT tops and the unmeasured temperature dependence; the high end is the computed 0.993). For a forest top densified by a flat punch use 0.6-0.9. For the first micrometers of growth let the coupon emissivity rise from the bare-Si value toward 0.98 rather than starting at 0.98
# units: source_key=-; doi=-; location=-; access=-; extraction=-; sample=-; growth=-; height_um=um; height_low_um=um; height_high_um=um; density_g_cm3=g/cm3; area_density_mg_cm2=mg/cm2; quantity=-; geometry=-; wavelength_um=um; wavelength_low_um=um; wavelength_high_um=um; temp_c=C; temp_low_c=C; temp_high_c=C; value=-; value_min=-; value_max=-; bound=-; emissivity_equiv=-; uncertainty=-; note=-
"""
with open(out, "w", newline="", encoding="utf-8") as fh:
    fh.write(header)
    w = csv.DictWriter(fh, fieldnames=cols, lineterminator="\n")
    w.writeheader()
    for r in rows:
        w.writerow({c: r.get(c, "") for c in cols})
print(len(rows), "rows ->", out)
