"""Build materials_copper_ofhc.csv (compiled): Ho-Powell-Liley 1972 k, NIST-JANAF Cu(cr) Cp, NIST SRM 736 expansion,
CDA C10100/C10200 room-temperature data, Ledbetter-Naimon 1974 elastic constants."""
import csv, sys
out, janaf_path = sys.argv[1], sys.argv[2]
M = 63.546  # g/mol, IUPAC standard atomic weight of Cu (agent-supplied for the unit conversion)
cols = ["source_key","doi","location","access","extraction","material","T_K","T_C","k_W_mK","cp_J_molK","cp_J_kgK",
        "thermal_strain_from293K_ppm","CTE_instant_um_mK","CTE_mean_um_mK","CTE_ref_C","density_kg_m3","E_GPa","E_se_GPa",
        "G_GPa","G_se_GPa","poisson","poisson_se","dlnE_dT_per_K","dlnG_dT_per_K","condition"]
rows = []
hpl = [(273.2,4.03),(298.2,4.01),(300,4.01),(323.2,3.99),(350,3.96),(373.2,3.95),(400,3.93),(473.2,3.88),(500,3.86),
       (573.2,3.81),(600,3.79),(673.2,3.74),(700,3.73),(773.2,3.68),(800,3.66),(873.2,3.61),(900,3.59),(973.2,3.54),
       (1000,3.52),(1073.2,3.47),(1100,3.46),(1173.2,3.41),(1200,3.39),(1273.2,3.34),(1300,3.32)]
for T, k in hpl:
    rows.append(dict(source_key="Ho1972", doi="10.1063/1.3253100", location="Thermal conductivity of copper, recommended values (solid), p. 332",
        access="oa (NIST SRD reprint)", extraction="table-transcribed (W cm-1 K-1 x100)", material="copper, well-annealed high purity",
        T_K=f"{T}", T_C=f"{T-273.15:.2f}", k_W_mK=f"{k*100:.0f}", condition="recommended values; +-2 % near room temperature, +-4 % at high temperature (Remarks)"))
jan = []
for line in open(janaf_path, encoding="utf-8"):
    p = line.strip().split("\t")
    try:
        T = float(p[0]); cp = float(p[1])
    except (ValueError, IndexError):
        continue
    if 298 <= T <= 1300.0 and "CRYSTAL" not in line and "TRANSITION" not in line:
        jan.append((p[0], p[1]))
for Ts, cps in jan:
    T = float(Ts); cp = float(cps)
    rows.append(dict(source_key="JANAF_Cu", doi="https://janaf.nist.gov/tables/Cu-001.txt", location="Cu(cr,l) table, Cp column",
        access="oa (NIST-JANAF web table)", extraction="table-transcribed (J mol-1 K-1; J kg-1 K-1 = x1000/63.546)", material="copper, crystal (reference state)",
        T_K=Ts, T_C=f"{T-273.15:.2f}", cp_J_molK=cps, cp_J_kgK=f"{cp*1000/M:.1f}", condition="thermochemical reference table (Chase 1998)"))
srm = [(293,0,16.64),(300,117,16.71),(320,453,16.90),(340,793,17.07),(360,1135,17.22),(380,1481,17.38),(400,1831,17.53),
       (420,2183,17.68),(440,2538,17.82),(460,2896,17.97),(480,3256,18.11),(500,3620,18.25),(520,3986,18.39),(540,4356,18.53),
       (560,4728,18.67),(580,5102,18.81),(600,5480,18.95),(620,5860,19.09),(640,6244,19.24),(660,6630,19.38),(680,7019,19.53),
       (700,7411,19.69),(720,7807,19.84),(740,8205,20.00),(760,8607,20.16),(780,9012,20.33),(800,9420,20.51)]
# self-consistency: trapezoid integral of expansivity vs tabulated strain
worst = 0.0
for (T0, e0, a0), (T1, e1, a1) in zip(srm, srm[1:]):
    pred = e0 + 0.5*(a0 + a1)*(T1 - T0)
    worst = max(worst, abs(pred - e1))
print(f"SRM 736: worst |strain(table) - strain(integrated expansivity)| = {worst:.1f} ppm")
for T, e, a in srm:
    rows.append(dict(source_key="NIST_SRM736", doi="https://tsapps.nist.gov/srmext/certificates/archives/736.pdf",
        location="certificate p. 1, table of thermal expansion and expansivity (293-800 K rows)", access="oa (NIST certificate, scanned PDF)",
        extraction="table-transcribed (mean CTE computed by us = strain/(T-293 K))", material="copper SRM 736 (99.99 at. %, annealed at 811 K)",
        T_K=str(T), T_C=f"{T-273.15:.2f}", thermal_strain_from293K_ppm=str(e), CTE_instant_um_mK=f"{a:.2f}",
        CTE_mean_um_mK="" if T == 293 else f"{e/(T-293):.2f}", CTE_ref_C="" if T == 293 else "19.85",
        condition="expansivity uncertainty +-0.03e-6/K (certificate p. 2)"))
cda_loc = "Physical Properties table (US units), alloys.copper.org/alloy/C10100 and /C10200, fetched 2026-12-11"
base = dict(source_key="CDA_C10100", doi="https://alloys.copper.org/alloy/C10100", location=cda_loc, access="vendor-page (Copper Development Association alloy page)",
            extraction="table-transcribed (US units converted: 1 Btu/(ft h F) = 1.730735 W/(m K); 1 Btu/(lb F) = 4186.8 J/(kg K); 1e-6/F = 1.8e-6/K; 1 ksi = 6.894757 MPa)",
            material="C10100 (OFE) and C10200 (OF): same values on both pages")
rows.append(dict(base, T_K="293.15", T_C="20", density_kg_m3=f"{8.94*1000:.0f}", k_W_mK=f"{226*1.730735:.1f}", cp_J_kgK=f"{0.092*4186.8:.1f}",
                 E_GPa=f"{17000*6.894757/1000:.1f}", G_GPa=f"{6400*6.894757/1000:.1f}", condition="values at 68 F (20 C); density from specific gravity 8.94 (0.323 lb/in3); typical values"))
for Tf, Tc, a in ((212, 100, 9.4), (392, 200, 9.6), (572, 300, 9.8)):
    rows.append(dict(base, T_K=f"{Tc+273.15:.2f}", T_C=str(Tc), CTE_mean_um_mK=f"{a*1.8:.2f}", CTE_ref_C="20", condition=f"mean CTE 68-{Tf} F"))
rows.append(dict(source_key="Ledbetter1974", doi="10.1063/1.3253150", location="Table 10 (p. 923) and Table 12 (p. 925)", access="oa (NIST SRD reprint)",
    extraction="table-transcribed (1e11 N/m2 x100 = GPa; Table 12 entries x1e-4 /K)", material="polycrystalline copper, annealed (average of published data)",
    T_K="", T_C="", E_GPa="123.5", E_se_GPa="0.7", G_GPa="45.4", G_se_GPa="1.2", poisson="0.350", poisson_se="0.009", dlnE_dT_per_K="-0.00048", dlnG_dT_per_K="-0.00071",
    condition="room temperature (not stated more precisely); average of polycrystal data with standard errors; dlnE/dT from polycrystal data"))
rows.append(dict(source_key="Ledbetter1974", doi="10.1063/1.3253150", location="Table 10 (p. 923) and Table 12 (p. 925)", access="oa (NIST SRD reprint)",
    extraction="table-transcribed (1e11 N/m2 x100 = GPa; Table 12 entries x1e-4 /K)", material="quasi-isotropic copper from single-crystal constants (Ledbetter-Naimon averaging)",
    T_K="", T_C="", E_GPa="122.2", E_se_GPa="0.3", G_GPa="45.2", G_se_GPa="0.1", poisson="0.352", poisson_se="0.004", dlnE_dT_per_K="-0.00036", dlnG_dT_per_K="-0.00039",
    condition="room temperature; derived from single-crystal data; dlnE/dT and dlnG/dT from averaged single-crystal data; (1/nu)dnu/dT = +0.8e-4 /K"))

# Ledbetter 1974 Fig. 9: polycrystal least-squares fit line, raster-digitized (digitize_ledbetter1974_fig9.py; robust cubic through the traced line)
fig9 = [(300,1.2794),(350,1.2474),(400,1.2154),(450,1.1834),(500,1.1514),(550,1.1193),(600,1.0873),(650,1.0552),(700,1.0232),
        (750,0.9911),(800,0.9590),(850,0.9269),(900,0.8947),(950,0.8625),(1000,0.8303),(1050,0.7980),(1100,0.7657),(1150,0.7333),
        (1200,0.7009),(1250,0.6685),(1300,0.6360)]
for T, E in fig9:
    rows.append(dict(source_key="Ledbetter1974", doi="10.1063/1.3253150", location="Fig. 9, p. 928 (polycrystal least-squares fit line)",
        access="oa (NIST SRD reprint)", extraction="digitized-raster (600 dpi render; axes calibrated on 15 x and 9 y tick marks; line traced column by column and smoothed by a robust cubic)",
        material="polycrystalline copper (fit to published data)", T_K=str(T), T_C=f"{T-273.15:.2f}", E_GPa=f"{E*100:.1f}",
        E_se_GPa="1.0" if T < 400 else "0.5",
        condition="E_se_GPa here is our reading uncertainty, not a standard error; the figure's data scatter about the line by several percent"))

header = """# dataset: materials_copper_ofhc
# title: Oxygen-free copper (C10100/C10200, OFHC): thermal conductivity and heat capacity 273-1300 K, thermal expansion 293-800 K, Young's modulus 300-1300 K, room-temperature density and elastic constants
# serves: Run 1 (thermal FEA: CF copper gaskets, cooling coil, heater power conductors); Run 5 (heat budget, coil)
# source: multiple (per row)
# doi: per row
# location: per row
# access: per row
# extraction: per row
# uncertainty: Ho 1972: +-2 % near room temperature, +-4 % at high temperature (their Remarks); SRM 736: expansivity +-0.03e-6/K (certificate p. 2); Ledbetter 1974: standard errors per row; JANAF and CDA give no uncertainty; transcription exact (checked against page renders)
# verified: Run 10 fork A, 2026-12-11: Ho 1972 copper table (p. 332) read from a 300 dpi render (the OCR layer is unreliable); JANAF Cp read from NIST's tab-separated table; SRM 736 table read from 300 dpi renders and checked for self-consistency (integrating the expansivity reproduces every tabulated strain within 1 ppm, script build_materials_copper_ofhc.py); CDA values read from the alloy pages' HTML (C10100 and C10200 identical); Ledbetter 1974 Tables 10 and 12 read from 200-220 dpi renders; Ledbetter 1974 Fig. 9 digitized (digitize_ledbetter1974_fig9.py): tick calibration residuals at most 2.1 K and 0.001e11 N/m2, the melting-point marker reads 1355.8 K (1357.6 K expected), and the smoothed line agrees with clean pixel traces within 0.002e11 N/m2 at 450-850 and 1050-1300 K (symbols sit on the line at 300, 350, 800 and 900-1000 K). Cross-check: SRM 736 mean CTE 20-100 C (interpolated, 17.0e-6/K) vs CDA 16.92e-6/K (68-212 F)
# conditions: k is for well-annealed high-purity copper; cold-worked or lower-purity copper (C11000 ETP, gaskets from OFHC sheet) can be a few percent lower; copper melts at 1357.6 K = 1084.5 C (Ho 1972 table; JANAF lists the transition at 1358 K; CDA lists 1981 F = 1082.8 C), so the tables stop at 1300 K
# notes: Disagreements: room-temperature k 401 W/(m K) (Ho 1972, 300 K) vs 391 W/(m K) (CDA, 68 F; 101 % IACS commercial OFE), 2.6 %; room-temperature E 123.5 GPa (Ledbetter 1974 polycrystal average) vs 117 GPa (CDA 17000 ksi), 5 %. cp agrees: JANAF 24.442 J/(mol K) at 298.15 K = 384.6 J/(kg K) vs CDA 385.2. JANAF Cp converted with M = 63.546 g/mol (agent-supplied standard atomic weight). E above room temperature can be estimated from the room-temperature slope (1/E)dE/dT = -4.8e-4 /K (polycrystal data) or -3.6e-4 /K (single-crystal average) and Fig. 9 (digitized here) gives the polycrystal fit line to 1300 K: 128 GPa at 300 K, 96 GPa at 800 K (527 C), 64 GPa at 1300 K; the room-temperature average of Table 10 (123.5 GPa) lies below the fit line, which is drawn through all data including high-temperature sets. SRM 736's mean CTE uses 293 K (19.85 C) as the reference.
# use: k(T) from Ho 1972 and cp(T) from JANAF for transient FEA; thermal strain or mean CTE from SRM 736 up to 527 C (800 K) for gasket and coil stress; above 800 K no expansion data are given here
# units: source_key=-; doi=-; location=-; access=-; extraction=-; material=-; T_K=K; T_C=C; k_W_mK=W/(m K); cp_J_molK=J/(mol K); cp_J_kgK=J/(kg K); thermal_strain_from293K_ppm=1e-6; CTE_instant_um_mK=1e-6/K; CTE_mean_um_mK=1e-6/K; CTE_ref_C=C; density_kg_m3=kg/m3; E_GPa=GPa; E_se_GPa=GPa; G_GPa=GPa; G_se_GPa=GPa; poisson=-; poisson_se=-; dlnE_dT_per_K=1/K; dlnG_dT_per_K=1/K; condition=-
"""
with open(out, "w", newline="") as fh:
    fh.write(header)
    w = csv.DictWriter(fh, fieldnames=cols, lineterminator="\n")
    w.writeheader()
    for r in rows:
        w.writerow({c: r.get(c, "") for c in cols})
print(len(rows), "rows ->", out)
