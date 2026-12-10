# Agilent KASW025025 (KF25 to 1/4 in. Swagelok adapter): how the model was reconstructed

KASW025025 is the adapter on BOM line G90, from the gas panel into the inlet tee. It is not a valve. No drawing or
CAD is reachable:

- agilent.com returns 403 to the runner and to the lab tunnel, for the store page and the Swagelok-adapter family page.
- Every Wayback copy of Agilent's vacuum-components catalog stops at 1 MiB, downloaded directly or through the tunnel.
- The Wayback capture of the family page (2026-04-21) loads its product table by script, and its one image is not
  archived, so there is no photo to fit either.

## What the evidence pins down

- **Overall length 1.47 in. (37.34 mm).** This is the one published body number, from Agilent's product listing.
  KASW025040 (NW40) lists the same length; KASW050025 (1/2 in. Swagelok) lists 1.77 in.
  - It is read as the KF sealing face to the back of the finger-tight nut, which puts the tube stop at
    1.47 - 0.60 in. (D, MS-01-140) = 22.10 mm.
  - If the listing excludes the nut, everything behind the flange moves 7.2 mm out.
- **KF25 flange:** the shared ISO-KF profile (`cad/library/standards/vacuum_flanges.py`: Lesker's OD 1.57 in.,
  15 deg clamp taper, ring-lip counterbore). The QF25-100-SRV ring and QF25-100-C clamp mate with it.
- **Swagelok end:** `_swagelok.py` (MS-01-140: D 0.60 in., 9/16 in. nut, 1/2 in. body hex, ferrules). The body face
  is 2.7 mm behind the stop.

## What is still guessed

- The split of the neck (19.05 dia to z = -9.40) and the hex (10 mm).
- Whether the 1.47 in. includes the nut.

A drawing, or the catalog's adapter table saved in `cad/vendor-cache/agilent/KASW025025/`, would settle both.

## Changes in reconstruction 17

- `build.py` no longer used `_swagelok.HEX_TOP`, which the Swagelok reconstruction had removed. The hex now starts
  at `_swagelok.BODY_FACE`.
- The stop moved from an estimated 34.0 mm to 22.10 mm, and the nut back from 49.24 to 37.34.
- `part.yaml` was edited by hand. `cad/library/swagelok/_evidence.py` needs the same evidence before
  `swagelok/_write_yaml.py agilent/KASW025025` is rerun.
