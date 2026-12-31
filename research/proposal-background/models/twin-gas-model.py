#!/usr/bin/env python3
"""How much does a plain twin change the gas its patterned neighbor sees? Behind question 3 in ../lead-questions.md.

Calculated, not measured: steady convection and diffusion over two reactive patches in a duct, option C's flow.
Run: python twin-gas-model.py
"""
# ---- part 1

import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sla, time

# geometry (repository option C): 44 mm bore, coupon top 5.8 mm below the axis -> 27.8 mm of gas above it at the center.
# Simplified to a rectangular duct of the same area above the sled.
W, H = 0.040, 0.0253          # m, duct width and height above the coupon (area 10.1 cm2)
T, P = 1011.0, 101325.0       # K (738 C coupon), Pa
sccm = 1500.0
Q = sccm/6e7*(T/273.15)       # m3/s at temperature
um = Q/(W*H)
D298 = 1/(0.58/0.11e-4+0.42/0.60e-4)      # m2/s, acetylene in 58% ethylene / 42% hydrogen (Blanc's law, my values for the pairs)
D = D298*(T/298.0)**1.75
print(f"mean speed {um*100:.1f} cm/s, D {D*1e4:.2f} cm2/s, total gas {P/8.314/T:.2f} mol/m3")

def edges(fine_lo, fine_hi, lo, hi, hf, g):
    n=int(round((fine_hi-fine_lo)/hf)); mid=np.linspace(fine_lo,fine_hi,n+1)
    a=[fine_lo]; h=hf
    while a[-1]>lo: h*=g; a.append(max(lo,a[-1]-h))
    b=[fine_hi]; h=hf
    while b[-1]<hi: h*=g; b.append(min(hi,b[-1]+h))
    return np.array(a[::-1][:-1]+list(mid)+b[1:])
def build(hf=0.5e-3, hz=0.25e-3):
    xe=edges(-8e-3,8e-3,-60e-3,40e-3,hf,1.25)
    ye=edges(-8e-3,8e-3,-W/2,W/2,hf,1.25)
    ze=[0.0]; h=hz
    while ze[-1]<H: ze.append(min(H,ze[-1]+h)); h*=1.15
    return xe,ye,np.array(ze)

def solve(vL, vR, xe, ye, ze, D=D, um=um):
    """vL, vR: surface uptake speed (m/s) of the left and right piece (6 x 13 mm openings, 2 mm strip between). C0 = 1 upstream."""
    dx,dy,dz=np.diff(xe),np.diff(ye),np.diff(ze); xc,yc,zc=[(e[1:]+e[:-1])/2 for e in (xe,ye,ze)]
    nx,ny,nz=len(dx),len(dy),len(dz); N=nx*ny*nz
    idx=lambda i,j,k: (i*ny+j)*nz+k
    I,J,K=np.meshgrid(np.arange(nx),np.arange(ny),np.arange(nz),indexing='ij')
    u=2.25*um*(1-(2*yc/W)**2)[:,None]*(1-(2*zc/H-1)**2)[None,:]
    u*=um/((u*dy[:,None]*dz[None,:]).sum()/(W*H))
    rows=[];cols=[];vals=[];diag=np.zeros((nx,ny,nz)); rhs=np.zeros((nx,ny,nz))
    def add(i,j,k,i2,j2,k2,a):
        rows.append(idx(i,j,k).ravel()); cols.append(idx(i2,j2,k2).ravel()); vals.append(-a.ravel())
    Ax=(dy[None,:,None]*dz[None,None,:]); Ay=(dx[:,None,None]*dz[None,None,:]); Az=(dx[:,None,None]*dy[None,:,None])
    # x faces: diffusion + upwind convection
    gx=D/((dx[1:]+dx[:-1])/2)
    a=np.broadcast_to(gx[:,None,None]*Ax,(nx-1,ny,nz)); F=np.broadcast_to(u[None,:,:]*Ax,(nx-1,ny,nz))
    s=(slice(0,nx-1),); 
    add(I[:-1],J[:-1],K[:-1],I[1:],J[1:],K[1:],a); diag[:-1]+=a+F            # downstream neighbor; outflow
    add(I[1:],J[1:],K[1:],I[:-1],J[:-1],K[:-1],a+F); diag[1:]+=a
    # inlet C=1, outlet zero gradient
    Fin=np.broadcast_to(u[None,:,:]*Ax,(1,ny,nz))[0]; ain=D/(dx[0]/2)*np.broadcast_to(Ax,(1,ny,nz))[0]
    diag[0]+=ain; rhs[0]+=ain+Fin
    diag[-1]+=Fin
    # y faces
    gy=D/((dy[1:]+dy[:-1])/2); a=np.broadcast_to(gy[None,:,None]*Ay,(nx,ny-1,nz))
    add(I[:,:-1],J[:,:-1],K[:,:-1],I[:,1:],J[:,1:],K[:,1:],a); diag[:,:-1]+=a
    add(I[:,1:],J[:,1:],K[:,1:],I[:,:-1],J[:,:-1],K[:,:-1],a); diag[:,1:]+=a
    # z faces
    gz=D/((dz[1:]+dz[:-1])/2); a=np.broadcast_to(gz[None,None,:]*Az,(nx,ny,nz-1))
    add(I[:,:,:-1],J[:,:,:-1],K[:,:,:-1],I[:,:,1:],J[:,:,1:],K[:,:,1:],a); diag[:,:,:-1]+=a
    add(I[:,:,1:],J[:,:,1:],K[:,:,1:],I[:,:,:-1],J[:,:,:-1],K[:,:,:-1],a); diag[:,:,1:]+=a
    # reactive floor
    on=np.abs(xc)<6.5e-3; L=(yc>-7e-3)&(yc<-1e-3); R=(yc>1e-3)&(yc<7e-3)
    v=np.zeros((nx,ny)); v[np.ix_(on,L)]=vL; v[np.ix_(on,R)]=vR
    vh=np.where(v>0,1/(1/np.where(v>0,v,1)+(dz[0]/2)/D),0)     # uptake in series with half a cell
    diag[:,:,0]+=vh*Az[:,:,0]
    A=sp.coo_matrix((np.concatenate(vals),(np.concatenate(rows),np.concatenate(cols))),shape=(N,N)).tocsr()+sp.diags(diag.ravel())
    b=rhs.ravel(); M=sla.spilu(A.tocsc(),drop_tol=1e-3,fill_factor=8); 
    c,info=sla.bicgstab(A,b,x0=np.ones(N),rtol=1e-8,atol=0,maxiter=400,M=sla.LinearOperator((N,N),M.solve))
    assert info==0,info
    C=c.reshape(nx,ny,nz); fl=vh*C[:,:,0]; area=lambda m:(Az[:,:,0]*fl)[np.ix_(on,m)].sum()/(Az[:,:,0][np.ix_(on,m)].sum())
    inn=(u[None]*Ax)[0].sum()+0; out=(u*C[-1]*Ax[0]).sum(); 
    return dict(JL=area(L),JR=area(R),C=C,fl=fl,xc=xc,yc=yc,on=on,L=L,R=R,n=N)
xe,ye,ze=build(); t=time.time()
r=solve(0.01,0.01,xe,ye,ze); print("cells",r['n'],"time %.1f s"%(time.time()-t),"symmetric?",r['JL'],r['JR'])
r=solve(1e3,1e3,xe,ye,ze); print("mass transfer limit for a full pair: k = %.4f m/s -> effective gas layer %.1f mm"%(r['JL'],D/r['JL']*1e3))

# ---- part 2

f=1-(25/29)**2          # share of the footprint covered by 4 um walls around 25 um openings
print("wall share of a 25 um grid with 4 um walls: %.3f"%f)
print("\nGROWTH (738 C, 1500 sccm). vp = uptake speed of a plain forest")
rows=[]
for vp in (1e-4,1e-3,3e-3,1e-2,3e-2,1e-1,1.0):
    pp=solve(vp,vp,xe,ye,ze); pg=solve(vp,f*vp,xe,ye,ze); gg=solve(f*vp,f*vp,xe,ye,ze); g0=solve(0.0,f*vp,xe,ye,ze); p0=solve(vp,0.0,xe,ye,ze)
    grid_next_plain=pg['JR']/(f*vp); grid_next_grid=gg['JR']/(f*vp); grid_alone=g0['JR']/(f*vp)
    plain_next_grid=pg['JL']/vp; plain_next_plain=pp['JL']/vp
    rows.append((vp,plain_next_plain,plain_next_grid,grid_next_plain,grid_next_grid,grid_alone))
    print("vp %.0e  gas felt (1 = fresh): plain by plain %.3f, plain by grid %.3f | grid by plain %.3f, grid by grid %.3f, grid alone %.3f | twin slows the grid by %.1f%% vs grid by grid, %.1f%% vs alone | plain sees %.1f%% less than the grid beside it"
          %(vp,plain_next_plain,plain_next_grid,grid_next_plain,grid_next_grid,grid_alone,100*(1-grid_next_plain/grid_next_grid),100*(1-grid_next_plain/grid_alone),100*(1-plain_next_grid/grid_next_plain)))

# where the process sits: carbon demand of a plain forest against each possible feed
rho=25.0                              # kg/m3 bare forest (20 to 30)
for rate in (34e-6,60e-6):
    Jc=rate/60*rho/0.012011
    c=P/8.314/T
    feeds={'ethylene (57%)':0.5698*2,'butadiene (1709 ppm)':1.7086e-3*4,'acetylene (268 ppm)':2.684e-4*2,'acetylene (456 ppm)':4.56e-4*2,'butadiene + acetylene + propylene':1.7086e-3*4+2.684e-4*2+8.87e-4*3}
    print("\ncarbon demand at %.0f um/min: %.2e mol C/m2/s"%(rate*1e6,Jc))
    for n,x in feeds.items():
        s=Jc/(x*c); k=0.0463
        print("   if fed by %-36s needs %.2e m/s of the gas; the most the gas layer can deliver is %.2e -> uses %.1f%% of it"%(n,s,k,100*s/k))

# ---- part 3

import time
t0=time.time()
def report(tag,vp,xe,ye,ze):
    pg=solve(vp,f*vp,xe,ye,ze); gg=solve(f*vp,f*vp,xe,ye,ze); pp=solve(vp,vp,xe,ye,ze)
    a=pg['JL']/vp; b=pg['JR']/(f*vp); c=gg['JR']/(f*vp); d=pp['JL']/vp
    print("%-22s vp %.0e  cells %d  plain beside grid %.3f, grid beside plain %.3f, grid beside grid %.3f, plain beside plain %.3f | plain %.1f%% below the grid beside it | neighbor effect on the grid %.1f%% | %.0f s"
          %(tag,vp,(len(xe)-1)*(len(ye)-1)*(len(ze)-1),a,b,c,d,100*(1-a/b),100*(1-b/c),time.time()-t0),flush=True)
for vp in (1e-2,3e-2): report("grid 0.5 / 0.25 mm",vp,xe,ye,ze)
x2,y2,z2=build(hf=0.35e-3,hz=0.17e-3)
for vp in (1e-2,3e-2): report("grid 0.35 / 0.17 mm",vp,x2,y2,z2)

# ---- part 4

def pair(vp,**kw):
    pg=solve(vp,f*vp,xe,ye,ze,**kw); gg=solve(f*vp,f*vp,xe,ye,ze,**kw)
    a=pg['JL']/vp; b=pg['JR']/(f*vp); c=gg['JR']/(f*vp)
    return a,b,100*(1-a/b),100*(1-b/c)
def at(TK):   # gas properties at TK for the same flow
    return dict(D=D298*(TK/298.0)**1.75, um=sccm/6e7*(TK/273.15)/(W*H))
cases={'GROWTH, 1011 K':(1011.0,(("ethylene, 34 um/min",8.59e-5),("ethylene, 60 um/min",1.52e-4),("C4H6+C2H2+C3H6, 34",9.75e-3),("butadiene, 34",1.43e-2),("C4H6+C2H2+C3H6, 60",1.72e-2),("butadiene, 60",2.53e-2))),
       'FILLING, 1173 K':(1173.0,(("ethylene",1.4e-3),("acetylene and similar, low",1.0e-2),("acetylene and similar, high",2.0e-2)))}
for tag,(TK,rows) in cases.items():
    kw=at(TK); print("%s: D %.2f cm2/s, mean speed %.1f cm/s"%(tag,kw['D']*1e4,kw['um']*100))
    for name,vp in rows:
        a,b,x,y=pair(vp,**kw)
        print("  %-28s v %.2e  twin %.3f sample %.3f | gas above the twin %.1f%% scarcer than above the sample | twin takes %.1f%% from the sample"%(name,vp,a,b,x,y),flush=True)

