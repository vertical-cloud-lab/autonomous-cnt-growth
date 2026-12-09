# Action items: 2026-12-08 debrief with Rob Davis and Brian Jensen

Taken from [`corrected.md`](corrected.md) (v2); times point into the recording. These are what Sterling
recalled in his memo, not minutes agreed by everyone. `[Brackets]` mark transcript guesses.

## Who said they'd do what

| Who | Action | When | Time |
|---|---|---|---|
| Rob | Lead the proposal as PI | MRI window, Jan 4–29, 2027 | 05:25 |
| Rob | Reach out to Don Futaba | Not stated | 06:23 |
| Brian | Watch the video of Sterling's MRS talk ([shared] link) | "At some point" | 06:48 |
| Sterling | Go "a bit wild" exploring the instrument with the LPBF protocol: what it looks like, specific parts, bill of materials, costing, lead times, everything the build needs | Before the deadline | 04:36 |
| Sterling | Help as much as he can with the technical work | Ongoing | 05:28 |
| Sterling | Follow up with Rob on which scientific questions only this instrument can answer | Not stated | 04:08, 07:18 |
| Sterling | Get the [Kuali record] started for the proposal | Before Jan 29, 2027; see the internal-routing date below | 05:46 |
| Sterling | Explore what simulations of CNT growth could be run (molecular dynamics or otherwise) | Not stated | 06:58, 07:46 |
| Sterling | Make the system design iterative and self-checking on processing and assembly | Ongoing | 07:52 |
| Sterling | Ask for example MRI proposals and crowdsource; ask Taylor [Sparks] for one or two | Not stated | 09:47 |
| Sterling | Run the proposal prose through cringe filtering | Before drafts circulate | 10:04 |
| Unassigned | Vendor interactions: specifications, 3D dimensions and measurements ("nice if somebody else could take on") | Not stated | 05:06 |
| Unassigned | Ask vendors what they sell, what they could do, cost, capabilities, lead time and precedent | Not stated | 08:04 |
| Unassigned | Order automation (some kind of autofill) and consolidating to few vendors (DigiKey, McMaster-Carr and the like) | Not stated | 05:48 |
| Unassigned | Make Benji [Maruyama] aware of the project | Not stated | 06:43 |

Per [CLAUDE.md](../../CLAUDE.md), `@claude` runs never contact anyone: any message above that Claude
drafts goes under `outreach/` for Sterling to send.

## Open questions

1. **Rob's question, the one the proposal hangs on:** which scientific questions need answering and can
   *only* be answered by this custom instrument, rather than by a commercial CVD system (04:08, 07:18)?
   Sterling said this is the part he is least placed to weigh in on, so it needs more conversations
   with Rob.
2. Which in-situ characterization serves those questions: optical, laser-based, something else (02:52)?
3. Porosity is of high interest. Is weighing the [deposit] after growth precise enough, or does it need
   an in-situ measurement (03:33)?
4. Which mechanical tests are worth building in (01:41–04:06):
   - nanoindentation, possibly with a custom (square?) indenter that pierces the forest while it grows;
   - oscillatory or cyclic loading (Rob);
   - three-point bending of forests grown on thin stainless steel foil, to separate out the CNT response
     (Rob);
   - infiltrated versus un-infiltrated specimens, since testing un-infiltrated forests may be hard.
5. Which growth variables need autonomous control: ethylene and other gas ratios, deposition thickness,
   substrate type (03:13)?
6. Does CNT-growth simulation fit molecular dynamics, or another method (06:58)?
7. What will the whole system cost (04:31)?
8. Who handles vendor interactions (05:06)?
9. AI-native scope (08:31–09:41): Claude with SSH access over Tailscale; a UR10e/UR12e arm on a MiR250
   mobile base; autonomous prototyping and assembly. What do the arm and base add to the budget, and
   what do they let the instrument do that it couldn't otherwise?
10. Transcript guesses only Sterling can settle (see the table in [`corrected.md`](corrected.md)): the
    [Kuali record] at 05:46 (v1 had "Claude repo"), [Brian] proposing nanoindentation at 01:41, "with
    some [prods] [on our side]" at 09:00, "[with Rob]" at 07:34, Benji [Maruyama] and Taylor [Sparks].

## Dates

| Date | What | Source |
|---|---|---|
| Nov 8–13, 2026 | AVS 72, Pittsburgh: where Rob likely saw autonomous ALD | [avs72.avs.org](https://avs72.avs.org/) |
| Nov 29 – Dec 4, 2026 | MRS Fall Meeting, Boston: Sterling's talk ("last week") | [mrs.org](https://mrs.org/meetings-events/annual-meetings/archive/meeting/2026-mrs-fall-meeting---exhibit) |
| Dec 8, 2026 | Meeting with Rob and Brian; this memo | Recording |
| Dec 9 and 10, 2026 | NSF MRI town halls | [NSF MRI program page](https://www.nsf.gov/funding/opportunities/mri-major-research-instrumentation-program) |
| Jan 4, 2027 | NSF MRI window opens (NSF 27-500) | [Solicitation](https://www.nsf.gov/funding/opportunities/mri-major-research-instrumentation-program/nsf27-500/solicitation) |
| About Jan 14, 2027 | Proposal complete in Kuali Research, *if* BYU's rule for MRI (ready "10 business days before the institutional deadline") still applies; Jan 18 is Martin Luther King Jr. Day. Confirm with BYU Research Development | [BYU Research Development](https://researchdevelopment.byu.edu/limited-submission-opportunities-nsf-major-research-instrumentation) (page still shows the old Oct–Nov window) |
| Jan 29, 2027, 5 p.m. local | NSF MRI window closes | [Solicitation](https://www.nsf.gov/funding/opportunities/mri-major-research-instrumentation-program/nsf27-500/solicitation) |
| Oct 18 – Nov 19, 2027 | Next MRI window, if January slips | Same |

NSF 27-500 in brief: requests from $100,000 to $4 million; no limit on proposals per organization (so no
BYU internal competition is needed for MRI this round); voluntary committed cost sharing is prohibited.
