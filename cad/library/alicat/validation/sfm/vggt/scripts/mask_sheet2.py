import cv2, numpy as np, sys
sys.path.insert(0, '/tmp/vggt/scripts'); from mask_util import unit_mask
idxs = [int(x) for x in sys.argv[1].split(',')]; outp = sys.argv[2]
tw, th = 400, 225; cols = 6
rows = (len(idxs) + cols - 1) // cols
sheet = np.zeros((rows * th, cols * tw, 3), np.uint8)
for j, i in enumerate(idxs):
    im = cv2.imread(f'/tmp/sfm/frames6/f_{i:04d}.jpg'); m, src = unit_mask(i)
    im[~m] = 255
    im = cv2.resize(im, (tw, th), interpolation=cv2.INTER_AREA)
    cv2.putText(im, f"{97+i/6:.1f} #{i} {src[0]}", (3, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2, cv2.LINE_AA)
    r, c = divmod(j, cols); sheet[r*th:(r+1)*th, c*tw:(c+1)*tw] = im
cv2.imwrite(outp, sheet)
