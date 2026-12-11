# Power, heat and utilities budget (simulation wave, run 5)

**Status (2026-12-11, in progress):** folder created; device inventory scan, Edison attempt (refused at
login) and the plan are in. Nameplates, models and results land in later commits on this branch.

Question: what electrical power, cooling water, exhaust and room heat does the instrument need, over
one run and over a campaign day, and what must BYU provide (circuits, breakers, receptacles, process
water or a chiller, make-up air, UPS)? It informs REQ-931, REQ-932, REQ-912, REQ-920, REQ-921 and the
interfaces IF-13 (cooling water) and IF-16 (facility power) in [`docs/interfaces.md`](../../docs/interfaces.md).

| Path | What |
|---|---|
| [`model/inventory_scan.py`](model/inventory_scan.py) | scans `bom/bom.csv` for every powered line and checks each has a row in `data/devices.csv` |
| [`literature/edison/`](literature/edison/README.md) | the four Edison literature queries (not run: the key was refused at login) |
