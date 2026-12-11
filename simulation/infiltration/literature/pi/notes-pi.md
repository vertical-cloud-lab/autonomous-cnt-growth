# Run 7 literature through the lab Pi browser: notes

Session 2026-12-11, 05:28 to about 08:00 UTC. Headed Chrome on a virtual display, sent through the
CubXL Pi's SOCKS tunnel (exit network: Brigham Young University), driven only with xdotool and read
from screenshots. IEEE pages were saved with Chrome's own "Save page as" and parsed offline; PDFs from
open repositories were read with PyMuPDF. Row ids below refer to `extract-pi.csv`; the page log is in
`sources-pi.md`.

**Access, in one line:** IEEE Xplore gave BYU full text. ScienceDirect, Springer Link, Wiley Online
Library, ACS Publications, the ASME Digital Collection and Google Scholar each put up a captcha on
the first page load; per the wave's rules I stopped there each time and did not interact. So none of
the Elsevier, Springer, Wiley or ACS papers on the list (Becker and Huttinger II to V, Norinaga and
Huttinger 2003, Middleman 1989, Currier 1990, Tomadakis and Sotirchos 1991 and 1993, both Faraji
papers, Stano 2014, Fazio 2011) was read in full through the publisher. Where an open copy or a
closely related open report exists, it is noted under the paper.

## Hutchison et al. 2010, JMEMS 19:75 (doi:10.1109/JMEMS.2009.2035639), verified full text (IEEE, BYU)

BYU's first CNT-framework paper. The fillers are LPCVD polysilicon and silicon nitride, **not carbon**:
the paper has no carbon-infiltration step (it mentions diamondlike carbon only as another group's
filler, its ref. [10]).

What matters for the CVI model:

- Forest: 4 nm Fe on 20 nm Al2O3, atmospheric-pressure ethylene CVD at 750 C (500 sccm H2, then
  700 sccm C2H4) in a 1-in tube, about 1 um/s initially. Unfilled density about 0.009 g/cm3
  (PI-001 to PI-003).
- Si infiltration: 580 C, 200 mTorr, 20 sccm SiH4, 2 h 50 min, 1.8 nm/min on a planar surface, which
  they equate to the radial rate on a tube (PI-004, PI-005). Total deposited thickness is therefore
  about 306 nm (our arithmetic, PI-031), against their statement that under 300 nm fills the
  interstices (PI-009). Si3N4: 720 C, 200 mTorr, DCS 10 sccm + NH3 14 sccm, 3 h (PI-006).
- Penetration benchmark: without vapor-access holes "only the top 20 um or so" fills solidly
  (PI-007); with 3 um holes, forests up to 200 um fill top to bottom (PI-008), and Fig. 3(a) shows a
  170 um forest in the 3 um square-hole grid, cleaved, with "excellent filling uniformity" (PI-023).
  Holes end up slightly narrower at the top (thicker Si there), a mild top-heavy gradient (PI-014).
  Small features (under a few tens of um wide) fill completely; large features seal a skin a few tens
  of um deep and keep interconnected voids inside (PI-028, PI-029).
- Microstructure after filling: inter-tube spacing about 600 nm, Si about 93 vol% and over 99 wt%,
  voids about 7 vol%, CNT volume fraction taken as 0.01 in their modulus model (PI-010 to PI-013).

Items asked for that the paper does **not** state:

- **Height of the forest in which only the top 20 um filled.** Not given. The 20 um figure is stated
  as a general observation (Sec. III and the Fig. 3(a) caption, "Without the vapor access holes shown,
  only the top 20 um or so fills solidly"), not for a named sample. The only heights given are the
  hole-patterned forests (170 um shown, up to 200 um fillable) and the 580 um hole array of Fig. 1(a,b).
- **Hole pitch.** Not stated. Holes are 3 um squares on a square grid (Fig. 1(b), "3-um square
  holes"; the text calls them "3-um-diameter"). I measured the pitch from the small web image of
  Fig. 1(b): the 10 um scale bar is 29 px and a 2-D FFT of the hole lattice gives a period of 15.2 to
  16.1 px, so **pitch about 5.4 +/- 0.4 um**, leaving CNT walls about 2.4 um wide between holes
  (PI-025; approximate, from a low-resolution image). Pads need 1 to 3 um holes (PI-026); 1 mm tall
  structures need larger holes, size not given (PI-027).
- **CNT diameter, wall count, areal density.** Not stated. Only the inter-tube spacing (about 600 nm,
  measured on a cleaved Si-filled section) and the 0.01 volume fraction used in the Halpin-Tsai
  estimate are given. A square-lattice areal density of 1/(600 nm)^2, about 3e8 cm^-2, would be our
  inference, not the paper's.
- **Whether the 20 um depth was measured at the end of the 2 h 50 min run.** Not stated. Sec. II-B
  gives only one Si recipe, so it is presumably that run, but the paper does not tie the 20 um
  observation to a run or a time.
- **Carbon infiltration step.** None in this paper.

For the model: the 20 um solid-skin depth with 1.8 nm/min SiH4 LPCVD at 200 mTorr, against full
filling of 170 to 200 um tall walls about 2.4 um thick between 3 um holes, is a usable two-point check
of the Thiele-modulus transport model (diffusion into the wall from the hole is about 1.2 um, so the
holes turn a 200 um diffusion path into a 1 to 2 um one plus an open 3 um channel).

## Hanna et al. 2014, JMEMS 23:1330 (doi:10.1109/JMEMS.2014.2312847), verified full text (IEEE, BYU)

The BYU carbon-infiltrated CNT (CI-CNT) mechanics paper; process follows Fazio et al. 2011.

- Growth at 750 C in H2 + C2H4 (1-in quartz tube), 6 min (cantilevers) or 40 min (3-point-bend
  columns); Fe 3 to 10 nm (PI-017, PI-018).
- **Carbon infiltration: 900 C, C2H4 added to Ar, 30 or 120 min** (PI-015, PI-016). Flows, pressure
  (atmospheric is implied by the same tube furnace but not stated) and deposited thickness are not
  given.
- The interior fracture surface (7 nm Fe, 120 min) shows a uniform coating, "typical of all samples
  imaged" (PI-019).
- Indirect infiltration-time benchmark: for 4 nm Fe forests, strength and modulus barely change
  between 30 and 120 min, read by the authors as complete infiltration within 30 min; 10 nm Fe forests
  (larger diameter, wider spacing, lower density) stiffen from 30 to 120 min, read as incomplete at
  30 min and complete by 120 min (PI-020, PI-021, PI-022). This is an inference from mechanics, not a
  measured density profile.
- Not in the paper: CNT diameter, forest density, mass gain or density after infiltration, sample
  heights for the cantilevers.
