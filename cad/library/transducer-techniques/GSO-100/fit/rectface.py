"""Rectify one face of the cell to a metric image with a mm grid, from its refined corners.
Face frames (u, v in mm, as seen from outside the part):
  top  (z=H): u = x (0 at the cable end), v = y
  end  (x=L): u = y, v = z  (seen from +x: u to the right is -y... we use u = -y so the image is not mirrored)
"""
import sys, json, numpy as np, cv2
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import meas
IN = 25.4
def grid_img(rect, origin, ppm, step_mm=1.0, label_every=5):
    im = rect.copy()
    h, w = im.shape[:2]
    u0, v0 = origin
    for k in range(int(np.ceil(u0 / step_mm)), int(np.floor((u0 + w / ppm) / step_mm)) + 1):
        X = int(round((k * step_mm - u0) * ppm))
        col = (255, 0, 255) if k % label_every == 0 else (255, 200, 0)
        cv2.line(im, (X, 0), (X, h), col, 1)
        if k % label_every == 0:
            cv2.putText(im, f"{k*step_mm:g}", (X + 2, 12), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 0, 255), 1)
    for k in range(int(np.ceil(v0 / step_mm)), int(np.floor((v0 + h / ppm) / step_mm)) + 1):
        Y = int(round((k * step_mm - v0) * ppm))
        col = (255, 0, 255) if k % label_every == 0 else (255, 200, 0)
        cv2.line(im, (0, Y), (w, Y), col, 1)
        if k % label_every == 0:
            cv2.putText(im, f"{k*step_mm:g}", (2, Y - 2), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 0, 255), 1)
    return im
