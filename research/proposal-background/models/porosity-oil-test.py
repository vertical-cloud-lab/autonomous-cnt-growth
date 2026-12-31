#!/usr/bin/env python3
"""Expected errors of porosity by weight and of the oil test, and ../figures/porosity-oil-test.png.

Calculated, not measured: straight, evenly spaced tubes, Darcy flow, oil that wets the carbon fully.
Run from this folder: python porosity-oil-test.py
"""
# ---- part 1

import numpy as np, math
from scipy.integrate import solve_ivp
from scipy.optimize import least_squares, brentq
rng=np.random.default_rng(3)
gam,mu,rhoL=0.0250,1.36e-3,746.0; N=120e12; s0=math.sqrt(2/(math.sqrt(3)*N))
def Dp(r,N=N):
    phi=N*math.pi*r*r; eps=1-phi; dP=gam*2*math.pi*r*N/eps
    K=r*r/(8*phi)*(-math.log(phi)-1.497+2*phi-phi**2/2-0.739*phi**4); return 2*K*dP/(mu*eps),eps
r0=(s0-54e-9)/2; D0,e0=Dp(r0)
# pore scale from D' at a known open fraction: at fixed eps, D' is proportional to tube radius and gap
def gap_from(D,eps):                     # solve for N at fixed solid fraction
    phi=1-eps
    f=lambda lr: math.log(Dp(math.exp(lr),phi/(math.pi*math.exp(2*lr)))[0]/D)
    r=math.exp(brentq(f,math.log(1e-10),math.log(1e-6))); n=phi/(math.pi*r*r); return math.sqrt(2/(math.sqrt(3)*n))-2*r
print("check: gap back from D' and open fraction",round(gap_from(D0,e0)*1e9,1),"nm")
print("sensitivity: +10% in D' ->",round((gap_from(1.1*D0,e0)/gap_from(D0,e0)-1)*100,1),"% in gap; +1 point in open fraction ->",round((gap_from(D0,e0+0.01)/gap_from(D0,e0)-1)*100,1),"%")
print("\nA. Free 2 uL drop: final wet radius against the drop's own size (cap at 25 degrees)")
for h in (100e-6,300e-6,600e-6):
    Rf=math.sqrt(2e-9/(math.pi*e0*h)); acap=(4*2e-9/(math.pi*math.radians(25)))**(1/3)
    print(f"  {h*1e6:.0f} um tall: soaks {Rf*1e3:.2f} mm, sphere radius {(3*2e-9/(4*math.pi))**(1/3)*1e3:.2f} mm, spread drop {acap*1e3:.2f} mm")
print("\nB. Held tube, contact radius 0.4 mm: spot and level in the tube against time; 60 frames from 1 s to the end")
def tR(R,a,D): return (R*R*np.log(R/a)-R*R/2+a*a/2)/D
def Rt(t,a,D):
    lo,hi=np.full_like(t,a*1.0000001),np.full_like(t,0.05)
    for _ in range(60):
        m=(lo+hi)/2; g=tR(m,a,D)>t; hi=np.where(g,m,hi); lo=np.where(g,lo,m)
    return (lo+hi)/2
a=0.4e-3
for h in (100e-6,300e-6,600e-6):
    Rend=2.5e-3; T=tR(Rend,a,D0); t=np.linspace(1,T,60); R=Rt(t,a,D0); V=math.pi*e0*h*R**2
    out={"spot":[],"level":[],"level_free":[]}
    for k in range(150):
        af=a*(1+rng.normal(0,0.03)); hh=h*(1+rng.normal(0,0.02)); eh=e0+rng.normal(0,0.006)
        Rm=R*(1+rng.normal(0,0.01))+rng.normal(0,20e-6,len(R)); Vm=V+rng.normal(0,0.01e-9,len(V))
        s=least_squares(lambda p:(Rt(t,af,math.exp(p[0]))-Rm)/20e-6,[math.log(D0)]); out["spot"].append(gap_from(math.exp(s.x[0]),eh))
        s=least_squares(lambda p:(math.pi*eh*hh*Rt(t,af,math.exp(p[0]))**2-Vm)/0.01e-9,[math.log(D0)]); out["level"].append(gap_from(math.exp(s.x[0]),eh))
        s=least_squares(lambda p:(math.pi*math.exp(p[1])*hh*Rt(t,af,math.exp(p[0]))**2-Vm)/0.01e-9,[math.log(D0),math.log(e0)]); out["level_free"].append((math.exp(s.x[1])))
    g=gap_from(D0,e0)
    print(f"  {h*1e6:.0f} um tall: {T:.0f} s to a 5 mm spot, {V[-1]*1e9:.1f} uL, tube level falls {V[-1]/(math.pi*(0.29e-3)**2)*1e3:.0f} mm; gap error from the spot {np.std(out['spot'])/g:.1%}, from the level with weighed open fraction {np.std(out['level'])/g:.1%}; open fraction from the level alone +/-{np.std(out['level_free'])*100:.0f} points")
print("\nC. A free drop whose edge is filmed, on a 100 um forest (2 uL, edge 0.8 to 1.6 to 1.0 mm)")
af=lambda t: np.where(t<2,0.8+0.8*(1-np.exp(-t/0.6)),1.57-0.57*(t-2)/18)*1e-3
Rf=math.sqrt(2e-9/(math.pi*e0*100e-6)); ev=lambda t,y:y[0]-Rf**2; ev.terminal=True
sol=solve_ivp(lambda t,y:[D0/np.log(max(math.sqrt(y[0])/float(af(t)),1.0005))],(0,40),[(0.82e-3)**2],max_step=0.02,events=ev,dense_output=True); Tend=sol.t[-1]
t=np.linspace(1,Tend,40); R=np.sqrt(sol.sol(t)[0]); print(f"  absorbed after {Tend:.0f} s at {R[-1]*1e3:.2f} mm")
res=[]
for k in range(60):
    b=1+rng.normal(0,0.02); Rm=R*(1+rng.normal(0,0.01))+rng.normal(0,20e-6,len(R))
    def mod(D):
        s=solve_ivp(lambda tt,y:[D/np.log(max(math.sqrt(max(y[0],1e-12))/(float(af(tt))*b),1.0005))],(t[0],t[-1]),[Rm[0]**2],t_eval=t,max_step=0.3,rtol=1e-6); return np.sqrt(s.y[0])
    s=least_squares(lambda p:(mod(math.exp(p[0]))-Rm)/20e-6,[math.log(D0)],diff_step=1e-3); res.append(gap_from(math.exp(s.x[0]),e0+rng.normal(0,0.006)))
print(f"  gap error {np.std(res)/gap_from(D0,e0):.1%} (mean offset {np.mean(res)/gap_from(D0,e0)-1:.1%})")

# ---- part 2

import numpy as np, math
rng=np.random.default_rng(21)
# state: drop volume V on top, wet radius R. Contact radius from a cap at an apparent angle th. Under the drop the forest fills through its thickness first.
def acap(V,th): return (4*V/(math.pi*th))**(1/3) if V>0 else 0.0       # small-angle cap
def run(V0,h,gapnm,th_deg,dt=2e-3,tmax=400,f=1.0,wall=1.0):
    r=(s0-gapnm*1e-9)/2; D,eps=Dp(r); th=math.radians(th_deg); V=V0; t=0
    amax=0.35e-3; R=0.0; Dz=D*1.7; tr=[]                                  # Dz: along-tube flow is faster (earlier cell: 0.029 s for 100 um)
    while V>0.004*V0 and t<tmax:
        # contact grows from first touch toward the cap value with a viscous time of ~0.3 s, then follows the cap
        a=min(acap(V,th),0.35e-3+(acap(V0,th)-0.35e-3)*(1-math.exp(-t/0.3)))
        z=min(h,math.sqrt(Dz*max(t,1e-6)))                                # depth reached below the drop
        if R<a*1.02: 
            R_new=a*1.02; q=eps*(math.pi*R_new**2*z-math.pi*R**2*(tr[-1][4] if tr else 0)); q=max(q,0); R=R_new; dV=min(q,V)
        else:
            dV=min(math.pi*eps*h*wall*D/math.log(R/a)*dt+ (eps*math.pi*R*R*(z-(tr[-1][4])) if tr and z>tr[-1][4] else 0),V); R=math.sqrt(R*R+math.pi*eps*h*wall*D/math.log(R/a)*dt/(math.pi*eps*h*wall))
        V-=dV; tr.append((t,V,a,R,z)); t+=dt
    return np.array(tr),D,eps
print("1. Time for the drop to disappear, and front/drop-edge ratio late in the run (gap 54 nm)")
for h,V0 in ((50e-6,1e-9),(100e-6,2e-9),(300e-6,2e-9),(300e-6,6e-9),(600e-6,2e-9),(600e-6,12e-9)):
    for th in (15,35):
        tr,D,eps=run(V0,h,54,th); i=np.searchsorted(-tr[:,1],-0.3*V0)
        print(f"  {h*1e6:3.0f} um tall, {V0*1e9:4.1f} uL, drop at {th} deg: gone after {tr[-1,0]:6.1f} s, wet circle {2e3*math.sqrt(V0/(math.pi*eps*h)):.1f} mm; with 30% left: edge {tr[i,2]*1e3:.2f}, front {tr[i,3]*1e3:.2f} mm")
print("  90% open, 100 um, 2 uL: wet circle",round(2e3*math.sqrt(2e-9/(math.pi*0.9*1e-4)),1),"mm across")
print("\n2. Pore size from the side view alone (volume and contact width against time) with open fraction from the dry weight")
def est(t,V,a,h,eps,V0):
    R2=(V0-V)/(math.pi*eps*h); ok=(R2>(1.25*a)**2)&(V>0.05*V0); 
    if ok.sum()<8: return np.nan
    t,R2,a=t[ok],R2[ok],a[ok]; L=np.log(np.sqrt(R2)/a); I=np.concatenate([[0],np.cumsum(np.diff(t)*0.5*(1/L[1:]+1/L[:-1]))]); return np.polyfit(I,R2,1)[0]
for h,V0 in ((100e-6,2e-9),(300e-6,6e-9),(600e-6,12e-9)):
    tr,D,eps=run(V0,h,54,25); 
    for fps in (10,30,100):
        tt=np.arange(0,tr[-1,0],1/fps); V=np.interp(tt,tr[:,0],tr[:,1]); a=np.interp(tt,tr[:,0],tr[:,2]); base=est(tt,V,a,h,eps,V0); g=[]
        for k in range(300):
            sc=1+rng.normal(0,0.005); b=rng.normal(0,10e-6)                                   # scale error, baseline error
            Vm=V*sc**3+math.pi*a**2*b*np.minimum(1,V/(0.1*V0))+rng.normal(0,0.01*V0,len(V)); am=a*sc+rng.normal(0,8e-6,len(a)); v0=V0*(1+rng.normal(0,0.003))
            g.append(est(tt,Vm,am,h*(1+rng.normal(0,0.02)),eps+rng.normal(0,0.006),v0))
        g=np.array(g); g=g[np.isfinite(g)]
        print(f"  {h*1e6:3.0f} um, {V0*1e9:.0f} uL, {fps:3d} frames/s: {len(tt):4d} frames, pore size scatter {np.std(g/base)*100:4.1f} %, usable {len(g)/3:.0f} %")
print("\n3. Hanging drop limit, dodecane (Tate's law with 0.65)")
for od in (0.2,0.31,0.41,0.72): print(f"  needle {od} mm: {2*math.pi*od/2*1e-3*gam*0.65/(rhoL*9.81)*1e9:.1f} uL")
print("\n4. Patterned samples: liquid the walls hold, per mm2 of sample, and the drop for a 5 mm circle")
for nm,f,h in (("grid 4 um walls, 100 um openings, 100 um tall",0.075,100e-6),("same, 500 um tall",0.075,500e-6),("grid 25 um openings, 100 um tall",0.257,100e-6),("3.5 um walls, 5.5 um channels, 50 um tall",0.39,50e-6),("plain, 100 um tall",1,100e-6)):
    q=f*e0*h*1e3; print(f"  {nm}: {q:.4f} uL/mm2; 5 mm circle {q*19.6:.2f} uL; whole 13 mm window {q*169:.1f} uL")
print("\n5. Open channels against walls: suction and speed (dodecane)")
for w,H in ((5.5e-6,50e-6),(100e-6,100e-6)):
    pc=gam*(2/w-1/H*0) if w<20e-6 else 4*gam/w; Kc=w*w/12*(1-0.63*w/(2*H)) if w<20e-6 else 0.035*w*w; print(f"  opening {w*1e6:.0f} um: suction {pc/1e3:.1f} kPa against {5.1e2:.0f} kPa in the walls; x2/t in a connected channel {2*Kc*pc/mu*1e6:.0f} mm2/s against {D0*1e6:.2f} in the wall")
print("\n6. Walls bending toward each other when liquid sits in the opening (4 um wall, free top): tip deflection")
for E in (0.5e9,5e9):
    for w,H in ((5.5e-6,50e-6),(100e-6,100e-6),(100e-6,500e-6)): 
        P=2*gam/w; print(f"  stiffness {E/1e9:.1f} GPa, {w*1e6:.0f} um opening, {H*1e6:.0f} um tall: {P*H**4/(8*E*(4e-6)**3/12)*1e6:.2f} um")
print("\n7. Drying: dodecane spot 5 mm across"); cs=18*0.1703/(8.314*298); rate=4*2.5e-3*4.5e-6*cs; print(f"  {rate*1e9*60:.1f} ug/min in still air; 1.2 mg takes {1.2e-6/rate/3600:.0f} h; at 100 C (vapor pressure about 2.1 kPa) about {1.2e-6/(4*2.5e-3*4.5e-6*1.45*2100*0.1703/(8.314*373))/60:.0f} min")

# ---- part 3

import numpy as np, math
import scipy.sparse as sp, scipy.sparse.linalg as sla
rng=np.random.default_rng(5)
# 1. quarter of a 13 mm square filled from a 1 mm radius source in the middle; quasi-steady Darcy flow, constant suction at the front
def fill(L=6.5e-3,n=52,a=1.0e-3,h=1e-4,D=D0,eps=e0):
    dx=L/n; x=(np.arange(n)+.5)*dx; X,Y=np.meshgrid(x,x,indexing="ij"); src=(X**2+Y**2)<=a*a; s=np.where(src,1.0,0.0); t=0; out=[]; cellV=eps*h*dx*dx
    k=D*eps/2                                                          # K dP/mu, so that x2 = D t in a strip
    while s.min()<1-1e-9:
        wet=s>=1-1e-12; idx=-np.ones((n,n),int); w=np.argwhere(wet&~src); idx[tuple(w.T)]=np.arange(len(w))
        rows,cols,val=[],[],[]; rhs=np.zeros(len(w)); diag=np.zeros(len(w)); q=np.zeros((n,n)); links=[]
        for di,dj in ((1,0),(-1,0),(0,1),(0,-1)):
            i,j=w[:,0]+di,w[:,1]+dj; ok=(i>=0)&(j>=0)&(i<n)&(j<n); me=np.arange(len(w))[ok]; i,j=i[ok],j[ok]
            iswet=wet[i,j]&~src[i,j]; issrc=src[i,j]; dry=~wet[i,j]
            rows+=list(me[iswet]); cols+=list(idx[i[iswet],j[iswet]]); val+=[-1.0]*int(iswet.sum()); np.add.at(diag,me[iswet],1.0)
            np.add.at(diag,me[issrc],2.0)                               # source at pressure 0
            c=1/(0.5+s[i[dry],j[dry]]); np.add.at(diag,me[dry],c); np.add.at(rhs,me[dry],-c); links.append((me[dry],i[dry],j[dry],c))
        P=np.zeros(len(w))
        if len(w): P=sla.spsolve(sp.csr_matrix((val+list(diag),(rows+list(range(len(w))),cols+list(range(len(w)))))),rhs)
        for me,i,j,c in links: np.add.at(q,(i,j),(P[me]+1)*c)
        # source cells touching dry cells
        S=np.argwhere(src)
        for di,dj in ((1,0),(-1,0),(0,1),(0,-1)):
            i,j=S[:,0]+di,S[:,1]+dj; ok=(i>=0)&(j>=0)&(i<n)&(j<n); i,j=i[ok],j[ok]; d=~wet[i,j]; np.add.at(q,(i[d],j[d]),1/(0.0+0.5+s[i[d],j[d]]))
        act=q>0; rate=k/dx**2*q/eps; dt=max(np.min((1-s[act])/rate[act]),1e-4); s[act]+=rate[act]*dt; s=np.minimum(s,1); t+=dt; out.append((t,4*s.sum()*cellV))
    return np.array(out)
o=fill(); Vtot=o[-1,1]; print(f"1. 13 mm square, 100 um tall: holds {Vtot*1e9:.1f} uL; filled after {o[-1,0]/60:.0f} min; half full at {o[np.searchsorted(o[:,1],0.5*Vtot),0]/60:.1f} min, 90% at {o[np.searchsorted(o[:,1],0.9*Vtot),0]/60:.1f} min")
r=lambda f1,f2:(f2-f1)*Vtot/(o[np.searchsorted(o[:,1],f2*Vtot),0]-o[np.searchsorted(o[:,1],f1*Vtot),0])*1e9*60
for p in ((0.1,0.2),(0.45,0.55),(0.85,0.95),(0.95,0.99)): print(f"   uptake between {p[0]:.0%} and {p[1]:.0%} full: {r(*p):.2f} uL/min")
ev=4*7.33e-3*4.5e-6*(18*0.1703/(8.314*298)); print(f"   once full, only evaporation: {ev/rhoL*1e9*60:.3f} uL/min; lost during filling at most {ev*o[-1,0]/(Vtot*rhoL):.1%}")
print("   15 mm full sample at 90% open, 100 um:",round(225*0.1*0.9,1),"uL")
# 2. porosity budgets
def budget(kind,A,f,sf,h,rho_f,n=200000,shift=True):
    phi=rho_f/1900/1.0; m=rho_f*A*f*h; back=2.55e-4*17e-9*1900; floor=A*(1-f)*17e-9*1900
    one=lambda c: rng.normal(0,1,n) if c else np.zeros(n)
    def est(bal=1,ht=1,ar=1,wl=1,bk=1,den=1,iron=1):
        mm=m+2e-9*one(bal)+(back+floor)*0.15*one(bk)+0.7e-9*one(iron); return 1-mm/(1900*(1+0.10*one(den))*A*(1+0.008*one(ar))*f*(1+sf*one(wl))*h*(1+0.02*one(ht)))
    allbut=dict(bal=0,ht=0,ar=0,wl=0,bk=0,den=0,iron=0); names=dict(bal="balance 2 ug",ht="height 2%",ar="footprint 0.8%",wl="wall width",bk="stray carbon after blank",iron="iron and oxide",den="carbon density 10%")
    print(f"   {kind}: forest {m*1e9:.0f} ug, open {1-phi:.1%}; stray carbon {(back+floor)*1e9:.0f} ug = {(back+floor)/m:.1%} of it, or {(back+floor)/m*phi*100:.1f} points if ignored")
    print("     ",", ".join(f"{names[k]} {np.std(est(**{**allbut,k:1}))*100:.2f}" for k in names if not(k=="wl" and sf==0)),"points")
    print(f"      between samples {np.std(est(den=0))*100:.1f} points; absolute {np.std(est())*100:.1f} points")
A=0.013**2; print("2. Dry weight")
budget("plain, bare 10 kg/m3, 100 um",A,1,0,1e-4,10); budget("plain, filled 200 kg/m3, 100 um",A,1,0,1e-4,200); budget("plain, filled 500 kg/m3, 100 um",A,1,0,1e-4,500)
budget("grid 4 um walls (0.2 um by microscope), 100 um openings, 100 um",A,0.075,0.05,1e-4,500); budget("same, walls by SEM (0.05 um)",A,0.075,0.0125,1e-4,500); budget("grid, 500 um tall",A,0.075,0.05,5e-4,500)
print("   hollow cores, closed to liquid:",[f"{120e12*math.pi*(d/2)**2*100:.1f} points for a {d*1e9:.0f} nm bore" for d in (4e-9,6e-9,8e-9)])
print("3. Fill to capacity, plain 100 um: dose 0.5 uL near the end +/-0.25, film and foot +0.1 to +0.8, height 2%, footprint 0.8%:",end=" ")
n=200000; e=(Vtot*1e9+rng.uniform(-.25,.25,n)+rng.uniform(0.1,0.8,n)-0.45)/(Vtot*1e9)*(1+rng.normal(0,.02,n))*(1+rng.normal(0,.008,n)); print(f"{np.std(e)*e0*100:.1f} points")
print("   patterned grid: walls hold",round(0.075*e0*16.9,1),"uL, openings",round(0.925*16.9,1),"uL")
# 4. near infrared from below: silicon / 2 nm SiO2 / 50 nm Al2O3 / forest (mixing by Bruggeman-type cylinders, field across the tubes)
def mix(phi,host,nc=2.2+0.9j):
    e1,e0h=nc**2,host**2; return np.sqrt(e0h*(e1*(1+phi)+e0h*(1-phi))/(e1*(1-phi)+e0h*(1+phi)))
def R(lam,ns,nf,layers):
    M=np.eye(2,dtype=complex)
    for n_,d in layers:
        dl=2*math.pi*n_*d/lam; M=M@np.array([[np.cos(dl),1j*np.sin(dl)/n_],[1j*n_*np.sin(dl),np.cos(dl)]])
    B,C=M@np.array([1,nf]); r=(ns*B-C)/(ns*B+C); return abs(r)**2
print("4. Light reflected at the base of the forest, seen from below")
for nm,lam,ns,lay in (("through silicon, 1050 nm",1050e-9,3.56,[(1.45,2e-9),(1.66,50e-9)]),("through silicon, 1300 nm",1300e-9,3.50,[(1.45,2e-9),(1.66,50e-9)]),("through quartz, 550 nm",550e-9,1.46,[(1.67,50e-9)])):
    for ph in (0.10,0.18,0.26):
        d,w=R(lam,ns,mix(ph,1.0),lay),R(lam,ns,mix(ph,1.42),lay); print(f"   {nm}, {1-ph:.0%} open: dry {d:.1%}, wet {w:.1%}, change {w/d-1:+.0%}")
print("   silicon 0.5 mm passes at 1050 nm (absorption 16 per cm), down and back:",f"{math.exp(-16*0.1):.0%}")

# ---- part 4

import numpy as np, math
rng=np.random.default_rng(11)
# liquids: viscosity (Pa s), surface tension (N/m), density, vapor pressure 25 C (Pa), diffusivity in air, molar mass
LQ={"dodecane":(1.36e-3,0.0250,746,18,4.5e-6,0.1703),"tetradecane":(2.10e-3,0.0261,759,1.6,4.2e-6,0.1984),"pentadecane":(2.55e-3,0.0267,765,0.6,4.1e-6,0.2124),"hexadecane":(3.03e-3,0.0271,770,0.2,4.0e-6,0.2264),"squalane":(28.3e-3,0.0282,805,1e-5,2.8e-6,0.4228)}
base=gam/mu
def Dl(l): m,g=LQ[l][:2]; return D0*(g/m)/base
print("0. Wicking speed D' (54 nm gap):",{l:round(Dl(l)*1e6,4) for l in LQ},"mm2/s; time factor against dodecane:",{l:round(D0/Dl(l),2) for l in LQ})
# 1. let go of the drop: a fully wetting oil spreads on the wet top (Cox-Voinov, no resting angle), while the rim feeds the forest
def free(V0,h,l,lnf=10.0,tmax=4000,n=6000):
    m,g=LQ[l][:2]; D=Dl(l); eps=e0; a=0.35e-3; V=V0-eps*h*math.pi*a*a; R=a*1.02; t=0; tr=[(0,V,a,R)]; tv=m/g
    dt=tv*0.02
    while V>0.01*V0 and t<tmax:
        th=min(4*V/(math.pi*a**3),1.4); da=(g/(9*m*lnf))*th**3*dt; a2=a+da
        if a2*1.01>R:
            dR2=(a2*1.01)**2-R*R; dV=eps*h*math.pi*dR2; R=a2*1.01
        else:
            dV=math.pi*eps*h*D/math.log(max(R/a2,1.0005))*dt; dV=min(dV,V); R=math.sqrt(R*R+dV/(math.pi*eps*h))
        a=a2; V-=dV; t+=dt; tr.append((t,V,a,R)); dt=min(dt*1.01,0.004*max(t,tv))
    return np.array(tr)
print("1. Drop let go (2 uL on 100 um, 54 nm gap): drop edge and hidden front, radius in mm")
for l in ("hexadecane","squalane"):
    for lnf in (7,12):
        tr=free(2e-9,1e-4,l,lnf); s=[]
        for fr in (0.8,0.5,0.2): i=np.searchsorted(-tr[:,1],-fr*2e-9); s.append(f"{fr:.0%} left at {tr[i,0]:.0f} s: drop {tr[i,2]*1e3:.2f}, front {tr[i,3]*1e3:.2f}")
        print(f"   {l}, log factor {lnf}: "+"; ".join(s)+f"; gone at {tr[-1,0]:.0f} s")
# how well two pore sizes can be told apart when the drop is let go: volume curves for D' +10 %
def vol_at(l,fac,ts,lnf):
    global D0
    keep=D0; D0=keep*fac; tr=free(2e-9,1e-4,l,lnf); D0=keep; return np.interp(ts,tr[:,0],tr[:,1])
tr=free(2e-9,1e-4,"hexadecane",10); ts=np.linspace(0.05,0.9,60)*tr[-1,0]; v1=vol_at("hexadecane",1,ts,10); v2=vol_at("hexadecane",1.1,ts,10); v3=vol_at("hexadecane",1,ts,8)
print(f"   10% bigger pores change the drop's volume by at most {np.max(abs(v2-v1))*1e9:.3f} uL; a 20% change in how fast the drop spreads changes it by {np.max(abs(v3-v1))*1e9:.3f} uL")
# 2. needle stays in the drop, foot held at constant width, pump supplies what the forest takes
def tcirc(R,a,D): return (R*R*np.log(R/a)-R*R/2+a*a/2)/D
print("2. Needle kept in the drop, foot 1 mm wide")
for l in LQ:
    D=Dl(l); m,g,rho,pv,Dv,M=LQ[l]
    s=[f"{2*R*1e3:.0f} mm spot {tcirc(R,0.5e-3,D):.0f} s ({math.pi*e0*1e-4*R*R*1e9:.2f} uL)" for R in (1.5e-3,2.5e-3,4e-3)]
    ev=4*2.5e-3*Dv*pv*M/(8.314*298); print(f"   {l}: "+", ".join(s)+f"; a 5 mm spot loses {ev*1e9*60:.4f} ug/min of {math.pi*e0*1e-4*(2.5e-3)**2*rho*1e9:.0f} ug")
o1=fill(a=0.5e-3); o2=fill(a=2.0e-3); V1=o1[-1,1]
for l in ("tetradecane","pentadecane","hexadecane","squalane"):
    f=D0/Dl(l); m,g,rho,pv,Dv,M=LQ[l]; ev=4*7.33e-3*Dv*pv*M/(8.314*298)*3
    # switch: 1 mm foot until 2.5 mm radius, then a 4 mm foot
    t1=tcirc(2.5e-3,0.5e-3,Dl(l)); v1_=math.pi*e0*1e-4*(2.5e-3)**2; t2=(o2[-1,0]-o2[np.searchsorted(o2[:,1],v1_),0])*f
    print(f"   whole 13 mm twin, 100 um, {l}: 1 mm foot throughout {o1[-1,0]*f/60:.0f} min; foot widened to 4 mm after the 5 mm spot: {(t1+t2)/60:.0f} min; evaporation {ev*(t1+t2)/(V1*rho)*100:.3f} % in slightly moving air")
print(f"   it holds {V1*1e9:.1f} uL at 100 um; 300 um {3*V1*1e9:.0f}, 600 um {6*V1*1e9:.0f} uL; time does not depend on height")
# 3. errors with the needle kept in
def mc(h,l,n=4000,sh=0.02,Tn=0.3,use="weight"):
    D=Dl(l); a=0.5e-3; tt=np.linspace(0.08,1,60)*tcirc(2.5e-3,a,D); Rg=np.linspace(a*1.0001,2.6e-3,4000); Rt=np.interp(tt,tcirc(Rg,a,D),Rg); Vt=math.pi*e0*h*Rt**2
    dT={"hexadecane":0.023,"squalane":0.05,"pentadecane":0.022}[l]; g=[]
    for _ in range(n):
        Vm=Vt*(1+rng.normal(0,0.005))+rng.normal(0,0.03e-9)+rng.normal(0,0.01e-9,len(Vt)); am=a*(1+rng.normal(0,0.03)); hm=h*(1+rng.normal(0,sh)); em=e0+rng.normal(0,0.006)
        R2=np.maximum(Vm/(math.pi*em*hm),am*am*1.02); y=R2*np.log(np.sqrt(R2)/am)-R2/2+am*am/2; g.append(np.polyfit(tt,y,1)[0]/D*(1+rng.normal(0,dT*Tn))*(1+0.0))
    return np.std(g)*100
print("3. Scatter in pore size with the needle kept in (0.5% pump, 0.03 uL start, foot width 3%, height 2%, 0.3 C):",{f"{l} {int(h*1e6)} um":f"{mc(h,l):.1f}%" for l in ("hexadecane","squalane") for h in (5e-5,1e-4,3e-4,6e-4)})
n=200000
for h in (5e-5,1e-4,3e-4,6e-4):
    V=V1*h/1e-4; e=(V+rng.normal(0,0.005,n)*V+rng.normal(0,0.05e-9,n)+rng.normal(0,0.11e-9,n)*h/1e-4)/V*(1+rng.normal(0,0.02 if h<2e-4 else 0.01,n))*(1+rng.normal(0,0.008,n)); print(f"   open fraction from the full uptake, {h*1e6:.0f} um: {np.std(e)*e0*100:.1f} points")

# ---- part 5

import numpy as np, math, scipy.sparse as sp, scipy.sparse.linalg as sla
def fill_rect(Lx,Ly,dx=0.125e-3,a=0.5e-3,h=1e-4,D=D0,eps=e0):
    nx,ny=int(round(Lx/dx)),int(round(Ly/dx)); x=(np.arange(nx)+.5)*dx; y=(np.arange(ny)+.5)*dx; X,Y=np.meshgrid(x,y,indexing="ij"); src=(X**2+Y**2)<=a*a; s=np.where(src,1.0,0.0); t=0; out=[]; cellV=eps*h*dx*dx; k=D*eps/2
    while s.min()<1-1e-9:
        wet=s>=1-1e-12; idx=-np.ones((nx,ny),int); w=np.argwhere(wet&~src); idx[tuple(w.T)]=np.arange(len(w)); rows,cols,val=[],[],[]; rhs=np.zeros(len(w)); diag=np.zeros(len(w)); q=np.zeros((nx,ny)); links=[]
        for di,dj in ((1,0),(-1,0),(0,1),(0,-1)):
            i,j=w[:,0]+di,w[:,1]+dj; ok=(i>=0)&(j>=0)&(i<nx)&(j<ny); me=np.arange(len(w))[ok]; i,j=i[ok],j[ok]; iswet=wet[i,j]&~src[i,j]; issrc=src[i,j]; dry=~wet[i,j]
            rows+=list(me[iswet]); cols+=list(idx[i[iswet],j[iswet]]); val+=[-1.0]*int(iswet.sum()); np.add.at(diag,me[iswet],1.0); np.add.at(diag,me[issrc],2.0); c_=1/(0.5+s[i[dry],j[dry]]); np.add.at(diag,me[dry],c_); np.add.at(rhs,me[dry],-c_); links.append((me[dry],i[dry],j[dry],c_))
        P=np.zeros(len(w))
        if len(w): P=sla.spsolve(sp.csr_matrix((val+list(diag),(rows+list(range(len(w))),cols+list(range(len(w)))))),rhs)
        for me,i,j,c_ in links: np.add.at(q,(i,j),(P[me]+1)*c_)
        S=np.argwhere(src)
        for di,dj in ((1,0),(-1,0),(0,1),(0,-1)):
            i,j=S[:,0]+di,S[:,1]+dj; ok=(i>=0)&(j>=0)&(i<nx)&(j<ny); i,j=i[ok],j[ok]; d=~wet[i,j]; np.add.at(q,(i[d],j[d]),1/(0.5+s[i[d],j[d]]))
        act=q>0; rate=k/dx**2*q/eps; dt=max(np.min((1-s[act])/rate[act]),1e-4); s[act]+=rate[act]*dt; s=np.minimum(s,1); t+=dt; out.append((t,4*s.sum()*cellV))
    return np.array(out)
oh=fill_rect(6.5e-3,3.0e-3); ohf=fill_rect(6.5e-3,3.0e-3,dx=0.1e-3)
print("half piece, dodecane, 54 nm: full after",round(oh[-1,0]/60,1),"min (finer grid",round(ohf[-1,0]/60,1),"), holds",round(oh[-1,1]*1e9,2),"uL")
half={}
for g in (41,54,67):
    D,eps=Dp((s0-g*1e-9)/2)[:2]
    for l in ("hexadecane","squalane"):
        Dq=D*(LQ[l][1]/LQ[l][0])/base; t=np.concatenate([[0],oh[:,0]*D0/Dq])/60; V=np.concatenate([[0],oh[:,1]*eps/e0])*1e9
        print(f"  {g} nm, {eps:.0%} open, {l}: 5 mm spot after {tcirc(2.5e-3,0.5e-3,Dq)/60:.1f} min; full after {t[-1]:.0f} min with {V[-1]:.1f} uL; after 3 min {np.interp(3,t,V):.2f} uL")
        if l=="hexadecane": half[g]=(t,V,eps)
m,gg,rho,pv,Dv,M=LQ["hexadecane"]; ev=4*math.sqrt(78e-6/math.pi)*Dv*0.27*M/(8.314*298)*3; print(f"  hexadecane lost while filling a half piece, 0.27 Pa, slightly moving air: {ev*half[54][0][-1]*60/(half[54][1][-1]*1e-9*rho)*100:.2f} %")
print("  end of filling: uptake over the last 5% of volume", round((0.05*half[54][1][-1])/(half[54][0][-1]-np.interp(0.95*half[54][1][-1],half[54][1],half[54][0])),2),"uL/min; evaporation only",round(ev/rho*1e9*60,4),"uL/min")
n=300000; rng=np.random.default_rng(3); V=half[54][1][-1]
for h,sh in ((100,0.02),(300,0.01),(600,0.01)):
    v=V*h/100; e=(v*(1+rng.normal(0,.005,n))+rng.normal(0,.05,n)+rng.normal(0,.04,n)*h/100)/v*(1+rng.normal(0,sh,n))*(1+rng.normal(0,.008,n)); print(f"  open fraction from the full uptake, half piece, {h} um: {np.std(e)*e0*100:.1f} points")
# dry weight on the half pieces: 78 mm2 of forest
A=78e-6
budget("half piece, plain, filled 500 kg/m3, 100 um",A,1,0,1e-4,500); budget("half piece, plain, filled 200 kg/m3, 100 um",A,1,0,1e-4,200); budget("half piece, grid 4 um walls, 100 um openings",A,0.075,0.05,1e-4,500)
print("  grid on the half piece: walls hold",round(0.075*e0*7.8,2),"uL, openings",round(0.925*7.8,1),"uL")

# ---- part 6

import os
apply_figure_style = set_frame = panel_letter = goodness_arrow = check_figure = render_check = panel_crops = lambda *a, **k: {}
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon
apply_figure_style(sizes=(11,10,9))
fig,(a,b,c)=plt.subplots(1,3,figsize=(12.0,4.2),gridspec_kw=dict(width_ratios=[1.12,1.15,1.0],wspace=0.26,left=0.01,right=0.82,top=0.87,bottom=0.15))
INK,CARBON,OIL,SI,GLASS="#222222","#3A3A3A","#D98C1F","#AEB6BF","#E6EEF4"
# a: carrier from above, to scale in mm
a.set_aspect("equal"); a.axis("off")
a.add_patch(Polygon([(0,0),(19,0),(22,3),(25,0),(44,0),(44,32),(25,32),(22,29),(19,32),(0,32)],closed=True,fc=GLASS,ec="#7E8B97",lw=1))
for y0 in (8.4,16.2): a.add_patch(Rectangle((14.5,y0),15,7.4,fc=SI,ec=INK,lw=0.8))
a.add_patch(Rectangle((15.5,16.9),13,6,fc=CARBON,ec="none"))
for i in range(9):
    for j in range(4): a.add_patch(Rectangle((15.5+0.25+i*1.417,16.9+0.25+j*1.437),1.17,1.19,fc=SI,ec="none"))
a.add_patch(Rectangle((15.5,9.1),13,6,fc=CARBON,ec="none"))
a.text(30.6,19.9,"sample",ha="left",va="center",fontsize=10); a.text(30.6,12.1,"plain twin",ha="left",va="center",fontsize=10)
a.annotate("",xy=(12.6,16),xytext=(2.0,16),arrowprops=dict(arrowstyle="-|>",color=INK,lw=1.2)); a.text(7.0,17.0,"gas",ha="center",va="bottom",fontsize=10)
a.plot([14.5,29.5],[6.4,6.4],color=INK,lw=0.8); a.plot([14.5,14.5],[5.8,7.0],color=INK,lw=0.8); a.plot([29.5,29.5],[5.8,7.0],color=INK,lw=0.8); a.text(22,5.6,"15 mm",ha="center",va="top",fontsize=9)
a.text(22,-1.8,"quartz carrier, seen from above\n(to scale)",ha="center",va="top",fontsize=10)
a.set_xlim(-1,45); a.set_ylim(-9,38); a.set_title("Every run makes two simple pieces",loc="center",fontsize=11)
# b: side view of the test on the twin, not to scale
b.axis("off"); b.set_xlim(-5.2,5.2); b.set_ylim(-1.9,5.2)
b.add_patch(Rectangle((-3.6,-0.55),7.2,0.55,fc=SI,ec="none")); b.add_patch(Rectangle((-3.2,0),6.4,1.05,fc=CARBON,ec="none"))
b.add_patch(Rectangle((-1.75,0),3.5,1.05,fc="#E2A955",ec="none"))
y=np.linspace(0,1,40); w=0.24+(0.62-0.24)*(1-y)**2.2; b.fill(np.r_[-w,w[::-1]],1.05+np.r_[y,y[::-1]]*0.75,color=OIL,lw=0)
b.add_patch(Rectangle((-0.24,1.8),0.48,2.5,fc="#C9D1D8",ec=INK,lw=0.8)); b.add_patch(Rectangle((-0.10,1.8),0.20,2.5,fc=OIL,ec="none"))
b.add_patch(Rectangle((-5.0,1.0),0.55,1.1,fc="#FFF3C4",ec=INK,lw=0.8)); b.text(-4.72,2.25,"light",ha="center",va="bottom",fontsize=10)
b.add_patch(Rectangle((4.35,1.05),0.65,1.0,fc="#4A5560",ec=INK,lw=0.8)); b.add_patch(Rectangle((4.10,1.3),0.25,0.5,fc="#4A5560",ec=INK,lw=0.8)); b.text(4.6,2.25,"camera",ha="center",va="bottom",fontsize=10)
b.plot([-4.4,-0.75],[1.55,1.55],color="#8A8A8A",lw=0.9,ls=(0,(4,3))); b.plot([0.75,4.05],[1.55,1.55],color="#8A8A8A",lw=0.9,ls=(0,(4,3)))
b.text(0.5,3.6,"needle stays in\nthe oil; a pump\nfeeds it",ha="left",va="center",fontsize=10)
b.annotate("wet spot kept\n1 mm wide",xy=(-0.60,1.13),xytext=(-2.35,3.2),ha="center",va="center",fontsize=10,arrowprops=dict(arrowstyle="-",color=INK,lw=0.8,shrinkB=0))
b.text(0,0.52,"oil, hidden",ha="center",va="center",fontsize=9,color="black"); b.text(0,-0.85,"twin, seen from the side\n(not to scale)",ha="center",va="top",fontsize=10)
b.set_title("The twin drinks oil from a needle",loc="center",fontsize=11)
# c: what the pump records
cols={41:"#7A4B00",54:"#C2740E",67:"#D9952F"}; ls={41:"-",54:(0,(6,2)),67:(0,(2,1.6))}
for g,(t,V,eps) in half.items():
    c.plot(np.r_[t,20],np.r_[V,V[-1]],color=cols[g],lw=2.2,ls=ls[g]); c.text(20.5,V[-1],f"{g} nm gaps, {eps:.0%} open",va="center",ha="left",fontsize=10,color=INK)
c.set_xlim(0,20); c.set_ylim(0,8.6); c.set_xlabel("Time (min)"); c.set_ylabel("Oil taken up (µL)"); c.set_xticks([0,5,10,15,20]); c.set_yticks([0,2,4,6,8])
c.text(4.9,1.75,"how fast it drinks\ngives the pore size",ha="left",va="center",fontsize=10); c.text(10.6,8.05,"where it stops gives the porosity",ha="center",va="center",fontsize=10)
c.set_title("The pump records both answers",loc="center",fontsize=11)
for side in ("top","right"): c.spines[side].set_visible(False)
# Shows: Oil test for porosity: two drawings and a line plot. A carrier with a sample beside a plain twin; a needle feeding oil to the twin; oil taken up against time for 41, 54 and 67 nm gaps, which level off at 5.4, 6.4 and 7.1 uL.
# Changed: the two pieces are now half-size and side by side across the gas flow, and the curves are for that half-size twin.
# Methods:
# 1. The carrier, 44 by 32 mm, and its 15 mm pocket are drawn to scale from the repository's design; splitting the pocket in two is a proposal. The side view is a sketch.
# 2. The curves are calculated, not measured: straight, evenly spaced tubes, 120 per square micrometer, on a 6 by 13 mm forest 100 um tall.
# 3. Flow through the forest follows Darcy's law, pulled by capillary suction at the front, from a 1 mm wide wet spot in the middle.
# 4. The oil is hexadecane at 25 C, which is taken to wet the carbon fully; evaporation is left out.
# 5. Each curve is one gap between tubes; at a fixed number of tubes a wider gap also means a more open forest.
fig.savefig("../figures/porosity-oil-test.png",dpi=200,bbox_inches="tight")
check_figure(fig,"porosity-oil-test.png",final_width_in=11.0,min_pt=8)
plt.close(fig)

