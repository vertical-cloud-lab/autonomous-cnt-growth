"""Front-face, bench and keyboard planes from the bench SfM model (SfM units)."""
import json, sys
import numpy as np, pycolmap, cv2
rng = np.random.default_rng(0)
rec = pycolmap.Reconstruction("/tmp/sfm/front_on/sparse_SIFT/0")
ref = [im for im in rec.images.values() if im.name == "t003.067.jpg"][0]
mask = np.load("/tmp/work/mask_t003.067.npy")
inner = cv2.erode(mask.astype(np.uint8), np.ones((25, 25), np.uint8)).astype(bool)
outer = cv2.dilate(mask.astype(np.uint8), np.ones((121, 121), np.uint8)).astype(bool)
H, W = mask.shape
hous, bench, kbd = [], [], []
for p2 in ref.points2D:
    if not p2.has_point3D(): continue
    x, y = p2.xy; xi, yi = int(x), int(y)
    if not (0 <= xi < W and 0 <= yi < H): continue
    X = rec.points3D[p2.point3D_id].xyz
    if inner[yi, xi]: hous.append(X)
    elif yi < 470: kbd.append(X)
    elif not outer[yi, xi] and yi < 1750 and 60 < xi < 1020: bench.append(X)
hous, bench, kbd = map(np.array, (hous, bench, kbd))
print("points: housing", len(hous), "bench", len(bench), "keyboard", len(kbd))
def ransac_plane(P, thr, it=3000):
    best = None
    for _ in range(it):
        s = P[rng.choice(len(P), 3, replace=False)]
        n = np.cross(s[1] - s[0], s[2] - s[0]); nn = np.linalg.norm(n)
        if nn < 1e-12: continue
        n /= nn; d = -n @ s[0]; inl = np.abs(P @ n + d) < thr
        if best is None or inl.sum() > best[2].sum(): best = (n, d, inl)
    n, d, inl = best
    c = P[inl].mean(0); u, s, vt = np.linalg.svd(P[inl] - c); n = vt[2]; d = -n @ c
    res = P[inl] @ n + d
    return n, d, inl, res.std()
cam_c = ref.projection_center()
out = {}
for name, P, thr in (("front", hous, 0.08), ("bench", bench, 0.15), ("keyboard", kbd, 0.15)):
    n, d, inl, sd = ransac_plane(P, thr)
    if n @ cam_c + d < 0: n, d = -n, -d          # normal toward the camera
    out[name] = dict(n=n.tolist(), d=float(d), inliers=int(inl.sum()), of=len(P), rms=float(sd))
    print(f"{name}: inliers {inl.sum()}/{len(P)}, rms {sd:.4f}, n {np.round(n,4)}")
nf, nb = np.array(out["front"]["n"]), np.array(out["bench"]["n"])
ang = np.degrees(np.arccos(abs(nf @ nb))); print(f"front vs bench angle {ang:.2f} deg")
# distance front plane -> bench plane, measured at the housing points' centroid
c = hous[np.abs(hous @ nf + out["front"]["d"]) < 0.08].mean(0)
dist = abs(nb @ c + out["bench"]["d"]); print(f"front-to-bench distance at the front-face centroid: {dist:.4f} SfM units")
out["front_centroid"] = c.tolist(); out["front_to_bench"] = float(dist); out["angle_front_bench_deg"] = float(ang)
json.dump(out, open("/tmp/work/planes.json", "w"), indent=1)
