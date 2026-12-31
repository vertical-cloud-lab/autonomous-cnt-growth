import numpy as np
from common import *
from twin import truth_mech as M
P = M.load_params()
print('mech params r_g', P['r_g'], 'r_t', P['r_t'], 'n_E', P['n_E'], 'E0', P['E0'])
for H in (20, 100, 1000, 10000):
    Ec, ph_ = M.punch_modulus(P, 14.0, H, 0.25, shear_fraction=True)
    print(f'E_z 14 MPa, H {H} um, a 0.25 mm: E_col {float(Ec):.1f} MPa, shear share {float(ph_):.3f}')
# limit: very short forest -> E_col -> E_z
print('H=1 um:', float(M.punch_modulus(P, 14.0, 1.0, 0.25)))
