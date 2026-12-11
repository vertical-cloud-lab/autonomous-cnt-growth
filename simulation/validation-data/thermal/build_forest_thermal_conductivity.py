"""Build forest_thermal_conductivity_compiled.csv: measured thermal diffusivity and conductivity of vertically
aligned CNT forests (and one CNT mat), one row per stated value, for Run 1's forest layer.

    python build_forest_thermal_conductivity.py <out.csv>

Every alpha and k below was transcribed from the open full text named in `location` (theses on the Georgia Tech
repository, PMC full texts, and the Nature Communications Source Data workbook). The columns `density_g_cm3`
(where marked), `k_film_W_mK` (where marked) and `k_rel_agent` are agent-derived; how is written in `k_film_basis`
and in the header notes.
"""
import csv
import sys

out = sys.argv[1]

# Graphite cp (NIST-JANAF C-002, graphite_cp_janaf.csv), J/(kg K), for the agent-derived k(T)/k(29 C) ratios
JANAF_CP = {298.15: 709.1, 300: 714.4, 350: 852.6, 400: 983.8, 450: 1106.4, 500: 1217.5, 600: 1402.4, 700: 1543.3}


def cp_graphite(T):
    ks = sorted(JANAF_CP)
    for a, b in zip(ks, ks[1:]):
        if a <= T <= b:
            return JANAF_CP[a] + (JANAF_CP[b] - JANAF_CP[a]) * (T - a) / (b - a)
    raise ValueError(T)


cols = ["source_key", "doi", "location", "access", "extraction", "sample", "cnt_type", "outer_diameter_nm",
        "height_um", "height_min_um", "height_max_um", "volume_fraction_pct", "density_g_cm3", "density_basis",
        "direction", "method", "boundary", "temp_c", "alpha_mm2_s", "alpha_min_mm2_s", "alpha_max_mm2_s",
        "alpha_unc_mm2_s", "k_stated_W_mK", "k_stated_unc_W_mK", "k_stated_basis", "k_film_W_mK", "k_film_basis",
        "k_rel_agent", "note"]
rows = []

# --- Gu 2011 (Georgia Tech MS thesis): LFA on Au- and carbon-coated forests, about 500 um, Table 4.3 ---------------
GU = dict(source_key="Gu2011thesis", doi="http://hdl.handle.net/1853/41049",
          location="Table 4.3, p. 49 (PDF p. 59); method Sec. 3.4, p. 34; growth Sec. 3.2, p. 30; thickness p. 48",
          access="oa (Georgia Tech repository, thesis PDF)", extraction="table-transcribed",
          cnt_type="MWCNT", height_um="500", direction="along tubes (through the forest height)",
          method="laser flash, front face Au-coated then carbon-coated, alpha extrapolated to zero pulse energy",
          boundary="forest layer (coating effect not separately corrected)",
          k_stated_basis="alpha x 1.3 g/cm3 (density of a MWCNT, not of the forest) x 713 J/(kg K): the tube-material conductivity")
for sample, f, a, k, extra in (("1X2 (one 2 nm Fe layer)", 0.9, 48.7, 45.2, ""),
                               ("2X1 (two 1 nm Fe cycles)", 2.0, 61.8, 57.3, ""),
                               ("4X0.5 (four 0.5 nm Fe cycles)", 4.2, 81.5, 75.5, ""),
                               ("MECH (1X2 mechanically densified 4 times)", 4.0, 52.0, 48.2,
                                "; lower alpha than 4X0.5 at the same fill attributed by the author to misalignment from densifying")):
    rho = f / 100 * 1.3
    rows.append(dict(GU, sample=f"{sample}; thermal CVD 750 C, Ar/H2 670/180 sccm, C2H4 150 sccm, Fe on Al2O3/SiO2/Si",
                     volume_fraction_pct=f"{f}", density_g_cm3=f"{rho:.4f}",
                     density_basis="agent-derived: filling factor x 1.3 g/cm3 (the thesis's MWCNT density)",
                     alpha_mm2_s=f"{a}", k_stated_W_mK=f"{k}",
                     k_film_W_mK=f"{a * 1e-6 * rho * 1000 * 713:.2f}",
                     k_film_basis="agent-derived: alpha x forest density x 713 J/(kg K)",
                     note="filling factor from net mass, thickness and TEM wall count (Sec. 3.3.1); measurement temperature not stated (room temperature implied)" + extra))

# --- Lin 2011 (Georgia Tech PhD thesis, Ch. 4): LFA on Au/Ti-coated free-standing forests, 760-1200 um ----------
LIN = dict(source_key="Lin2011thesis", doi="http://hdl.handle.net/1853/45929", access="oa (Georgia Tech repository, thesis PDF)",
           cnt_type="MWCNT", outer_diameter_nm="14", direction="along tubes (through the forest height)",
           method="laser flash (Netzsch LFA 447), 150 nm Au / 30 nm Ti on the front face, Cape-Lehman + pulse correction")
lin_sample = "water-assisted thermal CVD 750 C, Ar/H2 350/180 sccm, C2H4 150 sccm; inner diameter 8.9 nm; free-standing film"
rho_lin = 0.05 * 1.3
rows.append(dict(LIN, location="Sec. 4.3.1, p. 89 (PDF p. 117); Fig. 4.7 and Eq. 4.4, p. 90; packing density p. 82 (PDF p. 110)",
                 extraction="text-transcribed (thickness range read by eye from Fig. 4.7, a raster image)",
                 sample=lin_sample + "; type II (Au/Ti-coated)", height_min_um="760", height_max_um="1200",
                 volume_fraction_pct="5", density_g_cm3=f"{rho_lin:.3f}",
                 density_basis="agent-derived: packing density 5 % x 1.3 g/cm3 (Eq. 4.4)",
                 boundary="forest only: coating and coating/CNT interface shown to shift alpha by under 0.3 % (Fig. 4.8, Eq. 4.2)",
                 alpha_mm2_s="29.45", alpha_unc_mm2_s="0.52", k_stated_W_mK="27", k_stated_unc_W_mK="1",
                 k_stated_basis="alpha x 1.3 g/cm3 (CNT, Eq. 4.4) x 700 J/(kg K): the tube-material conductivity (Eq. 4.5 text uses the CNT's own density)",
                 k_film_W_mK=f"{29.45e-6 * rho_lin * 1000 * 700:.2f}",
                 k_film_basis="agent-derived: alpha x forest density x 700 J/(kg K)",
                 note="alpha independent of thickness for coated films (Fig. 4.7); the same forests uncoated (type I) read far higher and fall with thickness, which the thesis attributes to laser penetration; temperature not stated (room temperature implied)"))
rows.append(dict(LIN, location="Sec. 4.3.1, p. 91 (PDF p. 119); Fig. 4.7", extraction="text-transcribed",
                 sample=lin_sample + "; Au/Ti coating oxidized by a 5 min 100 W microwave treatment",
                 volume_fraction_pct="5", density_g_cm3=f"{rho_lin:.3f}",
                 density_basis="agent-derived: packing density 5 % x 1.3 g/cm3 (Eq. 4.4)",
                 boundary="forest only (coating check)", alpha_mm2_s="28.41",
                 k_film_W_mK=f"{28.41e-6 * rho_lin * 1000 * 700:.2f}",
                 k_film_basis="agent-derived: alpha x forest density x 700 J/(kg K)",
                 note="3.5 % below the Au/Ti-coated mean, within the method's reproducibility (about 3 %, p. 91)"))
rows.append(dict(LIN, location="Sec. 4.3.2.1, p. 94 (PDF p. 122)", extraction="text-transcribed",
                 sample=lin_sample + "; annealed 980 C, 2 h, Ar 350 sccm + H2 200 sccm",
                 volume_fraction_pct="5", density_g_cm3=f"{rho_lin:.3f}",
                 density_basis="agent-derived: packing density 5 % x 1.3 g/cm3 (Eq. 4.4)",
                 boundary="forest only", alpha_mm2_s="34",
                 k_film_W_mK=f"{34e-6 * rho_lin * 1000 * 700:.2f}",
                 k_film_basis="agent-derived: alpha x forest density x 700 J/(kg K)",
                 note="text gives about 34 mm2/s (ID/IG down about 7 %); approximate value"))
for ratio, a in (("50 %", "9"), ("about 80 %", "1.5")):
    rows.append(dict(LIN, location="Sec. 4.3.2.2, p. 96 (PDF p. 124); Fig. 4.12", extraction="text-transcribed",
                     sample=lin_sample + f"; compressed to a compression ratio of {ratio} (buckled) before measurement",
                     volume_fraction_pct="", boundary="forest only", alpha_mm2_s=a,
                     note=f"text: compression ratio {ratio} reduces alpha from about 30 to about {a} mm2/s (approximate); relevant if an in-situ mechanical test buckles the forest"))
for times, amin, amax, fpct in (("4", "48.89", "55.61", "20"), ("9", "90.00", "103.11", "45")):
    rows.append(dict(LIN, location="Sec. 4.3.2.3, p. 98 (PDF p. 126); Fig. 4.14, p. 99", extraction="text-transcribed",
                     sample=lin_sample + f"; mechanically densified {times} times (bilateral)",
                     volume_fraction_pct=fpct, alpha_min_mm2_s=amin, alpha_max_mm2_s=amax, boundary="forest only",
                     note=f"the text prints the range with the unit W m-1 K-1, but Fig. 4.14 plots it as measured thermal diffusivity (mm2 s-1), so it is taken as alpha; volume fraction is agent-derived (5 % x {times})"))

# --- Bougher 2015 (Georgia Tech PhD thesis, Ch. 2): photoacoustic, Table 2.2 ---------------------------------------
BO = dict(source_key="Bougher2015thesis", doi="http://hdl.handle.net/1853/56200",
          location="Table 2.2, p. 35 (PDF p. 63); samples Sec. 2.3.1, pp. 29-30; uncertainty p. 33; text p. 34",
          access="oa (Georgia Tech repository, thesis PDF)", extraction="table-transcribed",
          cnt_type="MWCNT", outer_diameter_nm="", density_g_cm3="0.08",
          density_basis="stated: approximately 80 kg/m3 for both recipes (p. 30)",
          method="photoacoustic, He at 7-140 kPa, data fit for k, density, absorption length and substrate contact; cp of graphite",
          k_stated_basis="layer conductivity fitted with the forest's own density")
bo = (("15", "LPCVD", "3.8", "0.7", "3.0", "0.6", ""), ("33", "LPCVD", "1.9", "0.5", "2.2", "0.5", ""),
      ("44", "LPCVD", "0.93", "0.3", "1.2", "0.3", ""),
      ("53", "LPCVD", "1.6", "0.5", "0.44", "0.4", "; the text (p. 34) gives the Ti-coated value as 0.44 +/- 0.04, the table as +/- 0.4; a top-foil check (p. 36, PDF p. 64) gave about 1.7 +/- 1.1, supporting the bare value"),
      ("110", "APCVD", "2.5", "1.1", "3.1", "1.0", ""))
# Where the text on p. 34 prints a different +/- than Table 2.2 (integration-pass re-read, 2026-12-11); the table is kept
BO_TEXT = {("15", "Ti"): "; the text (p. 34) gives 3.0 +/- 0.8, the table +/- 0.6",
           ("44", "bare"): "; the text (p. 34) gives 0.9 +/- 0.1, the table 0.93 +/- 0.3",
           ("53", "bare"): "; the text (p. 34) gives 1.6 +/- 0.3, the table +/- 0.5"}
for h, rec, kb, ub, kt, ut, extra in bo:
    for cfg, k, u in (("bare forest (laser absorbed in the forest)", kb, ub), ("150 nm Ti on the forest tips", kt, ut)):
        star = ("; flagged in the table: fit needed an unrealistic 400 mm2 K/W substrate contact, low confidence"
                if (h == "110" and cfg.startswith("bare")) else "")
        star += BO_TEXT.get((h, "bare" if cfg.startswith("bare") else "Ti"), "")
        rows.append(dict(BO, sample=f"VACNT, {rec} recipe, CNT diameter about 7-9 nm, {cfg}", height_um=h,
                         direction="along tubes (through the forest height)",
                         boundary="forest layer (substrate and top contacts fitted separately)",
                         k_stated_W_mK=k, k_stated_unc_W_mK=u, k_film_W_mK=k, k_film_basis="stated (layer value)",
                         note="mean of 3-5 spots +/- one standard deviation; the thesis treats the Ti-coated value as the reference; temperature not stated (room temperature implied)" + star + extra))
for cfg, k, u in (("bare mat", "0.11", "0.02"), ("150 nm Ti on the mat", "0.14", "0.02")):
    rows.append(dict(BO, sample=f"MWCNT mat (sheet) 20 um thick, {cfg}", cnt_type="MWCNT mat", height_um="20",
                     density_g_cm3="", density_basis="", direction="through the mat (across tubes lying in the mat plane)",
                     boundary="mat layer", k_stated_W_mK=k, k_stated_unc_W_mK=u, k_film_W_mK=k, k_film_basis="stated (layer value)",
                     note="not a forest: the only open number found here for conduction across tubes; temperature not stated"))

# --- Park 2026 (Adv. Sci.): LFA on uncoated free-standing forests, Fig. 2 and Sec. 2.2 ----------------------------
PK = dict(source_key="Park2026", doi="10.1002/advs.78540",
          location="Sec. 2.2 text and Fig. 2a-b; Sec. 4.4 (method); Sec. 4.1 (growth); PMC13731875 full text",
          access="oa (PMC13731875, CC BY 4.0)", extraction="text-transcribed", cnt_type="MWCNT",
          volume_fraction_pct="", density_g_cm3="0.3865",
          density_basis="stated: 386.5 mg/cm3 from mass and dimensions of up to six 1 mm forests",
          direction="along tubes (through the forest height)",
          method="laser flash (Netzsch LFA 457) on the bare free-standing forest; cp 1254 J/(kg K) by DSC at 25 C",
          boundary="forest only, uncoated (laser absorbed inside the forest)",
          k_stated_basis="alpha x forest bulk density x DSC cp (layer conductivity)")
for h, a, k, gd in (("500", "83", "40", "1.75"), ("1000", "77", "37", "1.67"), ("1500", "66", "32", "1.53")):
    rows.append(dict(PK, sample=f"thermal CVD 750 C, 1 atm, Ar/H2/C2H4 300/120/90 sccm, Fe 2 nm on Al2O3 10 nm on SiO2; delaminated by oxidation at 600 C; G/D {gd}",
                     height_um=h, alpha_mm2_s=a, k_stated_W_mK=k, k_film_W_mK=k, k_film_basis="stated (layer value)",
                     note="measured at room temperature (Sec. 4.4); heights are the paper's sample names (measured 503, 1006 and 1587 um, Sec. 2.1); one density and one cp used for all heights; uncoated forests read high in Lin 2011's comparison (laser penetration), so treat as an upper value"))

# --- Han 2026 (Nat. Commun.): LFA 25-400 C, Source Data sheet "Figure 4c" -----------------------------------------
HAN = dict(source_key="Han2026", doi="10.1038/s41467-026-68614-x",
           location="Fig. 4c and Source Data workbook sheet 'Figure 4c'; Methods (LFA 457, 1 x 1 cm Si substrates; growth); outer diameter SI Fig. 3 (SI p. 10); heights SI Fig. 24 (SI p. 31)",
           access="oa (PMC12923616, CC BY-NC-ND 4.0; Source Data xlsx from the publisher's ESM server)",
           extraction="table-transcribed (Source Data workbook, values rounded to 0.01 mm2/s)",
           cnt_type="MWCNT", outer_diameter_nm="11.19", direction="along tubes (through the forest height)",
           method="laser flash (Netzsch LFA 457), forest on a 1 x 1 cm Si substrate",
           boundary="probably forest plus Si substrate (see note)")
han = ((29, 64.86809, 58.066), (100, 52.25746, 45.33367), (200, 39.61403, 36.78633),
       (300, 31.85494, 29.26167), (400, 26.58976, 24.16933))
a0 = {"grown": han[0][1], "transferred": han[0][2]}
for t, ag, at in han:
    for which, a in (("as grown on SiO2/Si", ag), ("transferred onto SiO2/Si by ice-sublimation transfer", at)):
        key = "grown" if which.startswith("as") else "transferred"
        rel = (a / a0[key]) * cp_graphite(t + 273.15) / cp_graphite(29 + 273.15)
        rows.append(dict(HAN, sample=f"VACNT {which}; 3 nm Fe on SiO2, 720 C, NH3 reduction then C2H2; forests in the paper 10-200 um tall, LFA sample height not stated",
                         temp_c=str(t), alpha_mm2_s=f"{a:.2f}", k_rel_agent=f"{rel:.2f}",
                         note="DO NOT use for the forest's k(T) without checking: agent check with Run 1's silicon inputs (k 148 and 42.2 W/(m K), cp 714 and 903 J/(kg K) at 300 and 800 K, power-law interpolation) gives bulk Si diffusivity of about 88, 64, 45, 33 and 26 mm2/s at 29-400 C, within 2-5 % of the as-grown values at 300-400 C (the transferred values sit 7-12 % below it), so the measurement likely tracks the substrate; k_rel_agent = alpha(T)/alpha(29 C) x cp_graphite(T)/cp_graphite(29 C)"))

# --- Pei 2018 (Nanomaterials): PSTTR, Sec. 3 ---------------------------------------------------------------------
rows.append(dict(source_key="Pei2018", doi="10.3390/nano8090732",
                 location="Sec. 2 (growth, volume fraction, PSTTR) and Sec. 3 text with Fig. 3b; article 732, PMC6163777 full text",
                 access="oa (PMC6163777, CC BY 4.0)", extraction="text-transcribed",
                 sample="water-assisted thermal CVD 750 C, Ar/H2 120/80 sccm with about 100 ppm water, C2H4 80 sccm; Cu-coated tips pressed on Au/Cr glass",
                 cnt_type="MWCNT", outer_diameter_nm="", height_um="500", volume_fraction_pct="1.8",
                 density_g_cm3=f"{0.018 * 2.1:.4f}", density_basis="agent-derived: 1.8 % x 2.1 g/cm3 (the paper's MWCNT density)",
                 direction="along tubes (through the forest height)",
                 method="phase-sensitive transient thermoreflectance (808 nm modulated diode laser), heat capacity = array density x 700 J/(kg K)",
                 boundary="forest layer (Cu/CNT contact conductance fitted separately)",
                 k_stated_W_mK="18", k_stated_unc_W_mK="6", k_stated_basis="layer conductivity (fit with the array's own heat capacity)",
                 k_film_W_mK="18", k_film_basis="stated (layer value)",
                 note="CNT diameters 10-20 nm; implied diffusivity 18/(37.8 kg/m3 x 700) = 680 mm2/s (agent-derived), ten times every LFA value here, so treat as an outlier high value; temperature not stated"))

# --- Nylander 2021 (ACS AMI): bonded CNT-array TIM, slope of resistance vs height ----------------------------------
rows.append(dict(source_key="Nylander2021", doi="10.1021/acsami.1c05685",
                 location="Sec. 2 (growth, LFA method) and Sec. 3.1 with Fig. 3b; ACS Appl. Mater. Interfaces 13, 30992-31000; PMC8289226 full text",
                 access="oa (PMC8289226, CC BY 4.0)", extraction="text-transcribed",
                 sample="low-pressure cold-wall CVD (Aixtron Black Magic) 700 C, C2H2 200 sccm, Fe on Al2O3; arrays bonded between Si and Cu, bond line about 30 % of the grown length",
                 cnt_type="MWCNT", height_min_um="10", height_max_um="200", direction="along tubes (through the bond line)",
                 method="laser flash (Netzsch LFA 447), double layer plus contact resistance model; k from the slope of interface resistance against array height",
                 boundary="includes bonding and tube engagement (only part of the tubes bridge both surfaces)",
                 k_stated_W_mK="4.3", k_stated_basis="effective array conductivity from the resistance-height slope",
                 k_film_W_mK="4.3", k_film_basis="stated (effective value of a compressed, bonded array)",
                 note="not an as-grown forest: compressed to about 30 % of its height and bonded; listed as a bound for engaged, densified arrays; temperature not stated"))

header = """# dataset: forest_thermal_conductivity_compiled
# title: Thermal diffusivity and thermal conductivity of vertically aligned CNT forests (MWCNT, 0.9-5 vol. %, 15-1500 um tall; one dense forest and one CNT mat for comparison), one row per stated value, with an agent-derived layer conductivity for comparison with Run 1
# serves: Run 1 (thermal FEA of the reaction cell: the CNT forest layer on the Si coupon); Run 5 (heat budget); Run 9 (mesoscale forest model, transport check)
# source: multiple (per row)
# doi: per row
# location: per row
# access: per row
# extraction: per row
# uncertainty: per row (alpha_unc_mm2_s, k_stated_unc_W_mK as the sources state them; empty where the source gives none). Transcription exact (copied from the text layer or the Source Data workbook); the Lin 2011 thickness range was read by eye from a raster figure (+/-20 um). Approximate source values (Lin: about 34, 9 and 1.5 mm2/s) are marked in note. Between methods the spread is far larger than any stated uncertainty: 0.4-40 W/(m K) for as-grown forests
# verified: Run 10 forest-properties helper, 2026-12-11: every value read in the open full text at the location given (Georgia Tech theses read as PDFs; PMC articles read as full-text XML; Han 2026 values read from the Source Data workbook, sha256 ade8eb98...ee46, and matched to the text's room-temperature values 64.87 and 58.07 mm2/s); Lin 2011 Fig. 4.14 checked to confirm that its densified-forest range is a diffusivity, not a conductivity. Run 10 main thread, 08:15: Gu 2011 Table 4.3 diffusivities and densities (8 of 8). Integration pass, 2026-12-11 11:00 UTC: every row of all seven sources re-read from fresh downloads (Georgia Tech theses through the repository's DSpace API; Park, Han, Pei and Nylander as PMC full-text XML through NCBI efetch; the Han Source Data workbook, same sha256, and its SI for the diameter and heights): all transcribed values match, Lin Figs. 4.7 and 4.14 re-read on page renders, the agent-derived k_film and k_rel_agent columns recomputed; the Bougher text-versus-table differences in three +/- values are now noted, the Han substrate note narrowed to the as-grown series, Park's measured heights and Han's SI locations added (see VERIFICATION.md)
# conditions: all along the tubes (through the forest height) except the Bougher CNT-mat rows (through a mat); all at room temperature except Han 2026 (29-400 C); forests grown by thermal CVD at 700-770 C from C2H4 or C2H2 on Fe/Al2O3, the same process family as this instrument's (750 C, 1 atm, H2/Ar/C2H4)
# notes: (1) Basis matters: laser flash measures diffusivity alpha, and alpha of a sparse forest is about the tube material's own alpha, because both conduction and heat capacity scale with the CNT fill. Gu 2011 and Lin 2011 state k = alpha x rho_CNT x cp with rho_CNT = 1.3 g/cm3, which is the tube-material conductivity (27-76 W/(m K)), not the forest layer's; the layer conductivity is alpha x rho_forest x cp (agent-derived, column k_film_W_mK). (2) Agent-derived layer values for as-grown forests along the tubes: 0.41 W/(m K) at 0.012 g/cm3 and 1.15 W/(m K) at 0.026 g/cm3 (Gu), 1.34 W/(m K) at 0.065 g/cm3 (Lin); photoacoustic layer values 0.44-3.8 W/(m K) at 0.08 g/cm3 (Bougher); dense forests reach 32-40 W/(m K) at 0.39 g/cm3 (Park, uncoated, likely high); one PSTTR fit gives 18 W/(m K) at 0.038 g/cm3 (Pei, outlier: implied alpha 680 mm2/s). (3) Uncoated forests read high in laser flash (laser absorbed inside the forest): Lin's uncoated films read roughly 48-72 mm2/s against 29-30 mm2/s coated (Fig. 4.7, read by eye), so Park's 66-83 mm2/s (uncoated) is an upper value. (4) Temperature dependence: Han 2026's 25-400 C diffusivities fall with T almost exactly as bulk silicon's do (agent check in the rows' note), so they probably measure the forest-on-silicon stack; no clean open measurement of a forest's k above room temperature was found (see needs-full-text.md: Jakubinek 2010, Akoshima 2009, Panzer 2010). (5) Across the tubes, no forest measurement was found in open full text; the only open number is a MWCNT mat through its thickness, 0.11-0.14 W/(m K) (Bougher). (6) Agent-derived for Run 1's 1 atm H2/Ar at 750 C: radiation inside a forest with a 5 um absorption length (the value Bougher uses in his sensitivity example, p. 31) adds 16 sigma T^3 x 5 um / 3 = 0.002 W/(m K) at 1023 K, negligible; gas conduction in pores of order 0.1 um is strongly Knudsen-limited, so it can matter only across the tubes, where it may be comparable to the tube-to-tube path. (7) Not transcribed: Vasquez 2014 thesis Fig. 5.1 (photoacoustic, Al2O3-coated forests, vector plot, about 3 W/(m K)), same group and method as Bougher
# use: Run 1 assumes k = 0.5 W/(m K), isotropic, constant from 300 to 1200 K. For a 0.01-0.03 g/cm3 forest along the tubes the open data give 0.35-1.3 W/(m K) at room temperature from Gu's coated laser flash (alpha 49-62 mm2/s x density x 713 J/(kg K); 0.41 and 1.15 W/(m K) in his own 0.012 and 0.026 g/cm3 forests), 0.2-0.7 W/(m K) from Lin's alpha of 29-34 mm2/s at the same densities, and 0.06-1.4 W/(m K) when Bougher's photoacoustic layer values at 0.08 g/cm3 (0.44-3.8 W/(m K)) are scaled linearly to Run 1's density (agent-derived). Run 1's 0.5 W/(m K) is therefore a fair nominal value along the tubes; take 0.5 W/(m K) (range 0.2-1.5) along the tubes and 0.05 W/(m K) (range 0.02-0.15, from the mat value and gas conduction) across them if the model is anisotropic. Keep k constant with temperature (no clean open data above room temperature; the forest's diffusivity falls as cp rises, see graphite_cp_janaf.csv) and run the 0.2/1.5 W/(m K) cases as sensitivities. Do not use the stated 27-76 W/(m K) (tube-material basis) or 32-40 W/(m K) (dense, uncoated) for a 0.02 g/cm3 forest
# units: source_key=-; doi=-; location=-; access=-; extraction=-; sample=-; cnt_type=-; outer_diameter_nm=nm; height_um=um; height_min_um=um; height_max_um=um; volume_fraction_pct=%; density_g_cm3=g/cm3; density_basis=-; direction=-; method=-; boundary=-; temp_c=C; alpha_mm2_s=mm2/s; alpha_min_mm2_s=mm2/s; alpha_max_mm2_s=mm2/s; alpha_unc_mm2_s=mm2/s; k_stated_W_mK=W/(m K); k_stated_unc_W_mK=W/(m K); k_stated_basis=-; k_film_W_mK=W/(m K); k_film_basis=-; k_rel_agent=-; note=-
"""
with open(out, "w", newline="", encoding="utf-8") as fh:
    fh.write(header)
    w = csv.DictWriter(fh, fieldnames=cols, lineterminator="\n")
    w.writeheader()
    for r in rows:
        w.writerow({c: r.get(c, "") for c in cols})
print(len(rows), "rows ->", out)
for r in rows:
    if r.get("k_film_basis", "").startswith("agent"):
        print(f"  {r['source_key']:18s} rho={r.get('density_g_cm3')} alpha={r.get('alpha_mm2_s')} -> k_film={r['k_film_W_mK']}")
    if r.get("k_rel_agent"):
        print(f"  {r['source_key']:18s} T={r['temp_c']} alpha={r['alpha_mm2_s']} k_rel={r['k_rel_agent']}")
