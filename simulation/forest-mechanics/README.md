# Forest mechanics FEA (simulation wave, run 6)

Homogenized finite-element model of a CNT forest: transversely isotropic (axis = tube axis), zero
Poisson ratios, density-graded, with an elastic-viscoplastic, plastically compressible network (peak,
softening, rehardening, fold initiation versus propagation) in parallel with an elastic network that
stiffens on densification. Calibrated to published compression of four forest classes, checked blind
against a published flat-punch test, and used to size the load cells, stages and frame of the
mechanical module (`design/mechanical/`) and to predict foil bending and cool-down curl.

Every number here is a **simulation**. None is validated against this instrument's own measurements
yet (POC-501 and POC-503 are the planned checks).

## Questions and answers

| Question (requirement) | Answer (simulation) | Where |
|---|---|---|
| Forces for the REQ-504 tips on as-grown forests (REQ-501, REQ-505) | Buckling onset: 1.1 mN (0.1 mm punch, soft forest) to 12 N (2 mm punch, dense forest). At 30 % depth, up to 23 N. A 1.5 mm pillar of a dense forest needs 37 to 70 N at 80 % strain | [`out/sizing/tables.md`](out/sizing/tables.md) |
| Does the 1 N cell (GSO-100) suffice? | For onset with punches up to 1 mm on soft and LPCVD forests and up to 0.5 mm on floating-catalyst forests, at 20x noise or more (0.1 mm punch on the softest class: 22 to 50x) | same |
| Does the 10 N cell (GSO-1K) suffice? | Not for a 2 mm punch on dense forests (5 to 23 N), nor for 80 % strain on dense pillars wider than about 0.6 mm | same |
| In situ at growth temperature (REQ-501) | With modulus and buckling stress at 0.23 to 0.30 of room temperature at 750 C (Bhowmick 2018 via Run 10: dense interconnected pillars in vacuum, a trend only), punches of 0.25 mm or more keep the onset of soft and LPCVD forests at 20x the 1 N cell's noise (1.6 to 13 mN); 0.1 mm still works on floating-catalyst forests | [`out/sizing/tables.md`](out/sizing/tables.md) |
| Contact stiffness range the frame must handle | 280 N/m (0.1 mm punch, 3 mm forest) to 2.3 MN/m (2 mm punch, 0.05 mm forest), as-grown | [`out/sizing/sizing.json`](out/sizing/sizing.json) |
| Can the load train follow the post-peak drop? | Not on soft forests with large punches on thin forests: a 2 mm punch on a 0.2 mm class S forest unloads at 280 kN/m, stiffer than either cell (assumed 7 to 200 kN/m), so the drop appears as a displacement burst. A 0.5 mm punch on a 1 mm forest (3.5 kN/m) can be followed | same |
| Small-amplitude oscillation (REQ-506) | 0.1 um gives 0.7 to 6.5 mN (14 to 130x the 1 N cell noise), 15 um gives 0.1 to 1 N. The load train's resonance with the 1 N cell is about 40 to 160 Hz (assumed cell stiffness and moving mass), inside the 0.1 to 100 Hz band | same |
| How much does a forest add to a foil in four-point bending (REQ-507, SQ-55) | As-grown, 25 um foil: 0 to 68 % for 0.1 to 1 mm forests with in-plane modulus 0.01 to 10 MPa. The composite-beam formula overestimates this by 1.1 to 3.2x (1.6 to 3.2x for forests 0.5 mm and taller) because the forest shears. Infiltrated: +14 to +138 %, but saturating when only the load points are read (4 and 16 GPa on a 0.5 mm layer differ by under 2 % in stiffness) | [`out/bending/`](out/bending/) |
| Cool-down of an infiltrated patch on foil (900 to 20 C) | Mismatch strain 1.4 %; curvature radius 4 to 34 mm (elastic estimate; the foil yields first), so a 15 mm strip rises 0.8 to 7 mm | [`out/bending/bending.json`](out/bending/bending.json) |
| Where does a forest start to buckle | At the low-density base under uniform compression (front spreads upward), and just under the punch face under a punch on a thick forest, with rim shear at d/2a = 0.14 to 0.27 | [`figures/`](figures/) |

## Calibration (four classes)

Fast 1-D chain of folds (one element per fold, same material routine as the 2-D code), least squares
on the published points ([`cases/calibrate.py`](cases/calibrate.py), [`figures/calibration.png`](figures/calibration.png)):

| Class | Source | Fit (model against published) |
|---|---|---|
| S, soft fixed-catalyst, 0.11 g/cm3 | Hutchens 2011 thesis, 60 um pillars | peak 0.177 MPa (0.2); 0.093, 0.129, 0.246, 0.375 MPa at strain 0.05, 0.2, 0.45, 0.6 (0.1, 0.13, 0.27, 0.4); residual strain 0.799 after 0.84 (0.80); top-to-base density ratio 3.6 fitted (literature 1.8 to 4.4) |
| L, LPCVD | Lu et al. 2012, 215 um, uniaxial | 0.202, 0.377 MPa at 0.03, 0.06 (0.2, 0.38); peak 0.471 MPa (0.48); 74 % dissipated (70 to 80 %) |
| M, floating catalyst, 50 % H2, 0.125 g/cm3 | Raney 2012 thesis, Blesgen 2013 | 1.39, 1.94, 5.70 MPa at 0.15, 0.4, 0.8 (1.3 to 2.5, 1.9, 4.8 to 5.9); residual 0.100 (0.1); 1.05 MJ/m3 dissipated (1.08 +/- 0.44) |
| D, floating catalyst, 0 % H2, 0.23 g/cm3 | Raney 2012 thesis | 2.02, 10.8, 30.3 MPa at 0.1, 0.6, 0.8 (2, 10, 32.3 +/- 5.9); residual 0.087 (0.1); 3.61 MJ/m3 (4.73 +/- 1.45) |

Floating-catalyst forests recover about 90 % while dissipating about half the work; that needs the
plastic network to flow back easily on unloading (`r_ten`, tensile/compressive strength 0.04 in M and
D). Class S's folds have a softening well (Hutchens' hardening-softening-rehardening law), so a front
of collapsed folds spreads up from the low-density base as Hutchens saw in situ
([`figures/pillar_folds.png`](figures/pillar_folds.png)).

## Checks

| Check | Result |
|---|---|
| V1, V2 flat punch on a half-space (Sneddon) and on transversely isotropic solids (Delafargue and Ulm), in-house Q4 and CalculiX CAX8, Richardson-extrapolated | 0.9936 to 1.0007 of the closed form |
| V3 Hertz sphere (active-set contact) | 1.0015 to 1.0051 |
| V4 explicit against implicit; large-strain column at 50 % | 1.0007; 1.0003 to 1.006 |
| V5 punch on a layer (CalculiX, two meshes) | mesh change under 1 %; the Pasternak formula is off by 0.13 to 0.89x, so the FE table is used |
| V6 four-point bending of foil and bilayer; thermal curl (Timoshenko) | 1.0005, 0.9997; 0.9998 |
| C1 chain, elastic, quasi-static | 0.13 % from the exact answer |
| C2 chain against the 2-D pillar (class S, 20 folds) | 1.5 % RMS of the plateau |
| C3 loading time (transits) | class S stress at 30 % strain changes 1.2 % from 4000 to 8000 transits (runs use 4000); class M under 0.5 % at 2000 |
| C4 fold count (a physical length) | class S 15 and 30 folds within 0.2 % (plateau) and 5 % (peak); 60 and 120 folds fail near full compaction (inverted base fold); class M within 0.7 % for 50 to 200 |
| Blind: Lu 2012 flat punch (100 um on 215 um), class L fitted to Lu's uniaxial test only | mean pressure at d/2a = 0.10: 0.50 to 0.62 MPa for shear coupling 0.3 to 3x, mesh h/2, 2x loading time and a wider domain; published plateau 0.50 to 0.60. Constraint factor 1.3 to 1.4 (published 1.15) |
| Pathak 2013 cycles (Run 10's digitized SI Fig. S9): fitted to one load-unload of pillar S9d, predicting five cycles of pillar S9c | strain at zero force on unloading 0.21, 0.27, 0.28 against 0.17, 0.28, 0.30 for the cycles to 0.34, 0.53, 0.71; misses the first cycle (0.13 against 0.05) and the cycle past densification (0.28 against 0.67). S9c is 1.5x stronger than S9d; scaled by that, peak stresses are within 9 to 27 % and three of five loop areas within 12 %. The punch adheres (unloading reaches -0.07 MPa), which the model lacks. Cyclic recovery and damping are **not validated** |
| Poelma 2014 pillars (Run 10's digitized data) | peak stress 0.88 MPa +/- 4 % over 60 to 150 um diameters, force proportional to area^1.02: supports F = sigma A in the sizing; the same growth route (LPCVD) is 1.9x stronger than Lu's |

Files: [`validation/run_validation.py`](validation/run_validation.py) (V1 to V6,
[`out/validation/validation.json`](out/validation/validation.json)),
[`validation/chain_checks.py`](validation/chain_checks.py)
([`out/validation/chain_checks.json`](out/validation/chain_checks.json)),
[`cases/indent_lu2012.py`](cases/indent_lu2012.py)
([`out/indentation/lu2012.json`](out/indentation/lu2012.json)),
[`cases/poelma2014_check.py`](cases/poelma2014_check.py), [`cases/cyclic_pathak2013.py`](cases/cyclic_pathak2013.py) ([`figures/cyclic_pathak2013.png`](figures/cyclic_pathak2013.png)).

## Not modeled, or weak

- Shear and transverse moduli of a dry forest are not measured in any open source (Maschmann 2014 is
  closed); G = 0.1 E_z is used and varied 0.3 to 3x. Below about the punch pressure the forest kinks
  (a corotational shear instability), which is physical (rim shear) but stops the explicit run.
- The constraint factor is 20 % high against Lu 2012; forces under punches may be 20 % high.
- No viscoelasticity beyond a small overstress viscosity: small-amplitude loops dissipate almost
  nothing in the model, against tan delta 0.02 to 0.12 (Pathak 2012). Use the cyclic numbers for
  force ranges, not for damping.
- No temperature-dependent model. The in-situ sizing only scales modulus and buckling stress by 0.23
  to 0.30 at 750 C, read from Run 10's `forest_mechanics_temperature.csv` (Bhowmick 2018: dense,
  covalently interconnected pillars in vacuum, not a conventional forest), so it is a trend, not a
  property of these forests.
- Needle and wedge tips and square punches are not run (equal-area circle in the sizing).
- Load-cell stiffness is assumed (50 to 150 um full-scale deflection); the maker's web page does not
  give it. Edison refused the key at login (403) at 05:36 and again at 09:10 UTC; its queries are in
  [`literature/edison/`](literature/edison/).
- No adhesion between punch and forest: Pathak's pillars stick to the punch and are pulled back in
  tension on unloading. Recovery after densification is underpredicted.

## Rerun

From this folder, with Python 3.12 and the packages below (CalculiX `ccx` 2.21 from apt on the path):

```bash
python -m venv /tmp/fm && . /tmp/fm/bin/activate
PIP_TIMEOUT=600 PIP_RETRIES=2 pip install numpy==2.5.5 scipy==1.18.1 numba==0.68.1 matplotlib==3.11.2 pandas==3.1.2
export PYTHONPATH=.
python validation/run_validation.py        # V1-V6, 100 s
python cases/calibrate.py                  # four classes, about 25 min (S alone 15 min)
python validation/chain_checks.py          # C1-C4, 25 min
python cases/indent_lu2012.py              # blind check, 3 min
python cases/sizing.py                     # tables and figure, seconds
python cases/bending.py                    # CalculiX bending and curl, 1 min
python cases/poelma2014_check.py           # needs simulation/validation-data/ (Run 10)
python cases/cyclic_pathak2013.py          # needs simulation/validation-data/ (Run 10), 2 min
python cases/plot_calibration.py && python cases/visuals.py   # figures and the animation, 3 min
```

Versions used (2026-12-11, GitHub runner, 4 vCPU): Python 3.12.16, numpy 2.5.5, scipy 1.18.1, numba
0.68.1, matplotlib 3.11.2, pandas 3.1.2, gmsh 4.15.2, meshio 5.3.5, pyvista 0.49.3, CalculiX 2.21,
ffmpeg 8.0.1, edison-client 0.19.0. The animation (`build/animation/forest_mechanics.mp4`, not
committed) is on YouTube, unlisted: [LBn3Eg3URN0](https://www.youtube.com/watch?v=LBn3Eg3URN0).

## Layout

- `forestfe/`: `analytic.py` (closed forms), `mesh.py`, `linear.py` (implicit Q4), `ccx.py` (CalculiX
  input and output), `explicit.py` (2-D axisymmetric explicit dynamics, corotational, material
  routine), `chain1d.py` (fast fold chain), `column.py` (2-D pillar driver, loop metrics).
- `cases/`: calibration, blind check, sizing, bending, visuals. `validation/`: the checks.
- `literature/`: 135 calibration numbers with page references, 46 DOIs, review, sources and query logs.
- `out/`: numbers as text (JSON, CSV, Markdown); [`out/MANIFEST.md`](out/MANIFEST.md) lists what made each file.
- [`HANDOFF.md`](HANDOFF.md): changes proposed outside this folder. [`WORKLOG.md`](WORKLOG.md): this run's log.
