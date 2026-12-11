#!/usr/bin/env python3
"""Figures for the termination-model fits and the discrimination analysis.

    python plot_termination.py --out ../out/termination

Reads ../out/termination/published_fits.json (fit_published.py) and, if present,
../out/termination/discrimination.json (discriminate.py); writes published_fits.png and
discrimination.png next to them.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fit_published as FP  # noqa: E402
import models as M  # noqa: E402

# one fixed color per model (categorical slots of the dataviz reference palette; violet for M4 for contrast)
COL = {"M1": "#257de0", "M1s": "#f47230", "M2": "#00b894", "M3": "#f2a600", "M4": "#6a4ce2", "M5": "#008a17"}
INK, MUTED, GRID = "#1f1f1f", "#6b6b6b", "#e6e6e6"
SHORT = {"M1": "M1 each tube slows", "M1s": "M1s slows, then stops", "M2": "M2 fewer tubes, collective stop",
         "M3": "M3 slows and fewer, stop", "M4": "M4 fewer tubes, anchored", "M5": "M5 supply-limited"}


def style(ax):
    ax.grid(True, color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelcolor=INK, labelsize=8)


def base(m):
    return m[:-1] if m.endswith("c") and m[:-1] in COL else m


def curve(row, m, tt):
    f, names = FP.HMODELS[m]
    p = [row["height_only"][m]["params"][n] for n in names]
    return f(tt, *p)


def ci_text(row, key, unit, scale=1.0, fmt="{:.0f}"):
    c = row.get("best_params_ci", {}).get(key)
    if not c:
        return ""
    return f"{key} = {fmt.format(c['fit'] * scale)} {unit} ({fmt.format(c['p16'] * scale)} to {fmt.format(c['p84'] * scale)})"


def published(fits, out):
    rows = {r["name"]: r for r in fits["fits"]}
    fig, axs = plt.subplots(2, 4, figsize=(16, 7.6))
    axs = axs.ravel()

    def panel(ax, names, title, models=None, tscale=1.0, tunit="s", note="", key=None):
        for i, nm in enumerate(names):
            r = rows[nm]
            t, H = np.array(r["data"]["t_s"]), np.array(r["data"]["H_um"])
            tt = np.linspace(0, t.max() * 1.02, 600)
            ax.plot(t / tscale, H, "o", ms=3.2 if len(t) > 40 else 4.5, mfc="white", mec=INK, mew=0.8, zorder=3,
                    label="digitized data" if i == 0 else None)
            for m in (models or [r["best_height_only"]]):
                lw, ls = (2.0, "-") if m == r["best_height_only"] else (1.4, "--")
                lab = None
                if i == 0:
                    lab = f"{m} (best, AICc)" if m == r["best_height_only"] else f"{m}, ΔAICc {r['height_only'][m]['daicc']:.0f}"
                ax.plot(tt / tscale, curve(r, m, tt), color=COL[m], lw=lw, ls=ls, label=lab, zorder=2)
        ax.set_title(title + ("\n" + note if note else ""), fontsize=8.8, color=INK, loc="left")
        ax.set_xlabel(f"time ({tunit})", fontsize=8.5, color=INK)
        ax.set_ylabel("forest height (µm)", fontsize=8.5, color=INK)
        style(ax)
        ax.legend(fontsize=7, frameon=False, loc="lower right")

    r = rows["Futaba2005 Fig1"]
    panel(axs[0], ["Futaba2005 Fig1"], "Futaba 2005, Fig. 1 (water-assisted)", ["M1", "M4"],
          note=ci_text(r, "tau", "s", fmt="{:.0f}").replace("tau", "τ"))
    r = rows["Vinten2010 Fig3a 900 C"]
    panel(axs[1], ["Vinten2010 Fig3a 900 C"], "Vinten 2010, Fig. 3a (900 °C, video)", ["M1s", "M1"],
          note=ci_text(r, "ts", "s", fmt="{:.1f}").replace("ts", "stop at"))
    r = rows["Meshot2020 Fe"]
    panel(axs[2], ["Meshot2020 Fe", "Meshot2020 Fe/Mo"], "Meshot 2020, Fig. 6b (Fe and Fe/Mo)", ["M1s", "M1"],
          tscale=3600, tunit="h", note="stop at " + "; ".join(
              f"{rows[n]['best_params_ci']['ts']['fit'] / 3600:.2f} h ({rows[n]['best_params_ci']['ts']['p16'] / 3600:.2f} to "
              f"{rows[n]['best_params_ci']['ts']['p84'] / 3600:.2f})" for n in ("Meshot2020 Fe", "Meshot2020 Fe/Mo")))
    r = rows["Xiang2007 S1a ACCVD"]
    panel(axs[3], ["Xiang2007 S1a ACCVD"], "Xiang 2007, Fig. S1a (in-situ absorbance)", ["M4", "M1"],
          note=ci_text(r, "k", "", fmt="{:.2f}").replace("k =", "Weibull k ="))
    ein = [n for n in rows if n.startswith("Einarsson")]
    pick = [ein[0], ein[len(ein) // 2], ein[-1]]
    ks = [rows[n]["height_only"]["M4"]["params"]["k"] for n in ein]
    d1 = [rows[n]["height_only"]["M1"]["daicc"] for n in ein]
    panel(axs[4], pick, "Einarsson 2008, Fig. 3 (3 of 25 curves)", ["M4", "M1"],
          note=f"M4 best on {sum(rows[n]['best_height_only'] == 'M4' for n in ein)} of {len(ein)}; Weibull k median "
               f"{np.median(ks):.2f}\n({min(ks):.2f} to {max(ks):.2f}); M1 behind by ΔAICc ≥ {min(d1):.0f}")
    panel(axs[5], ["Puretzky2005 600 C", "Puretzky2005 850 C"], "Puretzky 2005, Fig. 12 (600, 850 °C)", ["M4", "M1"],
          note="600 °C: M4, k = %.2f\n850 °C: M1, τ = %.0f s" % (
              rows["Puretzky2005 600 C"]["best_params_ci"]["k"]["fit"],
              rows["Puretzky2005 850 C"]["best_params_ci"]["tau"]["fit"]))
    # Li 2016: joint height and average density, best joint model against constant density (M1)
    ax, axd = axs[6], axs[7]
    li = [n for n in rows if n.startswith("Li2016") and "joint" in rows[n]]
    mk = {"<15": "o", "40": "s", "120": "^", "450": "D"}
    for nm in li:
        r = rows[nm]
        lvl = nm.split()[1]
        t, H = np.array(r["data"]["t_s"]), np.array(r["data"]["H_um"])
        tr, rho = np.array(r["rho_data_g_cm3"]["t_s"]), np.array(r["rho_data_g_cm3"]["rho"])
        tt = np.linspace(1, 2450, 500)
        bj = r["best_joint"]
        for m, ls in ((bj, "-"), ("M1", ":")):
            p = [r["joint"][m]["params"][k] for k in FP.JMODELS[m]]
            Hp, rp = FP.joint_pred(m, np.array(p), tt, tt)
            c = COL[base(m)]
            ax.plot(tt / 60, Hp, color=c, ls=ls, lw=1.5 if ls == "-" else 1.2)
            axd.plot(tt / 60, rp * 1e3, color=c, ls=ls, lw=1.5 if ls == "-" else 1.2)
        ax.plot(t / 60, H, mk[lvl], ms=5, mfc="white", mec=INK, mew=0.9, label=f"{lvl} ppm (best {bj})")
        axd.plot(tr / 60, rho * 1e3, mk[lvl], ms=5, mfc="white", mec=INK, mew=0.9, label=f"{lvl} ppm (best {bj})")
    for a_, ttl, yl in ((ax, "Li 2016, Fig. 8b: height (separate growths)", "forest height (µm)"),
                        (axd, "Li 2016, Fig. 8d: average density (same growths)", "average density (mg/cm³)")):
        a_.set_title(ttl + "\n4 to 7 points per level: ranking tentative", fontsize=8.8,
                     color=INK, loc="left")
        a_.set_xlabel("time (min)", fontsize=8.5, color=INK)
        a_.set_ylabel(yl, fontsize=8.5, color=INK)
        style(a_)
    axd.set_ylim(0, 90)
    axd.plot([], [], color=MUTED, ls="-", label="best joint model (colored by model)")
    axd.plot([], [], color=COL["M1"], ls=":", label="M1, constant density")
    axd.legend(fontsize=6.8, frameon=False, loc="upper right")
    ax.legend(fontsize=6.8, frameon=False, loc="lower right")
    fig.suptitle("Termination hypotheses fitted to published forest growth curves (data digitized from the papers; "
                 "fits and 16 to 84 % bootstrap ranges: run 9)", fontsize=10.5, color=INK, x=0.01, ha="left")
    handles = [plt.Line2D([], [], color=COL[m], lw=2) for m in COL]
    fig.legend(handles, [SHORT[m] for m in COL], loc="lower center", ncol=6, fontsize=8, frameon=False)
    fig.tight_layout(rect=(0, 0.04, 1, 0.96))
    fig.savefig(out / "published_fits.png", dpi=150)
    plt.close(fig)


def discrimination(d, out):
    names = list(d["true_parameters"])
    n = len(names)
    fig, axs = plt.subplots(1, 3, figsize=(15, 4.9), gridspec_kw={"width_ratios": [1, 1, 1.25]})

    def matrix(ax, get, title):
        A = np.full((n, n), np.nan)
        for i, X in enumerate(names):
            for j, Y in enumerate(names):
                if X != Y:
                    A[i, j] = get(X, Y)
        L = np.log10(np.clip(A, 1e-1, None))
        im = ax.imshow(L, cmap="Blues", vmin=-1, vmax=7)
        for i in range(n):
            for j in range(n):
                if i == j:
                    ax.text(j, i, "—", ha="center", va="center", fontsize=8, color=MUTED)
                    continue
                v = A[i, j]
                txt = f"{v:.0f}" if abs(v) < 1e4 else f"{v:.0e}".replace("e+0", "e")
                col = "white" if L[i, j] > 4.5 else INK
                weight = "bold" if v < 10 else "normal"
                ax.text(j, i, txt, ha="center", va="center", fontsize=7.5, color=col, weight=weight)
                if v < 10:
                    ax.add_patch(plt.Rectangle((j - 0.5, i - 0.5), 1, 1, fill=False, ec="#ec4647", lw=1.6))
        ax.set_xticks(range(n), names, fontsize=8)
        ax.set_yticks(range(n), names, fontsize=8)
        ax.set_xlabel("rival model fitted", fontsize=8.5)
        ax.set_ylabel("true model (synthetic data)", fontsize=8.5)
        ax.set_title(title, fontsize=9.5, loc="left")
        return im

    ho = d["height_only_vs_noise"]
    matrix(axs[0], lambda X, Y: ho[f"{X}->{Y}"]["dAIC"]["2.0"],
           "Height only, 2 µm at 1 Hz (REQ-401)\nexpected ΔAIC; red box: not decisive (< 10)")
    hm = d["height_2um_1Hz_plus_mass_10s"]
    im = matrix(axs[1], lambda X, Y: hm[f"{X}->{Y}"]["10.0"],
                "Height (REQ-401) plus mass, 10 µg per 10 s (REQ-404)\non a 1 cm² forest")
    cb = fig.colorbar(im, ax=axs[1], fraction=0.046, pad=0.04)
    cb.set_label("log10 expected ΔAIC", fontsize=8)
    # c: hardest pairs against mass noise
    ax = axs[2]
    pairs = [k for k in hm if ho[k]["dAIC"]["2.0"] < 10]
    sms = sorted(float(s) for s in next(iter(hm.values())))
    # rivals that contain the truth as a special case (models.py): no data can make them lose by more
    # than their extra-parameter penalty, so they are listed, not plotted
    NESTED = {"M1->M1s", "M1->M3", "M1s->M3", "M2->M3"}
    nested = [k for k in pairs if k in NESTED]
    for k in pairs:
        if k in NESTED:
            continue
        X, Y = k.split("->")
        ys = np.clip([hm[k][str(s)] for s in sms], 1.0, None)
        ax.plot(sms, ys, "-o", ms=4.5, lw=1.8, color=COL[X], mfc=COL[Y], mec=COL[Y],
                label=f"truth {X}, rival {Y} (marker: rival color)")
    ax.axhline(10, color="#ec4647", lw=1, ls="--")
    ax.text(sms[0], 12, "decisive: ΔAIC > 10", fontsize=7.5, color=INK, va="bottom")
    ax.axvline(10, color=MUTED, lw=1, ls=":")
    ax.text(10.5, 2e1, "REQ-404\n10 µg", fontsize=7.5, color=INK)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("areal-mass noise per 10 s sample (µg on 1 cm²)", fontsize=8.5)
    ax.set_ylabel("expected ΔAIC with height at 2 µm, 1 Hz (floor 1)", fontsize=8.5)
    ax.set_title("Pairs height alone cannot separate, against mass noise", fontsize=9.5, loc="left")
    style(ax)
    ax.legend(fontsize=7, frameon=False, loc="upper right")
    if nested:
        ax.text(0.02, 0.02, "Not shown (rival contains the truth, so ΔAIC stays at its\nparameter penalty): "
                + ", ".join(k.replace("->", "→") for k in nested), transform=ax.transAxes, fontsize=6.8, color=MUTED)
    fig.suptitle("Which in-situ measurements tell the termination hypotheses apart (synthetic data from each model, "
                 "40 min run; simulation)", fontsize=10.5, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(out / "discrimination.png", dpi=150)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default=str(Path(__file__).resolve().parent.parent / "out" / "termination"))
    a = ap.parse_args()
    out = Path(a.out)
    published(json.loads((out / "published_fits.json").read_text()), out)
    print("wrote", out / "published_fits.png")
    if (out / "discrimination.json").exists():
        discrimination(json.loads((out / "discrimination.json").read_text()), out)
        print("wrote", out / "discrimination.png")


if __name__ == "__main__":
    main()
