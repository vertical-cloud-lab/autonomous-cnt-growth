import sys, json, numpy as np, cv2, importlib.util
spec = importlib.util.spec_from_file_location("fs", "/tmp/val/fitsil.py"); fs = importlib.util.module_from_spec(spec); sys.modules["fs"] = fs; spec.loader.exec_module(fs)
out = {}
for v in ("front", "close", "open", "wsu"):
    cfg = fs.VIEWS[v]; r = json.load(open(f"/tmp/val/res_{v}.json"))
    (Vb, Fb), (Vl, Fl) = fs.model(cfg["exclude"])
    sf = r["iou_scale"]; W, H = r["W"], r["H"]
    m = fs.raster(Vb, Fb, Vl, Fl, np.array(r["rvec"]), np.array(r["tvec"]), r["f"], r["k1"], r["cx"], r["cy"], W, H, sf, r["open_deg"])
    sam = cv2.resize(np.load(f"/tmp/val/sam_{v}_masks.npz")["all"], (m.shape[1], m.shape[0]), interpolation=cv2.INTER_NEAREST)
    def outline(mask):
        cs, _ = cv2.findContours(mask.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        img = np.zeros_like(mask, np.uint8); cv2.drawContours(img, cs, -1, 1, 1); return img
    oc, os_ = outline(m), outline(sam)
    dt_s = cv2.distanceTransform((1 - os_).astype(np.uint8), cv2.DIST_L2, 5)
    dt_c = cv2.distanceTransform((1 - oc).astype(np.uint8), cv2.DIST_L2, 5)
    d1 = dt_s[oc > 0] / sf; d2 = dt_c[os_ > 0] / sf
    d = np.r_[d1, d2]
    px_mm = r["f"] / r["camera_distance_mm"]
    out[v] = dict(mean_px=round(float(d.mean()), 1), median_px=round(float(np.median(d)), 1), p90_px=round(float(np.percentile(d, 90)), 1),
                  rms_px=round(float(np.sqrt((d ** 2).mean())), 1), px_per_mm_at_target=round(px_mm, 2),
                  median_mm=round(float(np.median(d)) / px_mm, 1), p90_mm=round(float(np.percentile(d, 90)) / px_mm, 1),
                  iou=round(fs.iou(m, sam), 4))
    print(v, out[v], flush=True)
json.dump(out, open("/tmp/val/outline.json", "w"), indent=1)
