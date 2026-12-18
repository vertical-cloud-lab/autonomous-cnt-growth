# Thin-film physics behind the metrology comparison (SIMULATED)

Written by `thin_film_optics.py`; bulk optical constants, so treat every number as a scale, not a spec. Assumed noise per wavelength: Delta 0.02 deg, Psi 0.01 deg.

## Ellipsometry

| Instrument | AOI | Al2O3, Fe (nm) | Fe state | dDelta/dFe (deg/nm) | sigma Fe alone (nm) | sigma Fe, Al2O3 fitted too (nm) | correlation | bias if Fe3O4 assumed (nm) | sigma Al2O3 alone (nm) |
|---|---|---|---|---|---|---|---|---|---|
| FS-1, 4 wavelengths | 65 | 10, 0.5 | oxidized in air (Fe2O3) | 2.78 | 0.0038 | 0.011 | -0.942 | -0.207 | 0.0051 |
| FS-1, 4 wavelengths | 65 | 10, 0.5 | metal in vacuum | 1.00 | 0.0044 | 0.005 | -0.416 | n/a | 0.0055 |
| FS-1, 4 wavelengths | 65 | 10, 1.0 | oxidized in air (Fe2O3) | 2.72 | 0.0038 | 0.011 | -0.941 | -0.418 | 0.0051 |
| FS-1, 4 wavelengths | 65 | 10, 1.0 | metal in vacuum | 0.98 | 0.0046 | 0.005 | -0.423 | n/a | 0.0059 |
| FS-1, 4 wavelengths | 65 | 10, 2.0 | oxidized in air (Fe2O3) | 2.68 | 0.0039 | 0.011 | -0.938 | -0.853 | 0.0050 |
| FS-1, 4 wavelengths | 65 | 10, 2.0 | metal in vacuum | 0.95 | 0.0050 | 0.006 | -0.436 | n/a | 0.0067 |
| FS-1, 4 wavelengths | 65 | 50, 4.0 | oxidized in air (Fe2O3) | 28.26 | 0.0004 | 0.001 | -0.811 | +4.927 | 0.0025 |
| FS-1, 4 wavelengths | 65 | 50, 4.0 | metal in vacuum | 4.11 | 0.0022 | 0.003 | +0.775 | n/a | 0.0071 |
| FS-1, 4 wavelengths | 70 | 10, 0.5 | oxidized in air (Fe2O3) | 4.82 | 0.0023 | 0.009 | -0.966 | -0.181 | 0.0034 |
| FS-1, 4 wavelengths | 70 | 10, 0.5 | metal in vacuum | 0.71 | 0.0039 | 0.004 | -0.194 | n/a | 0.0037 |
| FS-1, 4 wavelengths | 70 | 10, 1.0 | oxidized in air (Fe2O3) | 4.87 | 0.0023 | 0.009 | -0.966 | -0.362 | 0.0034 |
| FS-1, 4 wavelengths | 70 | 10, 1.0 | metal in vacuum | 0.74 | 0.0041 | 0.004 | -0.234 | n/a | 0.0040 |
| FS-1, 4 wavelengths | 70 | 10, 2.0 | oxidized in air (Fe2O3) | 4.99 | 0.0023 | 0.009 | -0.966 | -0.721 | 0.0033 |
| FS-1, 4 wavelengths | 70 | 10, 2.0 | metal in vacuum | 0.79 | 0.0044 | 0.005 | -0.298 | n/a | 0.0047 |
| FS-1, 4 wavelengths | 70 | 50, 4.0 | oxidized in air (Fe2O3) | 20.70 | 0.0005 | 0.001 | -0.767 | +4.987 | 0.0036 |
| FS-1, 4 wavelengths | 70 | 50, 4.0 | metal in vacuum | 3.16 | 0.0024 | 0.004 | +0.755 | n/a | 0.0072 |
| spectroscopic 400-1000 nm | 65 | 10, 0.5 | oxidized in air (Fe2O3) | 4.33 | 0.0010 | 0.004 | -0.958 | -0.168 | 0.0015 |
| spectroscopic 400-1000 nm | 65 | 10, 0.5 | metal in vacuum | 1.72 | 0.0010 | 0.001 | -0.476 | n/a | 0.0016 |
| spectroscopic 400-1000 nm | 65 | 10, 1.0 | oxidized in air (Fe2O3) | 4.20 | 0.0010 | 0.004 | -0.957 | -0.339 | 0.0015 |
| spectroscopic 400-1000 nm | 65 | 10, 1.0 | metal in vacuum | 1.65 | 0.0011 | 0.001 | -0.475 | n/a | 0.0017 |
| spectroscopic 400-1000 nm | 65 | 10, 2.0 | oxidized in air (Fe2O3) | 3.94 | 0.0010 | 0.003 | -0.955 | -0.693 | 0.0015 |
| spectroscopic 400-1000 nm | 65 | 10, 2.0 | metal in vacuum | 1.54 | 0.0012 | 0.001 | -0.474 | n/a | 0.0020 |
| spectroscopic 400-1000 nm | 65 | 50, 4.0 | oxidized in air (Fe2O3) | 28.44 | 0.0001 | 0.000 | -0.788 | +4.551 | 0.0009 |
| spectroscopic 400-1000 nm | 65 | 50, 4.0 | metal in vacuum | 4.12 | 0.0007 | 0.001 | +0.729 | n/a | 0.0022 |
| spectroscopic 400-1000 nm | 70 | 10, 0.5 | oxidized in air (Fe2O3) | 5.77 | 0.0006 | 0.003 | -0.977 | -0.139 | 0.0010 |
| spectroscopic 400-1000 nm | 70 | 10, 0.5 | metal in vacuum | 1.99 | 0.0009 | 0.001 | -0.285 | n/a | 0.0011 |
| spectroscopic 400-1000 nm | 70 | 10, 1.0 | oxidized in air (Fe2O3) | 5.56 | 0.0006 | 0.003 | -0.977 | -0.275 | 0.0010 |
| spectroscopic 400-1000 nm | 70 | 10, 1.0 | metal in vacuum | 1.92 | 0.0010 | 0.001 | -0.307 | n/a | 0.0011 |
| spectroscopic 400-1000 nm | 70 | 10, 2.0 | oxidized in air (Fe2O3) | 5.19 | 0.0006 | 0.003 | -0.975 | -0.541 | 0.0010 |
| spectroscopic 400-1000 nm | 70 | 10, 2.0 | metal in vacuum | 1.79 | 0.0011 | 0.001 | -0.343 | n/a | 0.0013 |
| spectroscopic 400-1000 nm | 70 | 50, 4.0 | oxidized in air (Fe2O3) | 20.74 | 0.0002 | 0.000 | -0.748 | +4.551 | 0.0012 |
| spectroscopic 400-1000 nm | 70 | 50, 4.0 | metal in vacuum | 3.16 | 0.0007 | 0.001 | +0.757 | n/a | 0.0021 |

## White-light interferometry across a bare / oxidized-Fe step (575 nm, normal incidence)

| Al2O3 (nm) | Fe (nm) | true step, Fe2O3 (nm) | phase-change error (nm) |
|---|---|---|---|
| 10 | 0.5 | 1.07 | 0.31 |
| 10 | 1.0 | 2.14 | 0.58 |
| 10 | 2.0 | 4.28 | 1.00 |
| 50 | 4.0 | 8.56 | 77.28 |

## Optical monitor in vacuum (633 nm, normal incidence)

| Fe (nm) | transmission change, glass witness | reflectance change, coupon |
|---|---|---|
| 0.5 | -6.8 % | +2.4 % |
| 1.0 | -12.9 % | +4.8 % |
| 2.0 | -23.5 % | +9.3 % |
| 4.0 | -39.7 % | +17.5 % |

## QCM (6 MHz, Sauerbrey)

81.5 Hz per ug/cm2: 1 nm of Fe (0.787 ug/cm2) shifts the crystal 64.2 Hz; 1 nm of Al2O3, 24.5 to 32.2 Hz.

## X-ray reflectivity (Cu K-alpha)

Fringe period in 2-theta: 1.0 nm: 8.83 deg; 2.0 nm: 4.41 deg; 10.0 nm: 0.88 deg; 50.0 nm: 0.18 deg.

Footprint along the beam: beam 0.05 mm at 0.2 deg: 14.3 mm; beam 0.05 mm at 0.5 deg: 5.7 mm; beam 0.05 mm at 1.0 deg: 2.9 mm; beam 0.1 mm at 0.2 deg: 28.6 mm; beam 0.1 mm at 0.5 deg: 11.5 mm; beam 0.1 mm at 1.0 deg: 5.7 mm.

## A gradient coupon (0.5 to 2 nm of Fe across 20 mm)

0.075 nm per mm. Inside a 1 mm wide ellipsometer spot: 0.075 nm with the gradient across the plane of incidence, 0.219 nm with it along the plane of incidence at 70 deg.
