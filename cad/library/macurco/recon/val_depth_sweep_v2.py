"""Housing-depth sweep against the bench silhouettes, final model (published 2 1/8 in. depth, 38.1 mm housing).
Scales the housing's depth about its front face and re-scores housing IoU (SAM 2.1 masks, holes filled) and the
bottom edge's signed offset in 8 registered bench views. Reads /tmp data (frames are third-party video, not committed).
Result: recon/validation/depth_sweep_v2.json."""
import sys, json
sys.path.insert(0, "/tmp/val"); sys.path.insert(0, "/tmp/work")
import numpy as np
import val_validate as V
import val_depth_sweep as D
import val_validate_v1 as W
V.MESH = np.load("/tmp/val/model_mesh_v2.npz")      # meshes exported with the front face at z = 55.4
ZF, DH0, ZB0 = 55.4, 38.1, 55.4 - 38.1


def verts(part, dh, pr):
    Vv = V.MESH[part + "_V"].copy()
    if part in D.HOUSING:
        Vv[:, 2] = ZF - (ZF - Vv[:, 2]) * dh / DH0
    else:
        z = Vv[:, 2]
        Vv[:, 2] = np.where(z <= ZB0, (ZF - dh) - (ZB0 - z) * pr / 15.875, (ZF - dh) + (z - ZB0))
    return Vv


D.verts = verts
nms = D.names[:8]
sh = {nm: np.load(f"/tmp/val/sam2_housing_{nm}.npy") for nm in nms}
res = {}
for dh in np.arange(34.0, 41.1, 0.5):
    ious, bots = [], []
    for nm in nms:
        im = V.by_name[nm]
        mm = W.fill(D.raster(im, D.HOUSING, sh[nm].shape, dh, 15.875))
        ious.append((mm & sh[nm]).sum() / (mm | sh[nm]).sum())
        e, _ = W.per_edge(mm, sh[nm], im); bots.append(e.get("bottom", np.nan))
    ious, bots = np.array(ious), np.array(bots)
    res[round(float(dh), 1)] = dict(iou=[round(float(x), 4) for x in ious], bottom_mm=[round(float(x), 2) for x in bots])
    print(f"dh {dh:5.1f}: IoU mean {ious[:7].mean():.4f} (7 views) {ious.mean():.4f} (8)  bottom edge median {np.median(bots[:7]):+.2f} mm")
json.dump(res, open("/tmp/val/depth_sweep_v2.json", "w"), indent=1)
