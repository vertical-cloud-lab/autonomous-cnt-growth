"""Orthophotos of a plane from posed SfM frames.  ortho(rec, image_name, n, d, c0, e1, e2, u_rng, v_rng, res)"""
import numpy as np, pycolmap, cv2
def ortho(rec, img_dir, name, n, d, c0, e1, e2, u_rng, v_rng, res):
    im = [i for i in rec.images.values() if i.name == name][0]; cam = rec.cameras[im.camera_id]
    us = np.arange(u_rng[0], u_rng[1], res); vs = np.arange(v_rng[0], v_rng[1], res)
    U, V = np.meshgrid(us, vs)
    c0p = c0 - (n @ c0 + d) * n                      # project the center onto the plane
    X = c0p[None, None] + U[..., None] * e1 + V[..., None] * e2
    T = im.cam_from_world(); R = T.rotation.matrix(); t = T.translation
    Xc = X.reshape(-1, 3) @ R.T + t
    uv = np.array(cam.img_from_cam(Xc)).reshape(U.shape + (2,)).astype(np.float32)
    img = cv2.imread(f"{img_dir}/{name}")
    out = cv2.remap(img, uv[..., 0] - 0.5, uv[..., 1] - 0.5, cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=(255, 255, 255))
    return out, us, vs
