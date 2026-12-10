"""Overlay the model's projected wireframe (box edges, feature circles) on a photo for a fitted camera."""
import sys, json, numpy as np, cv2
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import camfit
def draw(img_path, g, cam, out, crop=None, obs=None, color=(0, 255, 0)):
    im = cv2.imread(img_path)
    IN = 25.4; L, W, H, T = g.L * IN, g.W * IN, g.H * IN, g.T * IN
    def P(pts):
        pr, _ = camfit.project(np.array(pts, float), cam['f'], cam['cx'], cam['cy'], cam['rvec'], cam['tvec'], cam.get('k1', 0.0))
        return pr
    segs = []
    C = lambda x, y, z: (x, y, z)
    for (a, b) in [((0,-1,0),(1,-1,0)),((0,1,0),(1,1,0)),((0,-1,1),(1,-1,1)),((0,1,1),(1,1,1)),
                   ((0,-1,0),(0,1,0)),((1,-1,0),(1,1,0)),((0,-1,1),(0,1,1)),((1,-1,1),(1,1,1)),
                   ((0,-1,0),(0,-1,1)),((0,1,0),(0,1,1)),((1,-1,0),(1,-1,1)),((1,1,0),(1,1,1))]:
        segs.append([(a[0]*L, a[1]*W/2, a[2]*H), (b[0]*L, b[1]*W/2, b[2]*H)])
    # window on the load end, notch outlines, circles
    yi = W/2 - T
    for (p, q) in [((L,-yi,T),(L,yi,T)),((L,-yi,H-T),(L,yi,H-T)),((L,-yi,T),(L,-yi,H-T)),((L,yi,T),(L,yi,H-T))]:
        segs.append([p, q])
    for s in segs:
        pr = P(s); cv2.line(im, tuple(np.int32(pr[0])), tuple(np.int32(pr[1])), color, 1, cv2.LINE_AA)
    def circ(cx, cy, cz, r, axis, n=48):
        t = np.linspace(0, 2*np.pi, n)
        if axis == 'z': pts = np.stack([cx + r*np.cos(t), cy + r*np.sin(t), np.full(n, cz)], 1)
        else: pts = np.stack([np.full(n, cx), cy + r*np.cos(t), cz + r*np.sin(t)], 1)
        pr = P(pts); cv2.polylines(im, [np.int32(pr)], True, color, 1, cv2.LINE_AA)
    xb, xl = g.X_BOLT*IN, g.X_LOAD*IN
    circ(xb, 0, H, g.CB_D*IN/2, 'z'); circ(xb, 0, 0, g.CLR_D*IN/2, 'z')
    for s in (-1, 1):
        circ(xb, s*g.SET_Y*IN, H, g.SET_D*IN/2, 'z'); circ(xb, s*g.SET_Y*IN, 0, g.SET_D*IN/2, 'z')
        circ(L, s*g.PIN_Y*IN, H/2, g.PIN_D*IN/2, 'x')
    circ(xl, 0, H, g.NOTCH_W*IN/2, 'z'); circ(xl, 0, 0, g.NOTCH_W*IN/2, 'z'); circ(xl, 0, H - T, g.TAP_D*IN/2, 'z')
    circ(0, g.CABLE_Y*IN, g.CABLE_Z*IN, g.CABLE_D*IN/2, 'x')
    if obs:
        for k, v in obs.items():
            cv2.circle(im, tuple(np.int32(v)), 4, (0, 0, 255), 1, cv2.LINE_AA)
    if crop:
        x0, y0, x1, y1 = crop; im = im[y0:y1, x0:x1]
    s = min(1.0, 1100 / im.shape[1], 900 / im.shape[0])
    if s < 1: im = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    else:
        s2 = min(3.0, 900 / im.shape[1], 800 / im.shape[0]); im = cv2.resize(im, None, fx=s2, fy=s2, interpolation=cv2.INTER_CUBIC)
    cv2.imwrite(out, im)
