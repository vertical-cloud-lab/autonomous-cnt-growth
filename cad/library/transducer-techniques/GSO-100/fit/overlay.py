import sys, json, numpy as np, cv2
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import runview, boxcam
def draw(spec, sol, refined, out, crop=None, fix_note=''):
    im = cv2.imread(spec['img']) if not spec['img'].endswith('webp') else None
    L = boxcam.L_IN * 25.4
    names = [a+b+c for a in ('x0','x1') for b in ('ym','yp') for c in ('z0','z1')]
    P = np.array([boxcam.corner_xyz(n, L, sol['W'], sol['H']) for n in names])
    pr, _ = boxcam.project(P, sol['f'], sol['rvec'], sol['tvec'], sol['cx'], sol['cy'], sol['k1'])
    idx = {n: i for i, n in enumerate(names)}
    for a in names:
        for b in names:
            if a < b and sum(x != y for x, y in zip(a, b)) == 1:
                cv2.line(im, tuple(np.int32(pr[idx[a]])), tuple(np.int32(pr[idx[b]])), (0, 255, 0), 1, cv2.LINE_AA)
    for c, p in refined.items():
        cv2.circle(im, tuple(np.int32(p)), 4, (0, 0, 255), 1, cv2.LINE_AA)
        cv2.putText(im, c, tuple(np.int32(p) + 5), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 255), 1)
    if crop:
        x0, y0, x1, y1 = crop; im = im[y0:y1, x0:x1]
    s = min(1.0, 1100 / im.shape[1], 900 / im.shape[0])
    im = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    cv2.imwrite(out, im)
