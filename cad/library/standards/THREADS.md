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

## Fittings and flanges (second pass)

`build(threads=True)` on 12 Swagelok fittings and valves, 3 Lesker parts and the MKS 0248D valve's Swagelok ends,
2026-12-12 (commits bcd1861, 79c0d34 and 0db2200). The default build of each is unchanged, and the fidelity checks give
the same result before and after: none of these parts' `build_kwargs` asks for threads, and only three of them have a
maker's file cached. The MKS valve passes before and after. C41411000 and AGV0250PVIF already failed the issue 48 gates
at 556e567, for misses that have nothing to do with threads (features the reconstructions leave out or draw
differently, which their `fidelity_note`s describe), and they fail with identical numbers after; their threads stay
out of the check, since Lesker's files draw the holes plain.

**The shared pieces.**

- `swagelok/_swagelok.py`: `tube_port(..., threads=False)`. With `threads=True` it draws the stub with
  `port_body_helix` and the nut with `nut_helix` instead of the 60 deg rings; these generalize SS-400-3's own
  `_stub_helix` and `_nut_helix` (SS-400-3 itself is untouched). Also `ext_thread_helix` and `locknut_helix` (the
  bulkhead and panel threads), `npt_male_helix`, `thread_forms` and `threads_module` (threads.py is imported only when a
  part asks for threads). `swagelok/_dp.py` passes `threads` to both tube ends and the bottom's mounting holes.
- `threads.py`: taper threads. `tooth_tapered` carries the tooth's section along conical helices, one set per turn (on a
  cone a turn is not a translate of the last); `npt(tpi, e0)` is the ASME B1.20.1 basic form; `tapered_external_cutter`
  is `external_cutter` on a taper, with the root trimmed by the minor cone and the flanks square to the axis.

**The forms.**

- 7/16-20 UNF (all the 1/4 in. tube ends) and 3/4-20 UNEF (SS-CHS8-1-3's 1/2 in. ends): the rings' own profile, as
  SS-400-3 draws it: crest flat P/8, 60 deg flanks, crest and root on the rings' diameters (inside the B1.1 class 2A
  ranges on the body, 2B on the nut).
  The nut's root flats sit on the body's helix, so its ridges stay half a pitch from the body's crests wherever it is
  turned to. Every threaded build was checked for overlap between the body and each nut and ferrule: 0.000 mm3
  (finger-tight; SS-400-9 and SS-CHS8-1-3 also with the nuts made up, 1-1/4 turns: 0.000 mm3).
- 1/8-27 NPT (SS-400-1-2): ASME B1.20.1 basic form, 60 deg with the flanks square to the axis, thread height 0.8 P,
  crest and root truncated 0.033 P (flats 0.036 mm wide), pitch diameter E0 = 0.36351 in. at the thread's end, so the
  major diameter is 9.986 mm there and 10.608 mm at L4 (0.392 in.), on the 1:16 taper. Complete threads over the whole
  L4 (the standard's imperfect and vanish threads past L2 are not drawn), and a 45 deg chamfer at the end from 0.35 mm
  under the minor diameter. The default's rings put their crest cone at 0.405 in. at the large end, 0.32 mm under the
  standard major diameter at the thread's end; the threaded variant follows the standard, which is most of its +1.2 %
  volume.
- Tapped holes (M5 x 0.8 in the DP valves and C41411000, M8 x 1.25 in AGV0250PVIF): ISO 68-1 basic internal profile
  (crest flat P/4 at the minor diameter, root flat P/8 at the major), cut as a helical groove from the bore as drawn
  (a tap drill inside the 6H minor-diameter range, or the maker's minor diameter), over the hole's drawn depth to its
  flat floor. The crests are the bore's own cylinder.
- HSS25028125P-7: 1/4-28 UNF, ASME B1.1 basic profile on the set screw and on the nut, as the HBS bolt sets above. The
  set screw is threaded end to end and the groove runs out through its 45 deg end chamfers. Both basic profiles share
  one helix, so the flanks touch line to line (overlap 0.000 mm3).
- Hand: right everywhere (no maker says otherwise). Phase: not fitted anywhere, since no cached file draws a helix
  (Swagelok's parts other than SS-400-3 have no file; Lesker's files draw these holes plain); each docstring says where
  the crest or root flat crosses +X.

| Part | Threads drawn (form, size, pitch, length) | Default unchanged | Fidelity before → after | Build s, default → threads=True |
|---|---|---|---|---|
| swagelok/SS-400-1-2 | 1/8-27 NPT external (ASME B1.20.1 basic, 1:16 taper), 9.96 mm; 7/16-20 UNF body stub 8.68 mm and nut 7.46 mm | yes | not compared → not compared | 0.7 → 16.5 |
| swagelok/SS-400-4 | 7/16-20 UNF on four ports: body 8.68 mm, nut 7.46 mm each | yes | not compared → not compared | 2.0 → 24.5 |
| swagelok/SS-400-9 | 7/16-20 UNF on two ports: body 8.68 mm, nut 7.46 mm each | yes | not compared → not compared | 0.9 → 10.3 |
| swagelok/SS-400-61 | 7/16-20 UNF on two ports (8.68 / 7.46 mm), panel thread 12.23 mm, locknut 5.62 mm | yes | not compared → not compared | 1.5 → 21.8 |
| swagelok/SS-4C-1_3 | 7/16-20 UNF on two ports: body 8.68 mm, nut 7.46 mm each | yes | not compared → not compared | 1.4 → 14.3 |
| swagelok/SS-4FW-7 | 7/16-20 UNF on two ports: body 8.68 mm, nut 7.46 mm each | yes | not compared → not compared | 1.4 → 14.0 |
| swagelok/SS-SS4 | 7/16-20 UNF on two ports (8.68 / 7.46 mm), panel thread 9.31 mm, panel nut 4.60 mm (as the rings) | yes | not compared → not compared | 2.9 → 23.4 |
| swagelok/SS-CHS8-1-3 | 3/4-20 UNEF on two 1/2 in. ports: body 9.36 mm, nut 10.29 mm each | yes | not compared → not compared | 1.4 → 20.1 |
| swagelok/6LVV-DPLS4 | 7/16-20 UNF on two tube ends (8.68 / 7.46 mm); 4 x M5 x 0.8 mounting holes, 6.35 mm deep | yes | not compared → not compared | 1.6 → 22.0 |
| swagelok/6LVV-DPS4-C | as 6LVV-DPLS4 | yes | not compared → not compared | 1.4 → 16.8 |
| swagelok/6LVV-DPS4-CM-2 | as 6LVV-DPLS4 | yes | not compared → not compared | 1.9 → 17.5 |
| swagelok/6LVV-DPS4-O | as 6LVV-DPLS4 | yes | not compared → not compared | 1.5 → 17.0 |
| kurt-j-lesker/HSS25028125P-7 | 1/4-28 UNF (ASME B1.1 basic): set screw 31.75 mm (full length), nut 5.56 mm | yes | not compared → not compared | 0.2 → 14.3 |
| kurt-j-lesker/C41411000 | 4 x M5 x 0.8 internal (ISO basic) from the 4.124 bore, 17.0 mm deep | yes | FAIL → FAIL (identical results; pre-existing misses unrelated to threads) | 7.0 → 24.2 |
| kurt-j-lesker/AGV0250PVIF | 8 x M8 x 1.25 internal (ISO basic) from the 6.8 tap drill, 12.0 mm deep | yes | FAIL → FAIL (identical results; pre-existing misses unrelated to threads) | 2.5 → 17.7 |
| mks-instruments/0248D-10000SV | 7/16-20 UNF on its two Swagelok ends (SS-400-1-2ST stub 10.1 mm, hex to end; SS-402-1 nut 7.46 mm) | yes | pass → pass (same numbers) | 2.3 → 15.4 |
| swagelok/SS-400-3 (shared helper only) | none new (its own threads=True is unchanged) | yes | explained → explained (same numbers) | 1.6 (default) |

"Default unchanged": volume, bounding box, face and solid counts of the default `build()` equal those at 556e567 (for
C41411000 also its fidelity variant, `heights="cad", neck_od=45.0`). "Not compared": no maker's file is cached, so
`check_fidelity.py` has nothing to compare. Build seconds are CPU seconds on the shared runner at a load average near 16,
one process per family, so read them as upper bounds. All threaded builds are valid solids.

**Not done, and why.**

- FN-0275 and GA-0275 have no thread: the nipple's flanges carry clearance holes (the tapped face in their joint notes
  is RF450X275's), and the gasket is a plain ring. RF450X275 and `_cf.tapped_holes` were outside this pass's folders.
- ASVQF25-24DC: the model draws only the bonnet screws' heads; the six M5 holes and the screws' shanks are not
  modeled, so there is no thread to draw without adding new features.
- QF-SSC-ALM: Lesker's file draws the M8 bolt plain and gives no thread length, and below the ISO-F face the bolt is
  drawn at the 6.8 tap drill so it never overlaps the tapped part; a threaded bolt needs the mating hole's phase too.
- C41411000's Rp 1/8 inlet and the DP valves' 1/8 NPT air inlet stay plain bores: Whitworth's rounded crests and roots,
  and internal taper threads, are not in threads.py yet.
- VCR: none of the listed parts has a VCR end. The four 6LVV-DP*S4 valves have 1/4 in. Swagelok tube-fitting ends, and
  so does mks-instruments/0248D-10000SV (SS-400-1-2ST bodies, by its own part.yaml); both got those threads instead.
- The MKS valve's default draws each stub plain at the nominal 7/16 in., which overlaps the shared ring nut's ridges by
  52 mm3 per end; the default stays as it is (this pass changes no default), and the threaded variant has no overlap.
