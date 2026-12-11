import cv2, numpy as np, sys, os
idxs = [int(x) for x in sys.argv[1].split(',')]; outp = sys.argv[2]
tw, th = 480, 270; cols = 4
rows = (len(idxs) + cols - 1) // cols
sheet = np.zeros((rows * th, cols * tw, 3), np.uint8)
for j, i in enumerate(idxs):
    im = cv2.imread(f'/tmp/sfm/frames6/f_{i:04d}.jpg')
    lab = cv2.imread(f'/tmp/sfm/colmap/labels/k_{i:04d}.jpg.png', 0)
    ov = im.copy()
    if lab is not None:
        ov[lab == 1] = (0.5 * ov[lab == 1] + [0, 0, 127]).astype(np.uint8)   # red = label 1
        ov[lab == 2] = (0.5 * ov[lab == 2] + [127, 0, 0]).astype(np.uint8)   # blue = label 2
    ov = cv2.resize(ov, (tw, th), interpolation=cv2.INTER_AREA)
    cv2.putText(ov, f"{97+i/6:.1f} #{i}", (3, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2, cv2.LINE_AA)
    r, c = divmod(j, cols); sheet[r*th:(r+1)*th, c*tw:(c+1)*tw] = ov
cv2.imwrite(outp, sheet)
