# Stano et al. 2014 alumina ALD into 1.5 mm CNT arrays, against the model's transport

Published: Stano 2015 dissertation Ch. 4 (= Stano et al. 2014, DOI 10.1021/am505107s), rows PI-054 to PI-065 of `literature/pi/extract-pi.csv`. Simulation: `cvi_model.d_eff` for TMA in a forest of 43 nm tubes at 100 nm spacing, 100 C, 1 Torr; a saturating precursor advancing as a sharp front.

## Forest

- Porosity 0.846, S_v 1.32e+07 1/m, pore diameter 4 eps/S_v = 256 nm. N2 mean free path at 1 Torr 60 µm, Knudsen number 235: Knudsen diffusion only.
- Outer wall area 44 to 47 m2/g (inner diameter 0 to 10 nm) against BET 40 m2/g: the stated geometry is consistent.
- D_eff of TMA: 3.9e-05 m2/s at tortuosity 0.54, 2.1e-05 m2/s at tortuosity 1, 4.8e-06 m2/s at tortuosity 4.4.

## Check against Gordon et al. 2003

For one straight pore of 256 nm and 1.5 mm (aspect ratio 5,850), the sharp front needs 95.9 Torr s at 4 sites per nm2; Gordon's leading term gives the same (ratio 1.000000), and his full expression is 1.00054 times that. The forest needs 1.12 times the single pore at tortuosity 1 (tortuosity over the percolation factor).

## Exposure to coat the array

| tortuosity | sites per nm2 per cycle | one face, 1.5 mm (Torr s) | two faces, 0.75 mm each (Torr s) |
|---|---|---|---|
| 0.54 | 2 | 29 | 7 |
| 0.54 | 4 | 58 | 15 |
| 0.54 | 6 | 87 | 22 |
| 1 | 2 | 54 | 13 |
| 1 | 4 | 108 | 27 |
| 1 | 6 | 162 | 40 |
| 4.4 | 2 | 237 | 59 |
| 4.4 | 4 | 474 | 119 |
| 4.4 | 6 | 711 | 178 |

The nominal dose is a 0.2 s pulse at 0.1 to 1 Torr of TMA (0.02 to 0.2 Torr s). Depth it reaches from one face:

| tortuosity | sites per nm2 | depth at 0.02 Torr s (µm) | depth at 0.2 Torr s (µm) |
|---|---|---|---|
| 0.54 | 2 | 39 | 124 |
| 0.54 | 4 | 28 | 88 |
| 0.54 | 6 | 23 | 72 |
| 1 | 2 | 29 | 91 |
| 1 | 4 | 20 | 65 |
| 1 | 6 | 17 | 53 |
| 4.4 | 2 | 14 | 44 |
| 4.4 | 4 | 10 | 31 |
| 4.4 | 6 | 8 | 25 |

## Uptake after 100 cycles

Measured: 0.31 g alumina per g of array (24.1 wt% residue less the 0.52 wt% catalyst). A full conformal coat would give:

| sites per nm2 | growth (Å per cycle) | inner diameter (nm) | full coat (g/g) | coated fraction | implied one-face depth (µm) |
|---|---|---|---|---|---|
| 2 | 0.56 | 0 | 0.85 | 0.37 | 549 |
| 2 | 0.56 | 10 | 0.90 | 0.35 | 520 |
| 4 | 1.13 | 0 | 1.89 | 0.16 | 246 |
| 4 | 1.13 | 10 | 2.00 | 0.16 | 233 |
| 6 | 1.69 | 0 | 3.14 | 0.10 | 149 |
| 6 | 1.69 | 10 | 3.32 | 0.09 | 141 |

## Reading

- One face open (array on its substrate): the nominal dose reaches 8 to 124 µm of the 1.5 mm, so the deposit is top-heavy, as Stano found. Both faces open: the same from each face, so a two-sided profile with a depleted middle, as found.
- Diffusion alone cannot coat the freed array uniformly: from two faces it needs at least 7 Torr s, 36 times the largest nominal dose. Stano's uniform coat with the freed array turned parallel to the flow therefore points to gas flowing through the array, which this model does not include.
- The measured uptake implies a one-face depth of 141 to 549 µm if the coat is conformal where it reaches, deeper than the nominal dose gives. Either the TMA lingered after the 0.2 s pulse (a longer effective exposure), or fewer sites react per cycle on CNT walls than on oxide.
- So the data agree with the model's transport in kind and in order of magnitude, but cannot fit a tortuosity: the TMA partial pressure, the exposure and a depth profile in numbers are not reported (the journal's supporting information, with its Knudsen analysis, was behind a captcha).

Run time under a second. Command: `python stano_check.py`.
