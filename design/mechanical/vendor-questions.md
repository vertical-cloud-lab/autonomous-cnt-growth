# Questions for vendors (for the vendor-landscape child and Sterling)

Drafts that only this module needs are in `outreach/mechanical/` (Netzsch TMA in growth gas; the
University of Utah Nanofab for proof-of-concept access; Rob and Brian on samples and BYU
instruments). The vendor-landscape child (issue 9, task 8) owns the general vendor drafts; please add
these questions to its nanoindentation and motion drafts rather than sending a second message.

## Every nanoindenter or tester maker (Bruker, KLA, Alemnis, FemtoTools, Anton Paar, Micro Materials, TA Instruments)

1. Can an outside program start a test and read the raw force, displacement and time data (documented
   API or SDK, its license and cost)? (REQ-511; RISK-516; PR 15's RISK-103)
2. Can the head or stage be mounted beside another chamber or a robot's reach, with samples loaded
   from outside the enclosure (robot loading)?
3. The longest displacement and the highest force with sub-micrometer resolution (our forests are 0.05
   to 3 mm tall and need 0.1 mN to 10 N).
4. Any high-temperature use in hydrogen or hydrocarbon gas, and any precedent on carbon nanotube forests.
5. Budgetary price and lead time; where it is made (REQ-106 on PR 15's branch).

## FemtoTools (MEMS force probes sold separately)

1. Can FT-S probes (up to 2 N) be used in a custom frame, with which controller, and with what
   interface?
2. Is the 800 C FT-S200'000-HT probe usable in flowing hydrogen or a hydrocarbon at near-atmospheric
   pressure?

## Accu-Glass Products (or another bellows feedthrough maker)

1. A KF40 bellows linear feedthrough with an axial load above 150 N, or a pressure-balanced design,
   for low-pressure growth (the PHTL-K40-1's 22 N limits the probe to near-atmospheric growth).
2. Rated cycle life of the PHTL-K40-1 bellows at 1 to 25 mm strokes.

## Transducer Techniques (load cells)

1. Stainless versions of the GSO-100 and GSO-1K; temperature-compensated range; behavior in dry
   hydrogen and ethylene at room temperature.
2. The full-scale deflection (or stiffness) and the unloaded natural frequency of the GSO-100 and
   GSO-1K. (Simulation wave, run 6: they set RISK-525, RISK-526 and REQ-506's frequency range.)

## TA Instruments (Discovery DMA 850, BOM M91; fidelity task 11)

Draft: [`outreach/mechanical/ta-dma850-automation.txt`](../../outreach/mechanical/ta-dma850-automation.txt)
(not sent). The same company has [`outreach/vendors/43-ta-instruments.txt`](../../outreach/vendors/43-ta-instruments.txt)
(TGA and magnetic suspension balance for the in-situ mass): Sterling may send the two together.

1. Is the furnace motorized or opened by hand, may a robot open it without affecting the warranty,
   and can TA fit a motorized lid? (RISK-519)
2. Is there a furnace-open signal that TRIOS or an outside program can read?
3. Can TRIOS start a stored procedure from a command line or API once a robot has loaded a sample?
   (REQ-511; RISK-516)
4. The installation drawing: body width and depth, the three-point clamp's axis depth from the front
   face, and the furnace hinge location (the model's largest uncertainties, 30 and 25 mm).
5. Is the 38 cm site figure the body or the clearance? (The bench reserves 38 x 47 cm, 31 cm to the
   wall and 686 mm of headroom: DEC-521.)
6. Is a four-point bending fixture available? (REQ-507's four-point mode)

## KLA (Nano Indenter G200X, BOM M90; fidelity task 10)

The G200X site, lid and robot-loading questions are merged into
[`outreach/vendors/13-kla-nano-indenter.txt`](../../outreach/vendors/13-kla-nano-indenter.txt) as its
questions 6 to 8 (not sent). (RISK-520; RISK-516)

## NETZSCH (TMA 512 Hyperion Supreme, BOM M92; fidelity task 11)

[`outreach/mechanical/netzsch-tma-growth-gas.txt`](../../outreach/mechanical/netzsch-tma-growth-gas.txt)
now also asks for the external dimensions or site-preparation sheet (hoist travel, sample height with
the furnace raised) and whether Proteus or an outside program can raise the hoist and start a method.

The reconstruction (run 5, PR 40) adds five layout and loading questions, drafted in
[`outreach/mechanical/netzsch-tma-integration-questions.txt`](../../outreach/mechanical/netzsch-tma-integration-questions.txt)
(not sent): what the 650 mm height is measured to, the hoist's full travel, whether the swivel can be
driven or held part way, where the gas and power connections are (and the H2Secure tube's length), and the
H2Secure gas path on the Supreme.
