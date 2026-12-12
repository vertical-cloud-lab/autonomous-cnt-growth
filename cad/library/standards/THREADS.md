# Threads

By default a screw in the parts library has a plain shank at the major diameter and a nut a plain bore, which keeps
assemblies and renders light. `build(..., threads=True)` draws the real helical thread. Each part's
`vendor_cad.files[].build_kwargs` asks for the threaded variant, so `check_fidelity.py` compares thread with thread.
This note covers the 22 parts whose issue 48 exceptions were for threads.

## The builder

`threads.py` (this folder):

- `Form`: pitch, major diameter, crest and root flat widths, flank angle, external or internal; the depth and minor
  diameter follow. `iso_basic` and `unified_basic` give the ISO 68-1 / ASME B1.1 basic profile, `mcmaster_external`
  McMaster-Carr's CAD form (below), and `Form(...).with_depth()` any other maker's form.
- `tooth`: a trapezoid carried along a helix. Its faces are ruled surfaces between helical wires
  (`cq.Wire.makeHelix`), one set of four per turn, sewn into a closed solid with two flat end caps. A single face
  spanning many turns gives OCC a wrong volume and failed booleans; one face per turn fixes both.
- `external_cutter`: the groove, subtracted from the light model's shank. The crest stays the shank's own cylinder
  and a core cylinder trims the root, so both are true cylinders that the mating check finds; only the flanks are
  B-spline faces. An optional cone keeps the material inside it, which draws the run-out where the thread fades out
  under a head.
- `internal_cutter`: for a bore drawn at the minor diameter; the internal tooth, clipped to the major cylinder, is
  cut away.
- `mark_ring`: a small V ring where a thread starts (all that Lesker's files draw).
- `knurls.py`: straight V knurl on a socket head.
- `fit_thread.py`: the fitting tool. It reads the maker's file from the private vendor cache (on the runner only),
  samples its faces, unwraps each point to (axial position modulo the pitch, radius), and fits the radii, flank angles,
  flat widths and phase. It prints only the fitted parameters.

Phase is the axial position, modulo the pitch, of the middle of the crest flat where the thread crosses +X. A
right-hand thread advances one pitch per counterclockwise turn seen from +Z. Each part's `reconstruction:` entry for
its thread gives the form, hand, phase and run-out, where each came from, and a confidence.

## How each family was fitted

- **McMaster-Carr (18 parts).** McMaster's files use one form for every thread: 60 deg flanks, crest and root flats
  of P/8 each, depth 3H/4 (H = 0.866 P), crest on the nominal major diameter. The fits agree with it within 0.01 deg
  on the flank angle and 0.005 mm on the flats, with a flank RMS near 0.0005 mm. The nuts and the T-nut use the same
  form inside out (root flat on the major diameter). The phase is fitted per part. The run-out is a 45 deg cone under
  the head of the metric socket and button head screws and at the hex end of the leveling mount's stud, and a 25 deg
  cone on the inch socket head screws.
- **Inch socket head screws (92196A146, A148, A151, A198).** These files also draw the straight knurl on the head;
  without it the volume was off by 1.1 to 2.2 %, over the 0.5 % gate. `knurl=True` draws 45 straight V grooves whose
  angle, root diameter and angular phase were fitted to the files.
- **Locknut 93625A200.** McMaster's file draws this nut's thread left-handed (a mirrored model); the real nut is
  right-hand. The default stays right-hand and the check builds `thread_hand: "left"`, the CAD-true variant pattern of
  the library README.
- **Leveling mount 5537T983.** Only the stud is threaded; the jam nut's bore stays plain because the file draws it
  plain.
- **Thorlabs SS25S050.** 1/4-20 with 60 deg flanks and P/8 flats, but shallower than McMaster's form: depth 0.70 H,
  fitted.
- **Lesker HBS25028138 and HBS31224200.** Lesker's files draw no helix, only a small V ring where the bolt's thread
  starts. `thread_mark=True` draws that ring, and it is what the check builds. `threads=True` draws real threads on
  the bolts and nuts in the ASME B1.1 basic form; their phase is not fitted, since the files give none (confidence
  medium).
- **Swagelok SS-400-3: check unchanged.** The file draws the 7/16-20 body threads as plain cylinders with a lead-in
  chamfer and no thread form; by default ours draws 60 deg rings at the class 2A major diameter, from the shared
  `swagelok/_swagelok.py`. Any thread form, helical or not, differs from a plain cylinder by up to the thread's depth,
  so the "7/16-20 body threads" exception stays, and it is the honest one: the file leaves the thread out.
  `threads=True` (in the part's own `build.py`) carries the rings' profile along a right-hand helix on the body's three
  stubs and the three nuts, with the nut's ridges half a pitch from the body's crests at any nut position (no overlap
  finger-tight or made up). The phase is not fitted, since the file gives none: the rings' crest position where
  each port's helix crosses its local +X. The check still builds the rings (`nut: cad`). Its `part.yaml` is written by
  `swagelok/_write_yaml.py` from `_evidence.py`, so this option is recorded in `build.py`'s docstring, not in its
  `reconstruction:`.

## Before and after

`check_fidelity.py` on the 22 refs, 2026-12-12; before is commit d21dda8. Before, the surface maxima leave out the
excepted thread area, whose own largest difference is in the fourth column; after, the whole thread is in them.

| Part | Status before → after | Surface max, mating / elsewhere (mm), before → after | Before: max in the excepted area (mm) | Surface RMS (mm), before → after | Volume (%), before → after |
|---|---|---|---|---|---|
| mcmaster-carr/91292A113 | explained → pass | 0.002 / 0.008 → 0.002 / 0.118 | 0.409 | 0.140 → 0.006 | +11.23 → +0.06 |
| mcmaster-carr/91292A125 | explained → pass | 0.002 / 0.008 → 0.002 / 0.026 | 0.521 | 0.209 → 0.001 | +9.69 → +0.07 |
| mcmaster-carr/91292A126 | explained → explained | 0.002 / 0.008 → 0.002 / 0.026 (a) | 0.820 | 0.229 → 0.019 | +11.69 → +0.26 |
| mcmaster-carr/91292A127 | explained → pass | 0.002 / 0.008 → 0.002 / 0.076 | 0.531 | 0.231 → 0.005 | +11.98 → -0.14 |
| mcmaster-carr/91292A128 | explained → pass | 0.002 / 0.008 → 0.002 / 0.026 | 0.521 | 0.236 → 0.002 | +12.48 → -0.27 |
| mcmaster-carr/92095A226 | explained → pass | 0.002 / 0.003 → 0.002 / 0.010 | 0.651 | 0.270 → 0.001 | +13.23 → 0.00 |
| mcmaster-carr/92095A240 | explained → pass | 0.002 / 0.003 → 0.002 / 0.003 | 0.651 | 0.303 → 0.001 | +16.52 → 0.00 |
| mcmaster-carr/92095A242 | explained → pass | 0.002 / 0.003 → 0.002 / 0.004 | 0.651 | 0.314 → 0.001 | +17.78 → 0.00 |
| mcmaster-carr/92095A286 | explained → pass | 0.002 / 0.003 → 0.002 / 0.035 | 0.839 | 0.377 → 0.001 | +15.15 → +0.10 |
| mcmaster-carr/92095A290 | explained → pass | 0.002 / 0.003 → 0.002 / 0.013 | 0.821 | 0.389 → 0.001 | +15.67 → -0.30 |
| mcmaster-carr/92196A146 | explained → pass | 0.004 / 0.144 → 0.004 / 0.005 | 0.518 | 0.200 → 0.001 | +17.33 → +0.11 |
| mcmaster-carr/92196A148 | explained → pass | 0.004 / 0.144 → 0.004 / 0.008 | 0.518 | 0.216 → 0.001 | +19.91 → +0.16 |
| mcmaster-carr/92196A151 | explained → pass | 0.004 / 0.144 → 0.004 / 0.009 | 0.519 | 0.235 → 0.001 | +23.05 → -0.04 |
| mcmaster-carr/92196A198 | explained → pass | 0.004 / 0.173 → 0.004 / 0.039 | 0.519 | 0.239 → 0.001 | +19.30 → -0.38 |
| mcmaster-carr/91828A251 | explained → pass | 0.012 / 0.002 → 0.002 / 0.002 | 0.661 | 0.193 → 0.000 | -7.24 → +0.01 |
| mcmaster-carr/93625A200 | explained → pass | 0.012 / 0.006 → 0.002 / 0.006 | 0.531 | 0.136 → 0.000 | -5.85 → 0.00 |
| mcmaster-carr/5537T67 | explained → pass | 0.002 / 0.008 → 0.002 / 0.008 | 0.651 | 0.133 → 0.000 | -2.64 → 0.00 |
| mcmaster-carr/5537T983 | explained → pass | 0.003 / 0.003 → 0.003 / 0.007 | 0.813 | 0.254 → 0.001 | +3.50 → +0.07 |
| kurt-j-lesker/HBS25028138 | explained → pass | 0.004 / 0.008 → 0.004 / 0.008 | 0.022 | 0.003 → 0.003 | -0.09 → -0.09 |
| kurt-j-lesker/HBS31224200 | explained → pass | 0.008 / 0.003 → 0.008 / 0.003 | 0.022 | 0.002 → 0.002 | 0.00 → 0.00 |
| thorlabs/SS25S050 | explained → pass | 0.003 / 0.003 → 0.003 / 0.003 | 0.771 | 0.395 → 0.001 | +29.87 → -0.01 |
| swagelok/SS-400-3 | explained → explained (b) | 0.040 / 0.225 → 0.040 / 0.225 | 0.621 | 0.074 → 0.074 | -6.02 → -6.02 |

(a) Leaves out the remaining narrowed exception (largest difference 0.377 mm there; see below).
(b) The check builds the same rings as before (see above); its other exceptions (tube sockets, inside corners, edge
breaks, internal detail) are not about threads.

**20 of the 22 parts now pass with no exception.** 91292A126 and SS-400-3 are explained.

## Exceptions removed

- Metric socket head screws 91292A113, A125, A127, A128 and inch socket head screws 92196A146, A148, A151, A198: "the
  thread on the shank" and "the thread's run-out cone under the head". 91292A126 lost both too, for the narrowed one
  below.
- Button head screws 92095A226, A240, A242: "the thread on the shank", "the thread's root (minor diameter)" and "the
  thread's run-out cone under the head"; 92095A286, A290: the first and the last.
- Nuts 91828A251 and 93625A200: "the thread in the bore" and "the countersinks where they cut the thread's crests".
- T-nut 5537T67: "the thread in the hole" and "the thread's entry countersinks".
- Leveling mount 5537T983: "the thread on the stem" and "the thread's run-out at its lower end".
- Lesker HBS25028138 and HBS31224200: "the ring where the thread starts".
- Thorlabs SS25S050: "the 1/4-20 thread".

## What is still excepted

- **91292A126**: one narrowed exception, surface gate only, B-spline faces inside the thread's box: "mesh triangles that
  cut across the maker's B-spline thread flanks" (a file detail). The mesh of some flank faces in this file cuts
  across the curved surface, so samples on those triangles sit up to 0.35 mm off the file's own exact surface, while
  the triangles' corners lie within 0.0022 mm of our thread. Volume is +0.26 %, and mating, envelope and the rest of
  the surface pass.
- **SS-400-3**: as before, the file draws no thread form (see above).

## Cost of threads=True

CPU seconds per build, one process per part so nothing was cached yet, on the shared 4-CPU runner while it was heavily
loaded (load average about 20), so read them as upper bounds.

| Parts | Default build (s) | threads=True (s) | Faces, default → threaded |
|---|---|---|---|
| Metric socket head, M3 and M5 (91292A113, A125 to A128) | 0.17 to 0.19 | 5.8 to 8.3 | 16 → 78 to 118 |
| Button head, M6 and M8 (92095A226, A240, A242, A286, A290) | 0.11 to 0.12 | 4.5 to 7.8 | 20 → 69 to 121 |
| Inch socket head, threads and knurl (92196A146, A148, A151, A198) | 0.12 to 0.14 | 6.3 to 10.7 | 16 or 21 → 200 to 313 |
| Nuts (91828A251, 93625A200) | 0.46 to 0.65 | 2.9 to 3.6 | 29 or 41 → 47 or 60 |
| T-nut 5537T67 | 0.04 | 2.4 | 9 → 33 |
| Leveling mount 5537T983 | 0.45 | 8.4 | 60 → 162 |
| Lesker bolt sets, bolt and nut threads (HBS25028138, HBS31224200) | 0.20 | 9.9 to 11.6 | 31 → 144 or 176 |
| Thorlabs SS25S050 | 0.17 | 5.2 | 19 → 61 |
| Swagelok SS-400-3, body and three nuts | 1.6 | 19.3 | 364 → 379 |

Lesker's `thread_mark=True` (what their check builds) adds under 0.1 s. The cutters are cached by their arguments, so
a second screw of the same size in one process costs only the boolean. Keep assemblies and renders on the default and
use `threads=True` for fit checks and close-ups.

**Default builds are unchanged.** For all 22 parts the default `build()` gives the same volume, bounding box and face
count as at d21dda8. On the same 22 parts, `check_mating.py` passes 21 (SS-400-3 explained, 4 of 10 features excepted,
as before), and `check_dimensions.py` passes SS-400-3 (19 dimensions, worst 0.073 mm); the other 21 have no dimension
checks.
