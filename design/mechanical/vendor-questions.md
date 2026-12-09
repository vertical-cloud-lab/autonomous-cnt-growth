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
