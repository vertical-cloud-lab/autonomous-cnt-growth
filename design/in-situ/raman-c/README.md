# In-situ Raman for option C, the hot-wall baseline (issue 84)

> **Option since 2027-01-01 (DEC-424, Rob):** the base instrument carries no Raman. The parts are at qty 0, and this
> design is kept in case a later study needs it. What adding it would cost, with two vendors' ballpark prices:
> [`vendor-ballparks.md`](vendor-ballparks.md).

**Status (2026-12-17):** agent-proposed. The numbers come from models built on published constants, or
from vendor pages and estimates; nothing here has been measured, built or quoted. Option C is the 50 mm
quartz tube through MTI furnaces, with PR 92's fused flat windows. This folder is new, and it sits on
PR 92's branch.

## Answer in brief

- **Where it looks:** through the backlight-side window flat. A 45° short-pass dichroic sits in the
  47 mm gap between the backlight and the furnace lid's latch: it passes the camera's 470 nm backlight
  and turns 520 to 800 nm toward a Raman head on two stages beside it. Nothing changes on the tube, the
  furnace or the camera's path. The laser is focused to a line 2 mm long and 60 µm tall, 75 µm above the
  coupon on the forest's side face. Root growth puts the newest material at the base, so the line reads
  what grew in the last minutes.
- **Signal-to-noise at 750 °C** (forest at 736 °C), middle case of the published constants:
  - At 532 nm the forest's own thermal glow under the G band is 44 times the G signal, and it is 97.5 %
    of the background.
  - G/D to ±10 % takes 27 s per reading and ±5 % takes 107 s. Across the spread of the published
    constants, the ±10 % reading takes 0.26 s to 3 h.
  - The G position to ±1 cm⁻¹ (about ±35 K) takes 55 s.
  - Laser heating sets the power: 27 mW keeps the forest's mean rise to 20 K.
  - Carbon on the flats adds about 7 % per run to each reading, and the flats need a bake after
    5 runs.
  - 633 nm is about 80 times slower than 532 nm, and 785 nm is hopeless. 457 nm is better, but it would
    fight the camera's 470 nm backlight.
- **Precedents:** the G and D bands have been read in situ at 700 to 875 °C, but on thin films or on
  laser-heated spots a few micrometers across. ARES, for example, heats one silicon pillar with the
  Raman laser itself. The one forest seen through a reactor wall (Dee, MIT thesis 2020) stopped at
  650 °C, because glow from the hot heater saturated the detector. We found no Raman on a forest's side
  during growth, and none inside a full-size hot-wall tube.
- **Value against Raman after growth:**
  - An at-line station after growth measures each forest's D/G profile, 50 points up its side, in
    about 1.3 min. It needs no cell time and no person, and it covers REQ-311 and REQ-421.
  - Only in-situ Raman reads the growth front's D/G during the run, before cooling or later deposition
    adds carbon (SQ-01, SQ-03, SQ-32). It also gives a coarse forest temperature and the ethylene lines
    at the forest (SQ-08).
  - It barely changes throughput: stopping bad runs early saves at most 15 % of a run's cell time for a
    10 min growth.
- **Recommendation: both, staged.**
  1. At-line first.
  2. The in-situ head is designed into option C now (its CAD passes every check). Buy it only after a
     proof-of-concept gate passes: G/D to ±10 % within 60 s on a forest at 735 °C.
- **Cost (BOM lines; the spectrometer and laser are estimates until quoted):**
  - shared: $30.7k to $61.0k;
  - in-situ only: $10.3k to $11.9k;
  - at-line only: $6.7k to $12.0k;
  - total: $47.7k to $84.9k.

![Raman head on option C](cad/out/raman_overview.png)

## 1. Where it looks

`placement.py` compares six ways in against option C's geometry, using the line 75 µm above the
coupon, the slot (24 x 16 mm at z = -4) and the flats. `snr.py` gives the time per reading for each.

| Placement | Collection (NA, solid angle) | G/D ±5 %, middle case | Verdict |
|---|---|---|---|
| Backlight-side flat, 1 in. optics behind a dichroic | 0.058 x 0.043, 0.0079 sr | 107 s | **proposed**; no change to the tube, furnace or camera path |
| Same, 2 in. optics | 0.093 x 0.052, 0.0153 sr | 53 s | the upgrade if the POC is marginal (the slot then limits x) |
| Camera-side flat, coaxial with the camera through a dichroic | 0.058 x 0.043 | 107 s | rejected: a tilted plate in the telecentric lens's 46.5 mm gap adds astigmatism and offset to the height images |
| Beside the camera, through the camera-side slot | 0.019 x 0.052, 0.0031 sr | | rejected: the head hits the lens body within 300 mm of the forest |
| End-on from an inlet viewport | 0.028 x 0.023, 0.0020 sr, 708 mm away | 414 s | rejected: four times slower, blocked downstream by the sled's post, 43 to 130 µm of schlieren motion |
| Third flat and slot on top, through the lid | 0.05 x 0.05, 0.0079 sr | 121 s | rejected: sees only the forest's top (the first material grown, then the crust), optically thick after a few µm |
| A round-spot probe (C22b) through the backlight-side flat | | 8,500 s | rejected: at the same heating the round spot takes only 8 mW, and it sees 29 times more glow per unit of G signal |

**What the CAD shows** (`cad/model_raman.py`, on option C's model; report in
[`cad/out/report_raman.md`](cad/out/report_raman.md); all 12 checks pass):

- **Dichroic box and snout:** a dichroic box sits on the furnace's front face, behind the backlight
  (60 x 41 x 66 mm, black anodized). A snout runs to the slot under the lid's latch (0.5 mm under it,
  2.06 mm over the catch below the slot; listed as static clearances).
- **Head:** the head sits on a Zaber X-LSM025A focus stage (x, ±5 mm). An X-VSR20A vertical stage
  (z, ±6 mm) rides on its carriage. The stages are drawn as envelopes from the catalog drawings, at
  least 8.0 mm from the furnace shell. The X-VSR20A stays inside its 55 to 75 mm height range over the
  z travel. The head clears everything at both ends of both travels.
- **Light paths:** the collection cone (NA 0.058 x 0.043) reaches the objective. The backlight's path
  is crossed only by the dichroic. The camera's path is clear, and a light shield (a 60 mm tube from
  the furnace's rear face to the lens) closes the gap that a beam crossing an empty tube would
  otherwise leave through.
- **Fibers:** the single-mode excitation fiber runs about 1.03 m with 50 mm bends, and the collection
  bundle about 0.44 m with 75 mm bends. Both are routed past the furnace's +x end to the spectrometer
  and laser on the deck.
- **Lid:** everything beside the furnace lid stays in front of its latch (y < -148 mm), so the lid
  still swings open.

![Section at the coupon](cad/out/raman_section.png)

## 2. Signal-to-noise at 725 to 775 °C

`snr.py` takes each band's Stokes Raman signal from the forest's cross-section relative to its
absorption (β, in `params.yaml`). It sets that against these backgrounds:
- the forest's Planck glow through the collection étendue;
- the window silica's Raman and fluorescence;
- the ethylene Raman lines;
- the films on the flats;
- the detector's dark current.

It fits each band's precision as √(A + 2bW)/A. The constants and their sources are in
[`literature/constants.md`](literature/constants.md). The low, middle and high cases are the spread of
the published values: β from 3e-12 to 1.5e-10 sr⁻¹, the forest's conductivity, and the fiber and slit
coupling.

**Middle case, backlight-side flat, 532 nm, 750 °C set point (forest 736 °C):**

| Quantity | Value |
|---|---|
| laser at the forest | 26.9 mW (heating-limited; the head can deliver 37 mW) |
| G signal | 782 photoelectrons/s |
| forest glow under the G band / G signal | 44 |
| background shares | forest glow 97.5 %, window silica 0.5 %, dark 1.9 % |
| ethylene lines | ν2 (1623 cm⁻¹) 10 % of the G band, ν3 (1342 cm⁻¹) 12 % of the D band (69 % and 83 % in the low case): fitted as narrow lines at known positions, and a reading of C2H4 at the forest |
| G/D to ±10 % | 27 s (low 3 h, high 0.26 s) |
| G/D to ±5 % | 107 s (low 12 h, high 0.87 s) |
| G position to ±1 cm⁻¹ | 55 s |
| readings (±10 %) in a 10 min growth | 22 (low 0, high 2,321) |

**Wavelength.** The glow rises steeply toward the red, so the shortest practical wavelength wins:

| Laser | Glow / G (middle) | G/D ±5 % (middle) | Note |
|---|---|---|---|
| 457 nm | 0.48 | 15 s | its Stokes bands (480 to 520 nm) sit on the camera's 470 nm backlight |
| **532 nm** | **44** | **107 s** | chosen (DEC-422) |
| 633 nm | 3,700 | 2.4 h | |
| 785 nm | 340,000 | never | |

![Glow against wavelength](out/figures/fig_wavelength.png)

**Temperature.** For G/D to ±5 % in the middle case: 62 s at a 725 °C set point, 107 s at 750 °C and
184 s at 775 °C.

**Window fouling.** The transient run's deposition rates
(`simulation/coupled-cht/options/transient-c/`) are 0.64, 2.0 and 6.4 nm per run on each flat. The bake
comes when the backlight through both flats falls to half (DEC-343). Each run's film adds:

| Film and rate | Added per run | Runs between bakes |
|---|---|---|
| soot-like, middle | 7 % | 5 |
| soot-like, low | 2 % | 17 |
| soot-like, high | 23 % | 1 |
| graphite-like, middle | 16 % | 2 |
| graphite-like, high | | a bake every run |

The camera's backlight sets the bake schedule. Raman costs time between bakes but does not shorten
the schedule.

![Fouling between bakes](out/figures/fig_fouling.png)

**Laser heating.** `heating.py` and `heating_line.py` model the forest's anisotropic conduction, using
the low, middle and high conductivity cases (axial 1, 3 and 10 W/m/K; transverse 0.04, 0.10 and
0.30 W/m/K). A 20 K mean rise is the limit:

| Conductivity case | Power at the forest | Mean rise | Peak rise |
|---|---|---|---|
| middle | 26.9 mW | 20 K | 24 K |
| low | 10.6 mW | 20 K | 24 K |
| high | 37 mW (the head's maximum) | 9 K | 11 K |

The line spreads the power along 2 mm. At the same 20 K, the at-line probe's round spot would take only 8 mW.

**Calibrating the G band for temperature.** The G band moves -0.025 cm⁻¹/K (local slope at 735 °C:
-0.024 to -0.035) and broadens 0.005 cm⁻¹/K. The D and 2D bands move too, so band positions and widths
must be referenced at the growth temperature. Three ways to calibrate in place:
- a hydrogen hold before the ethylene, read against the coupon's thermocouple;
- a laser-power series, extrapolated to zero power, which also measures the laser heating;
- the coupon's Si 520 cm⁻¹ line, reached by stepping the z stage down onto the coupon, as ARES does.
  That is why the long-pass filter is a RazorEdge (C47).

The spectrometer starts at 270 cm⁻¹, so neither the radial breathing modes nor anti-Stokes thermometry
is available.

**What it can track during a run:**
- **G/D:** yes, about every 27 s in the middle case. In the low case it cannot track G/D at all.
- **Growth through intensity:** no. The line samples a fixed 60 µm band at the base of an optically
  thick forest, so the intensity follows density and alignment at the base. Height comes from the
  camera.

![Time per reading](out/figures/fig_time.png)

## 3. Precedents

29 entries are in [`literature/precedents.md`](literature/precedents.md), each giving what was measured,
the temperature, the laser, the time per spectrum, the geometry and the limits. Every DOI was checked
against Crossref.

- **ARES (AFRL):** in-situ Raman as the feedback signal. Nikolaev 2016: the G area over time, fit to a
  growth curve, is the planner's objective. The 532 nm laser both heats and probes one 10 µm silicon
  pillar, 5 s per spectrum, and temperature comes from the Si peak (±10 to 20 °C). Chang 2020 used
  Bayesian optimization at 800 to 1000 °C. Rao 2021 targeted RBM intensities, but fitted the RBMs from
  room-temperature scans after cooling.
- **Rao (2012, 2013):** growth rates and catalyst lifetimes of individual SWCNTs, at 500 to 1400 °C.
- **Chiashi 2004:** the G band over time at 850 °C (488 nm, about 2 mW, 1 s spectra), on a
  Joule-heated plate behind a quartz window. The G and Si signals fell as the temperature rose, and the
  laser heated the nanotubes at higher power density.
- **Picher (2009 to 2012):** growth kinetics, self-deactivation, activation energies and defect
  density, from in-situ Raman of SWCNT growth.
- **Finnie and Li-Pook-Than (2009, 2010):** G, D and RBM areas through four growth phases. At 725 °C in
  a mini hot-wall cell the glow was a faint tail. Above about 875 °C it hid the G baseline.
- **Bock 2012:** G, D, 2D and reflection over time, showing three growth phases.
- **Dee 2020 (MIT thesis), the closest precedent:** G/D and the loss of the Si peak during forest
  growth, cold wall, 10 mm working distance. It stopped at 650 °C, when the heater's glow saturated the
  detector.
- **Puretzky and Geohegan (ORNL, 2003 and 2005):** forest growth kinetics from time-resolved
  reflectivity and imaging, not Raman. We found no in-situ Raman of forests by them.
- **Commercial heated cells:** the Linkam CCR1000 (a hot-wall crucible with gas flowing through the
  sample), Linkam TS1000 to TS1500 stages, and the Harrick reaction chamber. All allow 6 to 8 mm working
  distance under a microscope objective. They suit the POC test.

## 4. Value against Raman after growth

| Option | BOM cost | Cell time per forest | Station time per forest | Person time per forest | What it gives |
|---|---|---|---|---|---|
| Conventional Raman microscope, by hand | $0 (an existing lab instrument) | 0 | 0 | 15 to 30 min | D/G at a few spots, days later |
| At-line station | $37k to $73k | 0 | 2.2 to 4.3 min | 0 | D/G profile up the side (50 points), every forest, minutes after unloading |
| In-situ head | $41k to $73k | 0 (reads during growth) | 0 | 0 | D/G of the newest material during growth; G-shift temperature; C2H4 and H2 lines at the forest |
| **Both** | **$48k to $85k** | 0 | 2.2 to 4.3 min | 0 | both; the in-situ reading at the base against the at-line profile at the same height separates as-grown defects from carbon added after growth |

**Science questions** (`requirements/questions.yaml`):

| Question | At-line answers | Only in-situ adds |
|---|---|---|
| SQ-01, what stops a forest | D/G against height, which is growth time given the camera's height record | whether the growth front's D/G changes before growth stops, timed within the run |
| SQ-03, path dependence | the result | a quality signal to respond to during the run |
| SQ-32, delaying termination by changing the gases | the result | the trigger, and a check of each change |
| SQ-08, run-to-run spread | every forest's D/G | the forest's temperature and the gas lines at the forest |
| REQ-311, D/G within 20 % of BYU's furnace forest | yes | not needed |

**The twin's campaigns** (`twin/`, issue 72):
- In-situ Raman is a cheap in-run fidelity, adding no station time. The twin's fidelities are insitu,
  indent (15 min), indent_cyclic (+6 min) and sem (+10 min), with a cell cycle of 55.3 min plus growth.
- An in-situ base reading (`ID_IG_base`) and an at-line profile (`ID_IG_profile`) are proposed as
  fields for the multi-fidelity policies.
- Stopping a bad run early frees at most 15 % of its cell time at 10 min of growth (26 % at 20 min),
  and only on the runs that are stopped. The case for in-situ rests on the science questions.

**Risk.** The in-situ risks are RISK-420 to RISK-424 and RISK-915 (updated):
- the low case cannot read the forest in a run;
- glow at higher set points;
- fouling;
- the effect of laser heating on growth;
- alignment drift;
- the Class 3B laser.

The at-line station carries little technical risk.

## 5. Recommendation

Both, staged (DEC-420, agent-proposed for Rob and Sterling):

1. **Now, at-line:** an at-line station by the load lock. The ORP-532-B probe sits on an X-VSR20A
   inside a Class 1 enclosure, sharing the spectrometer and laser through a fiber switch and a
   bifurcated bundle. It costs 0.3 s per point, about 1.3 min per forest, with no cell time and no
   person.
2. **Designed in now, bought later, in-situ:** keep the backlight-side flat, the slot and the 47 mm gap
   clear for Raman (REQ-423, IF-07). Buy the head (C40 to C59) only after the POC gate passes.
3. **The POC gate:** the ±10 % G/D reading in 60 s or less, on a forest held at 735 °C, with no more
   than 27 mW on a 2 mm x 60 µm line. Run it on a Raman microscope with a Linkam CCR1000 or TS1200 cell, or on Rob's
   furnace through a window. It also measures β, the glow and the G shift's slope. The middle case
   passes (26 s) and the low case fails (3 h).

## 6. What is designed

### Laser safety

`laser_safety.py` (ANSI Z136.1; REQ-915; RISK-915 updated):
- **Laser:** C22a is 100 mW, 532 nm, Class 3B. About 60 mW leaves the single-mode fiber, and at most
  37 mW reaches the forest.
- **Eyewear:** OD 2.0 is needed for 0.25 s exposure and OD 2.4 for 10 s. The proposal is OD 7+
  (Thorlabs LG3, C67) for alignment and service, and alignment at 1 mW or less.

Nominal ocular hazard distances (0.25 s):

| Beam | Power | NOHD |
|---|---|---|
| laser output with its fiber disconnected | 100 mW | 70 m |
| bare end of the single-mode fiber | 60 mW | 0.23 m |
| collimated beam inside the head | 60 mW | 156 m |
| line beyond its focus (the only beam that leaves the head) | 37 mW | 4.0 m |
| at-line probe beyond its focus | 48 mW | 0.49 m |

- **Class 1 in operation:** the beam lives inside the head, the closed dichroic box and the growth
  zone, and the camera-side shield closes the tube's far side.
- **Interlocks:** five interlocked covers (head, box lid, furnace lid, camera-side shield, at-line lid)
  and a position switch on the transfer arm feed a safety relay. The relay opens the laser's remote
  interlock, and two fail-closed shutters (10 ms) close the beam path. A cover opening drops the laser;
  growth continues, so it is not a safe-stop fault.
- **Registration:** the laser is registered with BYU's Laser Safety Officer before first light.

### Control and data

In `control/`:
- `cntctl/raman.py` holds the laser chain over 14 inputs. Its 7 properties (L1 to L7) are checked
  exhaustively over all 2^14 input combinations.
- `SimRaman` gives simulated spectra at the middle case's rates.
- `fit_bands` is a weighted least-squares fit of Lorentzians plus a Planck background. In validation it
  gave σ 10.7 % at 27 s and 5.4 % at 107 s, matching the model.
- `envelope.yaml` has a `raman:` block (at most 37 mW in situ and 10 mW at-line; exposure 0.1 to
  10 s). The `data-format.md` Raman stream, IO-50 to IO-56, and 11 tests round out the package. The
  full control suite passes (93 tests).

### BOM delta

In `design/in-situ/bom.csv`, rolled up into `bom/`:

| Lines | What | Unit prices |
|---|---|---|
| C22 | spectrometer, quantity 0 to 1, shared | $15k to $35k, estimate |
| C22a | respecified (DEC-423): a 100 mW single-frequency 532 nm laser on single-mode fiber (Cobolt 08-DPL; Oxxius LCX-532S as the alternative), quantity 1, shared. The listed WP-532-SOL-50 has a 105 µm multimode fiber, which cannot make a 60 µm line at 190 mm (REQ-422) | $9k to $16k, estimate (quote) |
| C22b | ORP-532-B probe, quantity 1, at-line | $3k to $8k, estimate |
| C40 to C59 | in-situ head: dichroic box, DMSP505R dichroic, laser-safety fabric boot, AC254-200 objective and AC254-050 coupling lens, Semrock Di03-R532 dichroic, FLH532-4 laser-line filter, LP03-532RE long-pass, FESH0650 short-pass, cage cube, f = -200 mm cylindrical lens (a 2.1 mm line), tubes and rods, collimator, X-LSM025A and X-VSR20A stages, adapter, bracket, camera shield, single-mode patch cable | fetched 2026-12-17, except the custom parts (estimates) |
| C60, C61 | bifurcated collection bundle (custom, quote); 1 x 2 single-mode visible fiber switch, high-power version (quote) | estimates |
| C62 to C67 | two SH1/M fail-closed shutters and the SC30 controller, five D4NS interlock switches and keys, G9SE-201 safety relay, arm position switch, two pairs of OD 7+ eyewear | fetched, except the position switch |
| C68 to C71 | at-line: X-VSR20A, enclosure, breadboard, black foil, probe mount and coupon nest | fetched or estimates |

### Clip

[`cad/out/raman_c_clip.mp4`](cad/out/raman_c_clip.mp4), 15 s, also unlisted on the lab's channel
([YouTube](https://www.youtube.com/watch?v=DMh7qKkBpVY)): the overview, a flight down to the section,
and the line on the forest's base.

## 7. Open items

- **Quotes** for the laser, fiber switch and custom bundle: drafts go under `outreach/vendors/` for
  Sterling to send. The Wasatch draft (No. 34) already covers the spectrometer; before sending it, add a
  single-mode fiber option to its laser question.
- **Shutter bodies** (SH1/M) are not drawn yet. Check the furnace lid's swing (y < -148) when they are
  placed in the excitation arm.
- **Mechanical checks:** check the X-VSR20A's 16 mm offset on the X-LSM025A's carriage against Zaber's
  moment rating. Check that the fabric boot (C42) lets the head travel ±5 mm in x and ±6 mm in z.
- **At-line station:** placement waits on the robot's reach and hand-off pose. It is not modeled.
- **Laser loop current:** the G9SE-201's contacts are rated down to 24 VDC 4 mA. If the laser's loop
  runs at less, add a gold-contact interposing relay.
- **Fiber NA:** the coupling lens gives NA 0.23 at the bundle, against the fibers' 0.22 (about 10 %
  clipped).
- **Unsourced constants:** the Raman intensity at temperature (0.7, range 0.5 to 1) and the ethylene ν2
  cross-section. The POC measures the first.
- **Simulation versus CAD:** the objective's lens vertex is 194 mm (its back focal length) from the
  forest. `snr.py` uses 190 mm, which gives about 2 % more NA than the real lens.

## Files

| File | What |
|---|---|
| `params.yaml` | every number, with its source |
| `placement.py`, `out/placement.json` | the six ways in |
| `snr.py`, `out/snr.json` | signal-to-noise, wavelengths, temperatures, fouling, at-line |
| `heating.py`, `heating_line.py`, `out/heating*.json` | laser heating of the forest |
| `laser_safety.py`, `out/laser_safety.json` | MPE, OD, NOHD |
| `value.py`, `out/value.md` | value table, costs by role, recommendation |
| `figures.py`, `out/figures/` | the three figures (Doumont rules) |
| `cad/model_raman.py`, `cad/render_raman.py`, `cad/out/` | CAD, checks, renders, clip |
| `literature/` | constants, precedents, references |
| `out/bom_lookup_*.csv` | the vendor-page lookups behind the BOM lines |

Rebuild: `python snr.py && python value.py && python laser_safety.py`. The CAD, renders and figures need
the CadQuery venv: `python cad/model_raman.py`, then `xvfb-run -a python cad/render_raman.py`, then
`python figures.py`.
