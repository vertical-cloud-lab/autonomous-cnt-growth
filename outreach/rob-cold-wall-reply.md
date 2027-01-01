# Questions for Rob after the call of 2026-12-28 (cold wall and catalyst)

Draft only, for Sterling to edit and send, or to bring to the meeting in early January. Nothing here has been sent.

> **Partly outdated (2026-12-31, issue 119).** Rob has since proposed sputtered iron on cleanroom alumina (PR 114) and
> Sterling agreed (DEC-210), so the e-beam module, its room size and its three-phase circuit below no longer apply;
> the questions about cold-wall systems and about coupons waiting in air still do. Rob's open questions on the sputter
> module are in [`design/substrate/sputter-module/README.md`](../design/substrate/sputter-module/README.md), section 11.
Updated by the issue 84 run of 2026-12-29: the call answered "what went wrong" and part of "which systems", so
those questions are cut. The first version (2026-12-15, a reply to Rob's comment on the v4 video at 2:14, with five
questions and a short comment-thread reply) is in this file's git history.

**What Rob has answered** (relayed by Sterling, a paraphrase, not a quote): his group had a lot of trouble with
cold-wall systems across different low-pressure CVD setups. Material deposited where it shouldn't, even on the
wires, which could cause shorts, and plasma arcing came up. In other facilities he has seen, cold-wall furnaces
often sat idle much more than hot-wall ones. He really liked depositing the catalyst by e-beam in place, so the
closed loop can change it along with the growth conditions.

## Email (or the list for the meeting)

Subject: Cold wall and e-beam catalyst: four questions

---

Thanks for the call, Rob. Two things changed.

The hot-wall tube stays our proposed baseline. Your deposits on the wires match the parts our cold-wall cell would put in the gas: its heater, leads and thermocouple. The tube has none.

We'd propose the e-beam evaporator as its own module that the robot serves, so the loop can choose each coupon's Fe and Al2O3.

Four questions:
1. Where did deposits build up in those systems, and after how many runs did they cause trouble?
2. Was the arcing from a plasma or from the heater's supply, and at what pressure?
3. How long do your coupons wait in air between e-beam and growth? Has the wait ever changed forest height?
4. In our simulation, ten pre-made films did as well as choosing each coupon's film. Which catalyst questions would need films chosen per coupon: Fe under 1 nm, thin Al2O3, wedges, or the anneal?

Could we still try the camera through the end of your tube furnace?

---

## Notes for Sterling (not part of the message)

- **Cut, because Rob answered them:** "What went wrong?" (deposits, shorts, arcing, idle time) and most of
  "Which systems?" (several low-pressure CVD setups).
- **Cut, because they matter less with the hot-wall tube as the baseline:** "Was it heated only from below?",
  "Was the gas preheated?" and "How did you measure substrate temperature?". They tested today's cold-wall cell
  against de Villoria et al. 2009 (RISK-342). Ask them only if Rob wants to keep the cold-wall cell in play (DEC-301
  stays his and Sterling's).
- **Why these four:** question 1 sets how often a cold-wall cell would need cleaning, the one number the downtime
  sweep had to assume ([`design/growth/options/cold-wall-experience/README.md`](../design/growth/options/cold-wall-experience/README.md),
  section 3). Question 2 checks the claim that arcing does not carry over to a near-atmospheric, plasma-free cell
  (section 2). Questions 3 and 4 are the catalyst study's open inputs: no controlled study of air exposure between
  deposition and growth was found, and in the twin per-coupon films found no taller forest than ten lots (72 %
  against 69 % of the tallest after 140 runs), so the evaporator's case rests on catalyst questions that ten films
  cannot answer, which Rob is best placed to name
  ([`design/substrate/catalyst-module/README.md`](../design/substrate/catalyst-module/README.md), sections 4 and 6).
- **The room:** the fit check puts option C and the evaporator in about 8.4 × 5.1 m, against the 6.0 × 4.65 m
  drawn for Rob's lab (C alone needs about 6.0 × 5.1 m), and the evaporator adds a 208 V three-phase circuit
  ([`design/substrate/catalyst-module/README.md`](../design/substrate/catalyst-module/README.md), section 5). Worth
  raising in person if Rob's lab is the room.
- **The camera question** is POC-IS-01's stage T (looking in through the end of his tube, no change to his
  furnace), still open from the first version.
- **Cringe-filter** (0.2.0, `cringe-filter lint --context email`): 0 findings on the message (166 words, against the
  email context's 170-word budget).
