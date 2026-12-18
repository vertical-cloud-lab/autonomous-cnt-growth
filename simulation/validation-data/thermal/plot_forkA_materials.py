"""Re-plot the metals datasets of this folder (our transcribed and digitized values, not the publishers' figures).
usage: python plot_forkA_materials.py   (reads the CSVs next to this script, writes PNGs to out/)"""
import os
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)
C1, C2, C3, C4 = "#257de0", "#f47230", "#00b894", "#f2a600"   # dataviz default categorical slots 1-4 (validated)
INK, INK2 = "#191919", "#666666"
plt.rcParams.update({"font.size": 9, "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2,
                     "axes.grid": True, "grid.color": "#e6e6e6", "grid.linewidth": 0.6, "axes.spines.top": False, "axes.spines.right": False})
read = lambda f: pd.read_csv(os.path.join(HERE, f), comment="#")

# 1. stainless: k, cp, mean CTE from three sources (small multiples, one quantity per panel)
ss = read("materials_ss304_316.csv")
kim304, kim316 = ss[(ss.source_key == "Kim1975") & ss.grade.str.startswith("304L")], ss[(ss.source_key == "Kim1975") & ss.grade.str.startswith("316L")]
otk = ss[(ss.source_key == "Outokumpu2013") & ss.grade.str.startswith("4307")]
mil = ss[ss.source_key == "MILHDBK5J_AISI301"]
fig, axs = plt.subplots(1, 3, figsize=(11, 3.4), constrained_layout=True)
series = [("Kim 1975, 304L (table)", kim304, C1, "o", "-"), ("Kim 1975, 316L (table)", kim316, C2, "s", "--"),
          ("MIL-HDBK-5J Fig. 2.7.1.0, AISI 301 family (vector-extracted)", mil, C3, "^", "-"), ("Outokumpu 2013, 4307/304L (table)", otk, C4, "D", "none")]
for ax, col, lab in zip(axs, ["k_W_mK", "cp_J_kgK", "CTE_mean_um_mK"], ["thermal conductivity, W/(m K)", "specific heat, J/(kg K)", "mean CTE from about 20 C, 1e-6/K"]):
    for name, d, c, m, ls in series:
        dd = d.dropna(subset=[col])
        if len(dd):
            ax.plot(dd.T_C, dd[col], color=c, marker=m, markersize=5, linewidth=1.6, linestyle=ls, label=name)
    ax.set_xlabel("temperature, C"); ax.set_title(lab, fontsize=9, color=INK, loc="left")
axs[0].legend(fontsize=7, frameon=False, loc="upper left")
fig.suptitle("Types 304/316 stainless: values transcribed or vector-extracted by Run 10 (materials_ss304_316.csv)", fontsize=9, color=INK)
fig.savefig(os.path.join(OUT, "ss304_316_k_cp_cte_by_source.png"), dpi=150); plt.close(fig)

# 2. 6061: E and Fty at temperature (percent of room temperature), and k(T)
al = read("materials_al6061t6.csv"); fx = al[al.extraction.str.startswith("vector")]
fig, axs = plt.subplots(1, 2, figsize=(9, 3.4), constrained_layout=True)
axs[0].plot(fx.T_C, fx.E_pct_RT, color=C1, marker="o", markersize=5, linewidth=1.6, label="E, typical (Fig. 3.6.2.2.4)")
axs[0].plot(fx.T_C, fx.Fty_pct_RT_0p5h, color=C2, marker="s", markersize=5, linewidth=1.6, label="Fty, 1/2 h exposure (Fig. 3.6.2.2.1(b))")
axs[0].plot(fx.T_C, fx.Fty_pct_RT_10000h, color=C3, marker="^", markersize=5, linewidth=1.6, linestyle="--", label="Fty, 10000 h exposure (Fig. 3.6.2.2.1(b))")
axs[0].set_xlabel("temperature, C"); axs[0].set_title("percent of room-temperature value", fontsize=9, loc="left", color=INK); axs[0].legend(fontsize=7, frameon=False)
axs[1].plot(fx.T_C, fx.k_W_mK, color=C1, marker="o", markersize=5, linewidth=1.6, label="MIL-HDBK-5J Fig. 3.6.2.0 (K, T6)")
nist = al[al.source_key == "NIST_Cryo6061"]
axs[1].plot(nist.T_C, nist.k_W_mK, color=C2, marker="D", markersize=6, linestyle="none", label="NIST cryogenic fit at 293 K")
axs[1].set_xlabel("temperature, C"); axs[1].set_title("thermal conductivity, W/(m K)", fontsize=9, loc="left", color=INK); axs[1].legend(fontsize=7, frameon=False)
fig.suptitle("6061-T6: vector-extracted from MIL-HDBK-5J figures by Run 10 (materials_al6061t6.csv)", fontsize=9, color=INK)
fig.savefig(os.path.join(OUT, "al6061_E_Fty_k_vs_T_digitized.png"), dpi=150); plt.close(fig)

# 3. copper: Young's modulus vs temperature (digitized line) with the room-temperature averages
cu = read("materials_copper_ofhc.csv")
f9 = cu[cu.location.str.startswith("Fig. 9")]; rt = cu[(cu.source_key == "Ledbetter1974") & cu.T_K.isna()]; cda = cu[(cu.source_key == "CDA_C10100") & cu.E_GPa.notna()]
fig, ax = plt.subplots(figsize=(5.2, 3.4), constrained_layout=True)
ax.plot(f9.T_K - 273.15, f9.E_GPa, color=C1, marker="o", markersize=5, linewidth=1.6, label="digitized from Ledbetter and Naimon 1974, Fig. 9 (polycrystal fit line)")
ax.errorbar([22] * len(rt), rt.E_GPa, yerr=rt.E_se_GPa, color=C2, marker="s", markersize=6, linestyle="none", label="Ledbetter and Naimon 1974, Table 10 (room temperature)")
ax.plot(cda.T_C, cda.E_GPa, color=C3, marker="^", markersize=6, linestyle="none", label="CDA C10100/C10200 page (68 F)")
ax.set_xlabel("temperature, C"); ax.set_title("copper Young's modulus, GPa", fontsize=9, loc="left", color=INK); ax.legend(fontsize=7, frameon=False)
fig.savefig(os.path.join(OUT, "copper_E_vs_T_digitized.png"), dpi=150); plt.close(fig)
print("wrote", sorted(f for f in os.listdir(OUT) if f.startswith(("ss304", "al6061", "copper"))))
