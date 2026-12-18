"""Build graphite_cp_janaf.csv: NIST-JANAF heat capacity of carbon in its reference state (graphite),
298.15-1500 K, converted to J/(kg K), as the specific heat of a CNT forest for Run 1.

    python build_graphite_cp_janaf.py <out.csv> <C-002.txt>

<C-002.txt> is https://janaf.nist.gov/tables/C-002.txt (tab-separated; read as data only).
"""
import csv
import sys

out, janaf_path = sys.argv[1], sys.argv[2]
M = 12.011  # g/mol, standard atomic weight of carbon used for the J/(mol K) -> J/(kg K) conversion
RUN1 = {300: 700, 800: 1300, 1200: 1600}  # Run 1 forest cp, J/(kg K) (simulation/thermal-fea/cell/run.py MAT["forest"])

lines = open(janaf_path, encoding="utf-8").read().splitlines()
if not lines or "C1(ref)" not in lines[0]:
    raise SystemExit(f"unexpected first line in {janaf_path!r}: {lines[:1]}")
rows = []
for line in lines[2:]:
    p = line.strip().split("\t")
    try:
        T, cp = float(p[0]), float(p[1])
    except (ValueError, IndexError):
        continue
    if 298.0 <= T <= 1500.0:
        cpk = cp * 1000.0 / M
        rows.append(dict(T_K=p[0], T_C=f"{T - 273.15:.2f}", cp_J_molK=p[1], cp_J_kgK=f"{cpk:.1f}",
                         run1_cp_J_kgK=str(RUN1[int(T)]) if T in RUN1 else "",
                         run1_over_janaf=f"{RUN1[int(T)] / cpk:.3f}" if T in RUN1 else ""))
if len(rows) != 16:
    raise SystemExit(f"expected 16 rows between 298.15 and 1500 K, got {len(rows)}")

header = """# dataset: graphite_cp_janaf
# title: Heat capacity of graphite (carbon reference state, NIST-JANAF table C-002) at 298.15-1500 K in J/(mol K) and J/(kg K), as the specific heat of a CNT forest, with Run 1's assumed forest cp alongside
# serves: Run 1 (thermal FEA of the reaction cell: CNT forest on the Si coupon); Run 5 (heat budget)
# source: M. W. Chase Jr., NIST-JANAF Thermochemical Tables, Fourth Edition, J. Phys. Chem. Ref. Data Monograph 9 (1998); table "Carbon (C), C1(ref)" (graphite reference state), NIST web edition
# doi: https://janaf.nist.gov/tables/C-002.txt
# location: Carbon (C) C1(ref) table, Cp column, rows 298.15-1500 K (tab-separated text; same values on the HTML page C-002.html)
# access: oa (NIST-JANAF web table, fetched 2026-12-11; C-002.txt sha256 d929a499d9e8...a3bf)
# extraction: table-transcribed (read by build_graphite_cp_janaf.py from the tab-separated table; J/(kg K) = J/(mol K) x 1000/12.011)
# uncertainty: transcription exact (machine-read and checked against the HTML table at 300, 800, 1000 and 1500 K); the web table states no uncertainty for Cp; the conversion uses M = 12.011 g/mol
# verified: Run 10 forest-properties helper, 2026-12-11: C-002.txt first line reads "Carbon (C) C1(ref)"; Cp 8.581, 19.827 and 23.904 J/(mol K) at 300, 800 and 1500 K match C-002.html; C-001 on the same site is niobium carbide, not graphite (checked and rejected)
# conditions: graphite, standard-state pressure 0.1 MPa (pressure has no practical effect on a solid's Cp); Run 1 rows: 300, 800 and 1200 K
# notes: Agent-derived: (1) for a CNT forest the specific heat per unit mass above room temperature follows graphite's closely, because both are set by the same in-plane and out-of-plane carbon phonons once T is well above the CNT-specific low-temperature regime (below about 100 K); no open measurement of CNT or forest cp above 400 K was found on this run (see needs-full-text.md); (2) the open measurements that exist are room-temperature values used as inputs by the conductivity papers: 700 J/(kg K) (Pei 2018; Lin 2011 thesis; Vasquez 2014 thesis), 713 J/(kg K) (Gu 2011 thesis), and 1254 J/(kg K) at 25 C by DSC on a dense forest (Park 2026), the last well above graphite's 714 and probably raised by adsorbed water or amorphous carbon (see forest_thermal_conductivity_compiled.csv); (3) a forest adsorbs water and hydrocarbons at room temperature, which adds apparent heat capacity below about 400 K but not at growth temperature
# use: Run 1 takes cp(T) for the forest from this table: 714 J/(kg K) at 300 K, 1651 at 800 K, 1895 at 1200 K (graphite). Run 1's 700/1300/1600 J/(kg K) is 2 % low at 300 K, 21 % low at 800 K and 16 % low at 1200 K (run1_over_janaf column); replace it with these values (range: graphite -5 % to +5 % above 400 K; 700-1250 J/(kg K) at room temperature for real forests). The forest's thermal mass (20 kg/m3 x 1 mm) is tiny next to the coupon's, so this mostly matters for the forest's thermal diffusivity, not for the cell's transient
# units: T_K=K; T_C=C; cp_J_molK=J/(mol K); cp_J_kgK=J/(kg K); run1_cp_J_kgK=J/(kg K); run1_over_janaf=-
"""
cols = ["T_K", "T_C", "cp_J_molK", "cp_J_kgK", "run1_cp_J_kgK", "run1_over_janaf"]
with open(out, "w", newline="", encoding="utf-8") as fh:
    fh.write(header)
    w = csv.DictWriter(fh, fieldnames=cols, lineterminator="\n")
    w.writeheader()
    for r in rows:
        w.writerow(r)
print(len(rows), "rows ->", out)
for r in rows:
    if r["run1_cp_J_kgK"]:
        print("  T", r["T_K"], "graphite", r["cp_J_kgK"], "Run 1", r["run1_cp_J_kgK"], "ratio", r["run1_over_janaf"])
