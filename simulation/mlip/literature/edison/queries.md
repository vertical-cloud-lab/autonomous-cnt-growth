# Edison literature queries: run 11 (MLIPs)

Four Edison Scientific literature tasks for simulation run 11 (machine-learned interatomic potentials) of the autonomous
CNT forest growth instrument. Task ids are written to [`task-ids.json`](task-ids.json) at
submission; each task's answer and fetched artifacts go in its `<label>-<task id>/` folder.
Status and file list: [`README.md`](README.md).

| Field | Value |
|---|---|
| Date | 2026-12-11 |
| Job | `JobNames.LITERATURE` = `job-futurehouse-paperqa3` (PaperQA3 literature review) |
| Client | `edison-client` 0.19.0, Python 3.12.16 |
| Endpoint | `https://api.platform.edisonscientific.com` (the client's default PROD stage) |
| Script | [`edison_tasks.py`](edison_tasks.py): `submit`, then `wait` (which also fetches) |

The query texts below are verbatim. The same strings are in `QUERIES` in the script and in
each task's `task.json` (`query`).

## `mlip-cnt-growth`

> Which machine-learned interatomic potentials (MLIPs, for example DeePMD, GAP, MTP, ACE, NequIP or Allegro, MACE, Behler-Parrinello or other neural-network potentials) and machine-learning-accelerated molecular dynamics have been used to simulate carbon nanotube or graphene nucleation, growth, chirality selection and catalyst deactivation on Fe, Co or Ni catalyst particles (metallic or carbide)? For each study give: the training data (DFT or DFTB level, number and type of configurations, whether hydrogen or hydrocarbon precursors such as C2H4, C2H2 or CH4 were included), validation against DFT and against experiment (carbon solubility, carbon diffusion, carbide stability, melting of Fe-C clusters, cap nucleation, growth rate, chirality distribution), simulated system size and time span, compute cost (GPU-hours), and whether the model and data are openly available. Include Hedman et al. 2024 (DeepCNT-22, Nature Communications) and any later work, and give DOIs.

## `fe-c-h-dft`

> Give DFT reference values, with functional, supercell and DOI, for the Fe-C-H chemistry of carbon nanotube chemical vapor deposition from ethylene or acetylene on iron catalysts: (1) carbon adsorption energies on Fe(110), Fe(100), Fe(111) and Fe3C (cementite) surfaces, and carbon solution energies at octahedral interstitial sites in bcc and fcc Fe and in Fe3C; (2) dehydrogenation and C-C scission barriers (nudged elastic band) for C2H4, C2H2 and CH4 on Fe surfaces and Fe clusters; (3) the carbon migration barrier in bcc Fe (DFT and experiment, about 0.8 to 0.9 eV) and fcc Fe, and surface and subsurface carbon diffusion barriers; (4) melting points of Fe and Fe-C nanoparticles against size and carbon content (simulation and experiment); (5) formation and adhesion energies of graphene and carbon caps on Fe; and (6) public DFT datasets that cover this chemistry (for example Materials Project, OMat24, Alexandria, OC20 and OC22, the DeepCNT-22 dataset, Fe-C or Fe-H GAP training sets).

## `foundation-potentials`

> How accurately do universal or foundation machine-learned interatomic potentials (MACE-MP-0, MACE-MPA-0, MACE-OMAT-0, fairchem UMA and eSEN, MatterSim, SevenNet, ORB v2 and v3, CHGNet, M3GNet, GRACE, PET-MAD, DPA-2 and DPA-3) reproduce DFT for: (a) surface adsorption energies and reaction barriers in heterogeneous catalysis (OC20-type benchmarks, nudged elastic band barriers, CatBench); (b) interstitial diffusion and point defects in metals, such as carbon and hydrogen in iron; (c) melting and liquid metals; and (d) carbon allotropes (graphene, nanotubes, amorphous carbon) and carbon on metal surfaces? Which benchmarks quantify these errors (Matbench Discovery, MLIP Arena, OC20, phonon and diffusion benchmarks), what systematic errors are known (potential-energy-surface softening, underestimated barriers), and which fine-tuning strategies on small DFT sets (tens to a few thousand structures) fixed them? Give numbers and DOIs.

## `deactivation`

> What do atomistic simulations and in-situ experiments say about why iron catalyst particles stop growing carbon nanotubes in thermal CVD at 650 to 900 C (ethylene or acetylene, with hydrogen and sometimes water): carbon encapsulation by amorphous or graphitic carbon, Ostwald ripening, subsurface diffusion into the alumina support, Fe3C formation versus metallic Fe as the active phase (environmental TEM studies such as Hofmann, Sharma, Yoshida, Wirth), the effect of H2 and water, and whether carbon supply or carbon diffusion (surface or bulk) limits the rate? Which simulations predicted measurable signatures in the shape of the forest height-versus-time curve, the mass gain, or the Raman D/G ratio during or after growth, and how were those tested? Give DOIs.
