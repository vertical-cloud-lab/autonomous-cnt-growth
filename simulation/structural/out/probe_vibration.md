# Floor vibration felt by the in-situ probe at the top port (probe_vibration.py)

Simulation, not measured. Vertical absolute acceleration of the cell's top port from floor vibration along X, Y and Z (uncorrelated), and the inertial force it puts on a load cell carrying 10 g of moving mass below it (scale linearly with the real mass). REQ-501 asks for 0.05 mN resolution, logged at 100 Hz or faster. Low-pass columns: RMS of the content below the corner (ideal filter). The floor spectra start at 1 Hz.

| Bench | Floor | Damping | Top port accel. RMS (mm/s2) | Force RMS per 10 g (mN) | below 20 Hz | below 10 Hz | below 5 Hz | below 2 Hz | Peak of the spectrum (Hz) |
|---|---|---|---|---|---|---|---|---|---|
| as designed | A: upper floor, VC-A envelope | 0.02 | 88.3 | 0.883 | 0.155 | 0.0854 | 0.0695 | 0.04686 | 31.2 |
| as designed | A: upper floor, VC-A envelope | 0.005 | 155.4 | 1.554 | 0.156 | 0.0855 | 0.0695 | 0.04686 | 31.2 |
| as designed | C: slab on grade, VC-D | 0.02 | 11.0 | 0.110 | 0.017 | 0.0062 | 0.0029 | 0.00103 | 31.2 |
| as designed | C: slab on grade, VC-D | 0.005 | 19.4 | 0.194 | 0.017 | 0.0062 | 0.0029 | 0.00103 | 31.2 |
| as designed | D: slab on grade, NIST-A | 0.02 | 5.4 | 0.054 | 0.007 | 0.0012 | 0.0003 | 0.00004 | 31.2 |
| as designed | D: slab on grade, NIST-A | 0.005 | 9.6 | 0.096 | 0.007 | 0.0012 | 0.0003 | 0.00004 | 31.2 |
| recommended | A: upper floor, VC-A envelope | 0.02 | 102.4 | 1.024 | 0.134 | 0.0842 | 0.0692 | 0.04681 | 32.9 |
| recommended | A: upper floor, VC-A envelope | 0.005 | 185.0 | 1.850 | 0.135 | 0.0842 | 0.0692 | 0.04681 | 33.0 |
| recommended | C: slab on grade, VC-D | 0.02 | 12.8 | 0.128 | 0.014 | 0.0060 | 0.0029 | 0.00103 | 32.9 |
| recommended | C: slab on grade, VC-D | 0.005 | 23.1 | 0.231 | 0.014 | 0.0060 | 0.0029 | 0.00103 | 33.0 |
| recommended | D: slab on grade, NIST-A | 0.02 | 6.3 | 0.063 | 0.006 | 0.0011 | 0.0003 | 0.00004 | 32.9 |
| recommended | D: slab on grade, NIST-A | 0.005 | 11.5 | 0.115 | 0.006 | 0.0011 | 0.0003 | 0.00004 | 33.0 |

Run time 10.3 s.
