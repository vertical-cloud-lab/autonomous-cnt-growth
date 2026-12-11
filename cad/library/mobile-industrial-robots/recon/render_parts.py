"""Render named CadQuery parts with pyvista. usage: render_parts.py <build.py> <out.png> [view ...]
views: iso_fl, iso_rl, iso_fr, iso_rr, front, side, top (several -> grid)."""
import sys, importlib.util, numpy as np, pyvista as pv
pv.OFF_SCREEN = True
def load(path):
    spec = importlib.util.spec_from_file_location("m", path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
def tess(wp, tol=0.5):
    vs, fs = [], []; off = 0
    for sol in wp.vals():
        v, f = sol.tessellate(tol, 0.3)
        vs.append(np.array([(p.x, p.y, p.z) for p in v])); fs.append(np.array(f) + off); off += len(v)
    v = np.vstack(vs); f = np.vstack(fs)
    return pv.PolyData(v, np.hstack([np.full((len(f), 1), 3), f]).astype(np.int64))
VIEWS = {"iso_fl": (1, 1, 0.55), "iso_fr": (1, -1, 0.55), "iso_rl": (-1, 1, 0.55), "iso_rr": (-1, -1, 0.55),
         "front": (1, 0, 0.0), "side": (0, 1, 0.0), "top": (0, 0, 1), "low_fl": (1, 0.6, 0.12)}
def render(parts, out, views, size=(1100, 800), title=None):
    n = len(views); cols = min(n, 2); rows = (n + cols - 1) // cols
    pl = pv.Plotter(off_screen=True, shape=(rows, cols), window_size=(size[0] * cols, size[1] * rows), border=False)
    meshes = [(tess(s), c) for s, c in parts]
    for i, v in enumerate(views):
        pl.subplot(i // cols, i % cols)
        for m, c in meshes: pl.add_mesh(m, color=c, smooth_shading=False, specular=0.2)
        b = np.array(meshes[0][0].bounds)
        allb = np.array([m.bounds for m, _ in meshes]); ctr = np.array([(allb[:, 0].min() + allb[:, 1].max()) / 2, (allb[:, 2].min() + allb[:, 3].max()) / 2, (allb[:, 4].min() + allb[:, 5].max()) / 2])
        d = np.array(VIEWS[v], float); d /= np.linalg.norm(d)
        pl.camera_position = [tuple(ctr + d * 3000), tuple(ctr), (0, 0, 1) if v != "top" else (1, 0, 0)]
        pl.camera.view_angle = 22
        pl.reset_camera(); pl.camera.zoom(1.15)
        pl.add_text(v, font_size=10)
        if title and i == 0: pl.add_text(title, position="upper_right", font_size=9)
    pl.set_background("white")
    pl.screenshot(out)
if __name__ == "__main__":
    m = load(sys.argv[1]); out = sys.argv[2]; views = sys.argv[3:] or ["iso_fl"]
    P = m.parts(antennas=True) if "antennas" in m.parts.__code__.co_varnames else m.parts()
    render([(s, c) for s, c in P.values()], out, views)
