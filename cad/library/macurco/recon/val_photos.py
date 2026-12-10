"""Validate the Macurco 6-series model against Macurco's product photos (shape fixed, camera fitted per photo).

Photos are third-party: read from /tmp/src/img (URLs in recon/sources.yaml), never committed. Masks are SAM 2.1
(recon/seg masks in /tmp/photo). Per photo: a 7-parameter camera (azimuth, elevation, roll, focal length, scale,
image offset; principal point at the image center) fitted to the silhouette; where the front face is visible, a joint
fit adds the window corners (SAM 2.1 window mask, line fits) and the LED and cover screw are held out; the side photos
are also fitted with the housing depth and plate raise free; the rear photo adds the two plug centers, with the
keyhole head and the device screws held out. Output: /tmp/photo/photos.json (copied to recon/validation/photos.json).
"""
import sys, json
sys.path.insert(0, "/tmp/photo"); sys.path.insert(0, "/tmp/work")
import numpy as np, cv2
import val_photo_fit as F
import val_photo_joint as F2

URL = {
    "2019_03_gd-6.jpg": "https://macurco.com/wp-content/uploads/2019/03/gd-6.jpg",
    "2018_07_ox-6.jpg": "https://macurco.com/wp-content/uploads/2018/07/ox-6.jpg",
    "2018_05_face-view-10.jpg": "https://macurco.com/wp-content/uploads/2018/05/face-view-10.jpg",
    "2019_03_h3-4-view-2.jpg": "https://macurco.com/wp-content/uploads/2019/03/h3-4-view-2.jpg",
    "2018_07_h3-4-view.jpg": "https://macurco.com/wp-content/uploads/2018/07/h3-4-view.jpg",
    "2018_05_h3-4-view-10.jpg": "https://macurco.com/wp-content/uploads/2018/05/h3-4-view-10.jpg",
    "2018_07_GD-6-Side-View-UL-Listing-1.jpg": "https://macurco.com/wp-content/uploads/2018/07/GD-6-Side-View-UL-Listing-1.jpg",
    "2018_07_label-view.jpg": "https://macurco.com/wp-content/uploads/2018/07/label-view.jpg",
    "2019_03_rear-view.jpg": "https://macurco.com/wp-content/uploads/2019/03/rear-view.jpg",
    "2018_06_macurco-whitehousing.jpg": "https://macurco.com/wp-content/uploads/2018/06/macurco-whitehousing.jpg",
}
WHAT = {
    "2019_03_gd-6.jpg": "GD-6 front", "2018_07_ox-6.jpg": "OX-6 front", "2018_05_face-view-10.jpg": "GD-12 front (same housing)",
    "2019_03_h3-4-view-2.jpg": "GD-6 three-quarter", "2018_07_h3-4-view.jpg": "OX-6 three-quarter", "2018_05_h3-4-view-10.jpg": "GD-12 three-quarter",
    "2018_07_GD-6-Side-View-UL-Listing-1.jpg": "GD-6 left side", "2018_07_label-view.jpg": "OX-6 left side", "2019_03_rear-view.jpg": "6-series rear",
    "2018_06_macurco-whitehousing.jpg": "CM-6 white housing three-quarter",
}
INIT = {  # group, azimuth, elevation, roll, focal guess
    "2019_03_gd-6.jpg": ("housing", 0, 0, 0, 3000), "2018_07_ox-6.jpg": ("housing", 0, 0, 0, 3000), "2018_05_face-view-10.jpg": ("housing", 0, 0, 0, 3000),
    "2019_03_h3-4-view-2.jpg": ("unit", 25, 8, 0, 3000), "2018_07_h3-4-view.jpg": ("unit", 25, 8, 0, 3000), "2018_05_h3-4-view-10.jpg": ("unit", 25, 8, 0, 3000),
    "2018_07_GD-6-Side-View-UL-Listing-1.jpg": ("unit", -88, 3, 0, 3000), "2018_07_label-view.jpg": ("unit", -85, 3, 0, 3000),
    "2019_03_rear-view.jpg": ("unit", 180, 0, 0, 3000),
}
WIN = ["win_tl", "win_tr", "win_br", "win_bl"]


def init_theta(obs, g, az, el, roll, f0):
    h, w = obs.shape; yo, xo = np.where(obs)
    th = np.array([az, el, roll, np.log(f0), 0.0, 0.0, 0.0])
    ys, xs = np.where(F.hull_mask(th, g, obs.shape, up=1))
    th[4] = np.log((xo.max() - xo.min()) / max(xs.max() - xs.min(), 1))
    ys, xs = np.where(F.hull_mask(th, g, obs.shape, up=1))
    th[5] = (xo.max() + xo.min()) / 2 - (xs.max() + xs.min()) / 2
    if yo.min() <= 1 and yo.max() < h - 2:
        th[6] = yo.max() - ys.max()
    elif yo.max() >= h - 2 and yo.min() > 1:
        th[6] = yo.min() - ys.min()
    else:
        th[6] = (yo.max() + yo.min()) / 2 - (ys.max() + ys.min()) / 2
    return th


def cam_summary(th):
    f, R, C, d = F.camera(th)
    return dict(f_px=round(f, 1), distance_mm=round(d, 1), az_el_roll_deg=[round(float(v), 2) for v in th[:3]],
                px_per_mm_at_target=round(float(np.exp(th[4])), 4), image_offset_px=[round(float(th[5]), 2), round(float(th[6]), 2)],
                principal_point="image center (crop offsets absorbed by image_offset_px)")


def scores(th, g, obs):
    full = F.full_mask(th, g, obs.shape); rms, p95 = F.contour_rms(full, obs)
    return dict(iou=round(F.iou(full, obs), 4), contour_rms_px=round(rms, 2), contour_p95_px=round(p95, 1)), full


def hough(gray, th, shape, p3, rmm, win, k):
    q, _ = F.project(np.array([p3]), th, shape); c = q[0]; x0, y0 = int(c[0]) - win, int(c[1]) - win
    crop = gray[max(y0, 0):y0 + 2 * win, max(x0, 0):x0 + 2 * win]
    cs = cv2.HoughCircles(crop, cv2.HOUGH_GRADIENT, dp=1, minDist=win, param1=60, param2=10, minRadius=int(0.7 * rmm * k), maxRadius=int(1.3 * rmm * k) + 1)
    if cs is None:
        return None, c
    cc = cs[0][0]
    return np.array([cc[0] + max(x0, 0) + 0.5, cc[1] + max(y0, 0) + 0.5, cc[2]]), c


def main():
    kpdet = json.load(open("/tmp/photo/kp.json"))      # window/LED/screw detections relative to the first silhouette fit
    fits0 = json.load(open("/tmp/photo/fits.json"))
    side = json.load(open("/tmp/photo/side_depth.json"))
    out = {}
    for n, (g, az, el, roll, f0) in INIT.items():
        obs = F.fill(np.load(f"/tmp/photo/{g}_{n}.npy")); H, W = obs.shape
        th_init = init_theta(obs, g, az, el, roll, f0)
        th_s, _ = F.fit(obs, g, th_init, [3.0, 3.0, 1.0, 0.3, 0.02, 3.0, 3.0])
        sil, _ = scores(th_s, g, obs)
        row = dict(photo=WHAT[n], url=URL[n], image_px=[W, H], mask=("housing (cover, window, screw)" if g == "housing" else "unit (housing + plate)"),
                   silhouette_fit=dict(**sil, **cam_summary(th_s)))
        img = cv2.imread("/tmp/src/img/" + n); gray = cv2.medianBlur(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), 3)
        if n in kpdet:          # front face visible: joint fit with the window corners, LED and screw held out
            th0 = np.array(fits0[n]["theta"])
            sm = np.load(f"/tmp/photo/window_{n}.npy")
            uv0, _ = F.project(np.array([F.KP[k] for k in WIN]), th0, (H, W)); det = F2.corners_from_mask(sm, uv0)
            held = {}
            for k in ("led", "screw"):
                if k in kpdet[n]["vec_px"]:
                    u, _ = F.project(F.KP[k][None], th0, (H, W)); held[k] = u[0] + np.array(kpdet[n]["vec_px"][k])
            kp3w = np.array([F.KP[k] for k in WIN])
            up_obs = cv2.resize(obs.astype(np.uint8), (W * F.UP, H * F.UP), interpolation=cv2.INTER_NEAREST) > 0

            def jcost(x):
                uvx, _ = F.project(kp3w, x, (H, W))
                return 1.0 - F.iou(F.hull_mask(x, g, (H, W)), up_obs) + F2.W_KP * float(((uvx - det) ** 2).sum(1).mean())
            cands = [F2.joint_fit(obs, g, s0, kp3w, det, [1.0, 1.0, 0.5, 0.2, 0.01, 1.5, 1.5]) for s0 in (th_s, th0)]
            th = min(cands, key=jcost)
            sc, full = scores(th, g, obs)
            uv, _ = F.project(np.array([F.KP[k] for k in WIN]), th, (H, W)); e_w = np.linalg.norm(uv - det, axis=1)
            e_h = {k: float(np.linalg.norm(F.project(F.KP[k][None], th, (H, W))[0][0] - v)) for k, v in held.items()}
            k_mm = float(np.exp(th[4])); allp = np.concatenate([e_w, list(e_h.values())])
            row["joint_fit"] = dict(**sc, **cam_summary(th), fit_keypoints_px={k: round(float(e), 2) for k, e in zip(WIN, e_w)},
                                    heldout_keypoints_px={k: round(v, 2) for k, v in e_h.items()},
                                    kp_rms_px=round(float(np.sqrt((allp ** 2).mean())), 2), kp_rms_mm=round(float(np.sqrt((allp ** 2).mean())) / k_mm, 2),
                                    heldout_rms_mm=round(float(np.sqrt(np.mean(np.square(list(e_h.values()))))) / k_mm, 2) if e_h else None)
            np.save(f"/tmp/photo/final_{g}_{n}.npy", full)
        elif "rear" in n:       # rear: joint fit with the plug centers; keyhole head and device screws held out
            hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
            gm = ((hsv[:, :, 0] > 45) & (hsv[:, :, 0] < 90) & (hsv[:, :, 1] > 60) & (hsv[:, :, 2] > 60)).astype(np.uint8)
            gm = cv2.morphologyEx(gm, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
            nl, lab, st, ce = cv2.connectedComponentsWithStats(gm)
            blobs = sorted([(st[i, 4], i) for i in range(1, nl)], reverse=True)[:2]
            zb = 15.875 - 14.0
            PL = {"plug_4way": ((2.2, 18.4), (-33.0, -9.5)), "plug_5way": ((-19.0, -2.8), (-33.8, -5.4))}
            cen3 = {k: np.array([(a + b) / 2, (c + d) / 2, zb]) for k, ((a, b), (c, d)) in PL.items()}
            det = {}
            for a, i in blobs:
                x, y, w, h = st[i, :4]; c2 = np.array([x + w / 2, y + h / 2])
                kname = min(cen3, key=lambda kk: np.linalg.norm(F.project(cen3[kk][None], th_s, (H, W))[0][0] - c2)); det[kname] = (c2, [int(w), int(h)])
            kp3 = np.array([cen3[k] for k in det]); kp2 = np.array([det[k][0] for k in det])
            th = F2.joint_fit(obs, g, th_s, kp3, kp2, [1.0, 1.0, 0.5, 0.2, 0.01, 1.5, 1.5])
            sc, full = scores(th, g, obs); k_mm = float(np.exp(th[4]))
            e_fit = {k: float(np.linalg.norm(F.project(cen3[k][None], th, (H, W))[0][0] - det[k][0])) for k in det}
            sizes = {}
            for k, ((a, b), (c, d)) in PL.items():
                Q = np.array([[a, c, zb], [b, c, zb], [b, d, zb], [a, d, zb]]); q, _ = F.project(Q, th, (H, W))
                sizes[k] = dict(model_px=[round(float(np.ptp(q[:, 0])), 1), round(float(np.ptp(q[:, 1])), 1)], photo_px=det[k][1] if k in det else None)
            held = {}
            for name, p3, rmm in (("keyhole_head", (0.0, 17.2, 18.875), 4.5), ("device_screw_top", (0.0, 41.67, 14.875), 2.6), ("device_screw_bottom", (0.0, -41.67, 14.875), 2.6)):
                dd, c = hough(gray, th, (H, W), p3, rmm, 22, k_mm)
                if dd is not None:
                    held[name] = float(np.linalg.norm(dd[:2] - c))
            allp = np.array(list(e_fit.values()) + list(held.values()))
            row["joint_fit"] = dict(**sc, **cam_summary(th), fit_keypoints_px={k: round(v, 2) for k, v in e_fit.items()}, plug_size_px=sizes,
                                    heldout_keypoints_px={k: round(v, 2) for k, v in held.items()},
                                    kp_rms_px=round(float(np.sqrt((allp ** 2).mean())), 2), kp_rms_mm=round(float(np.sqrt((allp ** 2).mean())) / k_mm, 2),
                                    heldout_rms_mm=round(float(np.sqrt(np.mean(np.square(list(held.values()))))) / k_mm, 2) if held else None,
                                    collar_profile_mm=dict(flange_width=104.0, collar_base=[59.2, 102.1], rim_outer=[57.0, 98.0], opening=[49.0, 88.7],
                                                           note="gradient peaks along 3 rows and 2 columns back-projected through this camera, corrected to each feature's depth; these set build.py's COLLAR_BASE, COLLAR_TOP and OPENING (so they are not a check)"))
            np.save(f"/tmp/photo/final_{g}_{n}.npy", full)
        if n in side:
            row["depth_free_fit"] = side[n]
        out[n] = row
        print(n, json.dumps({k: v for k, v in row.items() if k not in ("url", "photo")})[:900], flush=True)
    out["2018_06_macurco-whitehousing.jpg"] = dict(photo=WHAT["2018_06_macurco-whitehousing.jpg"], url=URL["2018_06_macurco-whitehousing.jpg"], image_px=[1195, 841],
                                                   excluded="no camera matches it (best housing IoU 0.93 over 54 starting poses; every other photo fits at 0.97-0.99): its side wall looks about twice as deep, relative to the front, as the 6-series housing in every other photo and video, so it shows a different (older or line-voltage) housing or a retouched image")
    json.dump(out, open("/tmp/photo/photos.json", "w"), indent=1)


if __name__ == "__main__":
    main()
