"""Tessellate the GSO body (no cable) face by face, labeling the faces the depth check uses.
Labels, top side: 1 top face (z = H), 2 free-block top = load seat inside the notch (z = H - T - GAP),
3 counterbore floor (z = H - CB_DEPTH), 4 set-screw faces; bottom side: 5 bottom face (z = 0), 6 free-block
bottom (z = T + GAP), 7 set-screw faces; 0 anything else. Output in mm."""
import sys, importlib.util, numpy as np
import cadquery as cq
p, out = sys.argv[1], sys.argv[2]
spec = importlib.util.spec_from_file_location("g", p); g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
IN = 25.4
zH, zN, zC = g.H * IN, (g.H - g.T - g.GAP) * IN, (g.H - g.CB_DEPTH) * IN
zB, zNB = 0.0, (g.T + g.GAP) * IN
V, F, LAB = [], [], []
n0 = 0
for name, wp in g.parts().items():
    if name == 'cable':
        continue
    shape = wp.val() if hasattr(wp, 'val') else wp
    for face in shape.Faces():
        vs, fs = face.tessellate(0.01, 0.1)
        if not fs:
            continue
        c = face.Center(); lab = 0
        nrm = face.normalAt() if face.geomType() == 'PLANE' else None
        if nrm is not None and nrm.z > 0.99:
            if abs(c.z - zH) < 0.02 and name == 'housing':
                lab = 1
            elif abs(c.z - zN) < 0.02 and name == 'element':
                lab = 2
            elif abs(c.z - zC) < 0.02:
                lab = 3
            elif name == 'set_screws' and c.z > zH - 1.0:
                lab = 4
        if nrm is not None and nrm.z < -0.99:
            if abs(c.z - zB) < 0.02 and name == 'bottom_plate':
                lab = 5
            elif abs(c.z - zNB) < 0.02 and name == 'element':
                lab = 6
            elif name == 'set_screws' and c.z < 1.0:
                lab = 7
        V.append(np.array([[v.x, v.y, v.z] for v in vs])); F.append(np.array(fs) + n0); LAB.append(np.full(len(fs), lab))
        n0 += len(vs)
V = np.concatenate(V); F = np.concatenate(F); LAB = np.concatenate(LAB)
np.savez(out, V=V, F=F, L=LAB, zH=zH, zN=zN, zC=zC, zNB=zNB)
print(V.shape, F.shape, {k: int((LAB == k).sum()) for k in range(8)})
