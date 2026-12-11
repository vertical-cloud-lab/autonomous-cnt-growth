"""Per-frame masks for the turntable clip: keep the rotating disc's contents, drop static textured pixels
(corner overlays, subtitles while they stay put) and everything off the disc."""
import glob, cv2, numpy as np, os
fs = sorted(glob.glob('/tmp/frames/smpw/f_*.png'))
G = [cv2.imread(f, cv2.IMREAD_GRAYSCALE) for f in fs]
H, W = G[0].shape
med = np.median(np.stack(G[::3]), axis=0).astype(np.uint8)
cv2.imwrite('/tmp/sfm/smpw/median.png', med)
# disc: bright region of the median, largest component, filled
disc = np.zeros((H, W), np.uint8); cv2.ellipse(disc, (865, 720), (840, 610), 0, 0, 360, 255, -1)
disc = cv2.erode(disc, np.ones((31, 31), np.uint8))
print("disc area frac", disc.mean() / 255)
K = 5
keep_frac = []
for i, f in enumerate(fs):
    a = cv2.GaussianBlur(G[i], (5, 5), 0).astype(np.int16)
    b = cv2.GaussianBlur(G[max(0, i - K)], (5, 5), 0).astype(np.int16)
    c2 = cv2.GaussianBlur(G[min(len(G) - 1, i + K)], (5, 5), 0).astype(np.int16)
    static = (np.abs(a - b) < 10) & (np.abs(a - c2) < 10)
    gx = cv2.Sobel(G[i], cv2.CV_32F, 1, 0); gy = cv2.Sobel(G[i], cv2.CV_32F, 0, 1)
    tex = np.hypot(gx, gy) > 40
    st_tex = cv2.dilate((static & tex).astype(np.uint8) * 255, np.ones((25, 25), np.uint8))
    m = disc.copy()
    m[st_tex > 0] = 0
    m[:150, :420] = 0; m[:150, W - 420:] = 0      # the channel's corner overlays
    cv2.imwrite(f'/tmp/sfm/smpw/masks/{os.path.basename(f)}.png', m)
    keep_frac.append(m.mean() / 255)
print('kept fraction per frame: min %.3f mean %.3f max %.3f' % (min(keep_frac), np.mean(keep_frac), max(keep_frac)))
vis = cv2.cvtColor(G[40], cv2.COLOR_GRAY2BGR); mm = cv2.imread(f'/tmp/sfm/smpw/masks/f_041.png.png', 0)
vis[mm == 0] = (vis[mm == 0] * 0.3).astype(np.uint8)
cv2.imwrite('/tmp/sheets/smpw_mask_vis.jpg', cv2.resize(vis, (960, 540)))
