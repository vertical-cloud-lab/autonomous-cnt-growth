# Work log: vendors

Newest at the top. One entry per session or agent run; approvals live in
[`decisions.csv`](../decisions/decisions.csv), not here.

## 2026-12-09: agent run ([Actions run 48254373199](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/48254373199))

- **Asked for:** [issue 26](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/issues/26), task 10 of 10 from the
  [issue 9 kickoff](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/issues/9): a vendor landscape for CVD
  systems, nanoindentation, in-situ optics, robots and gas safety, and one unsent inquiry draft per vendor.
- **Changed:**
  - 3af824e: the checker.
  - 3895ed5: CVD and robot notes, DEC-901 to DEC-906.
  - 76bacd9: gas notes.
  - 71beee4: nanoindentation notes.
  - 55c90ea: in-situ optics notes, `vendors.csv`, 57 drafts.
  - 1a7a869: `landscape.md` with tables generated from the CSV.
  - The commit that adds this entry: the README and DEC-907 to DEC-909.
- **Found** (sources in `lookups/` and `landscape.md`):
  - CVD Equipment stopped taking new system orders on 2026-09-10.
  - The only documented reducing-gas nanoindentation is Bruker's AN1510 (5% hydrogen in argon,
    800 °C), and Bruker's TI 990 is the only indenter with a documented external API.
  - Forest incandescence saturated the Raman spectrometer on AFRL's ARES (Waelder et al. 2024).
  - AIST's 2026 preprint calls for in-situ Raman, and Rob coauthored AIST's 2015 in-situ growth
    paper.
  - Hart's Robofurnace (2013) already automated CVD sample handling.
  - NSF 27-500 has no domestic-manufacture rule.
  - Duty-free entry (15 CFR 301) has recent nanoindenter precedents (UC Santa Barbara, Dartmouth).
- **Decided (working):**
  - The drafts were composed from one shared skeleton plus per-vendor content with a writing aid
    kept outside the tree. The `.txt` files are the deliverable and are meant to be edited by hand.
  - Drafts are numbered by category.
  - Vendors found but not drafted stay in the table (DEC-907).
- **Unsure / blocked:**
  - Edison returned 403, so there was no Edison pass (manual research only).
  - The shared web-search quota ran out, so some claims rest on search snippets (labeled).
  - Pages blocked to the runner were not retried through the lab Pi: KLA, Anton Paar, Deben,
    Thorlabs, Edmund, LMI, Netzsch.
  - Many prices are estimates.
  - The Planck and pyrometer-drift figures in the optics notes are our own calculations, not
    checked by a second pass.
  - Contact routes for KLA, Anton Paar and TA Instruments were not verified, and Keyence quotes
    only after a sign-in.
- **Next:**
  - Sterling reviews the drafts and sends them in the order in `landscape.md` section 9.
  - A follow-up run retries the blocked pages through the Pi.
  - Replies go to `bom/quotes/`.
  - A literature pass on in-situ mass and pyrometry during forest growth.
  - A cheap proof-of-concept on Raman thermal background at 650 to 800 °C before any Raman
    purchase.
- **Time:** agent about 1 h (07:43 to 08:45 UTC) on research, drafting and checks; person
  hands-on 0 h.
