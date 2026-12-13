# The coupled-cht sweep on BYU's supercomputer (ORC)

The runner (2 physical cores) can afford one coarse 3D case at a time and a short two-way heat-up. Mesh
convergence, finer radiation, the 64-run sweep and the full-length coupled heat-up go to ORC as ready-to-run Slurm
jobs. Nothing here has run on ORC yet. Sterling can start an ORC session from this PR's thread (the ORC handle,
named in words in CLAUDE.md), and [`BRIEF.md`](BRIEF.md) is the brief to give it.

## What each list answers

| List | Cases | Question | Restarts from |
|---|---|---|---|
| `base` | 2: BYU A (500 H2 + 700 C2H4 sccm, 950 °C, bare 20 mm coupon) and run 1's H2/Ar 60/40 at 1200 sccm with a forest, coarse mesh | the reference fields every other list restarts from; they repeat the runner's two cases on ORC's hardware | uniform 295 K |
| `mesh` | the same two recipes on the medium (731k cells) and fine (about 2.1M) meshes | does the coupon's temperature range and uniform zone change by more than 2 K and 1 mm from coarse to fine? If yes, the sweep moves to medium. On the runner, medium moved the range by 3.0 K and the ±5 K square by 2 mm, but its mesh has 122 runaway cells beside two stage posts to fix first ([`BRIEF.md`](BRIEF.md) step 6) | uniform 295 K |
| `rays` | BYU A at coarse with 48 and 96 fvDOM directions instead of 24 | does the viewport glass reach run 1's 80 to 90 °C with more directions? (It reads 58 °C with 24; run 1's exact view factors give 90.) | `base_byua` |
| `sweep` | the 64-run scrambled Sobol design in [`../doe/orc_design.csv`](../doe/orc_design.csv): heater set point 850 to 950 °C, total flow 600 to 1200 sccm, C2H4 20 to 58 %, He 0 to 30 %, Ar share of the diluent 0 to 50 %, water 0 to 500 ppm, inlet gas 315 to 1000 K (preheater off to on) | the response surfaces: coupon uniformity and uniform zone, residence time, carbon species at the catalyst, heater power, glass and seal temperatures | `base_byua` (fields and split mesh) |
| `coupons` | 20 cases: coupon side 10, 12, 15, 18 and 20 mm × quartz or SiC carrier × the 1 in. button as drawn or a 2 in. button with a 36.6 mm heated field; BYU A at 950 °C, from a uniform start, each geometry meshing itself once | the uniform zone against coupon size, carrier and heater, for the substrate run's coupon format (DEC-201) | none |
| `coupled` | the two-way preCICE heat-up from cold to 1800 s with 10 s windows, medium solid mesh, 4000 rays per face for the view factors | the full transient: coupon, glass and seal temperatures over the heat-up, and the stress at the hottest moment, both ways | `base_h2ar60`'s gas mesh |

## Sizing

Measured on the runner (AMD EPYC, 4 threads on 2 cores): the coarse BYU A case took 861 s for 3000 iterations on
4 ranks, about 1 thread-hour. ORC's cores are at least as fast per core, so the table uses runner thread-hours as
core-hours; the Slurm limits are about four times the estimate.

| List | Cases | Iterations | Core-hours per case | Core-hours | Cores per task | Slurm limit | Memory |
|---|---|---|---|---|---|---|---|
| base | 2 | 3000 | 1 | 2 | 8 | 4 h | 16 GB |
| mesh, medium | 2 | 4000 | 3 | 6 | 8 | 24 h | 48 GB |
| mesh, fine | 2 | 6000 | 12 | 24 | 8 | 24 h | 48 GB |
| rays | 2 | 1500 | 1 to 2 | 3 | 8 | 4 h | 16 GB |
| sweep | 64 | 5000 | 1.6 | 102 | 8 | 3 h | 16 GB |
| coupons | 20 | 3000 | 1 | 20 | 8 | 6 h | 16 GB |
| coupled | 1 | 180 windows, up to 8 iterations each | about 40 | 40 | 8 | 24 h | 24 GB |
| **total** | **93** | | | **about 200 (about 400 allocated)** | | | |

With the array tasks running side by side, the campaign takes about 4 to 6 hours of wall time once it starts,
set by the fine mesh and the coupled run.

## Data kept, and its size

Each case keeps its split mesh (`constant/*/polyMesh`), the starting and final fields (all regions, including the
radiation intensities), every log, `postProcessing/` (probes, residuals, wall heat), the dictionaries, the spec, and
the post-processing outputs (`post.json`, the coupon field `*_coupon.npz`, the uniform-zone table, the chemistry
JSON). Intermediate time folders and the decomposed `processor*` copies are deleted and listed under `dropped` in
each `PROVENANCE.json`. A coarse case is about 125 MB raw and 47 MB compressed (measured on the runner), so the
campaign is about 4 GB compressed: one Zenodo dataset record (CLAUDE.md, "Where data goes, by size"), with the
summary tables and figures in the repo.

## Files

| File | What it does |
|---|---|
| [`setup.sh`](setup.sh) | run 11's provenance and pack tools; the Python environment (numpy, scipy, gmsh, cantera, trimesh, embreex); the solver image; the coarse meshes; the case lists |
| [`cht.def`](cht.def) | the Apptainer image: the same OpenFOAM v2412, preCICE 3.5.0, adapters and OpenBLAS as [`../docker/Dockerfile`](../docker/Dockerfile) |
| [`specs.py`](specs.py) | writes `specs/{base,mesh,rays,sweep}.jsonl`, one case spec per line |
| [`case.sbatch`](case.sbatch) | one steady CHT case per array task, then `post.py` and `chem/loop.py`, with `PROVENANCE.json` |
| [`coupled.sbatch`](coupled.sbatch) | the two-way heat-up |
| [`submit.sh`](submit.sh) | submits the lists, the restarts waiting on `base` (`afterok`); records `jobs.csv` |
| [`pack.sh`](pack.sh) | scrubbed per-job bundles and `MANIFEST.csv`, with run 11's `pack.py` |
| [`get_tools.sh`](get_tools.sh) | extracts run 11's `provenance.py`, `pack.py` and `request_upload.py` at a pinned commit into `run11/` (gitignored), unchanged |
| [`lib.sh`](lib.sh) | paths, the environment lock and the provenance calls |

## The solver image

Docker isn't on ORC's nodes. Two ways in, in order:

1. `apptainer build --fakeroot cht.sif cht.def` on ORC, if unprivileged builds are allowed (setup.sh tries this).
2. If not: on the runner, `docker build -t cnt-cht:2412-ob simulation/coupled-cht/docker`, then
   `docker save cnt-cht:2412-ob | zstd -T0 -10 > cnt-cht.tar.zst` (about 1.3 GB), copy it with
   `scp cnt-cht.tar.zst orc:cnt_hpc/shared/` over the session's connection, and rerun setup.sh, which converts it
   with `apptainer build cht.sif docker-archive://...` (no root needed).

Check `module avail openfoam` first (CLAUDE.md): an ESI OpenFOAM v2306 or newer module would run the steady cases
without the image, but the coupled run needs preCICE and both adapters, so the image is the simpler path.

## Bring back

After `pack.sh`, the runner fetches over the session's `ssh orc` connection with run 11's `pack.py fetch`
(bundle by bundle, as the runner's disk allows): sha256 checks, the small files into
`orc/results/<campaign>/`, the age-encrypted Actions artifacts, and the plain Box and OneDrive copies. Then
`orc-data.yml` makes the Zenodo record. Every bundle is scanned for the ORC username, home paths, the numeric user id
and full hostnames before it leaves ORC and again on the runner.
