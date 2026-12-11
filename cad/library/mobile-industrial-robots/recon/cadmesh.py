"""Tessellate the three reconstructed parts into trimesh meshes (robot frame) for silhouette checks."""
import importlib.util, numpy as np, trimesh
ROOT = '/tmp/wt16/cad/library/'
def load(rel):
    s = importlib.util.spec_from_file_location(rel.replace('/', '_'), ROOT + rel + '/build.py'); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
def tm(wp, tol=1.0):
    vs, fs, off = [], [], 0
    for sol in wp.vals():
        v, f = sol.tessellate(tol, 0.5)
        vs.append(np.array([(p.x, p.y, p.z) for p in v])); fs.append(np.array(f) + off); off += len(v)
    return trimesh.Trimesh(np.vstack(vs), np.vstack(fs), process=False)
def mir(tol=1.0, antennas=False):
    return tm(load('mobile-industrial-robots/mir250').build(antennas=antennas), tol)
def erflex(tol=1.0, detail=True):
    return tm(load('enabled-robotics/102450').build(detail=detail), tol)
def charger(tol=1.0):
    return tm(load('mobile-industrial-robots/mir-charge-48v').build(), tol)
if __name__ == '__main__':
    import time; t = time.time()
    a = mir(); b = erflex(); c = charger()
    a.export('/tmp/an16/val/cad_mir.ply'); b.export('/tmp/an16/val/cad_erf.ply'); c.export('/tmp/an16/val/cad_chg.ply')
    print(len(a.faces), len(b.faces), len(c.faces), round(time.time() - t, 1))
