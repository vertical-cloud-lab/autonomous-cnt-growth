# Trace summary

3 science questions, 15 requirements; 0 errors, 2 warnings.

| Question | Status | Requirements | Verified |
|---|---|---|---|
| SQ-71 | proposed | REQ-701, REQ-702, REQ-703, REQ-708, REQ-709, REQ-710 | 0 of 6 |
| SQ-72 | proposed | REQ-701, REQ-710 | 0 of 2 |
| SQ-73 | proposed | REQ-708, REQ-710 | 0 of 2 |

## Agent-proposed numbers waiting for a person

- REQ-701: Move a sample carrier between every station in the cell (hotel, balance, growth load-lock tray, optical, mechanical stage) with no person touching it; at least 200 consecutive transfers without a failed pick or place.
- REQ-702: Place the carrier at any station within 0.5 mm and 0.5 deg of its nominal pose, after docking (MiR: +/-3 mm, +/-0.5 deg to a VL-marker) and a camera correction from the station fiducial.
- REQ-703: Reach every hand-off (heights 850 to 1210 mm, up to 300 mm inside an enclosure door) with the gripper vertical, with the base anywhere within three times MiR's docking tolerance, without collision at a 1.5 mm threshold.
- REQ-704: No robot part crosses the growth enclosure's face plane (20 mm margin) or comes within 500 mm of the gas cabinet; hand-off only to a tray the growth system presents outside its face, with the face plane also set as a UR safety plane.
- REQ-705: Pick a carrier only when its surface is at or below 60 C (fingers with PEEK or alumina inserts), measured or inferred by the growth system before it presents the tray.
- REQ-706: Carriers with forests travel and wait only in lidded holders (hotel, transport pod); lids closed except while the arm picks or places.
- REQ-707: Keep the mobile cobot's center of mass inside the wheel polygon at every pose of every sample path with 0.3 g lateral acceleration; for payloads over 2 kg, limit speed or reach so the same holds.
- REQ-708: Run 8 h without a person, including automatic charging; one full sample path (hotel, balance, growth, balance, test, hotel) in at most 15 min of robot time excluding growth and test.
- REQ-709: Serve stations up to 7 m apart in one room on docking lanes with 100 mm side gap; turn only where 100 mm clearance remains around the 494 mm turning circle.
- REQ-710: Log every transfer: carrier code (read by the wrist camera), station, time, dock pose, fiducial correction, gripper width and force, into the run record (format owned by the autonomy task).
- REQ-711: Operate as a collaborative application under a written risk assessment: the arm stops or slows when a person enters the docked work zone (MiR scanners or an added scanner), and no hot, sharp or CNT-laden payload moves at speed near a person.
- REQ-712: Keep the robot, its charger and its route in unclassified (non-hazardous) locations; neither the UR arm nor the MiR base is rated for Class I locations.
- REQ-713: With the same arm, demonstrate assembly tier 0 (kitting, step photos for the build record, fixture swaps) and, if funded, tier 1 (screw fastening of non-safety parts, helium-leak survey with a held sniffer probe); safety-critical assembly stays with people.

## Hazards at level II or III (need what-if, HAZOP or fault tree, and review)

- RISK-703 (level II): Robot is an ignition source where hydrogen or ethylene could accumulate

## BOM cost by science question

| Serves | Lines | Low (USD) | High (USD) | Unpriced lines |
|---|---|---|---|---|
| SQ-71 | 6 | 830 | 2,730 | 1 |
| enabling: proposal | 2 | 0 | 0 | 0 |
| enabling: safety | 1 | 8,000 | 20,000 | 0 |
| shared: SQ-71 + SQ-72 | 7 | 6,260 | 12,280 | 0 |
| shared: SQ-71 + SQ-72 + SQ-73 | 2 | 110,240 | 170,337 | 0 |
| shared: SQ-71 + SQ-73 | 1 | 3,000 | 6,000 | 0 |
