# Cell layout notes: the at-line thickness station

**For the layout run** (`design/lab-layout/`, `design/robotics/cell/`). Agent-proposed (PR 70 ping F-metrology,
2026-12-12). This folder doesn't edit the cell model. These are the numbers to place the station and add it to
the robot's sequences. Geometry and checks: [`cad/station.py`](cad/station.py), results in
[`cad/out/report.md`](cad/out/report.md).

| Item | Value | Source |
|---|---|---|
| Footprint | 300 x 600 mm breadboard (Thorlabs MB3060/M), 207 mm tall without the cover, about 210 mm with it | `cad/station.py` (envelopes until Film Sense's and Zaber's drawings are read) |
| Orientation | The stage axis (300 mm side) points at the robot's lane; the ellipsometer arms run along the bench (600 mm side) | DEC-252 |
| Hand-off | Load end of the stage, nothing overhead: 100 x 150 x 250 mm kept clear above the carrier (checked: closest fixed part 5.8 mm away) | `cad/out/report.md` |
| Hand-off height | Coupon top 92.5 mm above the breadboard top (105 mm above the bench); carrier on a nest with three pins, located by its V-notches | `cad/station.py` `levels()` |
| Carrier | The growth carrier (44 x 32 x 1.6 mm quartz in the growth model; the cell uses 60 x 30 mm): IF-01 is open, and the nest is parametric | `design/growth/cad/model.py`, `design/robotics/cell/README.md` |
| Time at the station | About 65 s per coupon: place 15 s, height set 5 s, 15 points 22.5 s, travel 7 s, pick 15 s (robot times are estimates) | `cad/out/report.md` |
| Power | 24 V DC for the two Zaber stages (1.3 A at most) from the control cabinet (control BOM E811); 120 V AC for the FS-8's supply (rating to ask Film Sense) and the camera's Pi 5 | `metrology/bom.csv` |
| Data | Ethernet to the cell switch: the FS-8 (FS-API over TCP/IP, browser UI) and the station camera's Pi 5; the stages on RS-232 through a USB adapter to the cell PC | `metrology/bom.csv` MTR1, MTR4, MTR12 |
| Camera | One more station unit (Pi 5 + HQ Camera, 16 mm lens) aimed at the load end, as the cell's other stations | MTR10 to MTR13; `design/robotics/cell/cell.py` `CAMS` |
| Light | Keep the station out of direct sunlight and from under a bright lamp; the cover blocks room light at the detector | MTR9 (quote question 5) |
| Hazards | LED light sources (the FS-8 uses LEDs, no laser); stage pinch points under 25 N continuous thrust (X-LSM100A) | maker pages |

## Where it goes in the sample path

Every coupon passes the station after deposition and before growth:

1. The evaporator's load lock.
2. The coupon flipper, which puts the coupon face up on its growth carrier (`design/substrate`).
3. **The thickness station.**
4. The hotel or the growth tray.

The forest's growth is then traced to the measured thicknesses, not the QCM's nominal ones (REQ-251, SQ-08).
The station sits best between the evaporator and the hotel, on the bench beside the balance (both are
before-growth measurements). Where exactly is the layout run's call.

A re-measure after growth is optional. The forest covers the window, so only the bare ledge and any
masked-off strip can be re-read; that is a check on the substrate reference, not on the catalyst.

## Open

- Add the station to `design/robotics/cell/cell.py` with this footprint and a hand-off pose, and run the cell
  checks with the real Hand-E and wrist envelope. The 100 x 150 x 250 mm corridor here is an estimate.
- S1 (fresh coupon to the growth tray) gains a stop at the station. REQ-708's 15 minutes per sample should
  then be re-checked with it.
