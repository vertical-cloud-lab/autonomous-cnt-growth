# What one infiltration's mass record identifies (simulation)

Cramer-Rao standard errors at the central inputs, 900 C cold-wall cell, REQ-312 recipe, 1 cm2 chip, one balance sample per 10 s from the start to 15 min after the seal; offset and drift fitted per run. ln quantities: the SE is a relative error (0.1 = 10 %).

Nominal runs: cold-wall, preheater off|300um: seal 20 min, 49.5 mg; cold-wall, preheater off|1000um: seal 31 min, 154.7 mg; cold-wall, preheater on|300um: seal 15 min, 41.8 mg; cold-wall, preheater on|1000um: seal 22 min, 131.1 mg.

## cold-wall, preheater off

| design | sigma (ug per 10 s) | SE ln_k_C2H4 | SE ln_tau | SE eps_p | SE alpha | corr(ln_tau, eps_p) | corr(ln_tau, alpha) |
|---|---|---|---|---|---|---|---|
| one forest, 300 um | 3.2 | 6.24e-05 | 0.00352 | 4.1e-05 | 0.00201 | +0.191 | -0.956 |
| one forest, 300 um | 10 | 0.000195 | 0.011 | 0.000128 | 0.00627 | +0.191 | -0.956 |
| one forest, 300 um | 100 | 0.00195 | 0.11 | 0.00128 | 0.0627 | +0.191 | -0.956 |
| one forest, 300 um, eps_p and alpha known | 3.2 | 1.91e-05 | 0.00101 | fixed | fixed | +nan | +nan |
| one forest, 300 um, eps_p and alpha known | 10 | 5.98e-05 | 0.00317 | fixed | fixed | +nan | +nan |
| one forest, 300 um, eps_p and alpha known | 100 | 0.000598 | 0.0317 | fixed | fixed | +nan | +nan |
| two forests, 300 and 1000 um | 3.2 | 2.29e-05 | 0.000213 | 1.64e-05 | 0.000194 | -0.107 | -0.899 |
| two forests, 300 and 1000 um | 10 | 7.15e-05 | 0.000666 | 5.11e-05 | 0.000607 | -0.107 | -0.899 |
| two forests, 300 and 1000 um | 100 | 0.000715 | 0.00666 | 0.000511 | 0.00607 | -0.107 | -0.899 |
| one forest, 1000 um | 3.2 | 3.27e-05 | 0.000306 | 1.82e-05 | 0.000274 | -0.131 | -0.948 |
| one forest, 1000 um | 10 | 0.000102 | 0.000955 | 5.68e-05 | 0.000856 | -0.131 | -0.948 |
| one forest, 1000 um | 100 | 0.00102 | 0.00955 | 0.000568 | 0.00856 | -0.131 | -0.948 |
| two forests, deposit density, forest conductivity and boundary layer also free | 3.2 | 4.49e-05 | 0.000677 | 1.95e-05 | 0.000528 | +0.028 | -0.793 |
| two forests, deposit density, forest conductivity and boundary layer also free | 10 | 0.00014 | 0.00212 | 6.08e-05 | 0.00165 | +0.028 | -0.793 |
| two forests, deposit density, forest conductivity and boundary layer also free | 100 | 0.0014 | 0.0212 | 0.000608 | 0.0165 | +0.028 | -0.793 |

## cold-wall, preheater on

| design | sigma (ug per 10 s) | SE ln_k_C2H4 | SE ln_tau | SE eps_p | SE alpha | SE ln_xM | SE ln_gamma | corr(ln_tau, eps_p) | corr(ln_tau, alpha) |
|---|---|---|---|---|---|---|---|---|---|
| one forest, 300 um | 3.2 | 0.000963 | 0.0617 | 0.0544 | 0.0574 | 0.439 | 0.29 | +0.974 | -0.996 |
| one forest, 300 um | 10 | 0.00301 | 0.193 | 0.17 | 0.18 | 1.37 | 0.907 | +0.974 | -0.996 |
| one forest, 300 um | 100 | 0.0301 | 1.93 | 1.7 | 1.8 | 13.7 | 9.07 | +0.974 | -0.996 |
| one forest, 300 um, eps_p and alpha known | 3.2 | 0.00022 | 0.00404 | fixed | fixed | 0.0175 | 0.0362 | +nan | +nan |
| one forest, 300 um, eps_p and alpha known | 10 | 0.000688 | 0.0126 | fixed | fixed | 0.0546 | 0.113 | +nan | +nan |
| one forest, 300 um, eps_p and alpha known | 100 | 0.00688 | 0.126 | fixed | fixed | 0.546 | 1.13 | +nan | +nan |
| two forests, 300 and 1000 um | 3.2 | 3.5e-05 | 0.000454 | 0.000136 | 0.000553 | 0.000594 | 0.00172 | -0.147 | -0.932 |
| two forests, 300 and 1000 um | 10 | 0.000109 | 0.00142 | 0.000425 | 0.00173 | 0.00186 | 0.00537 | -0.147 | -0.932 |
| two forests, 300 and 1000 um | 100 | 0.00109 | 0.0142 | 0.00425 | 0.0173 | 0.0186 | 0.0537 | -0.147 | -0.932 |
| one forest, 1000 um | 3.2 | 0.000121 | 0.000812 | 0.00317 | 0.00305 | 0.000689 | 0.0249 | +0.562 | -0.755 |
| one forest, 1000 um | 10 | 0.000379 | 0.00254 | 0.00992 | 0.00953 | 0.00215 | 0.0779 | +0.562 | -0.755 |
| one forest, 1000 um | 100 | 0.00379 | 0.0254 | 0.0992 | 0.0953 | 0.0215 | 0.779 | +0.562 | -0.755 |
| two forests, deposit density, forest conductivity and boundary layer also free | 3.2 | 9.69e-05 | 0.000888 | 0.000429 | 0.0012 | 0.00116 | 0.00336 | +0.498 | -0.802 |
| two forests, deposit density, forest conductivity and boundary layer also free | 10 | 0.000303 | 0.00278 | 0.00134 | 0.00377 | 0.00363 | 0.0105 | +0.498 | -0.802 |
| two forests, deposit density, forest conductivity and boundary layer also free | 100 | 0.00303 | 0.0278 | 0.0134 | 0.0377 | 0.0363 | 0.105 | +0.498 | -0.802 |

Run time 11.8 s. Command: `python balance_inference.py`.
