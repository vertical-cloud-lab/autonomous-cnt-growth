"""2x2 figure: KF16/25/40/50 joint sections (flanges, ring, installed O-ring, clamp halves) from _kf.py."""
import sys, importlib.util
sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parent))
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MPoly
from _secplot import section_polys
s = importlib.util.spec_from_file_location('lesker_kf', str(__import__('pathlib').Path(__file__).resolve().parents[1] / '_kf.py')); kf = importlib.util.module_from_spec(s); s.loader.exec_module(kf)
G = kf.JOINT_GAP
fig, axs = plt.subplots(2, 2, figsize=(12, 8.2))
for ax, size in zip(axs.ravel(), ["KF16", "KF25", "KF40", "KF50"]):
    P = kf.clamp_parts(size)
    S = kf.SIZES[size]
    fa = kf.flange(size, bore=S['tube_id'], neck_len=6).translate((0, 0, -G / 2))
    fb = kf.flange(size, bore=S['tube_id'], neck_len=6).rotate((0, 0, 0), (1, 0, 0), 180).translate((0, 0, G / 2))
    m, o = kf.ring(size)
    items = [(fa, '#b8c4ce', 'flange (ISO 2861 profile, Lesker drawing)'), (fb, '#b8c4ce', None), (m, '#e4e4e4', 'centering ring'),
             (o, '#303030', 'O-ring, installed (area kept)'), (P['half_ring_nut_side'], '#7f9bb8', 'clamp half ring (14.5 deg flank)')]
    for wp, col, name in items:
        for p in section_polys(wp, (0, 0, 0), (0, 1, 0), 0, 2):
            if p[:, 0].max() < 0: continue
            ax.add_patch(MPoly(p, closed=True, facecolor=col, edgecolor='k', lw=0.4))
        if name: ax.plot([], [], color=col, lw=6, label=name)
    R = kf.CLAMP[size]['od'] / 2
    c = kf.clamp_contact(size)
    ax.set_xlim(S['tube_id'] / 2 - 3, R + 1.5); ax.set_ylim(-11, 11); ax.set_aspect('equal')
    ax.grid(True, lw=0.3, color='#cccccc'); ax.set_axisbelow(True)
    ax.set_title(f"{size}: {G} mm face gap; flank bears at r {c['lip_r']:.2f} (clearance {c['clear_at_lip']:+.3f} mm)", fontsize=9)
    ax.set_xlabel('radius (mm)', fontsize=8); ax.set_ylabel('along the joint axis (mm)', fontsize=8); ax.tick_params(labelsize=7)
axs[0, 0].legend(loc='lower left', fontsize=7, frameon=True)
fig.suptitle("Kurt J. Lesker KF joints, reconstructed: section through the clamp's nut-side half (model geometry, not a photo)", fontsize=11)
fig.tight_layout(); fig.savefig(str(__import__('pathlib').Path(__file__).resolve().parent / 'joint_sections.png'), dpi=130)
