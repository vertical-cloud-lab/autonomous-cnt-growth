import cv2, numpy as np, sys
a, b = int(sys.argv[1]), int(sys.argv[2]); outp = sys.argv[3]
idxs = list(range(a, b + 1)); tw, th = 320, 180; cols = 8
rows = (len(idxs) + cols - 1) // cols
sheet = np.zeros((rows * th, cols * tw, 3), np.uint8)
for j, i in enumerate(idxs):
    im = cv2.resize(cv2.imread(f'/tmp/sfm/frames6/f_{i:04d}.jpg'), (tw, th), interpolation=cv2.INTER_AREA)
    s = cv2.Laplacian(cv2.cvtColor(cv2.imread(f'/tmp/sfm/frames6/f_{i:04d}.jpg'), cv2.COLOR_BGR2GRAY), cv2.CV_64F).var()
    cv2.putText(im, f"{97+i/6:.2f} #{i} s{int(s)}", (3, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1, cv2.LINE_AA)
    r, c = divmod(j, cols); sheet[r*th:(r+1)*th, c*tw:(c+1)*tw] = im
cv2.imwrite(outp, sheet)
