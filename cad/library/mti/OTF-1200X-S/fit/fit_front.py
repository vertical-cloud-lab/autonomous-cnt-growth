import sys, json, numpy as np, cv2
sys.path.insert(0, '/tmp/work')
import edgefit as ef
from scipy.optimize import least_squares
IMG = '/tmp/mti-src/img/OTF1200XS25_fb962bc9-1630-48c1-b5cb-3f46ebefe0f6.png'
E = {  # rough endpoints (full-res px), search half-width
 'topRear':   ((2300, 801), (3350, 806), 10),
 'capL_oT':   ((1880, 1065), (2040, 840), 10), 'capL_iT': ((2075, 1075), (2200, 860), 12),
 'bevTopL':   ((1860, 1123), (2025, 1123), 10), 'bevTopR': ((3545, 1135), (3725, 1140), 10),
 'bevBotL':   ((1845, 1267), (2025, 1267), 10), 'bevBotR': ((3545, 1288), (3735, 1288), 10),
 'capL_oF':   ((1832, 1330), (1895, 2240), 12), 'capL_iF': ((2043, 1330), (2072, 2250), 10),
 'split':     ((2150, 1797), (3450, 1800), 10), 'bottom': ((2150, 2298), (3450, 2300), 10),
 'capR_oT':   ((3725, 1120), (3580, 850), 12), 'capR_iT': ((3515, 1105), (3420, 860), 14),
 'capR_oF':   ((3743, 1330), (3706, 2240), 12), 'capR_iF': ((3533, 1330), (3507, 2250), 10),
 'baseTop':   ((2000, 2507), (3600, 2507), 10), 'baseBot': ((2000, 3131), (3550, 3131), 12),
 'baseL':     ((1866, 2560), (1878, 3090), 12), 'baseR': ((3706, 2560), (3694, 3090), 12),
}
C = {  # landmark: (edge, edge)
 'L_tr_o': ('capL_oT', 'topRear'), 'L_tr_i': ('capL_iT', 'topRear'),
 'L_tf_o': ('capL_oT', 'bevTopL'), 'L_tf_i': ('capL_iT', 'bevTopL'),
 'L_bb_o': ('capL_oF', 'bevBotL'), 'L_bb_i': ('capL_iF', 'bevBotL'),
 'L_sp_o': ('capL_oF', 'split'), 'L_sp_i': ('capL_iF', 'split'),
 'L_bo_o': ('capL_oF', 'bottom'), 'L_bo_i': ('capL_iF', 'bottom'),
 'R_tr_o': ('capR_oT', 'topRear'), 'R_tr_i': ('capR_iT', 'topRear'),
 'R_tf_o': ('capR_oT', 'bevTopR'), 'R_tf_i': ('capR_iT', 'bevTopR'),
 'R_bb_o': ('capR_oF', 'bevBotR'), 'R_bb_i': ('capR_iF', 'bevBotR'),
 'R_sp_o': ('capR_oF', 'split'), 'R_sp_i': ('capR_iF', 'split'),
 'R_bo_o': ('capR_oF', 'bottom'), 'R_bo_i': ('capR_iF', 'bottom'),
 'B_ft_L': ('baseL', 'baseTop'), 'B_ft_R': ('baseR', 'baseTop'), 'B_fb_L': ('baseL', 'baseBot'), 'B_fb_R': ('baseR', 'baseBot'),
}
if __name__ == '__main__':
    L, P = ef.run(IMG, E, C, sigma=2.0)
    for k, l in L.items(): print(f'{k:9s} n {l["n"]:2d} rms {l["rms"]:.2f}')
    json.dump({k: v.tolist() for k, v in P.items()}, open('/tmp/work/front_landmarks.json', 'w'), indent=0)
    ef.overlay(IMG, L, P, '/tmp/cs/front_edges.jpg', box=(1700, 700, 4300, 3300), scale=0.4)
