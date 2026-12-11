# Run 7 literature through the lab Pi browser: page log

Session 2026-12-11, browsing from 05:28 to 06:37 UTC (stopped early: every remaining item on the list
was behind a publisher captcha). Exit network of the Pi route: Brigham Young University (Utah, US).
Method: Chrome started normally with its own throwaway profile in /tmp, sent through an SSH SOCKS
tunnel through the lab's CubXL Pi, on a virtual display; driven only with xdotool and read from
screenshots kept in /tmp. No Playwright, no DevTools port, no sign-in, no captcha interaction. At the
end Chrome was closed, the tunnel and the display were stopped, and the profile was deleted. Downloads
stayed in /tmp; nothing from them is committed except short quotes and numbers in `extract-pi.csv`.

Routes: **plain fetch** = direct request from the runner (no Pi); **open access** = repository or
publisher copy that is free to read; **Pi browser** = the Chrome-through-Pi route above.
Outcomes: full text read; abstract only; captcha (stopped, not touched); blocked or unreachable.

## Pages and files

| Time (UTC) | Source (DOI or URL) | Route | Outcome |
|---|---|---|---|
| 05:34 | Becker and Huttinger 1998, Carbon 36:177 (Part II), https://www.sciencedirect.com/science/article/pii/S0008622397001759 | Pi browser | captcha (Cloudflare checkbox); stopped |
| 05:34 | Middleman 1989, https://link.springer.com/article/10.1557/JMR.1989.1515 | Pi browser | captcha (Springer "Client Challenge"); stopped |
| 05:35 | Currier 1990, https://ceramics.onlinelibrary.wiley.com/doi/10.1111/j.1151-2916.1990.tb07588.x | Pi browser | captcha (Cloudflare checkbox); stopped |
| 05:35 | Stano et al. 2014, https://pubs.acs.org/doi/10.1021/am505107s | Pi browser | captcha (Cloudflare checkbox); stopped |
| 05:36-05:37 | Hutchison et al. 2010, doi:10.1109/JMEMS.2009.2035639 (IEEE Xplore) | Pi browser | full text read (BYU access; page saved with Chrome "Save page as") |
| 05:38-05:39 | Hanna et al. 2014, doi:10.1109/JMEMS.2014.2312847 (IEEE Xplore) | Pi browser | full text read (BYU access) |
| 05:40 | Fazio et al. 2011, doi:10.1115/IMECE2011-64168 (ASME Digital Collection) | Pi browser | captcha (Cloudflare checkbox); stopped |
| 05:41 | Google Scholar query for Becker and Huttinger | Pi browser | captcha (reCAPTCHA); Scholar dropped for the run |
| 05:41 | Devlin, Barbero, Currier et al., LANL report LA-UR-90-1500, https://www.osti.gov/biblio/6690994 | plain fetch (open access, OSTI) | full text read (scanned PDF; quotes read from page images) |
| 05:52-05:54 | Li et al. 2008, doi:10.1016/j.compscitech.2007.07.007, https://hal.science/hal-00498992/document | plain fetch, then Pi browser | blocked (plain fetch timed out; HAL proof-of-work page stalled) |
| 05:55 | Li et al. 2008 copy, http://ir.ipe.ac.cn/handle/122111/2785 | plain fetch, then Pi browser | unreachable (connection failed) |
| 05:56 | Langhoff and Schnack 2008, https://publikationen.bibliothek.kit.edu/1000014415 | plain fetch (open access, KIT) | full text read |
| 05:57-05:59 | Stano 2015 PhD dissertation, NC State, https://repository.lib.ncsu.edu/handle/1840.16/10435 | plain fetch got a proof-of-work page; Pi browser (cleared without interaction) | full text read |
| 06:00-06:02 | Faraji 2015 PhD dissertation, NC State, http://www.lib.ncsu.edu/resolver/1840.16/10928 (found with the repository's own search page) | Pi browser | full text read |
| 06:04 | Dekker, Moene and Schoonman 1996, J. Mater. Sci., TU Delft repository, https://repository.tudelft.nl/record/uuid:f182a00c-9a9b-4edc-be70-0d8d8cc8d107 | plain fetch (open access) | full text read (scan, no text layer; read from page images) |
| 06:05 | Gostick et al. 2006, J. Power Sources, accepted manuscript, http://hdl.handle.net/10012/12838 | plain fetch (open access, UWSpace) | full text read |
| 06:06 | Li et al. 2008, https://hal.science/hal-00498992 (retry) | Pi browser | blocked (page load hung, no content) |
| 06:07 | Mokashi et al. 2023, https://publikationen.bibliothek.kit.edu/1000165776 | plain fetch (open access, KIT) | full text read |
| 06:07-06:08 | Lai et al. 2012, doi:10.1149/2.083206jes (IOPscience) | plain fetch 403; Pi browser | full text read (HTML) |
| 06:10-06:11 | Moene et al. 1994, doi:10.1149/1.2054700 (IOPscience) | Pi browser | full text read (PDF) |
| 06:13-06:14 | Snow 2020 MS thesis, BYU, https://scholarsarchive.byu.edu/etd/9216 (PDF: viewcontent article=10225) | plain fetch 403; Pi browser | full text read |
| 06:18-06:19 | Sypherd 2019 MS thesis, BYU, https://scholarsarchive.byu.edu/cgi/viewcontent.cgi?article=8733&context=etd | plain fetch 403; Pi browser | full text read |
| 06:23-06:25 | Lund 2019 PhD dissertation, BYU, https://scholarsarchive.byu.edu/etd/7769 (PDF: viewcontent article=8769; found via OpenAlex) | plain fetch 403; Pi browser | full text read (Chapter 5 in detail) |
| 06:28 | Tomadakis and Sotirchos 1993, J. Chem. Phys. 98:616, doi:10.1063/1.464604 (pubs.aip.org) | plain fetch 403; Pi browser | captcha (Cloudflare Turnstile); stopped |
| 06:29 | Barua and Povitsky 2023, Math. Comput. Appl. 28:112, doi:10.3390/mca28060112 | plain fetch (open access, CC BY) | full text read |
| 06:29 | Nam et al. 2020, Chem. Eng. Trans. 78, https://www.aidic.it/cet/20/78/036.pdf | plain fetch (open access) | read; not relevant (graphite and coal-tar composite with methane), no rows |
| 06:29 | Hydrogen-inhibition paper, J. Anal. Appl. Pyrolysis 2015, doi:10.1016/j.jaap.2015.08.009, https://hal.univ-lorraine.fr/hal-01266246 | plain fetch | blocked (challenge page instead of the PDF); not read |
| 06:29-06:30 | Fazio 2012 MS thesis, BYU, https://scholarsarchive.byu.edu/etd/3224 (PDF: viewcontent article=4223) | plain fetch 403; Pi browser | full text read |
| 06:31 | Ofori and Sotirchos 1996, J. Electrochem. Soc. 143:1962, doi:10.1149/1.1836933 (IOPscience) | plain fetch 403; Pi browser | full text read (PDF; OCR text layer, tables read from page images) |
| 06:32-06:33 | Gupte and Tsamopoulos 1989, J. Electrochem. Soc. 136:555, doi:10.1149/1.2096681 (IOPscience) | plain fetch 403; Pi browser | full text read (PDF; OCR text layer, key sentences checked on page images) |
| 06:35 | Bowden et al. 2023, Sci. Rep. 13, doi:10.1038/s41598-023-46748-y | plain fetch (open access) | full text read |
| 06:35-06:36 | Stevens et al. 2018, Appl. Phys. Lett. 112:211602, doi:10.1063/1.5034471, accepted manuscript on BYU ScholarsArchive (facpub, viewcontent article=3135) | plain fetch 403; Pi browser | full text read (accepted manuscript) |
| 06:37 | (end of session) | - | Chrome closed, tunnel and display stopped, profile deleted |

Not visited on purpose: Norinaga and Huttinger 2003, Becker and Huttinger Parts III to V, the
Tomadakis and Sotirchos AIChE J. papers and the Faraji 2014/2017 journal versions are on the same
publisher sites that had already shown a captcha (ScienceDirect, Wiley, ACS); the dissertation
chapters were read in their place where they exist.

## API lookups (plain fetch, no Pi)

- **Crossref** (api.crossref.org): every DOI above was checked before use; title searches found
  10.1149/1.1836933, 10.1149/1.2096681, 10.1063/1.464604 and the other Tomadakis and Sotirchos
  papers (10.1002/aic.690370107, 10.1002/aic.690370807, 10.1002/aic.690390304, 10.1557/proc-250-221).
- **OpenAlex** (api.openalex.org): open-access status and `oa_url` for each DOI; title searches that
  found the Lund 2019 and Fazio 2012 BYU records; a search for open-access CI-CNT papers (filter
  `is_oa:true`) that found Bowden 2023 and the Stevens 2018 accepted manuscript; searches for open
  pyrocarbon CVI dissertations (Karlsruhe), which found nothing usable.
- **Semantic Scholar, OSTI, HAL and figshare APIs**: open-copy checks earlier in the session
  (OSTI found LA-UR-90-1500; HAL found the Li et al. 2008 accepted manuscript, which HAL then would not
  serve).
