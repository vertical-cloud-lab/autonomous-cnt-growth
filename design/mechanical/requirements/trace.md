# Trace summary

5 science questions, 13 requirements; 0 errors, 0 warnings.

| Question | Status | Requirements | Verified |
|---|---|---|---|
| SQ-51 | proposed | REQ-501, REQ-502, REQ-503 | 0 of 3 |
| SQ-52 | proposed | REQ-501, REQ-502, REQ-503, REQ-504 | 0 of 4 |
| SQ-53 | proposed | REQ-504, REQ-505, REQ-506, REQ-509, REQ-510, REQ-511, REQ-512 | 0 of 7 |
| SQ-54 | proposed | REQ-507, REQ-508 | 0 of 2 |
| SQ-55 | proposed | REQ-507, REQ-508 | 0 of 2 |

## Agent-proposed numbers waiting for a person

- REQ-501: In the growth zone, at up to 850 C in the growth gas, apply and hold a compressive force on a forest from 0.1 mN to 1 N with 0.05 mN resolution, for up to 60 min, and log it at 100 Hz or faster.
- REQ-502: Move the in-situ punch over at least 5 mm toward the forest at 0.1 to 100 um/s, positioning to 0.1 um, and read the punch position relative to the substrate to 1 um.
- REQ-503: Keep the drift of the in-situ position reading below 1 um/min after 10 min at a steady growth temperature.
- REQ-504: Use interchangeable tips: flat punches of 0.1, 0.25, 0.5, 1 and 2 mm diameter, square punches of 0.5 and 1 mm, a 60 degree wedge or 0.2 mm needle for penetration, and a 1 mm sphere; reach at least 4 separate test spots per substrate in situ.
- REQ-505: At the at-line station, compress forests 0.05 to 3 mm tall to 80 % strain: displacement range at least 5 mm with 0.2 um resolution, force 0.05 mN to 10 N in two ranges (1 N and 10 N), logged at 1 kHz.
- REQ-506: At the at-line station, superpose an oscillation of 0.1 to 15 um amplitude at 0.1 to 100 Hz on a static preload, and run at least 10^4 load cycles unattended.
- REQ-507: Bend 25 and 50 um stainless foil strips 3 to 5 mm wide in four-point (and three-point) bending over spans of 10 to 20 mm, touching only bare foil, with 0.05 mN force resolution and 1 um deflection resolution.
- REQ-508: In the hot zone, read the first resonance of a forest-carrying foil reed (about 50 to 5000 Hz) to 1e-4 relative at least every 10 s during growth and infiltration, alongside a reference reed without catalyst.
- REQ-509: Image the forest sidewall during at-line compression at 5 um per pixel or finer and 30 frames/s or faster, time-stamped to within 10 ms of the force data.
- REQ-510: Specimen carriers are placed on and removed from the at-line station by the robot arm, on a kinematic mount that repeats to 10 um, with no tool change and a carrier id the station reads.
- REQ-511: Every motion, force, displacement, camera and resonance channel of the module is commanded and read by the instrument's own control code through a documented interface, raw data included; nothing is reachable only through a vendor's program.
- REQ-512: Move a forest from the end of growth to the at-line test in dry inert gas (dew point -40 C or drier) within 10 min, and log the specimen's environment from growth to test.
- REQ-513: The in-situ probe keeps the reactor leak-tight to the growth system's helium leak specification (proposed 1e-8 mbar L/s) over 10^4 strokes, and a force above 1.5 times the load cell's range stops the actuator within 50 ms without the control computer.

## Hazards at level II or III (need what-if, HAZOP or fault tree, and review)

- RISK-501 (level II): Hydrogen or ethylene leaks out through the in-situ probe's bellows, flange seal or electrical feedthrough
- RISK-502 (level II): Air enters the hot tube through a failed probe bellows while hydrogen flows
- RISK-503 (level II): A spark or hot surface in the probe's load cell or wiring inside the gas envelope ignites a flammable mixture during a purge transition

## BOM cost by science question

| Serves | Lines | Low (USD) | High (USD) | Unpriced lines |
|---|---|---|---|---|
| SQ-53 | 14 | 6,280 | 6,280 | 0 |
| enabling: safety | 3 | 210 | 460 | 0 |
| shared: SQ-51 + SQ-52 | 9 | 2,998 | 4,968 | 2 |
| shared: SQ-51 + SQ-52 + SQ-53 | 7 | 4,231 | 6,881 | 0 |
| shared: SQ-51 + SQ-52 + SQ-53 + SQ-54 + SQ-55 | 1 | 1,490 | 1,490 | 0 |
| shared: SQ-51 + SQ-52 + SQ-54 + SQ-55 | 1 | 60 | 200 | 0 |
| shared: SQ-52 + SQ-53 | 4 | 75 | 220 | 0 |
| shared: SQ-53 + SQ-54 + SQ-55 | 2 | 2,491 | 2,491 | 0 |
| shared: SQ-54 + SQ-55 | 6 | 738 | 4,645 | 0 |
