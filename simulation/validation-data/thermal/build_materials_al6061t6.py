"""Build materials_al6061t6.csv from MIL-HDBK-5J (table transcription + vector extraction of Figs. 3.6.2.0,
3.6.2.2.1(b), 3.6.2.2.4, pp. 3-273, 3-275, 3-277) and the NIST cryogenic 6061-T6 fits (computed at 293.15 K).
Usage: build_materials_al6061t6.py OUT.csv MIL-HDBK-5J.pdf   (re-runs the vector extraction; needs digitize_milhdbk5j_curves.py next to it)"""
import csv, subprocess, sys, re, math, os
out, pdf = sys.argv[1], sys.argv[2]
here = os.path.dirname(os.path.abspath(__file__))
TF = [68, 75, 122, 167, 212, 257, 302, 347, 392, 437, 482, 527, 572, 662, 752, 842, 932, 1000]
def run(page, wmin, wmax, xcal, ycal, frame, excl=""):
    args = [sys.executable, "-I", os.path.join(here, "digitize_milhdbk5j_curves.py"), pdf, str(page), str(wmin), str(wmax), xcal, ycal, frame,
            ",".join(str(t) for t in TF), excl]
    res = {}
    for line in subprocess.run(args, capture_output=True, text=True).stdout.splitlines():
        m = re.match(r"T_F=([\d.]+) T_C=[-\d.]+: ?(.*)$", line)
        if m:
            vals = [float(v) for v in m.group(2).split(",") if v.strip()]
            res[float(m.group(1))] = vals
    return res
X575, FR575 = "231.23,-400,411.12,800", "222.2,172.2,441.2,578.6"
C = run(575, 1.1, 1.2, X575, "578.57,0,537.97,0.05", FR575, "20,21,22,24,25")
K = run(575, 1.1, 1.2, X575, "578.57,0,537.97,20", FR575, "15,16,17,24,25")
A = run(575, 1.1, 1.2, X575, "578.57,7,537.97,8", FR575, "15,16,17,20,21,22")
FTY = run(577, 1.4, 1.6, "153.5,-400,507.65,800", "626.7,0,156.9,160", "135.9,156.9,507.6,626.7")
EM = run(579, 1.6, 1.7, "177.7,-400,481.35,1000", "481.1,20,259.8,120", "164.6,259.8,481.3,481.1")
cols = ["source_key","doi","location","access","extraction","T_F","T_C","k_Btu_hftF","k_W_mK","cp_Btu_lbF","cp_J_kgK",
        "CTE_mean_1e6_per_F","CTE_mean_um_mK","CTE_ref_C","CTE_instant_um_mK","E_GPa","Ec_GPa","G_GPa","poisson","density_kg_m3",
        "E_pct_RT","Fty_pct_RT_0p5h","Fty_pct_RT_10000h","n_Fty_curves","Fty_A_MPa","Fty_B_MPa","Ftu_A_MPa","Ftu_B_MPa","condition"]
KSI = 6.894757
rows = []
mil = dict(source_key="MILHDBK5J", doi="https://everyspec.com/MIL-HDBK/MIL-HDBK-0001-0099/MIL_HDBK_5J_139/", access="oa (public-domain DoD handbook, EverySpec copy)")
for d, Fy, Fu in (("L", (36, 38), (42, 43)), ("LT", (35, 37), (42, 43))):
    rows.append(dict(mil, location="Table 3.6.2.0(b2), p. 3-265 (T651 plate, 0.250-2.000 in.)", extraction="table-transcribed (ksi x6.894757 = MPa; lb/in3 x27679.9 = kg/m3)",
        T_F="", T_C="", E_GPa=f"{9.9*KSI:.1f}", Ec_GPa=f"{10.1*KSI:.1f}", G_GPa=f"{3.8*KSI:.1f}", poisson="0.33", density_kg_m3=f"{0.098*27679.9:.0f}",
        Fty_A_MPa=f"{Fy[0]*KSI:.0f}", Fty_B_MPa=f"{Fy[1]*KSI:.0f}", Ftu_A_MPa=f"{Fu[0]*KSI:.0f}", Ftu_B_MPa=f"{Fu[1]*KSI:.0f}",
        condition=f"room temperature design allowables, {d} direction; A- and B-basis (statistical minima, not typical values); E 9.9e3 ksi, Ec 10.1e3 ksi, G 3.8e3 ksi, density 0.098 lb/in3"))
for T in TF:
    r = dict(mil, location="Fig. 3.6.2.0 p. 3-273 (K, C, mean alpha); Fig. 3.6.2.2.1(b) p. 3-275 (Fty at temperature); Fig. 3.6.2.2.4 p. 3-277 (E at temperature)",
             extraction="vector-extracted (PyMuPDF drawing paths; axes calibrated on the major gridlines; US units converted)", T_F=str(T), T_C=f"{(T-32)/1.8:.1f}")
    if C.get(T): r["cp_Btu_lbF"] = f"{C[T][0]:.4f}"; r["cp_J_kgK"] = f"{C[T][0]*4186.8:.0f}"
    if K.get(T): r["k_Btu_hftF"] = f"{K[T][0]:.1f}"; r["k_W_mK"] = f"{K[T][0]*1.730735:.1f}"
    if A.get(T) and T >= 122: r["CTE_mean_1e6_per_F"] = f"{A[T][0]:.2f}"; r["CTE_mean_um_mK"] = f"{A[T][0]*1.8:.2f}"; r["CTE_ref_C"] = "21.1"
    if EM.get(T): r["E_pct_RT"] = f"{EM[T][0]:.1f}"
    if FTY.get(T):
        v = FTY[T]; r["Fty_pct_RT_0p5h"] = f"{max(v):.1f}"; r["Fty_pct_RT_10000h"] = f"{min(v):.1f}"; r["n_Fty_curves"] = str(len(v))
    r["condition"] = "6061 (K labeled T6); C and K at temperature; alpha mean between 70 F and T; E and Fty as percent of room-temperature value, at temperature (Fty for exposure 1/2 h and 10000 h; one curve where they coincide)"
    rows.append(r)
# NIST cryogenic fits at 293.15 K (computed)
kc = [0.07918, 1.0957, -0.07277, 0.08084, 0.02803, -0.09464, 0.04179, -0.00571, 0]
cc = [46.6467, -314.292, 866.662, -1298.3, 1162.27, -637.795, 210.351, -38.3094, 2.96344]
Ec = [7.771221E1, 1.030646E-2, -2.924100E-4, 8.993600E-7, -1.070900E-9]
Lc = [-4.1277E2, -3.0389E-1, 8.7696E-3, -9.9821E-6, 0]
lp = lambda c, T: 10 ** sum(ci * math.log10(T) ** i for i, ci in enumerate(c))
pl = lambda c, T: sum(ci * T ** i for i, ci in enumerate(c))
T = 293.15
rows.append(dict(source_key="NIST_Cryo6061", doi="https://trc.nist.gov/cryogenics/materials/6061%20Aluminum/6061_T6Aluminum_rev.htm",
    location="property page, fit coefficients for k, cp, E and (L-L293)/L293", access="oa (NIST web page)",
    extraction="computed (NIST curve fits evaluated at 293.15 K; instantaneous CTE = numerical derivative of the expansion fit)",
    T_F=f"{T*1.8-459.67:.1f}", T_C="20.0", k_W_mK=f"{lp(kc,T):.1f}", cp_J_kgK=f"{lp(cc,T):.0f}", E_GPa=f"{pl(Ec,T):.1f}",
    CTE_instant_um_mK=f"{(pl(Lc,T+0.5)-pl(Lc,T-0.5))*10:.1f}",
    condition="fits to data at 4-300 K (k fit error 0.5 %, cp 5 %, E 1 %, expansion 4 % relative to data, per the page); 293.15 K is at the top of the fitted range"))
header = """# dataset: materials_al6061t6
# title: Aluminum 6061-T6/T651: room-temperature design allowables, and conductivity, specific heat, mean CTE, modulus and yield strength against temperature to 537 C
# serves: Run 4 (structural FEA of the aluminum frame and plates); Run 1 (thermal FEA where aluminum parts touch the cell); Run 5 (heat budget)
# source: multiple (per row)
# doi: per row
# location: per row
# access: per row
# extraction: per row
# uncertainty: vector extraction: axes calibrated on the major gridlines (residual below 0.1 pt, i.e. below 0.3 F in temperature and 0.05 % of the percent axes, 0.001 Btu/(lb F), 0.1 Btu/(h ft F), 0.003e-6/F); the figures are smoothed design curves and MIL-HDBK-5J does not state their scatter; table values are A- and B-basis allowables; NIST fit errors as stated in the row
# verified: Run 10 fork A, 2026-12-11: Table 3.6.2.0(b2) read from the born-digital PDF text (pdftotext -layout); the three figures were extracted from their vector paths (script build_materials_al6061t6.py with digitize_milhdbk5j_curves.py) and spot-checked on 80 dpi renders (curve shapes, end points); checks: E curve reads 100.4 % at 75 F and Fty curve 99.9 % at 75 F (room temperature = 100 %); K at 75 F = 87.9 Btu/(h ft F) = 152 W/(m K) agrees with the NIST cryogenic fit at 293 K (154 W/(m K)); mean alpha 70-212 F = 13.04e-6/F = 23.5e-6/K
# conditions: MIL-HDBK-5J (31 January 2003), 6061 sheet, plate, extrusions and forgings (the figures cover all products; the K curve is labeled T6); room temperature in MIL-HDBK-5 is about 70-75 F
# notes: MIL-HDBK-5J is cancelled and superseded by MMPDS (not open); its 6061 data are used here because they are public domain. Disagreements: k at room temperature 152 W/(m K) (MIL-HDBK-5J Fig. 3.6.2.0) and 154 W/(m K) (NIST fit) against the 167 W/(m K) often quoted for 6061-T6 by ASM's data page (not readable from the runner: needs-full-text.md); cp 874 J/(kg K) at 68 F and 878 at 75 F (MIL-HDBK-5J) against 943 J/(kg K) from the NIST fit at 293 K (that fit's stated error is 5 %). E 68.3 GPa (tension) and 69.6 GPa (compression) in MIL-HDBK-5J vs 70.3 GPa from the NIST fit at 293 K. Fty at temperature depends on exposure time above about 120 C (250 F): at 150 C, 83.0 % (1/2 h) vs 75.8 % (10000 h); a frame held below 100 C keeps at least 91 % of its room-temperature yield. Alpha is not given below 122 F here because the mean coefficient from 70 F is ill-defined near 70 F.
# use: frame and plates: E = E_pct_RT/100 x 68.3 GPa, yield = Fty_pct_RT/100 x (A-basis 248 MPa L, 241 MPa LT for T651 plate up to 2 in.); for heat flow use k_W_mK(T) and cp_J_kgK(T)
# units: source_key=-; doi=-; location=-; access=-; extraction=-; T_F=F; T_C=C; k_Btu_hftF=Btu/(h ft F); k_W_mK=W/(m K); cp_Btu_lbF=Btu/(lb F); cp_J_kgK=J/(kg K); CTE_mean_1e6_per_F=1e-6/F; CTE_mean_um_mK=1e-6/K; CTE_ref_C=C; CTE_instant_um_mK=1e-6/K; E_GPa=GPa; Ec_GPa=GPa; G_GPa=GPa; poisson=-; density_kg_m3=kg/m3; E_pct_RT=percent; Fty_pct_RT_0p5h=percent; Fty_pct_RT_10000h=percent; n_Fty_curves=-; Fty_A_MPa=MPa; Fty_B_MPa=MPa; Ftu_A_MPa=MPa; Ftu_B_MPa=MPa; condition=-
"""
with open(out, "w", newline="") as fh:
    fh.write(header)
    w = csv.DictWriter(fh, fieldnames=cols, lineterminator="\n")
    w.writeheader()
    for r in rows:
        w.writerow({c: r.get(c, "") for c in cols})
print(len(rows), "rows ->", out)
