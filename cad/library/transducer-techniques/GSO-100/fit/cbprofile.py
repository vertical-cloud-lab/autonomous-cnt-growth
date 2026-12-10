"""Private check: intensity along the line through the counterbore center (far rim to near rim) in the image,
with the predicted far-side positions of the wall-floor junction and the clearance-hole edge vs depth."""
import sys, json, glob, numpy as np, cv2, importlib.util
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
spec = importlib.util.spec_from_file_location('g', __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..', 'build.py'))
g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
IN = 25.4
cams = json.load(open('/tmp/recon/views/cams.json'))
feat = sys.argv[1]; out = sys.argv[2]; views = sys.argv[3:]
fig, axs = plt.subplots(len(views), 1, figsize=(9, 2.6 * len(views)))
for ax, vid in zip(np.atleast_1d(axs), views):
    cam = cams[vid]; R, _ = cv2.Rodrigues(np.array(cam['rvec'], float)); t = np.array(cam['tvec'], float)
    im = cv2.imread(glob.glob(f'/tmp/recon/src/img/{vid}.*')[0], cv2.IMREAD_GRAYSCALE).astype(np.float32)
    C = -R.T @ t
    xc = g.X_BOLT if feat == 'cb' else g.X_LOAD
    r_out, r_in = (g.CB_D / 2, g.CLR_D / 2) if feat == 'cb' else (g.NOTCH_W / 2, g.TAP_D / 2)
    def proj(P):
        Pc = np.atleast_2d(P) @ R.T + t; return np.c_[cam['f'] * Pc[:, 0] / Pc[:, 2] + cam['cx'], cam['f'] * Pc[:, 1] / Pc[:, 2] + cam['cy']]
    # far direction: horizontal unit vector in the model pointing away from the camera
    hv = np.r_[C[0] / IN - xc, C[1] / IN, 0]; hv /= np.linalg.norm(hv); far = -hv
    # sample the image along the projection of the line through the center, in the plane z = H, from far rim to near rim
    ss = np.linspace(-1.6 * r_out, 1.6 * r_out, 600)          # inches along 'far'
    P = np.c_[(xc + ss * far[0]) * IN, ss * far[1] * IN, np.full_like(ss, g.H * IN)]
    q = proj(P)
    # instead: param by image distance from the far rim's image point, along the image direction of -far
    pr_far = proj(np.r_[(xc + r_out * far[0]) * IN, r_out * far[1] * IN, g.H * IN])[0]
    pr_near = proj(np.r_[(xc - r_out * far[0]) * IN, -r_out * far[1] * IN, g.H * IN])[0]
    dirv = (pr_near - pr_far) / np.linalg.norm(pr_near - pr_far)
    L = np.linalg.norm(pr_near - pr_far)
    ts = np.linspace(-0.3 * L, 1.3 * L, 800)
    pts = pr_far + ts[:, None] * dirv
    prof = cv2.remap(cv2.GaussianBlur(im, (0, 0), 1.0), pts[:, 0].astype(np.float32)[:, None], pts[:, 1].astype(np.float32)[:, None], cv2.INTER_LINEAR)[:, 0]
    ax.plot(ts, prof, 'k-', lw=1)
    ax.axvline(0, color='y'); ax.axvline(L, color='y')
    for d, col in ((0.06, 'c'), (0.08, 'g'), (0.10, 'm'), (0.12, 'b'), (0.14, 'orange'), (0.16, 'r')):
        for rr, ls in ((r_out, '-'), (r_in, '--')):
            p = proj(np.r_[(xc + rr * far[0]) * IN, rr * far[1] * IN, (g.H - d) * IN])[0]
            tt = (p - pr_far) @ dirv
            ax.axvline(tt, color=col, ls=ls, lw=0.8)
    ax.set_title(f'{vid}: {feat} profile, far rim (yellow) to near rim; junction (solid) and hole edge (dashed) at d = .06 c, .08 g, .10 m, .12 b, .14 o, .16 r', fontsize=7)
    ax.set_xlim(-0.2 * L, 1.2 * L)
plt.tight_layout(); plt.savefig(out, dpi=110)
