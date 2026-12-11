import json, numpy as np, pycolmap, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
rec = pycolmap.Reconstruction("/tmp/sfm/front_on/sparse_SIFT/0")
pl = json.load(open("/tmp/work/planes.json")); n = np.array(pl["front"]["n"]); d = pl["front"]["d"]; c0 = np.array(pl["front_centroid"])
P = np.array([p.xyz for p in rec.points3D.values()]); col = np.array([p.color for p in rec.points3D.values()]) / 255
e1 = np.cross(n, [0, 0, 1.0]); e1 /= np.linalg.norm(e1); e2 = np.cross(n, e1)
u = (P - c0) @ e1; v = (P - c0) @ e2; h = P @ n + d
sel = (np.abs(u) < 30) & (np.abs(v) < 30) & (np.abs(h) < 30)
fig, ax = plt.subplots(1, 3, figsize=(18, 6))
ax[0].scatter(u[sel], v[sel], c=col[sel], s=2); ax[0].set_title("top view (u,v) colored by RGB"); ax[0].set_aspect("equal")
s1 = ax[1].scatter(u[sel], v[sel], c=np.clip(h[sel], -12, 2), s=2, cmap="viridis"); ax[1].set_title("height above/below front plane"); ax[1].set_aspect("equal"); plt.colorbar(s1, ax=ax[1])
ax[2].scatter(v[sel], h[sel], c=col[sel], s=2); ax[2].set_title("side view (v,h)"); ax[2].set_aspect("equal"); ax[2].set_ylim(-15, 5)
for a in ax: a.grid(alpha=.3)
plt.tight_layout(); plt.savefig("/tmp/work/cloud_views.png", dpi=70)
np.savez("/tmp/work/cloud_frontframe.npz", u=u, v=v, h=h, col=col, e1=e1, e2=e2, c0=c0, n=n, d=d)
