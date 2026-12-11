"""Build materials_ss304_316.csv: Kim 1975 (ANL-75-55) Tables 2, 7, 10 transcribed (300-1300 K),
checked against Kim's Eqs. (5), (7), (16), (18), (22), (24), (28), (30); plus Outokumpu Table 13 and
ORNL-6005 Table 1 rows."""
import csv, sys, os, re, subprocess
out = sys.argv[1]
mil = sys.argv[2] if len(sys.argv) > 2 else None
here = os.path.dirname(os.path.abspath(__file__))
TK = [300, 400, 500, 600, 700, 800, 900, 1000, 1100, 1200, 1300]
# Kim Table 2 (cp, cal/(g K)), Table 7 (density g/cm3, mean CTE x1e5 1/K from 298.15 K), Table 10 (k, W/(cm K))
kim = {
 "304L": dict(cp=[0.1219,0.1251,0.1283,0.1315,0.1348,0.1380,0.1412,0.1444,0.1476,0.1509,0.1541],
              rho=[7.894,7.860,7.823,7.783,7.742,7.698,7.652,7.603,7.552,7.499,7.444],
              cte=[None,1.468,1.524,1.581,1.639,1.699,1.759,1.821,1.885,1.949,2.016],
              k=[0.1297,0.1459,0.1620,0.1782,0.1944,0.2106,0.2267,0.2429,0.2591,0.2753,0.2914]),
 "316L": dict(cp=[0.1192,0.1224,0.1256,0.1287,0.1319,0.1351,0.1383,0.1414,0.1446,0.1478,0.1510],
              rho=[7.954,7.910,7.864,7.818,7.771,7.723,7.674,7.624,7.574,7.523,7.471],
              cte=[None,1.890,1.917,1.944,1.973,2.002,2.031,2.061,2.092,2.123,2.156],
              k=[0.1396,0.1553,0.1710,0.1868,0.2025,0.2182,0.2339,0.2496,0.2653,0.2810,0.2967]),
}
eq = {
 "304L": dict(cp=lambda T: 0.1122 + 3.222e-5*T, rho=lambda T: 7.9841 - 2.6506e-4*T - 1.1580e-7*T*T,
              cte=lambda T: (1.2632e-5 + 4.8544e-9*T + 7.2376e-13*T*T)*1e5, k=lambda T: 8.116e-2 + 1.618e-4*T),
 "316L": dict(cp=lambda T: 0.1097 + 3.174e-5*T, rho=lambda T: 8.0842 - 4.2086e-4*T - 3.8942e-8*T*T,
              cte=lambda T: (1.7887e-5 + 2.3977e-9*T + 3.2692e-13*T*T)*1e5, k=lambda T: 9.248e-2 + 1.571e-4*T),
}
for g in kim:
    for p in ("cp", "rho", "cte", "k"):
        dev = max(abs(v - eq[g][p](T)) / v for T, v in zip(TK, kim[g][p]) if v is not None)
        print(f"Kim {g} {p}: max relative deviation table vs equation = {dev:.2e}")
CAL = 4.184
cols = ["source_key","doi","location","access","extraction","grade","T_K","T_C","k_W_mK","cp_cal_gK","cp_J_kgK",
        "density_kg_m3","CTE_mean_um_mK","CTE_ref_C","E_GPa","E_min_GPa","E_max_GPa","poisson","poisson_min","poisson_max",
        "yield_MPa","yield_min_MPa","yield_max_MPa","resistivity_uohm_m","T_F","k_Btu_hftF","cp_Btu_lbF","CTE_mean_1e6_per_F","Ec_GPa","G_GPa","ultimate_MPa","E_pct_RT","Fty_pct_RT","condition"]
rows = []
for g, lab in (("304L", "304L (Kim: also 304)"), ("316L", "316L (Kim: also 316)")):
    for i, T in enumerate(TK):
        d = kim[g]
        rows.append(dict(source_key="Kim1975", doi="10.2172/4152287",
            location="Table 2 p. 5 (cp); Table 7 p. 14 (density, mean CTE); Table 10 p. 20 (k)",
            access="oa (OSTI, scanned report with text layer)", extraction="table-transcribed (k x100, cp x4184, density x1000, CTE x1e5 converted)",
            grade=lab, T_K=T, T_C=f"{T-273.15:.2f}", k_W_mK=f"{d['k'][i]*100:.2f}", cp_cal_gK=f"{d['cp'][i]:.4f}",
            cp_J_kgK=f"{d['cp'][i]*CAL*1000:.1f}", density_kg_m3=f"{d['rho'][i]*1000:.0f}",
            CTE_mean_um_mK="" if d['cte'][i] is None else f"{d['cte'][i]*10:.2f}", CTE_ref_C="" if d['cte'][i] is None else "25",
            condition="recommended values (smoothed experimental data, Refs. 1, 2, 6, 7, 13 of the report)"))
otk = [("4301 (304)", 7900, 17.5, 0.73), ("4307 (304L)", 7900, 18.0, 0.73), ("4401 (316)", 8000, 17.5, 0.75), ("4404 (316L)", 8000, 17.5, 0.75)]
for g, rho, cte400, res in otk:
    base = dict(source_key="Outokumpu2013", doi="https://www.outokumpu.com/-/media/from-sharepoint/documents/product/outokumpu-steel-grades-properties-global-standards.pdf",
                location="Table 13 (physical properties, austenitic grades), p. 13", access="vendor-page (maker's PDF)",
                extraction="table-transcribed", grade=g, condition="typical values; data from EN 10088 or typical (table note)")
    rows.append(dict(base, T_C="20", T_K="293.15", k_W_mK="15", cp_J_kgK="500", density_kg_m3=str(rho), E_GPa="200", resistivity_uohm_m=f"{res:.2f}",
                     condition=base["condition"] + "; room temperature (RT) taken as 20 C"))
    rows.append(dict(base, T_C="100", T_K="373.15", CTE_mean_um_mK="16.0", CTE_ref_C="20"))
    rows.append(dict(base, T_C="400", T_K="673.15", k_W_mK="20", E_GPa="172", CTE_mean_um_mK=f"{cte400:.1f}", CTE_ref_C="20"))
for g, cond, E, Emin, Emax, nu, numin, numax, y, ymin, ymax in (
        ("304", "reannealed, 25 C tensile; E dynamic", "201.1", "200.1", "201.8", "0.286", "0.282", "0.291", "200", "170", "225"),
        ("304", "mill annealed, 25 C tensile; E dynamic", "200.8", "200.0", "201.1", "0.288", "0.284", "0.290", "245", "202", "290"),
        ("316", "reannealed, 25 C tensile; E dynamic", "197.4", "196.7", "198.0", "0.293", "0.290", "0.297", "", "", ""),
        ("316", "mill annealed, 25 C tensile", "", "", "", "", "", "", "248", "200", "295")):
    rows.append(dict(source_key="Brinkman1984_ORNL6005", doi="10.2172/707698", location="Table 1, p. 3 (minimum, mean, maximum over heats)",
                     access="oa (ORNL publications server, scanned report)", extraction="table-transcribed", grade=g, T_C="25", T_K="298.15",
                     E_GPa=E, E_min_GPa=Emin, E_max_GPa=Emax, poisson=nu, poisson_min=numin, poisson_max=numax,
                     yield_MPa=y, yield_min_MPa=ymin, yield_max_MPa=ymax, condition=cond + "; mean of the heats with min and max"))

if mil:
    KSI = 6.894757
    base = dict(source_key="MILHDBK5J_AISI301", doi="https://everyspec.com/MIL-HDBK/MIL-HDBK-0001-0099/MIL_HDBK_5J_139/", access="oa (public-domain DoD handbook, EverySpec copy)")
    for d, fty, ftu in (("L", 26, 73), ("LT", 30, 75)):
        rows.append(dict(base, location="Table 2.7.1.0(b), p. 2-223 (AISI 301 and related, annealed, AMS 5901; footnotes b, c: also AISI 304 annealed AMS 5513 and AISI 316 annealed AMS 5524)",
            extraction="table-transcribed (ksi x6.894757 = MPa; lb/in3 x27679.9 = kg/m3)", grade="301 and related annealed (304, 316 per footnotes)",
            E_GPa=f"{29.0*KSI:.1f}", Ec_GPa=f"{28.0*KSI:.1f}", G_GPa=f"{11.2*KSI:.1f}", poisson="0.27", density_kg_m3=f"{0.286*27679.9:.0f}",
            yield_MPa=f"{fty*KSI:.0f}", ultimate_MPa=f"{ftu*KSI:.0f}",
            condition=f"room temperature design values, {d} direction, S-basis (specification minimum) strengths; E and Ec 29.0e3 and 28.0e3 ksi, G 11.2e3 ksi, density 0.286 lb/in3"))
    py = sys.executable
    phys = subprocess.run([py, "-I", os.path.join(here, "digitize_milhdbk5j_fig2_7_1_0.py"), mil], capture_output=True, text=True).stdout.splitlines()
    for line in phys[1:]:
        TF, TC, a, c, k = line.split(",")
        if not k and not a:
            continue
        r = dict(base, location="Fig. 2.7.1.0, p. 2-224 (physical properties of AISI 301; alpha for the annealed condition)",
            extraction="vector-extracted (PyMuPDF drawing paths; axes calibrated on the major gridlines; US units converted)",
            grade="301 (figure); Table 2.7.1.0(b) applies its physical properties to related 302, 304, 316", T_F=TF, T_C=TC, T_K=f"{float(TC)+273.15:.2f}",
            condition="K and C at temperature; alpha mean between 70 F and T (annealed)")
        if k:
            r["k_Btu_hftF"] = k; r["k_W_mK"] = f"{float(k)*1.730735:.1f}"
        if c and not c.startswith("one"):
            r["cp_Btu_lbF"] = c; r["cp_J_kgK"] = f"{float(c)*4186.8:.0f}"
        if a and a != "?" and float(TF) >= 122:
            r["CTE_mean_1e6_per_F"] = a; r["CTE_mean_um_mK"] = f"{float(a)*1.8:.2f}"; r["CTE_ref_C"] = "21.1"
        rows.append(r)
    def curve(page, wmin, wmax, xcal, ycal, frame, temps, excl=""):
        res = {}
        out_ = subprocess.run([py, "-I", os.path.join(here, "digitize_milhdbk5j_curves.py"), mil, str(page), str(wmin), str(wmax), xcal, ycal, frame,
                               ",".join(str(t) for t in temps), excl], capture_output=True, text=True).stdout
        for line in out_.splitlines():
            m = re.match(r"T_F=([\d.]+) T_C=[-\d.]+: ?(.*)$", line)
            if m and m.group(2).strip():
                res[float(m.group(1))] = float(m.group(2).split(",")[0])
        return res
    TF = [68, 75, 122, 167, 212, 302, 392, 482, 572, 662, 752, 842, 932, 1022, 1112, 1190, 1202, 1292, 1382, 1472]
    fty = curve(279, 1.2, 1.35, "132.9,-400,489.1,1400", "500.2,20,249.7,180", "120.9,218.4,528.7,531.5", TF)
    em = curve(283, 1.35, 1.5, "200.3,200,431.9,1400", "660.9,0,467.2,100", "161.6,467.2,470.5,660.9", TF, "19,20,21,22")
    for T in TF:
        if T in fty:
            rows.append(dict(base, location="Fig. 2.7.1.1.1(a), p. 2-225", extraction="vector-extracted (PyMuPDF drawing paths; axes calibrated on the major gridlines)",
                grade="301, 302, 304, 304L, 321, 347 annealed", T_F=str(T), T_C=f"{(T-32)/1.8:.1f}", T_K=f"{(T-32)/1.8+273.15:.2f}", Fty_pct_RT=f"{fty[T]:.1f}",
                condition="tensile yield strength at temperature, percent of room-temperature value, exposure up to 1/2 h"))
        if T in em:
            rows.append(dict(base, location="Fig. 2.7.1.3.4, p. 2-229", extraction="vector-extracted (PyMuPDF drawing paths; axes calibrated on the major gridlines)",
                grade="301 half-hard sheet (agent note: used as the E(T) ratio for annealed 304/316, unverified for that use)", T_F=str(T), T_C=f"{(T-32)/1.8:.1f}", T_K=f"{(T-32)/1.8+273.15:.2f}",
                E_pct_RT=f"{em[T]:.1f}", condition="tensile and compressive modulus at temperature (typical), percent of room-temperature value, exposure up to 1/2 h"))

header = """# dataset: materials_ss304_316
# title: Types 304/304L and 316/316L stainless steel: thermal conductivity, specific heat, density and mean thermal expansion to 1027 C, elastic constants, and modulus and yield strength against temperature
# serves: Run 1 (thermal FEA of the CF six-way cross, flanges and stage hardware); Run 2 (reactor CFD wall properties); Run 4 (structural FEA of steel parts); Run 5 (heat budget)
# source: multiple (per row)
# doi: per row
# location: per row
# access: per row
# extraction: per row
# uncertainty: transcription exact (Kim's OCR text checked against page renders and against his fitting equations: see verified); Kim's report states no uncertainty for the recommended values; Outokumpu values are typical values rounded to 2-3 figures; ORNL-6005 gives the min-mean-max spread over heats; MIL-HDBK-5J vector extraction: axes calibrated on the major gridlines (residual below 0.2 pt: about 1 F in temperature, 0.03 Btu/(h ft F), 0.0003 Btu/(lb F), 0.1 percent), but the alpha axis labels of Fig. 2.7.1.0 sit 4-7 pt above their gridlines, so alpha carries up to 0.2e-6/F of label-assignment uncertainty (we used the gridline just below each label)
# verified: Run 10 fork A, 2026-12-11: Kim Tables 2, 7 and 10 read from the OCR text layer and checked against 130-150 dpi renders of pp. 5, 14 and 20; every transcribed value also matches Kim's Eqs. (5), (7) (cp), (16), (18) (density), (22), (24) (mean CTE) and (28), (30) (k) to better than 0.1 % (script build_materials_ss304_316.py). Outokumpu Table 13 read from the PDF text layer (born-digital). ORNL-6005 Table 1 checked against a 150 dpi render of p. 3. MIL-HDBK-5J Table 2.7.1.0(b) read from the text layer; Figs. 2.7.1.0, 2.7.1.1.1(a), 2.7.1.3.4 vector-extracted (digitize_milhdbk5j_fig2_7_1_0.py, digitize_milhdbk5j_curves.py) and checked on renders; the Fty curve reads 99.8 % at 75 F; the E ratio at 400 C (86.6 %) matches Outokumpu's 172/200 GPa (86.0 %)
# conditions: Kim: 304L and 316L, solid region; the report recommends the same values for 304 and 316 (the grades differ only in maximum carbon content, 0.08 or 0.10 % vs 0.03 %); conductivity fits are straight lines through data to 1600 K (304L) and 1200 K (316). MIL-HDBK-5J: AISI 301 data that its Table 2.7.1.0(b) also applies to annealed 304 and 316 (footnotes b, c); the Fty(T) curve names 301, 302, 304, 304L, 321 and 347 (not 316)
# notes: CTE_mean_um_mK is the MEAN linear expansion coefficient from CTE_ref_C to T (Kim Eq. 20: 25 C; Outokumpu: 20 C; MIL-HDBK-5J: 70 F = 21.1 C). Disagreements: (1) mean CTE near 100 C: Kim 14.7e-6/K (304L, 400 K) and 18.9e-6/K (316L) vs Outokumpu 16.0e-6/K for both and MIL-HDBK-5J 16.2e-6/K (70-212 F); Kim derived CTE from density data, and his 304L-316L split is not seen in the other sources (agent note: prefer Outokumpu/MIL-HDBK-5J for thermal stress). (2) Room-temperature k: Kim 12.97 (304L) and 13.96 (316L) W/(m K) at 300 K vs Outokumpu 15 and MIL-HDBK-5J 15.5 W/(m K) at 75 F; at 400 C Kim's equations give 19.0 and 19.8 (agent-derived from Eqs. 28, 30) vs Outokumpu 20 and MIL-HDBK-5J 20.4. (3) Room-temperature cp: Kim 510 and Outokumpu 500 J/(kg K) vs MIL-HDBK-5J 453 J/(kg K) at 75 F (its curve meets Kim's near 300 C and runs up to 2.5 % above it at 500-850 C). (4) Poisson's ratio: MIL-HDBK-5J 0.27 vs ORNL-6005 0.286-0.293 (dynamic, 25 C). E at room temperature agrees: 200 (Outokumpu), 199.9 (MIL-HDBK-5J), 200.8-201.1 (304) and 197.4 GPa (316) (ORNL-6005). cp is converted with 1 cal = 4.184 J (thermochemical calorie, assumed; the report does not say which calorie; an IT calorie would raise cp by 0.07 %).
# use: Kim rows give smooth k(T), cp(T), density(T) to 1027 C; for thermal stress use the Outokumpu or MIL-HDBK-5J mean CTE; E(T) = E_pct_RT/100 x 200 GPa (MIL-HDBK-5J ratio, from 301 half-hard sheet; matches Outokumpu at 400 C) up to 643 C; annealed 304/304L yield at temperature = Fty_pct_RT/100 x a room-temperature yield from this table (MIL-HDBK-5J S-basis 179 MPa L, 207 MPa LT; ORNL-6005 heat means 200-248 MPa)
# units: source_key=-; doi=-; location=-; access=-; extraction=-; grade=-; T_K=K; T_C=C; k_W_mK=W/(m K); cp_cal_gK=cal/(g K); cp_J_kgK=J/(kg K); density_kg_m3=kg/m3; CTE_mean_um_mK=1e-6/K; CTE_ref_C=C; E_GPa=GPa; E_min_GPa=GPa; E_max_GPa=GPa; poisson=-; poisson_min=-; poisson_max=-; yield_MPa=MPa; yield_min_MPa=MPa; yield_max_MPa=MPa; resistivity_uohm_m=uohm m; T_F=F; k_Btu_hftF=Btu/(h ft F); cp_Btu_lbF=Btu/(lb F); CTE_mean_1e6_per_F=1e-6/F; Ec_GPa=GPa; G_GPa=GPa; ultimate_MPa=MPa; E_pct_RT=percent; Fty_pct_RT=percent; condition=-
"""
with open(out, "w", newline="") as fh:
    fh.write(header)
    w = csv.DictWriter(fh, fieldnames=cols, lineterminator="\n")
    w.writeheader()
    for r in rows:
        w.writerow({c: r.get(c, "") for c in cols})
print(len(rows), "rows ->", out)
