"""Draws ../figures/height-by-iron.png and height-by-recipe.png from ../data. Run from this folder."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False})
GRAY, BLUE = "#7d7d7d", "#1f6fb4"

d = pd.read_csv("../data/hutchison-2008-fig-2-2b.csv")
fig, ax = plt.subplots(figsize=(7.6, 4.2))
tags = {"Run 1": (2.3, 288), "Run 2": (8.8, 119), "Run 3": (11.4, 50), "Run 4": (8.6, 22)}
for (run, g), m in zip(d.groupby("run"), "os^D"):
    x, y = g.iron_nm.to_numpy(), g.height_um.to_numpy()
    for i in range(len(x) - 1):
        if x[i + 1] - x[i] < 4.5:
            ax.plot(x[i:i + 2], y[i:i + 2], color=GRAY, lw=1.2, alpha=0.6)
    ax.scatter(x, y, marker=m, s=42, zorder=3, edgecolor="white", linewidth=0.8,
               color=[BLUE if abs(v - 5) < 0.2 else GRAY for v in x])
    ax.text(*tags[run], run, color="#555", va="center")
five = d[(d.iron_nm - 5).abs() < 0.2]
ax.plot([5, 5], [five.height_um.min(), five.height_um.max()], color=BLUE, lw=2, alpha=0.5)
for h in five.height_um:
    top = h == five.height_um.max()
    ax.text(5.3 if top else 4.7, h + (12 if top else 0), f"{h} µm", color=BLUE, fontweight="bold",
            ha="left" if top else "right", va="center")
ax.set(xlim=(-0.4, 24), ylim=(-6, 310), xlabel="Iron thickness (nm)", ylabel="Forest height (µm)")
ax.set_title("Forests peaked at 1.4 to 2 nm of iron, and runs differed fourfold at 5 nm", loc="left", fontsize=12, fontweight="bold")
fig.tight_layout()
fig.savefig("../figures/height-by-iron.png", dpi=200)

d = pd.read_csv("../data/roberts-2020-fig-13.csv")
fig, ax = plt.subplots(figsize=(8.4, 5.2))
y, ticks, labels = 0, [], []
for iron, gi in d.groupby("iron_nm"):
    c = GRAY if iron == 2 else BLUE
    recs = [(k, g.height_um) for k, g in gi.groupby(["temperature_C", "flow_sccm", "h2_to_c2h4"], sort=False)]
    rep = [h for _, h in recs if len(h) > 1]
    pooled = (sum(((h / h.mean() - 1) ** 2).sum() for h in rep) / sum(len(h) - 1 for h in rep)) ** 0.5
    ax.text(0, y, f"{iron} nm iron: typical spread {pooled:.0%} of the mean", color=c, fontweight="bold", va="center")
    y -= 1
    for (T, q, r), h in recs:
        ax.plot([h.min(), h.max()], [y, y], color=c, lw=2, alpha=0.6)
        ax.scatter(h, [y] * len(h), color=c, s=40, zorder=3, edgecolor="white", linewidth=0.8)
        note = "1 run" if len(h) == 1 else f"{h.max() / h.min():.1f}×" + (" (2 runs)" if len(h) == 2 else "")
        ax.text(1120, y, note, va="center")
        ticks.append(y); labels.append(f"{T} °C, {q} sccm, {r}")
        y -= 1
    y -= 0.4
ax.text(1120, 0, "Tallest ÷ shortest", va="center", color="#555")
ax.set_yticks(ticks, labels); ax.tick_params(axis="y", length=0); ax.spines["left"].set_visible(False)
ax.set(xlim=(0, 1100), ylim=(y + 0.8, 0.7), xlabel="Forest height (µm). One dot per run; rows give temperature, gas flow and H$_2$:C$_2$H$_4$")
fig.suptitle("Three runs of one recipe gave heights up to 2.5 times apart", x=0.02, ha="left", fontsize=12, fontweight="bold")
fig.tight_layout()
fig.savefig("../figures/height-by-recipe.png", dpi=200, bbox_inches="tight")
