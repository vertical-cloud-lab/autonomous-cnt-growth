# National R&D priorities

What NSF's MRI program points to on national R&D priorities, and the check that the copies here are
the official documents. What they mean for this instrument and the proposal is in
[`proposal/national-priorities.md`](../../proposal/national-priorities.md).

## Source check (2026-12-09)

1. **The MRI page links the memo once.** NSF's [MRI program page](https://www.nsf.gov/funding/opportunities/mri-major-research-instrumentation-program)
   says: "The program especially welcomes proposals for instruments that will advance discovery in one
   or more [national R&D priority areas], including capability for scientifically justified
   integration with SI-enabled workflows." The link text "national R&D priority areas" goes to
   <https://www.whitehouse.gov/wp-content/uploads/2026/07/White-House-Fiscal-Year-2028-RD-Priorities-Memorandum.pdf>
   (HTTP `Last-Modified: Tue, 21 Jul 2026 17:05:13 GMT`, 1,880,339 bytes). "SI-enabled" is NSF's
   wording on both the page and the solicitation; it is probably a typo for "AI-enabled", but quote it
   as written and ask the MRI program office rather than guess (draft question in
   [`outreach/mri-town-hall-questions.md`](../../outreach/mri-town-hall-questions.md)).
2. **Same document as the committed copy.** The file at that URL and the copy Brian attached are
   byte-identical: the same sha256 (below) and no difference under `cmp`. The text was also extracted
   page by page from both with pypdf 7.3.1 and with pdfminer.six 20260107; both extractions match, 14
   pages.
3. **The solicitation names the memo directly.** The Introduction of
   [NSF 27-500](https://www.nsf.gov/funding/opportunities/mri-major-research-instrumentation-program/nsf27-500/solicitation)
   says: "The Major Research Instrumentation (MRI) Program contributes to the national priority to
   Expand World-Class R&D Infrastructure for Broad Use (FY28 Administration R&D Budget Priorities
   Memorandum, NSTM-5/M-26-16), in particular User Facilities for the S&T Ecosystem, by providing U.S.
   organizations with cutting-edge shared-use instrumentation ...". It links the memo twice (Synopsis
   and Introduction).
4. **Other priority documents.** The MRI page's own text links no other priority document. Its
   solicitation's "NSF Priorities" paragraph links NSF's Gold Standard Science page, and every NSF
   page's header links "Updates on NSF Priorities". Both are NSF's own priorities and are public, so
   they are here. Neither the MRI page nor the solicitation links the Genesis Mission executive order;
   the memo cites it (see "Cited, not copied" below).

## Files

| File | What | Source and date | sha256 |
|---|---|---|---|
| [`2026-07-21-m-26-16-fy2028-rd-priorities.pdf`](2026-07-21-m-26-16-fy2028-rd-priorities.pdf) | OSTP/OMB memorandum M-26-16 (NSTM-5), July 21, 2026: *Ushering in a New Golden Age of American Innovation: Fiscal Year 2028 Administration Research and Development Budget Priorities* (Kratsios, Vought). 14 pages. Priority areas (pp. 2-7), R&D priority practices (pp. 8-13), implementation (p. 14). | Brian's attachment, Dec 8, 2026; identical to the whitehouse.gov file above | `27e3f16f41c83dfff983887283ec2e6309134022c963d9c92bc19fd011f4de7a` |
| [`2026-07-21-m-26-16-fy2028-rd-priorities.txt`](2026-07-21-m-26-16-fy2028-rd-priorities.txt) | The memo's text by page (pypdf 7.3.1), for `grep` and for the quote check in the proposal-consistency-check skill. Page 1 is a scan with OCR errors; quote it from the PDF. | Generated 2026-12-09 from the PDF | `24851bc188b14ff1003e6546a4f91960e3b098d7685b1f3d03b1db461f77c209` |
| [`2026-12-09-nsf-gold-standard-science-page.md`](2026-12-09-nsf-gold-standard-science-page.md) | NSF's Gold Standard Science page: the nine tenets from Executive Order 14303, and that reviewers "may also take note of proposals that demonstrate alignment" with them. | <https://www.nsf.gov/policies/gold-standard-science>, linked from NSF 27-500; text snapshot retrieved 2026-12-09 (the page is undated and changes) | `aabacb689da948bdd032eb152420973b4fc6ac959a0a010d923363e97a3d9688` |
| [`2025-08-22-nsf-gold-standard-science-implementation-plan.pdf`](2025-08-22-nsf-gold-standard-science-implementation-plan.pdf) | *Implementation of Gold Standard Science*, NSF's plan submitted to OSTP on Aug 22, 2025. 6 pages. Mostly NSF's own processes; for proposers, p. 3 ties the tenets to the Data Management and Sharing Plan. | <https://nsf-gov-resources.nsf.gov/files/NSF-GSS-Implementation-Plan-2025.pdf>, linked from the page above (`Last-Modified: Fri, 22 Aug 2025`) | `b42fc0052af3ad11227a2b5a69e4d61f64b104bd5191a996c2de54e623679cc0` |
| [`2025-04-18-nsf-statement-of-priorities.md`](2025-04-18-nsf-statement-of-priorities.md) | Statement of NSF priorities, April 18, 2025: Intellectual Merit and Broader Impacts unchanged; broadening-participation work "must aim to create opportunities for all Americans everywhere". Bears on how the broader impacts section is worded. | <https://www.nsf.gov/updates-on-priorities> (site header link); statement only, retrieved 2026-12-09 | `3bc14a8c82b9e72b420323abf37252c99ecf311f43300173ca9b3d58e8a539e7` |

All five are U.S. government works. The two `.md` snapshots are hashed as committed; NSF's live pages
are regenerated on every request, so their HTML has no stable hash.

## Cited, not copied

| Document | Where it comes up | URL |
|---|---|---|
| Executive Order 14363, *Launching the Genesis Mission* (November 2025) | The memo: "pursuant to Executive Order 14363" (p. 4); "build on the Genesis Mission" (p. 6) | <https://www.whitehouse.gov/presidential-actions/2025/11/launching-the-genesis-mission/> |
| Executive Order 14303, *Restoring Gold Standard Science* (May 2025) | NSF's Gold Standard Science page | <https://www.whitehouse.gov/presidential-actions/2025/05/restoring-gold-standard-science/> |
| OSTP, *Agency Guidance for Implementing Gold Standard Science* (June 2025) | NSF's Gold Standard Science page | <https://www.whitehouse.gov/wp-content/uploads/2025/03/OSTP-Guidance-for-GSS-June-2025.pdf> |
| *Science: A New Golden Age* | The memo implements its recommendations (p. 2); not linked from it | none recorded |

All three URLs returned HTTP 200 on 2026-12-09. Copy one here only if the proposal quotes it.

## Brian's note

Brian Jensen found the memo linked from the MRI page and sent it to Sterling and Rob on Dec 8, 2026. He
noted that it says a lot about AI-driven research and discovery, including a section on "Integration of
AI with Scientific Instrumentation", which suggests the proposed system may be well received. The
passages that bear most on this instrument, with page numbers:

- **Integration of AI with Scientific Instrumentation** (p. 6, under "Build the Foundation for a New Era
  of Scientific Discovery", p. 5).
- **AI as an Instrument of Scientific Discovery** (p. 5) and **Scientific Data Generation for AI** (p. 6).
- **Expand World-Class R&D Infrastructure for Broad Use** (p. 6), with mid-scale instrumentation, and
  **User Facilities for the S&T Ecosystem** (pp. 6-7), the part NSF 27-500 says MRI serves.
- **Chemistry and Materials Science** (p. 3) and **Engineering Sciences** (pp. 3-4) under the
  foundational research priority (pp. 2-4); the **Robotics** mission (p. 4).
- **Leverage R&D to Strengthen Regional Manufacturing and Industry** (p. 7).
- R&D priority practices: **Expand Hands-On Technical Learning** and **Support Early-Career
  Researchers** (p. 10), **Drive Greater Integration of Foundational and Applied Research** (pp.
  12-13), **Expand the Use of Non-Federal Cost Share** (p. 13; NSF 27-500 prohibits voluntary committed
  cost sharing, so this one does not carry over).

The section-by-section mapping, with quotes, is [`proposal/national-priorities.md`](../../proposal/national-priorities.md).
