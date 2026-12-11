"""render.png (4 views) and turntable.gif per part; docked-scene turntable MP4 (charger + MiR250 + ER-FLEX)."""
import sys, os, math, importlib.util, numpy as np, pyvista as pv, subprocess
from PIL import Image
pv.OFF_SCREEN = True
ROOT = '/tmp/wt16/cad/library/'
def load(rel):
    s = importlib.util.spec_from_file_location(rel.replace('/', '_'), ROOT + rel + '/build.py'); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
def tess(wp, tol=0.6):
    vs, fs, off = [], [], 0
    for sol in wp.vals():
        v, f = sol.tessellate(tol, 0.3)
        vs.append(np.array([(p.x, p.y, p.z) for p in v])); fs.append(np.array(f) + off); off += len(v)
    v = np.vstack(vs); f = np.vstack(fs)
    return pv.PolyData(v, np.hstack([np.full((len(f), 1), 3), f]).astype(np.int64))
def meshes_of(parts, T=None):
    out = []
    for name, (w, c) in parts.items():
        m = tess(w)
        if T is not None: m = m.transform(T, inplace=False)
        out.append((m, c, name))
    return out
def add(pl, ms):
    for m, c, n in ms: pl.add_mesh(m, color=c, smooth_shading=False, specular=0.25, specular_power=12)
def cam_for(ms, az, el, dist_scale=2.6, target=None):
    b = np.array([m.bounds for m, _, _ in ms]); lo = np.array([b[:, 0].min(), b[:, 2].min(), b[:, 4].min()]); hi = np.array([b[:, 1].max(), b[:, 3].max(), b[:, 5].max()])
    ctr = (lo + hi) / 2 if target is None else np.asarray(target); R = np.linalg.norm(hi - lo) * dist_scale
    a, e = math.radians(az), math.radians(el)
    pos = ctr + R * np.array([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)])
    return [tuple(pos), tuple(ctr), (0, 0, 1)]
def four(ms, out, title, views=((35, 22, 'front-left'), (145, 22, 'rear-left'), (-35, 22, 'front-right'), (-140, 30, 'rear-right'))):
    pl = pv.Plotter(off_screen=True, shape=(2, 2), window_size=(1600, 1200), border=False)
    for i, (az, el, lab) in enumerate(views):
        pl.subplot(i // 2, i % 2); add(pl, ms); pl.camera_position = cam_for(ms, az, el); pl.camera.view_angle = 24; pl.reset_camera(); pl.camera.zoom(1.25)
        pl.add_text(lab, font_size=9, color='#333333')
        if i == 0: pl.add_text(title, position='upper_right', font_size=8, color='#333333')
    pl.set_background('white'); pl.screenshot(out); pl.close()
def gif(ms, out, n=36, size=(480, 360), el=22):
    pl = pv.Plotter(off_screen=True, window_size=size); add(pl, ms); pl.set_background('white')
    frames = []
    for k in range(n):
        pl.camera_position = cam_for(ms, 35 + 360 * k / n, el); pl.camera.view_angle = 24; pl.reset_camera(); pl.camera.zoom(1.2)
        frames.append(Image.fromarray(pl.screenshot(return_img=True)).convert('P', palette=Image.ADAPTIVE, colors=64))
    pl.close(); frames[0].save(out, save_all=True, append_images=frames[1:], duration=110, loop=0, optimize=True)
if __name__ == '__main__':
    what = sys.argv[1:] or ['parts', 'scene']
    mirm = load('mobile-industrial-robots/mir250'); erfm = load('enabled-robotics/102450'); chgm = load('mobile-industrial-robots/mir-charge-48v')
    P_mir = mirm.parts(antennas=True); P_erf = erfm.parts(True); P_chg = chgm.parts()
    if 'parts' in what:
        ms = meshes_of(P_mir); four(ms, ROOT + 'mobile-industrial-robots/mir250/render.png', 'MiR250 reconstruction (reconstruction 16)'); gif(ms, ROOT + 'mobile-industrial-robots/mir250/turntable.gif')
        P_mir_noant = mirm.parts(antennas=False)
        ms = meshes_of(P_mir_noant) + meshes_of(P_erf); four(ms, ROOT + 'enabled-robotics/102450/render.png', 'ER-FLEX 250 (MC250 top module) on the MiR250'); gif(ms, ROOT + 'enabled-robotics/102450/turntable.gif')
        ms = meshes_of(P_chg); four(ms, ROOT + 'mobile-industrial-robots/mir-charge-48v/render.png', 'MiR Charge 48V reconstruction',
                                     views=((30, 22, 'front, from the right'), (-30, 22, 'front, from the left'), (150, 25, 'back, from the right'), (0, 8, 'front'))); gif(ms, ROOT + 'mobile-industrial-robots/mir-charge-48v/turntable.gif')
        print('parts done')
    if 'charger' in what and 'parts' not in what:   # the charger alone (after a change to its build only)
        ms = meshes_of(P_chg); four(ms, ROOT + 'mobile-industrial-robots/mir-charge-48v/render.png', 'MiR Charge 48V reconstruction',
                                     views=((30, 22, 'front, from the right'), (-30, 22, 'front, from the left'), (150, 25, 'back, from the right'), (0, 8, 'front'))); gif(ms, ROOT + 'mobile-industrial-robots/mir-charge-48v/turntable.gif')
        print('charger done')
    if 'scene' in what:
        T = np.eye(4); c, s = math.cos(math.pi), math.sin(math.pi); T[:2, :2] = [[c, -s], [s, c]]
        T[:3, 3] = (chgm.K['dock_center_from_wall'], chgm.K['plate_y'], 0.0)
        ms = meshes_of(P_chg) + meshes_of(mirm.parts(antennas=False), T) + meshes_of(P_erf, T)
        wall = pv.Plane(center=(-2, 194, 600), direction=(1, 0, 0), i_size=1200, j_size=2600); floor = pv.Plane(center=(700, 194, -1), direction=(0, 0, 1), i_size=2600, j_size=2600)
        os.makedirs('/tmp/an16/tt', exist_ok=True)
        pl = pv.Plotter(off_screen=True, window_size=(1280, 720)); add(pl, ms); pl.add_mesh(wall, color='#d9dcdf'); pl.add_mesh(floor, color='#c4c7ca'); pl.set_background('white')
        n = 360; tgt = (560, 194, 380)
        pl.show(auto_close=False, interactive=False)
        for k in range(n):
            az = 75 - 150 * k / (n - 1); el = 20 + 8 * math.sin(2 * math.pi * k / n)
            a, e = math.radians(az), math.radians(el); R = 3600.0
            pl.camera_position = [(tgt[0] + R * math.cos(e) * math.cos(a), tgt[1] + R * math.cos(e) * math.sin(a), tgt[2] + R * math.sin(e)), tgt, (0, 0, 1)]
            pl.camera.view_angle = 30
            if k == 0: pl.add_text('MiR250 + ER-FLEX 250 docked on the MiR Charge 48V: reconstruction 16 (CAD from public documents, renders and video)', font_size=8, color='#333333')
            pl.render(); pl.screenshot(f'/tmp/an16/tt/f{k:04d}.png')
        pl.close()
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-framerate', '30', '-i', '/tmp/an16/tt/f%04d.png', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', '/tmp/an16/tt/recon16_docked_turntable.mp4'], check=True)
        print('scene done')
