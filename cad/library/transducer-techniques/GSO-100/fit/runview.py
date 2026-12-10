"""Refine the visible box edges of one view, intersect them into corners, and solve camera + W, H."""
from __future__ import annotations
import sys, json
import numpy as np
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import meas, boxcam

def run(spec, verbose=True, free_W=True, free_H=True, fix_f=None, r=8):
    im, g = meas.load_gray(spec['img'])
    gx, gy = meas.grad(g, spec.get('sigma', 1.2))
    rough = {k: np.array(v, float) for k, v in spec['corners'].items()}
    lines = {}
    for e in spec['edges']:
        a, b = e[0], e[1]; skip = e[2] if len(e) > 2 else None
        rr = e[3] if len(e) > 3 else r
        m, dv, rms, n, pts = meas.fit_edge(gx, gy, rough[a], rough[b], r=rr, skip=skip)
        lines[(a, b)] = (m, dv, rms, n)
        if verbose:
            print(f"  edge {a}-{b}: rms {rms:.2f} px, {n} pts")
    refined = {}
    for c in rough:
        ls = [(m, dv) for (a, b), (m, dv, rms, n) in lines.items() if c in (a, b)]
        if len(ls) >= 2:
            # least-squares intersection of all incident lines
            A, bb = [], []
            for m, dv in ls:
                nv = np.array([-dv[1], dv[0]]); A.append(nv); bb.append(nv @ m)
            p = np.linalg.lstsq(np.array(A), np.array(bb), rcond=None)[0]
            refined[c] = p
        else:
            refined[c] = rough[c]
    use = {c: refined[c] for c in refined if c not in spec.get('exclude', [])}
    sol = boxcam.solve(use, (g.shape[1], g.shape[0]), free_W=free_W, free_H=free_H, fix_f=fix_f)
    if verbose:
        for c in rough:
            print(f"  corner {c}: rough {rough[c].round(1)} -> {refined[c].round(2)}")
        print(f"  f {sol['f']:.0f} px (+-{sol['f_sd']:.0f}), W {sol['W']/25.4:.4f} in (+-{sol['W_sd']/25.4:.4f}), "
              f"H {sol['H']/25.4:.4f} in (+-{sol['H_sd']/25.4:.4f}), rms {sol['rms']:.2f} px, dof {sol['dof']}")
    return sol, refined, lines

if __name__ == '__main__':
    spec = json.load(open(sys.argv[1]))
    run(spec)
