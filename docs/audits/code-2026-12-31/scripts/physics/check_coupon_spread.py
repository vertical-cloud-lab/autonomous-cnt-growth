"""Recompute the coupled-CHT coupon spreads quoted in the v5 video (60 / 12 / 7.5 K; option C 1.9 K; option B 33.6 K)
from the committed top-face maps (npz) and JSON summaries. Read-only."""
import json, sys
from pathlib import Path
import numpy as np
R = Path(__file__).resolve().parents[5]
O = R / "simulation/coupled-cht/out/cht"
for name in ("byua_950_coarse_bare", "byua_950_sub15", "byua_950_sub10", "byua_950_medium_bare3", "byua_950_xcoarse_bare",
             "byua_950_sic", "byua_950_btn2_sic", "base_h2ar60", "base_byua", "byua_950_pre"):
    js = json.loads((O / f"{name}.json").read_text())
    z = np.load(O / f"{name}_coupon.npz")
    T = z["T"]
    gx, gy = z["gx"], z["gy"]
    ic = T[len(gy)//2, len(gx)//2] - 273.15
    # corners: mean of the four corner grid cells
    cor = np.array([T[0,0], T[0,-1], T[-1,0], T[-1,-1]]) - 273.15
    eb = js["heater_W"] - js["outside_total_W"]
    print(f"{name:26s} heater {js['heater_W']:7.2f} W  out {js['outside_total_W']:7.2f} W (imbalance {eb:+.2f} W, {100*eb/js['heater_W']:+.1f} %)"
          f" | coupon {gx.size*0.25:.0f}x{gy.size*0.25:.0f} mm: center {ic:6.1f} C  max-min {T.max()-T.min():5.1f} K"
          f" (json {js['coupon_top']['range_K']}) corners {cor.min():.1f}..{cor.max():.1f} C; T_set {js['spec'].get('T_set_C')} gas {js['spec'].get('gas')} it {js['time']}")
