import cv2, numpy as np, sys
idxs = [int(x) for x in sys.argv[1].split(',')]; outp = sys.argv[2]
tw, th = 320, 180; cols = 8
rows = (len(idxs) + cols - 1) // cols
sheet = np.zeros((rows * th, cols * tw, 3), np.uint8)
for j, i in enumerate(idxs):
    im = cv2.imread(f'/tmp/sfm/frames6/f_{i:04d}.jpg'); m = cv2.imread(f'/tmp/sfm/colmap/masks/k_{i:04d}.jpg.png', 0)
    im[m == 0] = 255
    im = cv2.resize(im, (tw, th), interpolation=cv2.INTER_AREA)
    cv2.putText(im, f"{97+i/6:.1f} #{i}", (3, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 0, 255), 1, cv2.LINE_AA)
    r, c = divmod(j, cols); sheet[r*th:(r+1)*th, c*tw:(c+1)*tw] = im
cv2.imwrite(outp, sheet)
