# Robotics outreach drafts (issue 23)

Drafts only. Nothing here has been sent; Sterling reviews and sends.

| File | To (role) | BOM lines | What the answer settles |
|---|---|---|---|
| [`mir-ur-mobile-cobot-quote-request.txt`](mir-ur-mobile-cobot-quote-request.txt) | MiR / Universal Robots authorized distributor | R1, R2, R7, R11, XR1; options R13, R14 | The MC250 price (now a $110,000 to $170,000 build-up, not a quote), lead time, whether the UR12e-1300 and CB7 fit the MC250, interfaces, safety documents, and a demo or loan for POC-702 and POC-703 |
| [`enabled-robotics-mc250-payload-envelope.txt`](enabled-robotics-mc250-payload-envelope.txt) | Enabled Robotics, through the MiR / UR distributor | R1 | Whether the MC250 with a folded UR12e sits inside the MiR250's payload envelope (reconstruction run 16, PR 40: the estimated center of mass is behind its rear limit), and the module's own limits |

## Notes for Sterling (not part of the message)

- **Why one distributor:** consolidation (CLAUDE.md). MiR and UR are both Teradyne companies and
  many distributors carry both; many UR distributors also sell Robotiq grippers. If the distributor
  can't quote the Hand-E, Robotiq's own distributor list is the fallback.
- **Alternatives already priced** (BOM options): a fixed UR12e-1300 on a pedestal (R1a, R12),
  FANUC CRX-10iA/L from McMaster-Carr (R1c, part 7714N12), FANUC IMR250 (R1d).
- **The reply date** (January 8, 2027) leaves time before the NSF window closes on January 29; BYU's
  internal routing deadline may need it earlier.
- If they offer a demo, POC-702's plan (docking plus fiducial correction, 30 dockings at each of two
  stations) is what to ask them to run.
- cringe-filter (email context) passes with one warning: at 329 words the draft is long for an
  email. It's a quote request with seven questions; cut any you don't need.
