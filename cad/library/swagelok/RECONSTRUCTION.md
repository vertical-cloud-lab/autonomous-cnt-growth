# Swagelok parts: ultra-high-fidelity reconstruction (run 14 of 18, 2026-12-10)

Status: **in progress** (sources and drawing calibration done; CAD, fit and validation to follow). This
file is the method record for every part in this folder; each part's `part.yaml` carries its own
numbers.

## Why no vendor CAD

Swagelok serves 2D and 3D CAD through a configurator and TraceParts, both behind an account. Runs
never sign in. Everything here is rebuilt from Swagelok's public catalogs, product photos, video and
standards. The catalogs are Swagelok's copyright: read and rendered in `/tmp` only, cited by page.

## Sources (fetched 2026-12-10 with a plain fetch; no lab-Pi route needed)

| Source | What it gives | Confidence |
|---|---|---|
| [MS-01-140 rev AJ](https://www.swagelok.com/downloads/webcatalogs/en/ms-01-140.pdf), Gaugeable Tube Fittings | Tables: A, Ax, D, E, F per fitting (p. 14 union, p. 16 bulkhead union, p. 17 male connector, p. 33 union elbow, p. 40 union tee, p. 46 union cross); nut G and L (p. 57); ferrule part numbers (p. 58); installation, 1-1/4 turns (p. 70). **The cutaways are vector art** (p. 17: 742 paths, no raster), so the nut, both ferrules, camming mouth, tube stop and threads come out as exact polygons | tables: exact; art: see calibration |
| [MS-13-151 rev P](https://www.swagelok.com/downloads/webcatalogs/en/ms-13-151.pdf), Installer's Pocket Guide | Real side-view product photos (p. 40 union, p. 44 bulkhead unions, p. 45 male connector): reference views for the silhouette check (kept in `/tmp`) | photos: real parts |
| [MS-01-176 rev N](https://www.swagelok.com/downloads/webcatalogs/en/ms-01-176.pdf), Check Valves | C and CH series dimensions and art | exact |
| [MS-01-92 rev N](https://www.swagelok.com/downloads/webcatalogs/en/ms-01-92.pdf), Filters | FW series dimensions and art | exact |
| [MS-01-165 rev P](https://www.swagelok.com/downloads/webcatalogs/en/ms-01-165.pdf), DP Series Diaphragm Valves | DP dimensions, actuator, handle, switch option | exact |
| [MS-01-142 rev P](https://www.swagelok.com/downloads/webcatalogs/en/ms-01-142.pdf), Metering Valves | S series dimensions | exact |
| [MS-01-107 rev W](https://www.swagelok.com/downloads/webcatalogs/en/ms-01-107.pdf), [MS-01-179 rev M](https://www.swagelok.com/downloads/webcatalogs/en/ms-01-179.pdf) | Straight length before a bend; bender radius | exact |
| ASME B1.1 (7/16-20 UNF), ASME B1.20.1 (1/8-27 NPT) | Thread forms | standard |

## Drawing calibration (the catalog art as an orthographic camera)

A vector cutaway is an orthographic projection, so its "intrinsics" are a scale per axis. For the
1/4 in. joint (MS-01-140 p. 17; the same art is pasted into pp. 14, 16, 33, 40), fitting the scale
by least squares to the table and standard dimensions gives:

| Axis | Scale (pt/mm) | Fitted to | Residuals (mm) |
|---|---|---|---|
| Axial | 2.3974 | D 0.60 in., nut L 0.50 in. | +0.023, -0.028 |
| Radial | 2.2804 | nut across corners (9/16 in. hex), tube OD 1/4 in., 7/16-20 major diameter | +0.021, -0.101, +0.026 |

The art is 5.1 % longer axially than radially (an aspect ratio, like a non-square pixel). An isotropic
scale misses the tube OD by 6 % and the thread by 5 %, so the two-scale model is the one used. Its
check: the 20 TPI thread pitch, which isn't in the fit, comes out at 1.26 mm against 1.27 mm.
The fitting bodies (tee, elbow, bulkhead) are drawn at 2.32 to 2.34 pt/mm against their own A or Ax,
2.7 % smaller than the joint art, so body features taken from the art carry about 0.5 mm of uncertainty.
Table dimensions are always matched exactly; the art only places what the tables don't dimension.
