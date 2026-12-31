import numpy as np, sys
O=str(__import__('pathlib').Path(__file__).resolve().parents[6])+'/simulation/coupled-cht/out/cht/'
for n in sys.argv[1:]:
    z=np.load(O+n+'_coupon.npz'); T=z['T']-273.15; gx=np.asarray(z['gx']); gy=np.asarray(z['gy'])
    # grid spacing 0.25 mm; build coordinates centered on coupon center
    nx,ny=T.shape[1],T.shape[0]
    x=(np.arange(nx)+0.5)*0.25-nx*0.125; y=(np.arange(ny)+0.5)*0.25-ny*0.125
    X,Y=np.meshgrid(x,y)
    out=[]
    for s in (10,12,13,15,20):
        m=(np.abs(X)<=s/2)&(np.abs(Y)<=s/2)
        if s*4<=nx: out.append(f"{s} mm sq: {T[m].max()-T[m].min():5.1f} K")
    print(f"{n:24s} "+"; ".join(out))
