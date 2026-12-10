import sys, importlib.util, numpy as np
p = sys.argv[1]; out = sys.argv[2]
spec = importlib.util.spec_from_file_location("g", p); g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
V, F, C = [], [], []
for name, wp in g.parts().items():
    if name == 'cable': continue
    vs, fs = wp.val().tessellate(0.02, 0.2)
    off = sum(len(v) for v in V)
    V.append(np.array([[v.x, v.y, v.z] for v in vs])); F.append(np.array(fs) + off)
    hexc = g.COLORS[name].lstrip('#'); rgb = [int(hexc[i:i + 2], 16) for i in (0, 2, 4)]
    C.append(np.tile(rgb, (len(fs), 1)))
np.savez(out, V=np.concatenate(V), F=np.concatenate(F), C=np.concatenate(C).astype(float)); print('ok')
