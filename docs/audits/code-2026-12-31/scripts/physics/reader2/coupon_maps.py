import json, numpy as np, sys
O=str(__import__('pathlib').Path(__file__).resolve().parents[6])+'/simulation/coupled-cht/out/cht/'
for n in sys.argv[1:]:
    z=np.load(O+n+'_coupon.npz'); T=z['T']-273.15; gx,gy=z['gx'],z['gy']
    ny,nx=T.shape
    # T[iy, ix]; summarize: row means along x (flow) and column means along y
    xm=T.mean(axis=0); ym=T.mean(axis=1)
    print(f"{n:24s} x-profile (upstream->downstream, 5 pts): {np.round(xm[np.linspace(0,nx-1,5).astype(int)],1)}  y-profile: {np.round(ym[np.linspace(0,ny-1,5).astype(int)],1)}  gx {gx.min():.1f}..{gx.max():.1f} gy {gy.min():.1f}..{gy.max():.1f}")
    print("     corners", np.round([T[0,0],T[0,-1],T[-1,0],T[-1,-1]],1), "center", round(T[ny//2,nx//2],1), "argmax", np.unravel_index(T.argmax(),T.shape), "argmin", np.unravel_index(T.argmin(),T.shape))
