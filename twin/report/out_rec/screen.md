| Rule | Seed 0: recommended / best tested | Seed 1: recommended / best tested | Seed 2: recommended / best tested | Seed 3: recommended / best tested | Mean recommended | Paired change, points (seeds better / worse) | Confirmation runs, median of about 3,000 |
|---|---|---|---|---|---|---|---|
| the fix as kept (rerun on this runner) (`s30_sweep_rp`) | 88.5 / 89.5 % | 87.4 / 90.5 % | 87.0 / 90.5 % | 88.7 / 95.2 % | 87.9 % |  | 0 |
| top-two, pooled noise (`rp_c8_top2`) | 92.6 / 97.3 % | 87.7 / 93.4 % | 88.7 / 89.1 % | 88.5 / 92.8 % | 89.4 % | +1.5 (3 / 1) | 331 |
| knowledge gradient, pooled noise (`rp_c8_kg`) | 95.2 / 97.7 % | 86.6 / 93.2 % | 86.5 / 93.4 % | 89.1 / 95.6 % | 89.4 % | +1.5 (2 / 2) | 331 |
| top-two, the model's noise (`rp_c8m_top2`) | 93.3 / 98.4 % | 89.2 / 93.6 % | 85.3 / 89.3 % | 87.6 / 90.6 % | 88.9 % | +1.0 (2 / 2) | 331 |
| top-two, the model's noise, 16 recipes in the pool (`rp_c8m16_top2`) | 97.0 / 97.3 % | 85.4 / 90.4 % | 80.5 / 91.7 % | 86.1 / 95.4 % | 87.3 % | -0.6 (1 / 3) | 331 |
| top-two, the model's noise, plus the 2 tallest new sweep readings (`rp_c8mw_top2`) | 85.3 / 97.2 % | 86.1 / 89.1 % | 87.3 / 89.2 % | 86.9 / 93.6 % | 86.4 % | -1.5 (1 / 3) | 331 |
