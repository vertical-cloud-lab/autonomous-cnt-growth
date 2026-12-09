# Shared-use and broad-access plan

Draft for the Instrument Management Plan and Broader Impacts of the MRI development proposal
(NSF 27-500). Status (2026-12-09): **agent-drafted; nothing here is agreed.** Rob and Sterling decide
the allocation, the staffing and the fee policy. BYU's research office decides the recharge rules. BYU
EHS decides the safety prerequisites. Every number marked *agent-proposed* is a first guess.

REQ-105 is from the national-priorities pull request (PR 15, open). REQ-916 and REQ-919 to REQ-941
are in [`design/safety/requirements.yaml`](../design/safety/requirements.yaml).

## What the solicitation asks for

The Instrument Management Plan must describe the space, who operates and maintains the instrument,
user training, how access is allocated, how new users are attracted and supported, and the expected
usage and downtime. A development proposal must also confirm shared use at the end of the award. Above $1.4 million the
proposal must address regional or national impact and give concrete plans for external users. NSF
accepts no letters from potential users. (NSF 27-500, summarized in
[`nsf-27-500.md`](../.claude/skills/proposal-consistency-check/nsf-27-500.md).) This plan covers each
item.

## Who will use it

Rob Davis (BYU Physics) and Brian Jensen (BYU Mechanical Engineering) work on
carbon-nanotube-templated microfabrication, in which a patterned nanotube forest is the framework for
high-aspect-ratio MEMS (Hutchison et al., *J. Microelectromech. Syst.* 19 (2010),
doi:[10.1109/JMEMS.2009.2035639](https://doi.org/10.1109/JMEMS.2009.2035639)). Sterling Baird (BYU
Mechanical Engineering) builds autonomous laboratories and the software that plans their experiments.

Other BYU groups need nanotube forests with known growth histories, or a test bed for closed-loop
experiments: materials, chemistry, mechanical engineering and the capstone program. Outside BYU, the
likely users are groups at Utah universities and colleges with no CVD growth capability of their own,
groups elsewhere that study nanotube growth or forest mechanics, and companies that make or use
nanotube materials. Most of them will use the instrument remotely (below), so distance does not limit
who can take part.

The proposal will describe these groups by research area and need. It will not use letters from
potential users, which NSF does not accept.

## How people get access

| Mode | Who | What they can do | Prerequisites |
|---|---|---|---|
| **Open data** | anyone | download the recipe of every run, in-situ measurements, mechanical test results and metadata in the documented format of the instrument | none |
| **Remote recipe** | any approved researcher, at BYU or elsewhere | submit a growth recipe and a measurement plan as a file. Software checks it against the operating envelope and it joins the queue; staff or the robot load the substrate, and results come back as data | a short online course on the recipe format and the operating envelope (*agent-proposed*); no lab access |
| **Trained operator** | BYU researchers and visiting researchers | load and unload, start runs inside the envelope during staffed hours, run mechanical tests | BYU lab safety training, the instrument SOP, two supervised runs (REQ-940) |
| **Instrument staff** | the instrument manager and designated staff | everything above, plus self-tests, detector bump tests, leak tests, cylinder changes, maintenance, and proposing envelope changes to EHS | the above plus the BYU EHS flammable gas, laser and lockout training as EHS requires |

Remote users submit recipes only. No one outside the lab controls hardware directly. The hardwired
interlocks, the operating envelope and the queue apply to every recipe, whoever writes it
([`design/safety/interlocks.md`](../design/safety/interlocks.md), REQ-920, REQ-940). Unattended or
overnight runs start only after BYU EHS approves them (risk RISK-953).

## Allocation

At least 25 % of scheduled instrument time goes to users outside the PI groups, including users
outside BYU (REQ-105, *agent-proposed*). The rest goes to research in the PI groups and to planned maintenance
and self-tests, about one day a month at first (*agent-proposed*) and then set from the first year's
downtime record. Unused external time returns to the general queue two weeks ahead
(*agent-proposed*), so the instrument does not sit idle.

An allocation committee reviews requests each quarter: the PI, a co-PI, the instrument manager and
one member from outside the PI groups. Its criteria are scientific merit, readiness of the recipe,
the training of the user, and whether the request needs a change to the operating envelope. Envelope
changes also go to EHS. The instrument manager can approve short requests that fit the envelope
between meetings.

## Who runs and maintains it

An instrument manager, a staff scientist or senior graduate student named in the proposal, keeps
the training records, the self-test and bump-test logs, the queue and the usage record. If that person
is not a PI, co-PI or senior person, the proposal adds their biographical sketch (NSF 27-500).

During the award, the development team builds, commissions and runs the instrument, and the
development budget covers the people who work on the development. After commissioning, BYU's
operations and maintenance commitment letter covers operation for the lifetime of the instrument: space,
staff time, consumables and service, recovered in part through user fees under the BYU recharge rules.
Fees for external users follow the BYU rate-setting process; this plan states no rates.

## Usage and downtime

The instrument records the user, group and affiliation (BYU, other academic, industry), access
mode, recipe, hours and outcome of every session automatically (REQ-941). It also logs downtime by
cause: planned maintenance, faults, safety trips, waiting for parts. The annual report to NSF and the
allocation committee use these numbers:

| Metric | Year 1 target after commissioning (*agent-proposed*) |
|---|---|
| Scheduled hours used | 60 % or more |
| Share of hours to users outside the PI groups | 25 % or more |
| Remote recipes run | 50 or more |
| Unplanned downtime | 10 % or less of scheduled hours |
| Safety trips investigated and closed | 100 % |
| Data sets published in the open format | every completed run, within 12 months unless a user agreement says otherwise |

## Hands-on technical learning

BYU has a long record of undergraduates building and running research instruments. One example is
the 2009 Physics capstone report on nanotube forest growth whose flow settings are this design's
basis ([`design/safety/safety_calcs.py`](../design/safety/safety_calcs.py)). The instrument extends
that record. Undergraduate and graduate researchers build, test and run the subsystems during
development (growth module, in-situ optics, mechanical testing, robot hand-offs), then operate the
instrument and write its procedures; each placement lasts at least a semester. Mechanical engineering
capstone teams can take on bounded parts of the build, such as fixtures, the substrate carrier and test
stands, with real requirements, a bill of materials and checks to work against in the open design
repository. Remote recipe access lets students at colleges without a CVD system design growth
experiments and analyze real data in their coursework or research.

Operator training covers flammable gas, high temperature, lasers, robots and nanomaterials on one
instrument, and students carry those skills to other laboratories and to industry.

## Open by design

The design is public as it is made: CAD, the bill of materials with vendors and part numbers, the
control software, the safety analysis and the assembly instructions. This covers the solicitation's
"knowledge transfer and dissemination of the design". Data use one documented format with complete
metadata, so other groups can reuse them and connect their own planning software through the same
recipe interface. The Data Management and Sharing Plan (2 pages at most) states the repository, the
format and any embargo.

## Fit with national priorities

These passages describe what this plan does. The memo is guidance to federal agencies for their
budget proposals, so the proposal cites it as context and not as a requirement on BYU.

| Passage | Where | How this plan meets it |
|---|---|---|
| "Integration of AI with Scientific Instrumentation. Agencies should build on the Genesis Mission by proposing investments in robotics, automated laboratories, modernization of user facilities to operate within closed-loop AI scientific workflows, …" and "the redesign of these instruments with open interfaces, standardized data formats, and cross-vendor interoperability" | OSTP/OMB M-26-16, p. 6 | Remote recipe access through one documented interface; open data format; open design |
| "When broadly accessible, this infrastructure enables scientists to pursue cutting-edge research and focus on conducting their best science, rather than the time and capital required to build their own infrastructure and facilities." | M-26-16, p. 6 ("Expand World-Class R&D Infrastructure for Broad Use") | Groups without CVD growth use this instrument remotely instead of building their own |
| "… include new infrastructure to achieve the greatest utilization by a broad community of researchers, including the private sector and other non-Federal researchers." | M-26-16, p. 7 | 25 % of time for users outside the PI groups, including industry; usage reported each year |
| "Placements should be substantive, last at least one semester, and provide participants with meaningful access to advanced scientific instrumentation, datasets, and challenges not available in traditional academic settings." | M-26-16, p. 10 ("Expand Hands-On Technical Learning") | Semester-long student roles in building and running the instrument; remote recipe access for students elsewhere |
| "NSF's broadening participation activities, including activities undertaken in fulfillment of the Broader Impacts criterion, and research on broadening participation, must aim to create opportunities for all Americans everywhere." | NSF, Statement of NSF priorities, April 18, 2025 | Access by need and merit through the allocation committee, open to any researcher, with remote access so that geography and institution type do not limit participation |

The memo is in [`reference/policy/`](../reference/policy/README.md). Page numbers are the PDF's
printed page numbers, read on 2026-12-09. The NSF statement was read on its updates page on the same
date.

## Open questions for Rob and Sterling

1. Is 25 % for outside users right, or should it be higher if the request exceeds $1.4 million
   (which needs regional or national impact and concrete external-user plans)?
2. Who is the instrument manager, and is the position in the development budget?
3. Does BYU already run a recharge center that could host the instrument's user fees?
4. Which colleges or companies should be approached about remote access? Outreach drafts would go
   under `outreach/` for Sterling to send.
5. Should the proposal promise unattended runs before BYU EHS has agreed to them (RISK-953)?
