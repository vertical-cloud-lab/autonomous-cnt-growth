# Draft reply to Rob's cold-wall comment on the v4 video (2:14)

Draft only, for Sterling to edit and send. Nothing here has been sent. Written by the agent run for issue 84
(child 1), 2026-12-15. There are two versions: an email with the questions, and a short reply for the video's
comment thread that points to the email.

Rob's comment: "I'm concerned about having a cold wall reactor for the carbon nanotube growth. I know the optics
are nice, but the cold wall reactors are kind of tough to deal with. We've had a lot of problems with them in the
past. … Cold wall reactors are pretty tricky compared to hot wall furnaces."

## Email

Subject: Cold wall: what changed, and five questions

---

Thanks, Rob. This changed the design.

Since v4 a tube furnace preheats the gas, which the cold-wall cell barely heats. In our model that raises acetylene at the catalyst from 29 to 576 ppm (gas at 750 °C); we haven't measured it yet.

The closest failure in the cold-wall papers was a sample heated only from below: sparse, unaligned forests until a top heater was added (de Villoria et al. 2009). So we now propose a hot-wall baseline: a tube furnace like yours, with a camera slot and a load lock. The cold-wall cell, heated from both sides, stays as the challenger. A small test in your lab would decide.

About your group's cold-wall systems:
1. Which systems, and what heated the sample?
2. Was it heated only from below?
3. Was the gas preheated, and to what temperature?
4. What went wrong?
5. How did you measure substrate temperature, and how far off the setpoint was it?

Could we try the camera through the end of your tube furnace?

---

## Short reply for the comment thread

---

Thanks, Rob, this changed the design. We now propose a hot-wall tube furnace with a camera slot and a load lock as the baseline. The cold-wall cell, heated from both sides, becomes the challenger. I'll email you a few questions about your group's cold-wall systems: what heated the sample, what went wrong and how you measured its temperature.

---

## Notes for Sterling (not part of either message)

- **Sources:** the acetylene numbers are ping J's coupled model, BYU recipe A at 1200 sccm with the button at
  950 °C and the gas leaving the preheat tube at 750 °C
  ([`simulation/coupled-cht/README.md`](../simulation/coupled-cht/README.md), "Cantera in the loop"). The
  literature and questions are from
  [`research/edison/2026-12-15-cold-vs-hot-wall/README.md`](../research/edison/2026-12-15-cold-vs-hot-wall/README.md),
  sections 3 and 6. The design is in [`design/growth/options/`](../design/growth/options/README.md); the test in
  Rob's lab is POC-301's stage C (cell layout, preheat sweep, coupon thermocouple) and the camera question is
  POC-IS-01's stage T (looking in through the end of his tube, no change to his furnace).
- **What "propose" means here:** DEC-340 is agent-proposed. DEC-301 (today's cell) stays Rob's and Sterling's
  to settle.
- **If Rob asks what the model says about the three layouts** (added by the retry run, after the coupled model
  ran on B and C; simulated, coarse mesh, unmeasured;
  [`simulation/coupled-cht/options/`](../simulation/coupled-cht/options/README.md)): across a 15 mm coupon, the
  hot-wall tube holds 1.9 K, today's cell 12.1 K and the cell heated from both sides 33.6 K. The hot-wall tube's
  2 in. preheater keeps the gas 4.2 s at 750 °C, and at 850 and 950 °C the model has it over-cracking the feed,
  so its useful preheat is off to 750 °C. Neither number changes the email above.
- **Cringe-filter** (0.2.0, `cringe-filter lint`): the email has 0 findings in the `email` context (170 words,
  at its budget); the short reply has 0 findings in the `message` context (58 words). The first draft had 281
  words, bold headings and an "X, not Y" sentence; all three are gone.
