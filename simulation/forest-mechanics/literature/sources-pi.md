# Sources read through the lab Pi (Run 6, forest mechanics)

Every query and page visited for `pi-fulltext-notes.md`, in order. The browser (Chrome on a virtual
display, driven only by plain mouse and keyboard input) went out through the lab Pi's SOCKS tunnel, so
publishers saw BYU's network. Exit network checked by organization only: AS6510 Brigham Young
University. No sign-ins, no captcha solving. Date for every entry: 2026-12-11.

Outcome codes: `read` (full text read), `abstract-only`, `paywalled` (no full text even from BYU's
network), `captcha` (site stopped for the rest of the run), `blocked` (refused, 403), `metadata` (DOI
lookup only).

| # | Engine or site | Query or DOI | Date | Outcome | Notes |
|---|---|---|---|---|---|
| 1 | Crossref API (runner, plain fetch) | DOI lookups for papers b, g, h, i | 2026-12-11 | metadata | b: 10.1016/j.jmps.2011.05.002, plus an erratum 10.1016/j.jmps.2012.06.002 (JMPS 60, 1753-1756, 2012); g: 10.1016/j.carbon.2011.04.066; h: 10.1109/JMEMS.2014.2312847; i: 10.1038/nnano.2007.186 |
| 2 | Google Scholar (Chrome through the Pi) | home page `scholar.google.com`, before any query | 2026-12-11 | captcha | Redirected to Google's "unusual traffic from your computer network" reCAPTCHA page on the first page load. Per the run rules, Scholar was dropped for the rest of the run; none of the three planned queries was run. |
| 3 | OpenAlex API (runner, plain fetch) | open-access status of all nine DOIs plus the erratum | 2026-12-11 | metadata | All ten listed as closed access with no open location (so all were tried through the Pi). DOIs for d, e, f from Crossref: d 10.1016/j.carbon.2011.03.043; e 10.1007/s11340-012-9609-1; f 10.1016/j.carbon.2013.09.013 |
| 4 | Wiley Online Library (Chrome through the Pi) | doi.org/10.1002/adfm.201000305 (paper a) | 2026-12-11 | captcha | Redirected to advanced.onlinelibrary.wiley.com, which showed a Cloudflare "Verify you are human" checkbox. Not clicked; Wiley dropped for the rest of the run. |
| 5 | ScienceDirect (Chrome through the Pi) | doi.org/10.1016/j.jmps.2011.05.002 (paper b) | 2026-12-11 | captcha | Redirected to the ScienceDirect article page, which showed an "Are you a robot?" Cloudflare challenge. Not clicked; ScienceDirect dropped for the rest of the run, so papers b (and its erratum), d, f and g could not be read from the publisher. |
| 6 | nature.com (curl through the Pi) | nature.com/articles/nnano.2007.186.pdf (paper i) | 2026-12-11 | abstract-only | Returned the article page with "Access through your institution" and "Buy or subscribe": not entitled from this network. Abstract read from the page. |
| 7 | link.springer.com (curl through the Pi) | Springer PDF for 10.1007/s11340-012-9609-1 (paper e) | 2026-12-11 | read | Full 4-page PDF served to BYU's network; kept in /tmp only. |
| 8 | science.org (Chrome through the Pi) | doi.org/10.1126/science.1118957 (paper c) | 2026-12-11 | captcha | Cloudflare "Verify you are human" checkbox on the article page. Not clicked; science.org dropped for the rest of the run (main text and supporting material unread). |
| 9 | IEEE Xplore (Chrome through the Pi) | doi.org/10.1109/JMEMS.2014.2312847 (paper h), then the page's PDF button | 2026-12-11 | read | Page showed "Access provided by: Brigham Young University"; PDF downloaded by the browser to /tmp only. |
| 10 | DataCite API (runner, plain fetch) | Caltech theses by Hutchens and Raney | 2026-12-11 | metadata | Hutchens 2011 thesis doi 10.7907/BPW6-Z145; Raney 2012 thesis doi 10.7907/25R0-JT92 |
| 11 | WebSearch (runner) | "Hutchens thesis Caltech carbon nanotube forests compression buckling 2011" | 2026-12-11 | metadata | Found the thesis record and PDF link. |
| 12 | thesis.library.caltech.edu (runner, then curl through the Pi) | Hutchens thesis PDF | 2026-12-11 | blocked | Connection timed out from the runner and the Pi closed the SOCKS connection; the same files are served from thesis.caltech.edu. |
| 13 | thesis.caltech.edu (runner, plain fetch) | thesis.caltech.edu/6454 (Hutchens 2011 thesis, open access) | 2026-12-11 | read | 145-page PDF; Chapters 4 and 5 are papers a and b. Used in place of the blocked journal versions. |
| 14 | thesis.caltech.edu (runner, plain fetch) | thesis.caltech.edu/7009 (Raney 2012 thesis, open access) | 2026-12-11 | read | 239-page PDF; Section 3.1 reproduces paper g. Used in place of the blocked journal version. |
| 15 | WebSearch (runner) | "Continuum analysis of carbon nanotube array buckling enabled by anisotropic elastic measurements and modeling" pdf | 2026-12-11 | metadata | No full text found; only abstract pages (paper f). |
| 16 | WebSearch (runner) | "Buckling initiation and displacement dependence in compression of vertically aligned carbon nanotube arrays" pdf OR thesis Stony Brook | 2026-12-11 | metadata | Found Cao's 2010 Stony Brook M.S. thesis and the CaltechAUTHORS record for paper b. |
| 17 | authors.library.caltech.edu (runner, plain fetch) | CaltechAUTHORS record for 10.1016/j.jmps.2011.05.002 | 2026-12-11 | metadata | Files restricted (metadata only). |
| 18 | commons.library.stonybrook.edu (runner, then curl through the Pi) | Cao 2010 thesis PDF (viewcontent) | 2026-12-11 | blocked | Cloudflare "Just a moment" page (HTTP 403) on both routes; browser not tried. |
| 19 | dspace.sunyconnect.suny.edu (runner, plain fetch) | DSpace record 464bc0ce-6157-40eb-b1e6-1730172545cc, original bitstream | 2026-12-11 | read | Cao 2010 Stony Brook M.S. thesis (open access), used in place of paper d. |
| 20 | OpenAlex API (runner, plain fetch) | abstracts for 10.1126/science.1118957, 10.1016/j.carbon.2013.09.013, 10.1038/nnano.2007.186 | 2026-12-11 | abstract-only | Abstract found for c only. |
| 21 | experts.illinois.edu (runner, WebFetch) | publication page for paper f | 2026-12-11 | blocked | HTTP 403. |

After entry 19 the browser, the SOCKS tunnel and the virtual display were stopped. Downloaded PDFs were
kept in /tmp only and are not in the repo.
