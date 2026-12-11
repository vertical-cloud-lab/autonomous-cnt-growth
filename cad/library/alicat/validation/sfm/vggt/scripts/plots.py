import json, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
BLUE, ORANGE, AQUA, GRAY, INK, INK2 = '#257de0', '#f47230', '#00b894', '#9c9c9c', '#1f1f1f', '#5c5c5c'
plt.rcParams.update({'font.size': 10, 'axes.edgecolor': GRAY, 'axes.labelcolor': INK, 'xtick.color': INK2, 'ytick.color': INK2,
                     'axes.spines.top': False, 'axes.spines.right': False})
R = json.load(open('/tmp/vggt/runs/F23/ratios_er2.json'))['raw']
J = json.load(open('/tmp/vggt/runs/F23/faces_er2.json'))
W = R['W']
fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
# (a) plane positions along the depth axis v, per frame
for face, col, lab in (('back', BLUE, 'back face plane'), ('front', ORANGE, 'front face plane')):
    tt = [r['t'] for r in J['rows'] if r['face'] == face and r['npts'] > 3000]
    vv = [r['center'][1] / W for r in J['rows'] if r['face'] == face and r['npts'] > 3000]
    ax[0].plot(tt, vv, 'o', ms=7, color=col, mec='white', mew=1.5, label=lab)
pre = [r['center'][1] / W for r in J['rows'] if r['face'] == 'back' and r['npts'] > 3000 and r['t'] < 174.3]
b0 = np.median(pre)
ax[0].axhspan(b0 + 0.443 - 0.01, b0 + 0.443 + 0.01, color=GRAY, alpha=0.35, lw=0)
ax[0].text(176.25, b0 + 0.443 + 0.025, 'expected front plane\n(published D/W = 0.443)', color=INK2, fontsize=8.5, ha='right', va='bottom')
ax[0].set_xlabel('video time (s)'); ax[0].set_ylabel('plane position along front-back axis (units of W)')
ax[0].set_title('VGGT dense flip run: front and back planes do not\nstay registered across the flip', fontsize=10, color=INK, loc='left')
ax[0].legend(frameon=False, fontsize=9, loc='lower left')
# (b) focal length per frame by run
runs = [('t4', 'full frames\n(4)'), ('A24', 'masked\nwalk-around (24)'), ('B24', 'masked\n172-183 s (24)'), ('F23', 'masked dense\nflip (23)')]
for k, (rn, lab) in enumerate(runs):
    f = json.load(open(f'/tmp/vggt/runs/{rn}/info.json'))['fx_1920']
    x = k + np.linspace(-0.15, 0.15, len(f))
    ax[1].plot(x, f, 'o', ms=6, color=BLUE, mec='white', mew=1.2)
    ax[1].text(k, max(f) + 40, f'median {np.median(f):.0f}', ha='center', fontsize=8.5, color=INK2)
ax[1].axhspan(885, 894, color=ORANGE, alpha=0.5, lw=0)
ax[1].text(3.45, 905, 'COLMAP self-calibrated 885 to 894 px', color=INK2, fontsize=8.5, ha='right', va='bottom')
ax[1].set_xticks(range(len(runs))); ax[1].set_xticklabels([l for _, l in runs], fontsize=8.5)
ax[1].set_ylim(800, 2300); ax[1].set_ylabel('VGGT focal length fx (px at 1920 x 1080)')
ax[1].set_title('VGGT focal length per frame vs COLMAP', fontsize=10, color=INK, loc='left')
fig.tight_layout(); fig.savefig('/tmp/vggt/vggt_planes_focal.png', dpi=150)
# side view of F23 housing points in box coordinates (v-w), by frame group
z = np.load('/tmp/vggt/runs/F23/labeled_points.npz'); Rb = np.load('/tmp/vggt/runs/F23/box_axes.npy')
p, f, r, t = z['p'], z['f'], z['r'], z['t']
q = p @ Rb.T / W
fig, ax = plt.subplots(figsize=(6.2, 5.2))
groups = [(lambda tt: tt < 174.3, BLUE, 'back + top views, 173.2 to 174.2 s'), (lambda tt: (tt > 175.1) & (tt < 175.6), ORANGE, 'flipped front + top views, 175.2 to 175.5 s'),
          (lambda tt: (tt > 175.8) & (tt < 176.3), AQUA, 'back views after the flip, 175.8 to 176.2 s')]
rng = np.random.default_rng(0)
for fn, col, lab in groups:
    m = (r == 1) & fn(t[f]); idx = np.where(m)[0]; idx = rng.choice(idx, min(len(idx), 6000), replace=False)
    ax.scatter(q[idx, 1], q[idx, 2], s=1.5, color=col, alpha=0.5, lw=0, label=lab)
ax.set_aspect('equal'); ax.set_xlabel('front-back axis v (units of W)'); ax.set_ylabel('up axis w (units of W)')
ax.set_title('Housing points from VGGT (dense flip run), side view:\nthe three view groups land in different places', fontsize=10, color=INK, loc='left')
lg = ax.legend(frameon=False, fontsize=8.5, markerscale=6, loc='upper left')
fig.tight_layout(); fig.savefig('/tmp/vggt/vggt_flip_sideview.png', dpi=150)
print('ok')
