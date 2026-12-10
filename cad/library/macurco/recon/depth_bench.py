import json, numpy as np
cf = np.load("/tmp/work/cloud_frontframe.npz"); u, v, h, col = cf["u"], cf["v"], cf["h"], cf["col"]
mmu = json.load(open("/tmp/work/scale_kbd.json"))["mm_per_unit"]
r, g, b = col.T * 255
wood = (r > 120) & (r > b + 25) & (g > b + 5) & (r - g < 70)          # beige bench color
near = (u > -25) & (u < 25) & (v > -25) & (v < 25) & (h < -5) & (h > -14)
P = np.c_[u, v, h][wood & near]; print("wood points near the unit:", len(P))
rng = np.random.default_rng(1); best = None
for _ in range(4000):
    s = P[rng.choice(len(P), 3, replace=False)]; nn = np.cross(s[1] - s[0], s[2] - s[0])
    if np.linalg.norm(nn) < 1e-9: continue
    nn /= np.linalg.norm(nn); dd = -nn @ s[0]; inl = np.abs(P @ nn + dd) < 0.12
    if best is None or inl.sum() > best[2].sum(): best = (nn, dd, inl)
nn, dd, inl = best; c = P[inl].mean(0); _, _, vt = np.linalg.svd(P[inl] - c); nn = vt[2]; dd = -nn @ c
if nn[2] < 0: nn, dd = -nn, -dd
res = P[inl] @ nn + dd
ang = np.degrees(np.arccos(abs(nn[2])))
# distance from the front plane (h=0) to the bench plane, evaluated over the housing footprint (u,v around the front centroid)
uu, vv = np.meshgrid(np.linspace(-8, 8, 9), np.linspace(-10, 10, 9))
hb = -(nn[0] * uu + nn[1] * vv + dd) / nn[2]
print(f"bench plane: {inl.sum()} inliers of {len(P)}, rms {res.std():.3f} units ({res.std()*mmu:.2f} mm); tilt to front plane {ang:.2f} deg")
print(f"front-to-bench over the footprint: mean {-hb.mean():.3f} units = {-hb.mean()*mmu:.2f} mm (range {-hb.max()*mmu:.2f} to {-hb.min()*mmu:.2f} mm)")
# bootstrap the plane fit for an uncertainty
bs = []
Q = P[inl]
for _ in range(300):
    S = Q[rng.integers(0, len(Q), len(Q))]; c = S.mean(0); _, _, vt = np.linalg.svd(S - c); m = vt[2]
    if m[2] < 0: m = -m
    hbb = -(m[0] * uu + m[1] * vv - m @ c) / m[2]; bs.append(-hbb.mean() * mmu)
print(f"bootstrap: {np.mean(bs):.2f} +/- {np.std(bs):.2f} mm (plane fit only; scale adds 0.5 %)")
json.dump(dict(depth_mm=float(-hb.mean() * mmu), sd_fit_mm=float(np.std(bs)), tilt_deg=float(ang), n=int(inl.sum())), open("/tmp/work/depth_bench.json", "w"))
