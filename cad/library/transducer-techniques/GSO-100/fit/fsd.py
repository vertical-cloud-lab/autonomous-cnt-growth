"""Focal-length and principal-point uncertainty per view from the chamfer residual Jacobian at the solution
(Gauss-Newton covariance, inflated by sqrt(3) for correlated neighbouring edge samples)."""
import sys, json, numpy as np, cv2
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import dimfit, chamfer, camfit
cams = json.load(open('/tmp/recon/views/cams.json'))
out = {}
import os
old = json.load(open('/tmp/recon/views/intrinsics_sd.json')) if os.path.exists('/tmp/recon/views/intrinsics_sd.json') else {}
for v in (sys.argv[1].split(',') if len(sys.argv) > 1 else ['i02', 'i04', 'i47', 'i03', 'i40', 'i33', 'i06', 'i22', 'i16', 'i11']):
    gray, ign, cam = dimfit.load_view(v, cams)
    dt, e = chamfer.edge_dt(gray)
    E = dimfit.edges_tagged(chamfer.Dims(dimfit.G)); vis = dimfit.visible_idx(E, cam)
    P = np.concatenate([E[i][0] for i in vis], 0)
    def resid(p):
        c = dict(f=np.exp(p[0]), cx=p[1], cy=p[2], rvec=p[3:6], tvec=p[6:9], k1=0.0)
        d, w = dimfit.score(dt, ign, P, c, 6.0)
        return d * w
    p0 = np.array([np.log(cam['f']), cam['cx'], cam['cy'], *cam['rvec'], *cam['tvec']])
    r0 = resid(p0); J = np.zeros((len(r0), 9))
    steps = [1e-3, 0.5, 0.5, 1e-4, 1e-4, 1e-4, 0.01, 0.01, 0.05]
    for k in range(9):
        dp = np.zeros(9); dp[k] = steps[k]
        J[:, k] = (resid(p0 + dp) - resid(p0 - dp)) / (2 * steps[k])
    inl = r0 < 3.0
    s2 = np.mean(r0[inl] ** 2)
    cov = np.linalg.pinv(J[inl].T @ J[inl]) * s2 * 3.0
    sd = np.sqrt(np.diag(cov))
    out[v] = dict(f=cam['f'], f_sd=float(cam['f'] * sd[0]), cx_sd=float(sd[1]), cy_sd=float(sd[2]), dist_mm=float(np.linalg.norm(cam['tvec'])))
    print(f"{v}: f {cam['f']:.0f} +- {cam['f'] * sd[0]:.0f} px, cx +- {sd[1]:.1f}, cy +- {sd[2]:.1f} px, object distance {np.linalg.norm(cam['tvec']):.0f} mm")
old.update(out); json.dump(old, open('/tmp/recon/views/intrinsics_sd.json', 'w'), indent=1)
