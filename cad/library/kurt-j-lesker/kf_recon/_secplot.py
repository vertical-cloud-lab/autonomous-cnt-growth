"""2D section (plane through the joint axis) of CadQuery parts, filled polygons, for checks and the report."""
import numpy as np, trimesh, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MPoly
def tm(wp, tol=0.01, ang=0.1):
    V, F, off = [], [], 0
    for s in wp.solids().vals():
        v, t = s.tessellate(tol, ang)
        V += [(p.x, p.y, p.z) for p in v]; F += [(a + off, b + off, c + off) for a, b, c in t]; off += len(v)
    return trimesh.Trimesh(np.array(V), np.array(F), process=True)
def section_polys(wp, origin=(0, 0, 0), normal=(0, 1, 0), xi=0, yi=2):
    m = tm(wp)
    s = m.section(plane_origin=origin, plane_normal=normal)
    if s is None: return []
    out = []
    for ent in s.entities:
        e = ent.discrete(s.vertices)
        out.append(np.c_[e[:, xi], e[:, yi]])
    return out
def plot(items, path, xlim=None, ylim=None, title='', origin=(0, 0, 0), normal=(0, 1, 0), xi=0, yi=2, size=(9, 6), labels=None, notes=()):
    fig, ax = plt.subplots(figsize=size)
    for wp, col, name in items:
        for p in section_polys(wp, origin, normal, xi, yi):
            ax.add_patch(MPoly(p, closed=True, facecolor=col, edgecolor='k', lw=0.4, alpha=0.9))
        ax.plot([], [], color=col, lw=6, label=name)
    ax.set_aspect('equal')
    if xlim: ax.set_xlim(*xlim)
    if ylim: ax.set_ylim(*ylim)
    ax.grid(True, lw=0.3, color='#cccccc'); ax.set_axisbelow(True)
    ax.set_title(title, fontsize=10); ax.set_xlabel('mm'); ax.set_ylabel('mm (joint axis)')
    ax.legend(loc='upper left', fontsize=7, frameon=False)
    for (x, y, t) in notes: ax.annotate(t, (x, y), fontsize=7)
    fig.tight_layout(); fig.savefig(path, dpi=150); plt.close(fig)
