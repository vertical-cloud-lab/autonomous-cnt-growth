import sys, json
sys.path.insert(0, "/tmp/val"); sys.path.insert(0, "/tmp/work")
import numpy as np, cv2
import val_validate as V, val_pose as P
NAMES = ["t000.000.jpg", "t001.567.jpg", "t003.067.jpg", "t004.467.jpg", "t005.933.jpg", "t007.233.jpg", "t008.533.jpg", "t009.600.jpg"]
def fill(m):
    cnt, _ = cv2.findContours(m.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    f = np.zeros(m.shape, np.uint8); cv2.drawContours(f, [max(cnt, key=cv2.contourArea)], -1, 1, -1); return f > 0
def per_edge(mm, sm, im):
    cnt, _ = cv2.findContours(mm.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); c = max(cnt, key=cv2.contourArea)[:, 0, :].astype(float)
    s8 = sm.astype(np.uint8); inv = cv2.distanceTransform(1 - s8, cv2.DIST_L2, 5); ins = cv2.distanceTransform(s8, cv2.DIST_L2, 5)
    sd = np.array([inv[int(y), int(x)] - ins[int(y), int(x)] for x, y in c])
    uv, _ = V.project(im, P.to_world(np.array([[0, 0, 0], [1, 0, 0], [0, 1, 0]], float), z_front=0.0))
    o, ux, uy = uv[0], uv[1] - uv[0], uv[2] - uv[0]
    ab = np.linalg.solve(np.stack([ux, uy], 1), (c - o).T).T
    side = np.where(np.abs(ab[:, 0]) / 38.0 > np.abs(ab[:, 1] - 2.15) / 55.0, np.where(ab[:, 0] > 0, "right", "left"), np.where(ab[:, 1] > 2.15, "top", "bottom"))
    mmpp = 1.0 / np.mean([np.linalg.norm(ux), np.linalg.norm(uy)])
    return {k: round(float(np.median(sd[side == k]) * mmpp), 2) for k in ("left", "right", "top", "bottom") if (side == k).sum() > 20}, mmpp
def run(mesh_file, tag):
    V.MESH = np.load(mesh_file); rows = []
    for nm in NAMES:
        im = V.by_name[nm]; H, W = 1920, 1080; row = {"view": nm}
        mh = fill(V.raster(im, V.GROUPS["housing"], (H, W), {})); sh = np.load(f"/tmp/val/sam2_housing_{nm}.npy")
        mu = fill(V.raster(im, V.GROUPS["unit"], (H, W), {})); su = fill(np.load(f"/tmp/val/sam_unit_{nm}.npy"))
        mw = V.raster(im, V.GROUPS["window"], (H, W), {}); sw = np.load(f"/tmp/val/sam_window_{nm}.npy") if nm != "t010.067.jpg" else None
        for g, a, b in (("housing", mh, sh), ("unit", mu, su), ("window", mw, sw)):
            if b is None or a.sum() == 0: continue
            iou = (a & b).sum() / (a | b).sum(); mean, rms, p95 = V.contour_err(a, b)
            row[g] = dict(iou=round(float(iou), 4), contour_mean_px=round(mean, 2), contour_rms_px=round(rms, 2), contour_p95_px=round(p95, 1))
        row["housing_edges_mm"], mmpp = per_edge(mh, sh, im); row["mm_per_px"] = round(float(mmpp), 4)
        rows.append(row)
        print(tag, nm, {g: (row[g]["iou"], row[g]["contour_rms_px"]) for g in ("housing", "unit", "window") if g in row}, row["housing_edges_mm"], flush=True)
    json.dump(rows, open(f"/tmp/val/val_{tag}.json", "w"), indent=1)
    return rows
if __name__ == "__main__":
    for f, tag in (("/tmp/val/model_mesh.npz", "old"), ("/tmp/val/model_mesh_v1.npz", "v1")):
        run(f, tag)
