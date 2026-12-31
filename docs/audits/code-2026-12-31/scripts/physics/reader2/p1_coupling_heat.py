"""Heat that run 2's as-drawn preheat tube delivers into the inlet coupling, from its committed profile."""
import csv, math, numpy as np
R=str(__import__('pathlib').Path(__file__).resolve().parents[6])+'/'
X_SEAL0, X_CPL, X_KF, X_FLANGE = -208.636, -158.369, -154.432, -104.775
OD=25.0e-3
for case in ("byuA-1200sccm-750C-medium","byuA-1200sccm-750C-fine","byuA-1200sccm-1000C-medium","byuA-1200sccm-750C-medium-gcap07"):
    rows=list(csv.DictReader(open(R+f'simulation/cfd/tube/out/profile_{case}.csv')))
    x=np.array([float(r['x_mm']) for r in rows]); To=np.array([float(r['T_quartz_outer_K']) for r in rows])
    Tb=np.array([float(r['T_bulk_K']) for r in rows])
    m=(x>=X_SEAL0)&(x<=X_CPL)
    xs=x[m]/1e3; q=100.0*(To[m]-303.15)*math.pi*OD          # W/m, run 2's coupling BC h=100 to 30 C metal
    Q=np.trapezoid(q,xs)
    m2=(x>=X_CPL)&(x<=X_KF)
    Q2=np.trapezoid(100.0*(To[m2]-303.15)*math.pi*OD, x[m2]/1e3) if m2.sum()>1 else 0
    print(f"{case:36s} quartz outer at O-ring end {np.interp(X_SEAL0,x,To)-273.15:6.1f} C, gas bulk {np.interp(X_SEAL0,x,Tb)-273.15:6.1f} C; "
          f"heat into coupling bore (run 2 BC) {Q:5.2f} W (+KF gap {Q2:4.2f} W); gas bulk at tube outlet {Tb[-1]-273.15:5.1f} C")
print("coupled model preheater-on BC: 750 C gas + black 750 C disc at x = -208.6 mm (the O-ring end)")
sig=5.670e-8; A=math.pi/4*0.0205**2
print(f"  black 750 C inlet disc radiates {sig*1023.15**4*A:.1f} W into the bore; gas enthalpy above 42 C: "
      f"{1.5352e-5*2700*(750-42):.1f} W (cp 2700 J/kg K assumed)")
