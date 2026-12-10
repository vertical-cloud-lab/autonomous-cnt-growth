"""Summary figure of the photo fits (our numbers only, no photo content): ../out/fit_summary.png.
Left: fitted minus modeled value per dimension, with the stated uncertainty. Right: the hidden-depth checks,
one dot per view, against the model or drawing value."""
import os, json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, 'data')
INK, INK2, GRID, BLUE = '#191919', '#666666', '#e6e6e6', '#257de0'
plt.rcParams.update({'font.size': 9, 'text.color': INK, 'axes.labelcolor': INK, 'xtick.color': INK2,
                     'ytick.color': INK, 'axes.edgecolor': INK2, 'font.family': 'DejaVu Sans'})

c = json.load(open(os.path.join(D, 'combined_dims.json')))
MODEL = dict(L=1.350, W=0.900, H=0.630, T=0.080, X_BOLT=0.175, X_LP=1.225, NOTCH_W=0.250, X_LOAD=1.237,
             NOTCH_OFFSET=0.012, CB_D=0.250, SET_Y=0.275, SET_D=0.112, PIN_Y=0.250, PIN_Z=0.326, PIN_D=0.125,
             TAP_D=0.138)
NAMES = dict(L='length L', W='width W', H='height H', T='wall and bottom plate T', X_BOLT='bolt-down hole x',
             X_LP='load hole x', NOTCH_W='U-notch width', X_LOAD='U-notch round-end center x',
             NOTCH_OFFSET='notch end beyond load hole (paired)', CB_D='counterbore diameter', SET_Y='set screws y',
             SET_D='set screw hole (ring incl. edge break)', PIN_Y='lock-up pin holes y', PIN_Z='lock-up pin holes z',
             PIN_D='lock-up pin hole diameter', TAP_D='load hole, apparent (6-32 thread)')
order = list(MODEL)
dev = np.array([(c[k]['mean'] - MODEL[k]) * 1000 for k in order])
unc = np.array([c[k]['unc'] * 1000 for k in order])
n = [c[k]['n'] for k in order]

s = json.load(open(os.path.join(D, 'depthscan.json')))['views']
dc = json.load(open(os.path.join(D, 'depth_checks.json')))
ctrl = dc['edge_scan_summary']['notch_plate_lower_control']['d']
seam = dc['edge_scan_summary']['cb_wall_seam']['d']
rim = [0.090, 0.092, 0.092]          # load hole rim scanned below the plate (i11 clear; i16, i02 weak): see part.yaml
cbfloor_scan = [s['i03']['cb_floor_hole']['d_peak_in'], s['i03']['cb_floor_wall']['d_peak_in'], 0.116, 0.112]   # i03 clear; i01 weak
da = dc['depth_anything_v2_large_518']
cb_da = list(da['cb_depth_from_face_gradient_in']['per_view'].values())
notch_da = list(da['notch_depth_from_face_gradient_in']['per_view'].values())
rows = [('notch plate lower edge, edge scan (control)', ctrl, 0.080),
        ('seam on the counterbore wall, edge scan', seam, 0.080),
        ('load hole rim below the plate, edge scan', rim, 0.090),
        ('counterbore floor, edge scan (not resolved)', cbfloor_scan, 0.120),
        ('notch recess, Depth Anything V2 L (control)', notch_da, 0.090),
        ('counterbore floor, Depth Anything V2 L', cb_da, 0.120)]

fig, (a1, a2) = plt.subplots(1, 2, figsize=(13.5, 5.2), gridspec_kw=dict(width_ratios=[1.0, 1.0], wspace=0.75))
y = np.arange(len(order))[::-1]
a1.axvline(0, color=INK2, lw=1)
a1.errorbar(dev, y, xerr=unc, fmt='o', ms=6, color=BLUE, ecolor=BLUE, elinewidth=2, capsize=0, mec='white', mew=1.5, zorder=3)
a1.set_yticks(y); a1.set_yticklabels([f'{NAMES[k]} ({m})' for k, m in zip(order, n)])
a1.set_xlabel('photo fit minus model (0.001 in.)')
a1.set_title('Fitted dimensions against the model\n(number of views in parentheses; bars: stated uncertainty)', fontsize=9.5, loc='left')
a1.grid(axis='x', color=GRID, lw=0.8); a1.set_axisbelow(True)
for sp in ('top', 'right'):
    a1.spines[sp].set_visible(False)

y2 = np.arange(len(rows))[::-1]
for yy, (lab, vals, ref) in zip(y2, rows):
    a2.plot([ref, ref], [yy - 0.32, yy + 0.32], color=INK, lw=2, solid_capstyle='butt', zorder=2)
    a2.plot(vals, np.full(len(vals), yy), 'o', ms=6, color=BLUE, mec='white', mew=1.5, zorder=3, alpha=0.9)
a2.set_yticks(y2); a2.set_yticklabels([r[0] for r in rows])
a2.set_xlabel('depth below the top face (in.)')
a2.set_xlim(0.04, 0.21)
a2.set_title('Hidden depths at the calibrated cameras\n(one dot per view)', fontsize=9.5, loc='left')
a2.grid(axis='x', color=GRID, lw=0.8); a2.set_axisbelow(True)
for sp in ('top', 'right'):
    a2.spines[sp].set_visible(False)
h1, = a2.plot([], [], 'o', ms=6, color=BLUE, mec='white', mew=1.5, label='per-view estimate')
h2, = a2.plot([], [], '|', ms=12, mew=2, color=INK, label='model or drawing value')
a2.legend(handles=[h1, h2], loc='upper right', frameon=False, fontsize=8.5)
fig.text(0.01, 0.01, 'GSO-100 / GSO-1K reconstruction: twelve calibrated photos of six units; numbers in fit/data/.',
         fontsize=7.5, color=INK2)
out = os.path.join(HERE, '..', 'out', 'fit_summary.png')
fig.savefig(out, dpi=150, bbox_inches='tight', facecolor='white')
print('wrote', os.path.normpath(out))
