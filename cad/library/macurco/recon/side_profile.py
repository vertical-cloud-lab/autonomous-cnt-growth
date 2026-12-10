import numpy as np, cv2, sys
for f in ("/tmp/src/img/2018_07_GD-6-Side-View-UL-Listing-1.jpg", "/tmp/src/img/2018_07_label-view.jpg"):
    im = cv2.imread(f); g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    fg = (im.min(2) < 225)
    fg = cv2.morphologyEx(fg.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)).astype(bool)
    cols = np.where(fg.sum(0) > 20)[0]; x0, x1 = cols.min(), cols.max()
    print("==", f.split("/")[-1], "object x", x0, x1)
    prof = []
    for x in range(x0, x1 + 1):
        ys = np.where(fg[:, x])[0]
        prof.append((x, ys.min(), ys.max(), ys.max() - ys.min() + 1, int(np.median(g[ys.min():ys.max(), x]))))
    prof = np.array(prof)
    hmax = prof[:, 3].max(); print("max column height px", hmax)
    # print a compact profile every 4 px
    for row in prof[::4]: print(" x %3d  top %3d  bot %3d  h %3d  med gray %3d" % tuple(row))
