# CVI model: known answers and convergence (simulation)

All checks pass: **True** (0.5 s on the runner). Source: `validate.py`.

## 1. Steady profile against the analytic Thiele solution (Robin top)

| phi | max error / c_inf, N = 25, 50, 100, 200, 400 | order (200 to 400) | pass |
|---|---|---|---|
| 0.1 | 1.8e-05, 4.6e-06, 1.2e-06, 2.9e-07, 7.3e-08 | 1.99 | True |
| 1 | 1.9e-04, 5.0e-05, 1.3e-05, 3.3e-06, 8.4e-07 | 1.99 | True |
| 3 | 1.1e-04, 2.7e-05, 6.6e-06, 1.6e-06, 4.1e-07 | 2.00 | True |
| 10 | 5.3e-05, 1.3e-05, 3.4e-06, 8.4e-07, 2.1e-07 | 2.00 | True |

## 2. Uniform limit

phi0 = 4.2e-03; deposited mass against rho_PyC H (eps0 - eps(r0 + v t)) over 300000 s: worst relative error 6.4e-05 (pass: True).

## 3. Carbon conservation

Deposited 7.30449e-01 kg/m2 against 7.30449e-01 kg/m2 through the top (relative difference 8.7e-07; pass: True).

## 4. Mesh convergence (skin-forming test case, phi0 about 1.3)

| N | time to seal (s) | fill at seal | bottom/top added density at seal | CPU (s) |
|---|---|---|---|---|
| 25 | 54.30 | 0.2710 | 0.0983 | 0.02 |
| 50 | 54.19 | 0.2708 | 0.0975 | 0.02 |
| 100 | 54.16 | 0.2708 | 0.0972 | 0.02 |
| 200 | 54.15 | 0.2707 | 0.0971 | 0.02 |
| 400 | 54.15 | 0.2707 | 0.0970 | 0.02 |

N = 100 within 2 % of N = 400 on every deciding output: True.

## 5. Time-step convergence (N = 100)

| rtol | time to seal (s) | fill at seal | bottom/top at seal | RHS calls |
|---|---|---|---|---|
| 1e-03 | 54.247 | 0.27097 | 0.09722 | 38 |
| 1e-04 | 54.159 | 0.27076 | 0.09722 | 260 |
| 1e-05 | 54.158 | 0.27076 | 0.09722 | 194 |
| 1e-06 | 54.158 | 0.27076 | 0.09722 | 236 |
| 1e-07 | 54.158 | 0.27076 | 0.09722 | 248 |
| 1e-08 | 54.158 | 0.27076 | 0.09722 | 242 |

rtol = 1e-6 within 0.1 % of rtol = 1e-8: True.

## 6. Arrangements before contact

max |eps_random - eps_hex| = 4.84e-03 (second-order bound 1.00e-02; pass: True).
