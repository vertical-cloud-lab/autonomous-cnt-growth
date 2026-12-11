# Sources reached through the lab Pi (Run 3, gas-phase chemistry)

Log of every page visited and query typed through the CubXL Pi tunnel on 2026-12-11, for the
gas-phase chemistry run (Run 3 of the simulation wave). The companion summaries are in
[`pi-fulltext.md`](pi-fulltext.md); extracted data are in [`validation_data/`](validation_data/)
(files ending `-pi.csv`).

## How the pages were reached

- Route: a headed Google Chrome on a virtual display (Xvfb) on the GitHub runner, with its traffic
  sent through an SSH SOCKS tunnel to the CubXL Pi over the lab tailnet. Chrome was launched
  normally (own profile, SOCKS proxy flag, no remote debugging, no automation framework, no
  user-agent change) and driven with `xdotool` (mouse and keyboard) at a person's pace; pages were
  read from screenshots of the display. PDFs found in the browser were saved to a temporary folder
  on the runner (never to this repo) and read there.
- Tunnel exit network (organization only): **Brigham Young University**.
- No sign-ins anywhere. Captchas are recorded, never solved.
- Times are UTC.

## Log

| Time (UTC) | Site | Query, DOI or page | Result | Notes |
|---|---|---|---|---|
| 05:28 | ipinfo.io (through the tunnel, curl) | exit network check | ok | exits via Brigham Young University |
| 05:29 | pubs.acs.org (via doi.org) | doi:10.1021/nn900446a (Meshot et al. 2009, ACS Nano) | captcha | Cloudflare "Performing security verification ... Verify you are human" checkbox; waited about 20 s, it did not clear by itself; not clicked; stopped |
| 05:30 | scholar.google.com | home page (before any query) | captcha | redirected to google.com/sorry: reCAPTCHA "I'm not a robot", "unusual traffic from your computer network"; not solved; none of the three target queries could be typed; stopped |
| 05:30 | sciencedirect.com (via doi.org) | doi:10.1016/j.jaap.2009.05.001 (Norinaga et al. 2009, J. Anal. Appl. Pyrolysis) | captcha | "Are you a robot? ... completing the captcha challenge below", Cloudflare "Verify you are human" checkbox; not clicked; stopped |
| 05:31 | onlinelibrary.wiley.com (via doi.org) | doi:10.1002/kin.20302 (Norinaga, Janardhanan, Deutschmann 2008, Int. J. Chem. Kinet.) | ok | article page loaded, "Full Access", institution shown as Harold B. Lee Library (BYU); cookie banner: "Deny Non-Essential" |
| 05:32 | onlinelibrary.wiley.com | doi:10.1002/kin.20302, ePDF reader (/doi/epdf/) | ok | full text (10 pages) displayed in Wiley's reader; read from screenshots |
| 05:32 | onlinelibrary.wiley.com | doi:10.1002/kin.20302, reader's download button (/doi/pdfdirect/) | captcha | Cloudflare "Performing security verification", spinner then "Verify you are human" checkbox; not clicked; tab closed; no PDF saved |
| 05:44 | onlinelibrary.wiley.com | doi:10.1002/kin.20302 article page, Supporting Information section | ok | one file listed: kin20302_suppl_figs.doc (89 KB), "Supporting figures"; no mechanism file |
| 05:45 | onlinelibrary.wiley.com | /action/downloadSupplement for kin20302_suppl_figs.doc | captcha | Cloudflare "Verify you are human" checkbox; not clicked; file not downloaded |
| 05:45 | detchem.com (plain fetch from the runner, not through the Pi; the site does not block runners) | /mechanisms, its search index, and the page "Pyrolysis of ethylene, acetylene, and propylene in CVD of carbon", version 1.0 (March 2005) | ok | the site the 2008 paper names for downloading the mechanism (p. 201); no forms, no sign-in, no license or terms text on the page; the imprint names the provider (omegadot software & consulting GmbH) and says DETCHEM is a registered trademark of Olaf Deutschmann |
| 05:46 | detchem.com (plain fetch) | /mechanisms/pyrolysis-of-ethylene-acetylene-and-propylene-in-cvd-of-carbon-10-march-2005/download/{gm_C2H4_C2H2_C3H6_2005_chemkin.txt, td__C2H4_C2H2_C3H6_2005.txt, gm_C2H4_C2H2_C3H6_2005_detchem.txt} | ok | saved to a temporary folder on the runner (not committed); 66,249 / 75,445 / 64,808 bytes |
| 05:49 | pubs.acs.org (via doi.org) | doi:10.1021/nn101842g (Plata et al. 2010, ACS Nano) | ok | article page loaded with no challenge this time; "Subscribed", institution shown as Brigham Young Univ |
| 05:50 | pubs.acs.org (via doi.org) | doi:10.1021/nn900446a (Meshot et al. 2009, ACS Nano), second visit | ok | article page loaded with no challenge; "Subscribed", Brigham Young Univ; full text read from the HTML page (screenshots) |
| 05:51 | pubs.acs.org | "Open PDF" for doi:10.1021/nn101842g (/ancac3/article-pdf/...) | captcha | Cloudflare "Verify you are human" checkbox; not clicked; tab closed; full text read from the HTML article page instead |
| 05:51 | pubs.acs.org | doi:10.1021/nn900446a, Figure 2 "View Large" (opens the figure image in a new tab) | ok | figure read at 150% zoom; digitized from screenshots kept on the runner only |
| 05:55 | pubs.acs.org | doi:10.1021/nn900446a, Figure 8 "View Large" | ok | figure read at 150% zoom; digitized from screenshots |
| 05:59 | pubs.acs.org | doi:10.1021/nn900446a, reference list (ref. 45) | ok | in-page link from the Figure 2 caption did nothing; ref. 45 read from the list: Plata et al. |
| 06:00 | pubs.acs.org (via doi.org) | doi:10.1021/nn101842g (Plata et al. 2010), second visit | ok | no challenge; full text read from the HTML page |
| 06:01 | pubs.acs.org | doi:10.1021/nn101842g, Figure 2 "View Large" | ok | read at 150% zoom; digitized from screenshots |
| 06:07 | pubs.acs.org | doi:10.1021/nn101842g, Supporting Information section, embedded figshare viewer (expanded) for nn101842g_si_001.pdf (647.42 kB) | ok | SI read page by page on screen (Figures S1-S4, Tables S1-S2); its "Download" button was not used; Tables S1 and S2 typed into validation_data |
| 06:12 | pubs.acs.org (via doi.org) | doi:10.1021/es901626p (Plata et al. 2009, Environ. Sci. Technol.) | ok | no challenge; "Subscribed", Brigham Young Univ; full text read from the HTML page |
| 06:15 | pubs.acs.org | doi:10.1021/es901626p, Supporting Information, embedded figshare viewer (expanded) | ok | 13-page SI read on screen (Figure S1 reactor and sampling points, Tables S2-S3 preheater carbon deposits); not downloaded |
| 06:17 | detchem.com (headed browser through the tunnel, new tab) | /mechanisms/pyrolysis-of-ethylene-acetylene-and-propylene-in-cvd-of-carbon-10-march-2005, "Thermodynamic data" tab | ok | the tab shows the NASA-7 thermo file as text in a code viewer, with no per-file download link; the page's "Export" button opens a dialog ("No guarantee is made that the data is complete or correct.") offering only a DETCHEM-format export with "Compact" or "Original" thermo data and optional transport data "generated from the master species database"; dialog cancelled, nothing exported |
| 06:18 | detchem.com (curl through the tunnel) | https://detchem.com/mechanisms/pyrolysis-of-ethylene-acetylene-and-propylene-in-cvd-of-carbon-10-march-2005/download/td__C2H4_C2H2_C3H6_2005.txt | ok | the thermo file's direct URL (file name has a double underscore; it is named in the page's embedded data, not as a link); the www. host answers 301 to the bare host; 200, text/plain, 75,445 bytes, saved to a temporary folder on the runner only; sha256 identical to the 05:46 plain-fetch copy |
| 06:20 | pubs.acs.org | doi:10.1021/es901626p, Figure 1 "View Large" (/view-large/figure/...) | captcha | Cloudflare "Performing security verification ... Verify you are human" checkbox; not clicked; tab closed; Figure 1 read from the inline image on the article page instead |
| 06:26 | pubs.acs.org (via doi.org) | doi:10.1021/ie061207p (Norinaga & Deutschmann 2007, Ind. Eng. Chem. Res.) | ok | no challenge; "Subscribed", Brigham Young Univ; full text read from the HTML page |
| 06:28 | pubs.acs.org | doi:10.1021/ie061207p, Figure 1 "View Large" | captcha | Cloudflare "Verifying..." then "Verify you are human" checkbox after about 10 s; not clicked; tab closed; figures read from the inline images instead |
| 06:37 | pubs.acs.org | doi:10.1021/ie061207p, Supporting Information, embedded figshare viewer (expanded) | ok | 50-page SI: Table S1 reaction mechanism, Table S2 species, Table S3 thermodynamic data (NASA-7), Figures S1-S9; Figure S6 (ethylene minor species, 900 C, 8 kPa) digitized from screen |
| 06:41 | ndownloader.figstatic.com (curl through the tunnel) | https://ndownloader.figstatic.com/files/4706962 (the viewer's "Download" link, read from the browser status bar; the article's own link, pubs.acs.org/iecred/article-supplement/3486637/pdf/ie061207p_si_001/, was not used) | ok | 200, application/pdf, 513,233 bytes, 50 pages (PDF made 2007-02-16 from a Word file); saved to a temporary folder on the runner only, not committed; no license or copyright text inside the PDF |
| 06:42 | pubs.acs.org (via doi.org) | doi:10.1021/i160031a028 (a wrong guess for Kunugi 1969) | ok | loaded with no challenge, but it is a different paper (Brownfield & McKillop 1969, fluid flow in a heated rotated cylinder); not read |
| 06:42 | api.crossref.org (plain fetch from the runner, not through the Pi) | bibliographic queries for Kunugi 1969 and Ruiz 2007 | ok | Kunugi, Sakai, Soma 1969, "Kinetics and Mechanism of Thermal Reaction of Ethylene", Ind. Eng. Chem. Fundam. 8, 374-383, doi:10.1021/i160031a002; Ruiz, Callejas, Millera et al. 2007, "Soot formation from C2H2 and C2H4 pyrolysis at different temperatures", J. Anal. Appl. Pyrolysis 79, 244-251, doi:10.1016/j.jaap.2006.10.012 |
| 06:43 | pubs.acs.org (via doi.org) | doi:10.1021/i160031a002 (Kunugi, Sakai, Soma 1969) | captcha | Cloudflare "Verify you are human" checkbox; waited about 15 s, it did not clear; not clicked; stopped |
| 06:43 | sciencedirect.com (via doi.org) | doi:10.1016/j.jaap.2006.10.012 (Ruiz et al. 2007, J. Anal. Appl. Pyrolysis 79, 244) | captcha | "Are you a robot? ... completing the captcha challenge below", Cloudflare checkbox; not clicked; stopped |
| 06:47 | pubs.acs.org | doi:10.1021/i160031a002 (Kunugi et al. 1969), reached again with the browser's Back button from the ScienceDirect captcha page | ok | the article page now loaded with no challenge shown ("Subscribed", Brigham Young Univ); the checkbox was never clicked; only the "Article PDF first page preview" was read (abstract, Table I); "This content is only available via PDF", and "Open PDF" was not tried (ACS PDF links hit captchas all session) |
| 06:48 | pubs.acs.org (via doi.org) | doi:10.1021/ie061207p, second visit (Figure 3, acetylene feed) | ok | no challenge; Figure 3 read inline at 100% zoom and digitized |
| 06:50 | pubs.acs.org (via doi.org) | doi:10.1021/es901626p, second visit (Experimental Methods; hydrogen-content section) | ok | no challenge; read from screenshots |

## Close

- 06:51 UTC: the browser, the SSH tunnel and the virtual display were stopped. The temporary Chrome
  profile was deleted.
- Screenshots, the downloaded SI PDF and the detchem files stay in temporary folders on the runner.
  None of them is in this repo.
- Captchas met: Google Scholar (home page), ScienceDirect (twice: Norinaga 2009, Ruiz 2007), and
  pubs.acs.org.
  - On ACS: the first Meshot visit, every PDF link, two "View Large" figure pages, and the first
    Kunugi visit.
  - Wiley's PDF and supplement download links also hit captchas.
- None of the captchas was clicked or solved.
