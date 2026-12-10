"""Fallback camera calibration: fit a turntable camera model to the SAM silhouettes with Lesker's
mesh (scaled to mm), then refine every view's 6-DoF pose on IoU with one shared focal length.
Model: X_cam = Rc(elev, roll) Rz(sigma*k*step) (Ro X + to) + tc, f shared, k1 = 0, (cx, cy) = center.
Usage: python fit_silhouette.py <PN> [--f0 5000] [--out fit.json]"""
import sys, os, json, time, argparse
import numpy as np, cv2, trimesh
from scipy.optimize import minimize
from scipy.spatial.transform import Rotation as Rot
sys.path.insert(0, os.path.dirname(__file__))
from camlib import load_lesker, render, iou, W, H

ap = argparse.ArgumentParser(); ap.add_argument('pn'); ap.add_argument('--f0', type=float, default=5000)
ap.add_argument('--faces', type=int, default=5000); ap.add_argument('--out', default='fit.json')
a = ap.parse_args()
base = os.path.join('/tmp/kfwork/video', a.pn)
N = 32
masks = [cv2.imread(os.path.join(base, 'masks', f'v{k:02d}.png'), 0) > 0 for k in range(N)]
def down(m, s): return cv2.resize(m.astype(np.float32), (int(W * s), int(H * s)), interpolation=cv2.INTER_AREA) > 0.5
M4 = [down(m, 0.25) for m in masks]; M2 = [down(m, 0.5) for m in masks]
V, F, lscale = load_lesker(a.pn)
low = trimesh.Trimesh(V, F, process=False).simplify_quadric_decimation(face_count=a.faces)
VL, FL = np.asarray(low.vertices), np.asarray(low.faces)
ext = V.max(0) - V.min(0); ring = int(np.argmin(ext)); others = [i for i in range(3) if i != ring]
# A: Lesker frame -> turntable frame with the ring axis on x_tt
A = np.zeros((3, 3)); A[0, ring] = 1; A[1, others[0]] = 1; A[2, others[1]] = 1
if np.linalg.det(A) < 0: A[2] *= -1
ctr = (V.max(0) + V.min(0)) / 2
STEP = 2 * np.pi / N

def Rz(t): c, s = np.cos(t), np.sin(t); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
def Rx(t): c, s = np.cos(t), np.sin(t); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def Rcam(elev, roll):
    e = elev
    R = np.array([[1, 0, 0], [0, -np.sin(e), -np.cos(e)], [0, np.cos(e), -np.sin(e)]])
    c, s = np.cos(roll), np.sin(roll)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]) @ R

def poses(p, sigma):
    """p = [ro(3), to_x, to_y, elev, roll, tcx, tcy, Z, logf, dstep]"""
    Ro = Rot.from_rotvec(p[0:3]).as_matrix()
    to = np.array([p[3], p[4], 0.0])
    Rc = Rcam(p[5], p[6]); tc = np.array([p[7], p[8], p[9]])
    out = []
    for k in range(N):
        Rt = Rz(sigma * k * (STEP + p[11]))
        R = Rc @ Rt @ Ro
        t = Rc @ Rt @ (to - Ro @ ctr) + tc      # object centered on ctr
        out.append((R, t))
    return out, float(np.exp(p[10]))

def cost(p, sigma, views, M, scale):
    P, f = poses(p, sigma)
    return -np.mean([iou(render(VL, FL, P[k][0], P[k][1], f, 0.0, scale), M[k]) for k in views])

t0 = time.time()
# ---- coarse search (orthographic-like: long f, moment-free; translation from mask centroid)
areas = [m.sum() for m in masks]; kface = int(np.argmax(areas))
cent = [np.argwhere(m)[:, ::-1].mean(0) for m in masks]
span = max(ext)
f0 = a.f0
best = []
sub = list(range(0, N, 4))
for sigma in (1, -1):
    th0s = [np.radians(b + d) - sigma * kface * STEP for b in (90, -90) for d in (-15, 0, 15)]
    for th0 in th0s:
        for psi in np.radians(np.arange(0, 360, 15)):
            for elev in np.radians([5, 15, 25]):
                Ro = Rz(th0) @ Rx(psi) @ A
                rv = Rot.from_matrix(Ro).as_rotvec()
                # place the turntable axis at the mean mask centroid, size from the largest mask
                Z = f0 * span / (2.2 * np.sqrt(areas[kface] / np.pi))
                cx_, cy_ = np.mean(cent, 0)
                p = np.array([*rv, 0, 0, elev, 0, (cx_ - W / 2) * Z / f0, (cy_ - H / 2) * Z / f0, Z, np.log(f0), 0.0])
                c = cost(p, sigma, sub, M4, 0.25)
                best.append((c, sigma, p))
best.sort(key=lambda x: x[0])
print('coarse search: %d candidates, best mean IoU %.3f (%.0f s)' % (len(best), -best[0][0], time.time() - t0), flush=True)
# ---- refine the top candidates with all views at 1/4 res (f fixed at f0 first)
res = []
seen = []
for c, sigma, p in best[:40]:
    key = (sigma, tuple(np.round(p[:3], 1)))
    if any(np.allclose(np.array(key[1]), np.array(s[1]), atol=0.3) and s[0] == sigma for s in seen): continue
    seen.append(key)
    if len(seen) > 4: break
    free = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]
    sub8 = list(range(1, N, 4))
    def fc(x, p=p.copy(), sigma=sigma):
        q = p.copy(); q[free] = x; return cost(q, sigma, sub8, M4, 0.25)
    r = minimize(fc, p[free], method='Powell', options={'maxfev': 500, 'xtol': 1e-3, 'ftol': 1e-4})
    q = p.copy(); q[free] = r.x
    res.append((r.fun, sigma, q)); print('  candidate sigma %+d  IoU %.3f -> %.3f' % (sigma, -c, -r.fun), flush=True)
res.sort(key=lambda x: x[0])
fun, sigma, p = res[0]
print('turntable fit at 1/4 res: IoU %.4f (%.0f s)' % (-fun, time.time() - t0), flush=True)
# ---- add step correction and refine at 1/2 res
free = list(range(12)); free.remove(10)
def fc2(x, p=p.copy()):
    q = p.copy(); q[free] = x; return cost(q, sigma, range(N), M2, 0.5)
r = minimize(fc2, p[free], method='Powell', options={'maxfev': 900, 'xtol': 1e-4, 'ftol': 1e-5})
p[free] = r.x
print('turntable fit at 1/2 res: IoU %.4f (%.0f s)' % (-r.fun, time.time() - t0), flush=True)
# ---- focal-length profile: refit at fixed f (Z and the rest free)
prof = []
for fv in [2500, 3500, 5000, 7000, 10000, 15000, 25000]:
    q = p.copy(); q[9] = p[9] * fv / np.exp(p[10]); q[7] *= fv / np.exp(p[10]); q[8] *= fv / np.exp(p[10]); q[10] = np.log(fv)
    def fc3(x, q=q):
        s = q.copy(); s[free] = x; return cost(s, sigma, range(0, N, 2), M4, 0.25)
    r = minimize(fc3, q[free], method='Powell', options={'maxfev': 500, 'xtol': 1e-4, 'ftol': 1e-5})
    q[free] = r.x
    prof.append((fv, -r.fun, q.copy())); print('  f %6d  IoU %.4f' % (fv, -r.fun), flush=True)
json.dump({'pn': a.pn, 'sigma': sigma, 'p_turntable': p.tolist(), 'profile': [(fv, s, q.tolist()) for fv, s, q in prof],
           'ctr': ctr.tolist(), 'A': A.tolist(), 'lesker_scale': lscale, 'faces_lowres': int(len(FL))},
          open(os.path.join(base, a.out), 'w'), indent=1)
print('done (%.0f s)' % (time.time() - t0))
# ---- per-view 6-DoF refinement at 1/2 res with f fixed at the profile's best value
fbest, sbest, qbest = max(prof, key=lambda x: x[1])
# re-polish the turntable model at f_best on all views at 1/2 res
def fc4(x, q=qbest.copy()):
    s_ = q.copy(); s_[free] = x; return cost(s_, sigma, range(N), M2, 0.5)
r = minimize(fc4, qbest[free], method='Powell', options={'maxfev': 600, 'xtol': 1e-4, 'ftol': 1e-5})
qbest[free] = r.x
P, f = poses(qbest, sigma)
print('turntable model at f=%.0f: mean IoU (1/2 res) %.4f' % (f, -r.fun), flush=True)
per = []
for k in range(N):
    R0, t0_ = P[k]
    def fv_(x, k=k, R0=R0, t0_=t0_):
        R = Rot.from_rotvec(x[:3]).as_matrix() @ R0; t = t0_ + x[3:]
        return -iou(render(VL, FL, R, t, f, 0.0, 0.5), M2[k])
    r = minimize(fv_, np.zeros(6), method='Powell', options={'maxfev': 400, 'xtol': 1e-5, 'ftol': 1e-5})
    R = Rot.from_rotvec(r.x[:3]).as_matrix() @ R0; t = t0_ + r.x[3:]
    per.append({'view': k, 'R': R.tolist(), 't': t.tolist(), 'iou_half_turntable': -fv_(np.zeros(6)),
                'iou_half_refined': -r.fun, 'delta_rot_deg': float(np.degrees(np.linalg.norm(r.x[:3]))),
                'delta_t_mm': float(np.linalg.norm(r.x[3:]))})
    print('  view %02d IoU %.4f -> %.4f  drot %.2f deg  dt %.2f mm' % (k, per[-1]['iou_half_turntable'], -r.fun,
          per[-1]['delta_rot_deg'], per[-1]['delta_t_mm']), flush=True)
out = json.load(open(os.path.join(base, a.out)))
out.update({'f_best': f, 'q_best': qbest.tolist(), 'per_view': per})
json.dump(out, open(os.path.join(base, a.out), 'w'), indent=1)
print('all done (%.0f s)' % (time.time() - t0))
