"""Tessellate the GSO body (no cable) to triangles in mm for silhouette rendering."""
import sys, importlib.util, numpy as np
import cadquery as cq
p = sys.argv[1]; out = sys.argv[2]
spec = importlib.util.spec_from_file_location("g", p); g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
parts = g.parts()
V, F = [], []
for name, wp in parts.items():
    if name in ('cable',): continue
    shape = wp.val() if hasattr(wp, 'val') else wp
    vs, fs = shape.tessellate(0.02, 0.2)
    off = sum(len(v) for v in V)
    V.append(np.array([[v.x, v.y, v.z] for v in vs])); F.append(np.array(fs) + off)
V = np.concatenate(V); F = np.concatenate(F)
np.savez(out, V=V, F=F); print(V.shape, F.shape, V.min(0), V.max(0))
