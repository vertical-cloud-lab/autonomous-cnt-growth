# Search and access log: Run 10 main thread (2026-12-11)

Each topic folder keeps its own query log (`<topic>/sources.md`) for the searches its helper ran.
This file covers the main thread: Edison, the lab Pi browser, the publisher pages that stopped at a
bot check, and the vendor pages. Times are UTC.

## Edison

| Time | What | Result |
|---|---|---|
| 05:25 | `edison_client` import | failed, `No module named 'lmi.config'` |
| 05:26 | `api.platform.edisonscientific.com/auth/login` | HTTP 403 |

Not retried. The five queries that would have run are in [`edison/README.md`](edison/README.md).
Every dataset here comes from the manual searches.

## The lab Pi browser

How it ran:

- Xvfb on display :99.
- An SSH SOCKS tunnel through the CubXL Pi. The tunnel check reported the exit network by
  organization only.
- Plain Google Chrome with its own profile in `/tmp` and `--proxy-server=socks5://127.0.0.1:1080`.
  No Playwright, CDP or remote debugging.
- Input by `xdotool`: typed URLs, clicks and scrolls, with pauses of several seconds.
- Pages were read from screenshots and from select-all and copy.
- No sign-ins and no captcha solving.

| Time | Site | Page | Outcome |
|---|---|---|---|
| 05:33 | Google Scholar | search "in situ height kinetics carbon nanotube forest ethylene termination" | captcha; stopped, and Scholar was not used again this run |
| 05:33 | ACS (pubs.acs.org) | Meshot 2009, 10.1021/nn900446a | "Just a moment..." bot check; stopped |
| 05:34 | Wiley | Norinaga 2008, 10.1002/kin.20302 | "Just a moment..." bot check; stopped |
| 05:34 | Elsevier (doi.org to ScienceDirect) | 10.1016/j.carbon.2013.06.083 | "Just a moment..." bot check; stopped |
| 05:35 | Springer | 10.1007/s00339-005-3256-7 | "Client Challenge" page; stopped |
| 05:35 | AIP | Meshot and Hart 2008, APL 92, 113107 | "Just a moment..." bot check; stopped |
| 05:35 | RSC | 10.1039/c3nr34067h | "Just a moment..." bot check; stopped |
| 05:37 | typeset.io (SciSpace) | Amick et al. 2005 reprint (CloudFront 403 from the runner) | PDF downloaded and read (see `vibration/sources.md`) |
| 05:39-05:43 | BYU ScholarsArchive | etd/7733 (Sypherd 2019 thesis); the Download button sat behind a cookie banner, so the direct `viewcontent.cgi` link was opened | PDF read (see `infiltration/`) |
| 05:44 | DwyerOmega | SMPW-K-F product page and its spec sheet | values in `thermal/lab-browser-values.md` |
| 05:45 | Chemours (viton.com) | products page | service-life table not found; see `thermal/lab-browser-values.md` |
| 05:47 | Kurt J. Lesker | VPZL-450 part page and the Kodial viewport family page | values in `thermal/part_ratings_compiled.csv` and `VERIFICATION.md` |

**Result:** this run could not read publisher full text through BYU's network. Every major
publisher stopped at a bot check at the first article. So the datasets rest on open copies:

- theses (MIT DSpace, BYU ScholarsArchive, UVA Libra);
- OSTI and PubMed Central;
- author and institutional repositories;
- open-access articles under CC BY.

Some papers had no open copy. Those are listed in the `needs-full-text.md` files, so a later
session with library access can check them.

## Direct fetches from the runner

| Time | What | Result |
|---|---|---|
| 05:34 | Crossref, Norinaga, Janardhanan and Deutschmann, ethylene pyrolysis | DOI confirmed |
| 05:37 | Europe PMC full-text XML, PMC12750536 (Aurenzi 2025, CC BY) | read; model inputs noted in `furnace/references.md` |
| 05:38 | Crossref, Amick et al. title | DOI 10.1117/12.617970 |
| 05:45 | Chempoint copy of the Viton aerospace white paper | read; no hours-at-temperature table |
| 05:46 | Lesker VPZL-450, Accu-Glass 15D-4TC2P-450, MTI OTF-1200X-S and HeatWave Labs (cathode.com) pages | Accu-Glass, MTI and HeatWave answered (HTTP 200) and were read directly; Lesker gave no HTTP response and was read in the lab browser |
| 05:48 | MTI's "Temp. Distribution" image (Shopify CDN) | digitized, `furnace/digitize_mti_profile.py` |
| 05:50 | Crossref, 10.1021/acs.iecr.5c04214 | metadata confirmed |

## What is not committed

No publisher PDFs, no vendor PDFs and no screenshots. Downloads stayed in `/tmp` and were deleted at
the end of the run. The repo holds DOIs and links, short quotes, the numbers taken from each source,
and the scripts that took them.
