import cv2, numpy as np
idxs = list(range(457, 480)); tw, th = 320, 180; cols = 8; rows = 3
sheet = np.zeros((rows * th, cols * tw, 3), np.uint8)
for j, i in enumerate(idxs):
    im = cv2.imread(f'/tmp/sfm/frames6/f_{i:04d}.jpg'); L = cv2.imread(f'/tmp/vggt/flip/masks/f_{i:04d}_lab.png', 0)
    im[L == 0] = 255; im[L == 2] = (0.5 * im[L == 2] + [127, 0, 0]).astype(np.uint8)
    im = cv2.resize(im, (tw, th), interpolation=cv2.INTER_AREA)
    cv2.putText(im, f"{97+i/6:.2f}", (3, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 1, cv2.LINE_AA)
    r, c = divmod(j, cols); sheet[r*th:(r+1)*th, c*tw:(c+1)*tw] = im
cv2.imwrite('/tmp/vggt/sheets/flip_frames_masks.png', sheet)
