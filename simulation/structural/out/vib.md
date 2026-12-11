# Vibration response of the growth bench (vib.py)

Simulation, not measured. Image motion = the camera's aim point minus the substrate (object space): Z is the forest-height direction, X the other image axis. RMS over 1 to 100 Hz for floor vibration (each floor spectrum applied along X, Y and Z separately; the table gives the worst axis and the root-sum-square of the three). Pump: amplitude at 53.3 Hz (1x) and 106.7 Hz (2x) for a 6.8 N force (amplitude) at the pump's center of mass along X, Y or Z (worst axis). Damping 2 % unless stated.

## as designed

Modes used: 80 (to 245 Hz) plus the static correction.

| Floor | Damping | Image Z RMS (um) | Image X RMS (um) | Top port vertical accel. RMS (mm/s2) | Substrate Z RMS (um) |
|---|---|---|---|---|---|
| A: upper floor, VC-A envelope | 0.02 | 9.602 (9.782) | 5.695 (5.920) | 87.79 (88.34) | 2.552 (2.572) |
| B: upper floor, VC-B ambient | 0.02 | 4.801 (4.891) | 2.848 (2.960) | 43.89 (44.17) | 1.276 (1.286) |
| C: slab on grade, VC-D | 0.02 | 1.200 (1.211) | 0.712 (0.733) | 10.94 (11.01) | 0.317 (0.319) |
| D: slab on grade, NIST-A | 0.02 | 0.595 (0.598) | 0.353 (0.359) | 5.41 (5.44) | 0.157 (0.157) |
| E: poor upper floor, ISO operating theater | 0.02 | 19.013 (19.380) | 11.277 (11.740) | 174.40 (175.50) | 5.080 (5.120) |
| A: upper floor, VC-A envelope | 0.005 | 20.523 (20.887) | 15.210 (15.530) | 153.98 (155.43) | 4.367 (4.414) |
| B: upper floor, VC-B ambient | 0.005 | 10.261 (10.444) | 7.605 (7.765) | 76.99 (77.72) | 2.184 (2.207) |
| C: slab on grade, VC-D | 0.005 | 2.565 (2.590) | 1.901 (1.934) | 19.23 (19.41) | 0.545 (0.550) |
| D: slab on grade, NIST-A | 0.005 | 1.272 (1.279) | 0.943 (0.952) | 9.53 (9.62) | 0.270 (0.272) |
| E: poor upper floor, ISO operating theater | 0.005 | 40.635 (41.356) | 30.116 (30.753) | 305.21 (308.09) | 8.662 (8.756) |
| A: upper floor, VC-A envelope | 0.05 | 4.868 (4.993) | 2.587 (2.805) | 66.47 (66.70) | 1.959 (1.969) |
| B: upper floor, VC-B ambient | 0.05 | 2.434 (2.497) | 1.294 (1.402) | 33.24 (33.35) | 0.980 (0.984) |
| C: slab on grade, VC-D | 0.05 | 0.608 (0.615) | 0.323 (0.342) | 8.26 (8.29) | 0.243 (0.244) |
| D: slab on grade, NIST-A | 0.05 | 0.302 (0.303) | 0.160 (0.165) | 4.07 (4.09) | 0.119 (0.120) |
| E: poor upper floor, ISO operating theater | 0.05 | 9.640 (9.917) | 5.123 (5.596) | 132.39 (132.83) | 3.914 (3.934) |

Pump forcing (amplitudes; worst of the three force directions):

| Harmonic | Damping | Image Z (um) | Image X (um) | Top port vertical accel. (mm/s2) | Substrate (um), max axis |
|---|---|---|---|---|---|
| 1x 53.3 Hz | 0.02 | 0.189 | 0.362 | 14.93 | 0.132 |
| 2x 106.7 Hz | 0.02 | 0.100 | 0.023 | 9.21 | 0.043 |
| 1x 53.3 Hz | 0.005 | 0.149 | 0.361 | 14.55 | 0.129 |
| 2x 106.7 Hz | 0.005 | 0.397 | 0.024 | 36.80 | 0.177 |
| 1x 53.3 Hz | 0.05 | 0.269 | 0.355 | 16.23 | 0.145 |
| 2x 106.7 Hz | 0.05 | 0.050 | 0.021 | 4.16 | 0.015 |

## braced and anchored bench, TR6 post as designed

Modes used: 80 (to 255 Hz) plus the static correction.

| Floor | Damping | Image Z RMS (um) | Image X RMS (um) | Top port vertical accel. RMS (mm/s2) | Substrate Z RMS (um) |
|---|---|---|---|---|---|
| A: upper floor, VC-A envelope | 0.02 | 15.049 (16.049) | 50.446 (51.331) | 90.37 (102.56) | 1.915 (2.243) |
| B: upper floor, VC-B ambient | 0.02 | 7.525 (8.025) | 25.223 (25.665) | 45.18 (51.28) | 0.958 (1.122) |
| C: slab on grade, VC-D | 0.02 | 1.881 (2.006) | 6.306 (6.416) | 11.26 (12.79) | 0.239 (0.280) |
| D: slab on grade, NIST-A | 0.02 | 0.937 (0.999) | 3.140 (3.195) | 5.57 (6.33) | 0.118 (0.138) |
| E: poor upper floor, ISO operating theater | 0.02 | 29.805 (31.784) | 99.886 (101.638) | 179.49 (203.56) | 3.806 (4.453) |
| A: upper floor, VC-A envelope | 0.005 | 30.343 (32.816) | 109.743 (111.979) | 152.00 (186.31) | 3.196 (4.132) |
| B: upper floor, VC-B ambient | 0.005 | 15.171 (16.408) | 54.871 (55.990) | 76.00 (93.15) | 1.598 (2.066) |
| C: slab on grade, VC-D | 0.005 | 3.793 (4.102) | 13.718 (13.997) | 18.98 (23.27) | 0.399 (0.516) |
| D: slab on grade, NIST-A | 0.005 | 1.893 (2.046) | 6.844 (6.984) | 9.40 (11.53) | 0.198 (0.256) |
| E: poor upper floor, ISO operating theater | 0.005 | 60.082 (64.980) | 217.292 (221.720) | 301.30 (369.16) | 6.336 (8.188) |
| A: upper floor, VC-A envelope | 0.05 | 8.807 (9.216) | 21.177 (21.450) | 70.75 (75.25) | 1.485 (1.602) |
| B: upper floor, VC-B ambient | 0.05 | 4.404 (4.608) | 10.589 (10.725) | 35.38 (37.63) | 0.743 (0.801) |
| C: slab on grade, VC-D | 0.05 | 1.100 (1.151) | 2.647 (2.681) | 8.80 (9.37) | 0.185 (0.199) |
| D: slab on grade, NIST-A | 0.05 | 0.547 (0.572) | 1.317 (1.334) | 4.34 (4.63) | 0.091 (0.098) |
| E: poor upper floor, ISO operating theater | 0.05 | 17.451 (18.260) | 41.939 (42.478) | 140.81 (149.68) | 2.959 (3.189) |

Pump forcing (amplitudes; worst of the three force directions):

| Harmonic | Damping | Image Z (um) | Image X (um) | Top port vertical accel. (mm/s2) | Substrate (um), max axis |
|---|---|---|---|---|---|
| 1x 53.3 Hz | 0.02 | 0.029 | 0.337 | 1.40 | 0.013 |
| 2x 106.7 Hz | 0.02 | 0.027 | 0.047 | 1.76 | 0.019 |
| 1x 53.3 Hz | 0.005 | 0.023 | 0.329 | 1.45 | 0.014 |
| 2x 106.7 Hz | 0.005 | 0.106 | 0.170 | 6.16 | 0.071 |
| 1x 53.3 Hz | 0.05 | 0.047 | 0.360 | 1.60 | 0.014 |
| 2x 106.7 Hz | 0.05 | 0.016 | 0.027 | 1.66 | 0.011 |

## recommended: braced and anchored bench, pump isolation, pedestal post

Modes used: 80 (to 255 Hz) plus the static correction.

| Floor | Damping | Image Z RMS (um) | Image X RMS (um) | Top port vertical accel. RMS (mm/s2) | Substrate Z RMS (um) |
|---|---|---|---|---|---|
| A: upper floor, VC-A envelope | 0.02 | 1.427 (1.687) | 1.834 (2.452) | 89.34 (102.39) | 1.921 (2.269) |
| B: upper floor, VC-B ambient | 0.02 | 0.714 (0.844) | 0.917 (1.226) | 44.67 (51.19) | 0.961 (1.135) |
| C: slab on grade, VC-D | 0.02 | 0.178 (0.211) | 0.229 (0.306) | 11.13 (12.77) | 0.239 (0.283) |
| D: slab on grade, NIST-A | 0.02 | 0.088 (0.105) | 0.114 (0.152) | 5.51 (6.32) | 0.118 (0.140) |
| E: poor upper floor, ISO operating theater | 0.02 | 2.826 (3.342) | 3.632 (4.855) | 177.47 (203.23) | 3.819 (4.506) |
| A: upper floor, VC-A envelope | 0.005 | 5.688 (6.041) | 3.740 (5.012) | 147.02 (185.00) | 3.126 (4.155) |
| B: upper floor, VC-B ambient | 0.005 | 2.844 (3.020) | 1.870 (2.506) | 73.51 (92.50) | 1.563 (2.078) |
| C: slab on grade, VC-D | 0.005 | 0.711 (0.755) | 0.467 (0.626) | 18.36 (23.11) | 0.390 (0.519) |
| D: slab on grade, NIST-A | 0.005 | 0.353 (0.375) | 0.232 (0.311) | 9.09 (11.45) | 0.193 (0.257) |
| E: poor upper floor, ISO operating theater | 0.005 | 11.261 (11.962) | 7.404 (9.923) | 291.44 (366.58) | 6.199 (8.234) |
| A: upper floor, VC-A envelope | 0.05 | 0.577 (0.755) | 1.152 (1.491) | 70.33 (74.95) | 1.499 (1.617) |
| B: upper floor, VC-B ambient | 0.05 | 0.288 (0.377) | 0.576 (0.745) | 35.16 (37.47) | 0.750 (0.809) |
| C: slab on grade, VC-D | 0.05 | 0.072 (0.094) | 0.144 (0.186) | 8.75 (9.33) | 0.186 (0.201) |
| D: slab on grade, NIST-A | 0.05 | 0.036 (0.047) | 0.071 (0.092) | 4.32 (4.61) | 0.092 (0.099) |
| E: poor upper floor, ISO operating theater | 0.05 | 1.142 (1.498) | 2.282 (2.952) | 139.98 (149.08) | 2.987 (3.219) |

Pump forcing (amplitudes; worst of the three force directions):

| Harmonic | Damping | Image Z (um) | Image X (um) | Top port vertical accel. (mm/s2) | Substrate (um), max axis |
|---|---|---|---|---|---|
| 1x 53.3 Hz | 0.02 | 0.039 | 0.122 | 1.10 | 0.010 |
| 2x 106.7 Hz | 0.02 | 0.001 | 0.007 | 0.08 | 0.001 |
| 1x 53.3 Hz | 0.005 | 0.062 | 0.233 | 1.72 | 0.016 |
| 2x 106.7 Hz | 0.005 | 0.002 | 0.009 | 0.11 | 0.001 |
| 1x 53.3 Hz | 0.05 | 0.017 | 0.068 | 0.59 | 0.005 |
| 2x 106.7 Hz | 0.05 | 0.001 | 0.004 | 0.06 | 0.001 |

## as designed bench, pedestal post carried by the cell

Modes used: 80 (to 252 Hz) plus the static correction.

| Floor | Damping | Image Z RMS (um) | Image X RMS (um) | Top port vertical accel. RMS (mm/s2) | Substrate Z RMS (um) |
|---|---|---|---|---|---|
| A: upper floor, VC-A envelope | 0.02 | 0.269 (0.344) | 1.185 (1.212) | 92.83 (93.32) | 2.820 (2.838) |
| B: upper floor, VC-B ambient | 0.02 | 0.134 (0.172) | 0.593 (0.606) | 46.42 (46.66) | 1.410 (1.419) |
| C: slab on grade, VC-D | 0.02 | 0.034 (0.037) | 0.148 (0.151) | 11.57 (11.63) | 0.351 (0.353) |
| D: slab on grade, NIST-A | 0.02 | 0.017 (0.017) | 0.073 (0.074) | 5.72 (5.75) | 0.173 (0.174) |
| E: poor upper floor, ISO operating theater | 0.02 | 0.533 (0.687) | 2.347 (2.403) | 184.36 (185.32) | 5.609 (5.645) |
| A: upper floor, VC-A envelope | 0.005 | 0.857 (0.960) | 3.461 (3.499) | 170.60 (171.71) | 5.097 (5.136) |
| B: upper floor, VC-B ambient | 0.005 | 0.429 (0.480) | 1.731 (1.750) | 85.30 (85.86) | 2.549 (2.568) |
| C: slab on grade, VC-D | 0.005 | 0.107 (0.112) | 0.433 (0.437) | 21.31 (21.45) | 0.636 (0.640) |
| D: slab on grade, NIST-A | 0.005 | 0.053 (0.054) | 0.215 (0.216) | 10.56 (10.63) | 0.315 (0.317) |
| E: poor upper floor, ISO operating theater | 0.005 | 1.697 (1.900) | 6.853 (6.929) | 338.09 (340.29) | 10.107 (10.183) |
| A: upper floor, VC-A envelope | 0.05 | 0.148 (0.201) | 0.486 (0.511) | 66.74 (66.95) | 2.053 (2.062) |
| B: upper floor, VC-B ambient | 0.05 | 0.074 (0.100) | 0.243 (0.256) | 33.37 (33.48) | 1.026 (1.031) |
| C: slab on grade, VC-D | 0.05 | 0.019 (0.021) | 0.061 (0.063) | 8.30 (8.32) | 0.254 (0.255) |
| D: slab on grade, NIST-A | 0.05 | 0.009 (0.009) | 0.030 (0.031) | 4.09 (4.10) | 0.125 (0.125) |
| E: poor upper floor, ISO operating theater | 0.05 | 0.294 (0.409) | 0.963 (1.018) | 132.91 (133.34) | 4.099 (4.118) |

Pump forcing (amplitudes; worst of the three force directions):

| Harmonic | Damping | Image Z (um) | Image X (um) | Top port vertical accel. (mm/s2) | Substrate (um), max axis |
|---|---|---|---|---|---|
| 1x 53.3 Hz | 0.02 | 0.063 | 0.144 | 14.28 | 0.126 |
| 2x 106.7 Hz | 0.02 | 0.267 | 0.172 | 7.88 | 0.051 |
| 1x 53.3 Hz | 0.005 | 0.065 | 0.151 | 14.05 | 0.124 |
| 2x 106.7 Hz | 0.005 | 1.215 | 0.266 | 33.44 | 0.230 |
| 1x 53.3 Hz | 0.05 | 0.057 | 0.127 | 15.24 | 0.135 |
| 2x 106.7 Hz | 0.05 | 0.067 | 0.109 | 3.76 | 0.015 |

## recommended, with the pedestal post carried by the cell

Modes used: 80 (to 260 Hz) plus the static correction.

| Floor | Damping | Image Z RMS (um) | Image X RMS (um) | Top port vertical accel. RMS (mm/s2) | Substrate Z RMS (um) |
|---|---|---|---|---|---|
| A: upper floor, VC-A envelope | 0.02 | 0.582 (0.746) | 1.036 (1.311) | 87.71 (102.64) | 1.923 (2.325) |
| B: upper floor, VC-B ambient | 0.02 | 0.291 (0.373) | 0.518 (0.656) | 43.85 (51.32) | 0.961 (1.162) |
| C: slab on grade, VC-D | 0.02 | 0.073 (0.093) | 0.129 (0.164) | 10.93 (12.80) | 0.239 (0.290) |
| D: slab on grade, NIST-A | 0.02 | 0.036 (0.046) | 0.064 (0.081) | 5.40 (6.33) | 0.118 (0.143) |
| E: poor upper floor, ISO operating theater | 0.02 | 1.156 (1.479) | 2.055 (2.598) | 174.25 (203.73) | 3.821 (4.615) |
| A: upper floor, VC-A envelope | 0.005 | 1.139 (1.522) | 2.109 (2.709) | 142.78 (185.32) | 3.082 (4.252) |
| B: upper floor, VC-B ambient | 0.005 | 0.570 (0.761) | 1.055 (1.355) | 71.39 (92.66) | 1.541 (2.126) |
| C: slab on grade, VC-D | 0.005 | 0.142 (0.190) | 0.264 (0.339) | 17.83 (23.15) | 0.385 (0.531) |
| D: slab on grade, NIST-A | 0.005 | 0.071 (0.095) | 0.131 (0.168) | 8.83 (11.47) | 0.191 (0.263) |
| E: poor upper floor, ISO operating theater | 0.005 | 2.257 (3.014) | 4.178 (5.365) | 283.07 (367.22) | 6.112 (8.425) |
| A: upper floor, VC-A envelope | 0.05 | 0.379 (0.449) | 0.630 (0.760) | 69.86 (74.83) | 1.521 (1.649) |
| B: upper floor, VC-B ambient | 0.05 | 0.189 (0.224) | 0.315 (0.380) | 34.93 (37.41) | 0.761 (0.824) |
| C: slab on grade, VC-D | 0.05 | 0.047 (0.056) | 0.079 (0.095) | 8.69 (9.31) | 0.189 (0.205) |
| D: slab on grade, NIST-A | 0.05 | 0.023 (0.028) | 0.039 (0.047) | 4.29 (4.60) | 0.093 (0.101) |
| E: poor upper floor, ISO operating theater | 0.05 | 0.755 (0.892) | 1.252 (1.509) | 139.05 (148.84) | 3.030 (3.282) |

Pump forcing (amplitudes; worst of the three force directions):

| Harmonic | Damping | Image Z (um) | Image X (um) | Top port vertical accel. (mm/s2) | Substrate (um), max axis |
|---|---|---|---|---|---|
| 1x 53.3 Hz | 0.02 | 0.007 | 0.023 | 1.06 | 0.010 |
| 2x 106.7 Hz | 0.02 | 0.003 | 0.013 | 0.05 | 0.001 |
| 1x 53.3 Hz | 0.005 | 0.012 | 0.024 | 1.66 | 0.015 |
| 2x 106.7 Hz | 0.005 | 0.004 | 0.018 | 0.06 | 0.001 |
| 1x 53.3 Hz | 0.05 | 0.003 | 0.020 | 0.57 | 0.005 |
| 2x 106.7 Hz | 0.05 | 0.003 | 0.007 | 0.05 | 0.001 |

Run time 51 s.
