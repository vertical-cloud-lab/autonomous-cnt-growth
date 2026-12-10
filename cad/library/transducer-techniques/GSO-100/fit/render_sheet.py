"""Our reconstruction only: a labeled six-view sheet (with a y = 0 section) and turntable frames."""
import sys, importlib.util, tempfile, math
from pathlib import Path
import numpy as np
BUILD, OUTDIR = sys.argv[1], Path(sys.argv[2]); MODE = sys.argv[3] if len(sys.argv) > 3 else 'sheet'
TITLE = sys.argv[4] if len(sys.argv) > 4 else 'Transducer Techniques GSO-100'
OUTDIR.mkdir(parents=True, exist_ok=True)
spec = importlib.util.spec_from_file_location("g", BUILD); g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
import cadquery as cq, pyvista as pv
from PIL import Image, ImageDraw, ImageFont
pv.OFF_SCREEN = True
tmp = Path(tempfile.mkdtemp())
IN = 25.4
P = g.parts()
def meshes(parts, tag):
    out = {}
    for k, w in parts.items():
        f = tmp / f"{tag}_{k}.stl"; cq.exporters.export(w, str(f), tolerance=0.01, angularTolerance=0.1); out[k] = pv.read(str(f))
    return out
M = meshes(P, 'full')
cutter = cq.Workplane("XY").box(200, 100, 100).translate((0, 50, 0))   # removes y > 0
Ps = {}
for k, w in P.items():
    try:
        s = w.cut(cutter)
        if s.val().Volume() > 1e-6: Ps[k] = s
    except Exception:
        pass
MS = meshes(Ps, 'sec')
c = np.array([g.L * IN / 2 - 4, 0, g.H * IN / 2])
font = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
EDGES = True
def shot(ms, pos, up=(0, 0, 1), parallel=False, size=(900, 640), focus=c, zoom=1.0, sec=False):
    pl = pv.Plotter(off_screen=True, window_size=size); pl.set_background('white')
    for k, m in ms.items():
        col = g.COLORS[k]
        pl.add_mesh(m, color=col, smooth_shading=False, specular=0.25, show_edges=False)
        if EDGES and k not in ('cable',):
            fe = m.extract_feature_edges(feature_angle=35, boundary_edges=False, non_manifold_edges=False, manifold_edges=False)
            if fe.n_points: pl.add_mesh(fe, color='#3a3d42', line_width=1.2)
    pl.camera_position = [tuple(pos), tuple(focus), up]
    pl.camera.view_angle = 24
    if parallel: pl.enable_parallel_projection()
    pl.reset_camera(); pl.camera.zoom(zoom)
    pl.enable_anti_aliasing('ssaa')
    img = pl.screenshot(return_img=True); pl.close(); return img
if MODE == 'sheet':
    V = [('isometric, load end', M, c + [70, -55, 45], (0, 0, 1), False, 1.25),
         ('isometric, cable end', M, c + [-70, 55, 45], (0, 0, 1), False, 1.25),
         ('top (U-notch, counterbore, set screws)', M, c + [0, 0, 150], (0, 1, 0), True, 1.3),
         ('load end (window, lock-up pin holes)', M, c + [150, 0, 0], (0, 0, 1), True, 1.5),
         ('cable end (panel, cable exit)', M, c + [-150, 0, 0], (0, 0, 1), True, 1.5),
         ('section at y = 0 (flexure inferred)', MS, c + [0, 150, 0], (0, 0, 1), True, 1.3)]
    tiles = []
    for lab, ms, pos, up, par, z in V:
        im = Image.fromarray(shot(ms, pos, up, par, zoom=z)); d = ImageDraw.Draw(im)
        d.text((14, 10), lab, fill=(30, 30, 30), font=ImageFont.truetype(font, 22)); tiles.append(im)
    W, H = tiles[0].size
    sheet = Image.new('RGB', (3 * W, 2 * H + 70), 'white')
    for i, t in enumerate(tiles): sheet.paste(t, ((i % 3) * W, (i // 3) * H))
    d = ImageDraw.Draw(sheet)
    d.text((16, 2 * H + 10), f"{TITLE}: renders of our reconstruction (not photos). Housing and bottom plate (light), element (mid gray), set screws (dark), labels (black). Units mm.",
           fill=(30, 30, 30), font=ImageFont.truetype(font, 20))
    d.text((16, 2 * H + 38), "Envelope 34.29 x 22.86 x 16.00 mm (1.350 x 0.900 x 0.630 in.); flexure cut-outs inside are inferred, not seen.", fill=(60, 60, 60), font=ImageFont.truetype(font, 18))
    sheet.save(OUTDIR / 'views.png', optimize=True); print(OUTDIR / 'views.png', sheet.size)
else:
    n = int(sys.argv[5]) if len(sys.argv) > 5 else 240
    R = 95.0; el = math.radians(28)
    for i in range(n):
        ms = M if i < n * 2 // 3 else MS
        a = 2 * math.pi * i / (n * 2 // 3) - math.radians(50)
        if i >= n * 2 // 3:
            a = math.radians(90) + 0.6 * math.sin(2 * math.pi * (i - n * 2 // 3) / (n // 3)) * 0.5
        pos = c + R * np.array([math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el)])
        im = Image.fromarray(shot(ms, pos, size=(1280, 720), zoom=1.15)); d = ImageDraw.Draw(im)
        d.text((24, 18), TITLE + ": reconstruction (render, not a photo)", fill=(30, 30, 30), font=ImageFont.truetype(font, 28))
        sub = "section at y = 0: housing, bottom plate, element; flexure cut-outs inferred" if i >= n * 2 // 3 else "anodized aluminum housing on a separate bottom plate; 1/4 in. U-notch over the 6-32 load point"
        d.text((24, 58), sub, fill=(70, 70, 70), font=ImageFont.truetype(font, 20))
        im.save(OUTDIR / f"f{i:04d}.png")
    print('frames', n)
