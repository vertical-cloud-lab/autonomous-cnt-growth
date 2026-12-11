import cv2, os, numpy as np
def unit_mask(i):
    """whole-unit mask at 1080x1920: refined SAM 2 (dilated 5 px) if present, else the COLMAP whole-unit mask."""
    rp = f'/tmp/sfm/refined/k_{i:04d}.jpg.png'
    if os.path.exists(rp):
        m = cv2.imread(rp, 0) > 0
        m = cv2.dilate(m.astype(np.uint8), np.ones((11, 11), np.uint8)) > 0
        if i >= 0:
            return m, 'refined'
    m = cv2.imread(f'/tmp/sfm/colmap/masks/k_{i:04d}.jpg.png', 0) > 0
    return m, 'colmap'
