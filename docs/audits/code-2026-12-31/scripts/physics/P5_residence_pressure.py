#!/usr/bin/env python3
"""P5 and hand checks: preheater residence times, and the pressure they are quoted at.

Plug flow: tau = V / Q_actual, Q_actual = sccm x (T / 273.15 K) x (101.325 kPa / P)  (the repo's sccm is at 0 C, 1 atm:
design/growth/analysis/sizing.py:28, simulation/coupled-cht/props.py mass_flow, simulation/cfd/tube/tube_cht.py).
"""
import math

T_STD, P_STD = 273.15, 101.325


def tau(d_mm, L_mm, sccm, T_C, P_kPa):
    V = math.pi / 4 * (d_mm / 10) ** 2 * (L_mm / 10)                      # cm3
    Q = sccm / 60 * (T_C + 273.15) / T_STD * P_STD / P_kPa                # cm3/s at T and P
    return V, V / Q


print("tube                         sccm   T(C)   P(kPa)   V(cm3)   tau(s)")
rows = [("MTI 20.5 mm ID x 200 mm", 20.5, 200, 1200, 750),
        ("MTI 20.5 mm ID x 200 mm", 20.5, 200, 1200, 1000),
        ("MTI 20.5 mm ID x 200 mm", 20.5, 200, 649, 750),
        ("MTI 20.5 mm ID x 200 mm", 20.5, 200, 728, 750),
        ("MTI 20.5 mm ID x 200 mm", 20.5, 200, 480, 750),
        ("option C 44 mm ID x 200 mm", 44.0, 200, 1200, 750)]
for name, d, L, q, T in rows:
    for P in (101.325, 88.0, 86.0):
        V, t = tau(d, L, q, T, P)
        print(f"{name:27s} {q:5d}  {T:5d}   {P:7.3f}  {V:7.1f}   {t:6.3f}")
print()
print("quoted: 0.88 s (REQ-302, v5 video) and 0.71 s at 1000 C = the 1 atm rows; 4.2 s (option C, coupled 1D, 1 atm; "
      "plug flow 4.06 s)")
print("quoted: 'BYU's 2018 to 2024 theses use 338/311 sccm (649 sccm at Provo's 86 kPa), at which the present tube "
      "gives 1.63 s' (docs/overview.md:284-285, requirements.yaml:259-260): 1.63 s is the 1 atm row; at 86 kPa it is "
      "1.38 s, and the 'every recipe since 2013' range 1.45 to 2.2 s is 1.23 to 1.87 s. All stay above REQ-302's 1 s.")
