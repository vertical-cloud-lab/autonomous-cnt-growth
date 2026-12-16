# The gas train's ends for option C: exhaust, backflow and pressure protection, water addition

Issue 84 (Sterling's ping of 2026-12-16): design the two ends of option C's gas train (the proposed hot-wall
baseline, DEC-340, agent-proposed; PR 87 and PR 89), which today are only placeholders:

- design/safety/bom.csv SF25, "stainless poppet check valve ... or an oil bubbler", at quantity 0;
- `control/envelope.yaml`'s tube pressure limits, "relief and bubbler set the hardware limit";
- `control/cntctl/faults.py` F10, which names "relief valve or oil bubbler on the tube";
- no water delivery for option C, although PR 89's sweep predicts about 7 times taller forests with 100 ppm water.

**Status: work in progress (started 2026-12-16 08:03 UTC).** Everything here is agent-proposed and unreviewed.
