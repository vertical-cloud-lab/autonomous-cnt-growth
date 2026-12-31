#!/usr/bin/env python3
"""Can the proposed runs tell iron, loading and furnace apart? Behind question 1 and the January test in ../lead-questions.md.

Calculated, not measured: the spreads are assumed, and the published ones used are cited in the text.
Run: python cause-separation-simulation.py
"""
# ---- part 1

import numpy as np
rng=np.random.default_rng(11)

# ---- A. January test in the present furnace: every run holds one piece of a reference wafer and one piece of another wafer
# log-height = run part (furnace and loading, shared by both pieces) + wafer part (iron) + piece noise
def january(nruns,nwaf,sR,sW,sE,reps=20000):
    run=rng.normal(0,sR,(reps,nruns)); waf=rng.normal(0,sW,(reps,nwaf))
    which=np.arange(nruns)%nwaf                                   # other wafers used in turn
    ref=run+rng.normal(0,sE,(reps,nruns)); oth=run+waf[:,which]+rng.normal(0,sE,(reps,nruns))
    vref=ref.var(axis=1,ddof=1)                                   # run + noise
    d=oth-ref                                                     # wafer + 2 noise
    vd=d.var(axis=1,ddof=1)
    return vref,vd
print("A. JANUARY TEST. right call = the larger of the reference's own spread and the spread of the difference points to the larger cause")
print("   runs wafers | run SD, wafer SD, piece SD (%) | right call | median spread of reference (10-90%) | median spread of difference (10-90%)")
for nr,nw in ((10,5),(10,3),(10,10),(6,3)):
    for sR,sW,sE in ((15,5,5),(5,15,5),(15,7.5,5),(7.5,15,5),(15,5,10),(5,15,10)):
        a,b=january(nr,nw,sR,sW,sE); right=(a>b) if sR>sW else (b>a)
        q=lambda v: tuple(np.sqrt(np.percentile(v,(50,10,90))))
        print("   %4d %6d | %4.1f %4.1f %4.1f | %5.1f%% | %4.1f (%.1f-%.1f) | %4.1f (%.1f-%.1f)"%((nr,nw,sR,sW,sE,100*right.mean())+q(a)+q(b)))

# ---- B. In the instrument: 3 fixed-recipe groups of n runs, two pieces a run
# group 1 on target + argon; group 2 on target + room air (adds sL); group 3 random iron shift, measured, argon (adds sI)
def instrument(n,sG,sL,sI,sE,reps=20000):
    def grp(extra): 
        x=rng.normal(0,1,(reps,n)); base=rng.normal(0,sG,(reps,n))+extra*x
        p=base[...,None]+rng.normal(0,sE,(reps,n,2)); return p,x
    g1,_=grp(0); g2,_=grp(sL); g3,x3=grp(sI)
    m=lambda g: g.mean(-1); noise=np.concatenate([g1,g2,g3],1); nv=((noise[...,0]-noise[...,1])**2/2).mean(1)   # piece variance from pairs
    v1=m(g1).var(axis=1,ddof=1); v2=m(g2).var(axis=1,ddof=1)
    G=np.sqrt(np.clip(v1-nv/2,0,None)); L=np.sqrt(np.clip(v2-v1,0,None))
    xc=x3-x3.mean(1,keepdims=True); y3=m(g3); slope=(xc*(y3-y3.mean(1,keepdims=True))).sum(1)/(xc**2).sum(1)      # iron is measured, so its share is a slope
    return G,L,np.abs(slope)
print("\nB. INSTRUMENT, groups of 19. right call = the largest estimated share is the largest true one")
for sG,sL,sI in ((15,5,5),(5,15,5),(5,5,15),(15,7.5,7.5),(7.5,15,7.5),(7.5,7.5,15)):
    G,L,I=instrument(19,sG,sL,sI,5.0); est=np.stack([G,L,I]); truth=int(np.argmax([sG,sL,sI])); 
    md=np.median(est,axis=1); lo,hi=np.percentile(est,(10,90),axis=1)
    print("   growth %4.1f loading %4.1f iron %4.1f | right call %5.1f%% | growth %4.1f (%.1f-%.1f), loading %4.1f (%.1f-%.1f), iron %4.1f (%.1f-%.1f)"%(sG,sL,sI,100*(est.argmax(0)==truth).mean(),md[0],lo[0],hi[0],md[1],lo[1],hi[1],md[2],lo[2],hi[2]))

# ---- C. power to show the spread cut in half between two groups of 19 (F test, two-sided 5%)
from scipy import stats
for n in (15,19,25):
    c=stats.f.ppf(0.975,n-1,n-1); print("C. n=%d per group: power to show SD halved %.2f"%(n,stats.f.sf(c/4,n-1,n-1)+stats.f.cdf(1/c/4,n-1,n-1)))

# ---- part 2
import numpy as np
rng=np.random.default_rng(23)

# ---- A. Black 2009, Table 3 (p. 7-8): is the printed deviation divided by n or by n-1? (trial 1 height, mean of three trials, printed deviation; micrometers)
rows={"0.507 nm, H2 190, C2H4 174":(1020,1073,45),"0.507 nm, H2 190, C2H4 59":(680,735.7,56),"0.304 nm, H2 190, C2H4 174":(1040,1147,76),
      "0.304 nm, H2 190, C2H4 59":(576,617,49),"0.405 nm, H2 284, C2H4 118":(679,751.0,51)}
print("A. BLACK 2009. Given trial 1, the mean and the printed deviation, trials 2 and 3 follow; no real solution means that divisor is impossible")
for k,(x1,m,s) in rows.items():
    out=[]
    for name,div in (("n",3),("n-1",2)):
        d1=x1-m; rest=div*s*s-d1*d1; disc=rest/2-(d1/2)**2
        out.append("%s: "%name+("impossible" if disc<0 else "trials 2,3 = %.0f, %.0f"%(m-d1/2+np.sqrt(disc),m-d1/2-np.sqrt(disc))))
    print("   %-28s printed %.1f%%, with n-1 %.1f%% | trial 1 is %.0f%% below the mean | %s"%(k,100*s/m,100*s*np.sqrt(1.5)/m,100*(m-x1)/m,"; ".join(out)))

# ---- B. January test. Every run: one piece of the reference wafer beside one piece of another wafer, tube burned clean first.
# shared = furnace or loading (both pieces); wafer = iron from one coating to the next; piece = across a wafer or across the tube, plus measuring error
def january(nr,nw,sS,sW,sP,reps=40000):
    S=rng.normal(0,sS,(reps,nr)); W=rng.normal(0,sW,(reps,nw)); which=np.arange(nr)%nw
    ref=np.exp((S+rng.normal(0,sP,(reps,nr)))/100); nei=np.exp((S+W[:,which]+rng.normal(0,sP,(reps,nr)))/100)
    cv=lambda x: 100*x.std(1,ddof=1)/x.mean(1)
    a=ref-ref.mean(1,keepdims=True); b=nei-nei.mean(1,keepdims=True)
    return cv(ref),cv(nei),(a*b).sum(1)/np.sqrt((a**2).sum(1)*(b**2).sum(1))
names=["together","neighbors only","apart","both hold"]
def call(cr,cn,r,hold=12.0,ratio=0.6,rc=0.5):
    out=np.full(cr.shape,2); out[r>rc]=0; out[cr<ratio*cn]=1; out[(cr<hold)&(cn<hold)]=3
    return out
truths=lambda big,small: {"together":(big,small,small),"neighbors only":(small,big,small),"apart":(small,small,big)}
print("\nB. JANUARY TEST. rule: both hold if each piece's spread < 12%; else neighbors only if reference spread < 0.6 x neighbors'; else together if correlation > 0.5; else apart")
print("   runs wafers | main cause, others (%) | true pattern    | called right | called as: "+", ".join(names))
for nr,nw in ((8,4),(10,5),(12,6),(15,5)):
    for big in (15,20,30):
        for t,(sS,sW,sP) in truths(big,5).items():
            c=call(*january(nr,nw,sS,sW,sP)); share=[100*(c==i).mean() for i in range(4)]
            print("   %4d %6d | %4d, 5 | %-15s | %5.1f%% | "%(nr,nw,big,t,share[names.index(t)])+", ".join("%.0f"%x for x in share))
    c=call(*january(nr,nw,5,5,5)); share=[100*(c==i).mean() for i in range(4)]
    print("   %4d %6d | none, all 5 | %-11s | %5.1f%% | "%(nr,nw,"both hold",share[3])+", ".join("%.0f"%x for x in share))
cr,cn,r=january(10,5,5,5,5); print("   ten runs, all causes 5%%: spread of reference median %.1f%% (10-90%%: %.1f-%.1f), neighbors %.1f%% (%.1f-%.1f)"%((np.median(cr),)+tuple(np.percentile(cr,(10,90)))+(np.median(cn),)+tuple(np.percentile(cn,(10,90)))))
print("\nC. how the calls for ten runs and a 20% main cause depend on the rule's cut-offs")
for hold in (10,12,14):
    for ratio,rc in ((0.5,0.5),(0.6,0.5),(0.7,0.5),(0.6,0.4),(0.6,0.6)):
        res=[]
        for t,(a,b,c_) in truths(20,5).items(): res.append(100*(call(*january(10,5,a,b,c_,10000),hold,ratio,rc)==names.index(t)).mean())
        res.append(100*(call(*january(10,5,5,5,5,10000),hold,ratio,rc)==3).mean())
        print("   hold %2d ratio %.1f corr %.1f | together %.0f, neighbors %.0f, apart %.0f, hold %.0f"%((hold,ratio,rc)+tuple(res)))

# ---- part 3
print("runs wafers | main, others (%) | right call: together, neighbors only, apart, both hold")
for nr,nw in ((10,3),(10,5),(10,10),(12,12)):
    for big in (15,20,30):
        res=[]
        for t,(a,b,c_) in truths(big,5).items(): res.append(100*(call(*january(nr,nw,a,b,c_,40000))==names.index(t)).mean())
        res.append(100*(call(*january(nr,nw,5,5,5,40000))==3).mean())
        print("  %3d %4d | %2d, 5 | %.0f, %.0f, %.0f, %.0f"%((nr,nw,big)+tuple(res)))

