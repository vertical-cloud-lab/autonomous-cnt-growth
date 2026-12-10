"""Ignore mask for saturated yellow/orange tape and brass pins (HSV), dilated."""
import cv2, numpy as np
def tape_mask(img_path, dil=9):
    bgr = cv2.imread(img_path)
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    m = ((h >= 8) & (h <= 35) & (s > 90) & (v > 60)).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    m = cv2.dilate(m, np.ones((dil, dil), np.uint8))
    return m
def cable_mask(img_path, quad, pad=6):
    """Ignore low-saturation pixels (gray cable) outside the hand-picked top-face polygon grown by pad px."""
    bgr = cv2.imread(img_path); hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    low = (hsv[..., 1] < 90).astype(np.uint8)
    poly = np.zeros(low.shape, np.uint8)
    q = np.array(quad, np.float32); c = q.mean(0); order = np.argsort(np.arctan2(q[:, 1] - c[1], q[:, 0] - c[0]))
    cv2.fillPoly(poly, [np.int32(q[order])], 1)
    poly = cv2.dilate(poly, np.ones((2 * pad + 1, 2 * pad + 1), np.uint8))
    m = low & (1 - poly)
    return cv2.dilate(m, np.ones((5, 5), np.uint8))

if __name__ == '__main__':
    import sys
    m = tape_mask(sys.argv[1]); print(m.mean())
    cv2.imwrite(sys.argv[2], m * 255)
