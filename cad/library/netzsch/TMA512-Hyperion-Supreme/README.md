# NETZSCH TMA 512 Hyperion Supreme (BOM M92): sources only

Not modeled yet. NETZSCH publishes no external dimensions, CAD or dimensioned drawing for the
TMA 512 Hyperion (its brochure and one-page technical specifications were checked on 2026-12-10), so
a model scaled from photos would have no absolute size. [`part.yaml`](part.yaml) records what NETZSCH's
documents do say, with page numbers: a top-loading design with a motorized double furnace hoist,
0.001 to 4 N, 3-point bending on 24 x 5 mm specimens with 5, 10 or 20 mm free length, and hydrogen up
to 100 % with the SiC furnace and the H2Secure box. It also lists what would unblock a reconstruction
(an installation sheet with dimensions and hoist travel) and the automation notes for the integration
pass. The DMA option (M91) is reconstructed in [`../../ta-instruments/DMA850`](../../ta-instruments/DMA850/README.md).
