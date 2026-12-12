# TraceParts downloads: a plain browser, OS-level mouse and keys

How issue 50 searched traceparts.com signed in with Sterling's account on 2026-12-11, downloaded Swagelok's SS-400-3
STEP, and stopped at TraceParts' captchas. The browser is the one issue 45 used for Lesker (see
[`../lesker_vacucad/README.md`](../lesker_vacucad/README.md)): a normal headed Chrome on a virtual display (Xvfb), its
traffic sent through the CubXL Pi (blocked-site-search skill), driven only by `xdotool` moves, clicks and keys, and the
page read from screenshots by OCR. Nothing attaches to it: no Playwright, no CDP, no remote debugging, no stealth
patches, no captcha solving. Read CLAUDE.md, "Vendor CAD" and "TraceParts sign-in", first.

```bash
sudo apt-get install -y xdotool tesseract-ocr && python3 -m pip install pillow pytesseract
scripts/traceparts/rig.sh start            # Xvfb :99, the SOCKS tunnel, Chrome with a fresh profile in /tmp
scripts/traceparts/nav.sh "https://www.traceparts.com/en/sign-in"
scripts/traceparts/signin.sh               # once: TRACEPARTS_USERNAME / TRACEPARTS_PASSWORD from the environment
python3 scripts/traceparts/tp.py search SS-400-3                 # result titles with the exact part number
python3 scripts/traceparts/tp.py open X Y SS-400-3               # open one; checks "Manufacturer Part Number"
python3 scripts/traceparts/tp.py step swagelok SS-400-3          # STEP AP214 from the CAD models tab
python3 scripts/traceparts/search_only.py parts.tsv              # vendor<TAB>part<TAB>term; never downloads
scripts/traceparts/rig.sh stop             # in a Bash call of its own; deletes the signed-in profile
```

- **Sign-in.** `signin.sh` pipes each value from the environment into `xdotool type --file -`, so the values never
  appear in a command line, a log or a screenshot, and screenshots start only after the form is submitted. On
  2026-12-11 the sign-in page showed no captcha.
- **Downloads.** A part page's "CAD models" tab has a format list (a native select: `tp.py` scrolls it with the wheel
  and clicks the OCR-found entry) and a download icon. The file is then prepared in the "My activity" panel and
  arrives as a zip (the `.stp` and a `.txt` of the part's properties). Some catalogs are "limited": the page counted
  "0 / 6 CAD downloads from limited catalogs, renews every 24 hours", and some results carry a "Get unlimited" badge.
  For SS-400-1-2 TraceParts answered "The CAD file delivery of this product has failed" (once for AP214, once for
  AP242).
- **Captchas, observed on 2026-12-11.** Both stopped the run; neither was solved or retried:
  - an MTCaptcha in the download box on the third part, after two downloads (15:30 UTC);
  - a "Temporarily unavailable" page and then a site-wide "CheckPoint" captcha during the search-only pass, after
    32 searches about 26 s apart (23 to 41 s) and the download pass's page loads (15:46 UTC).
  A later run should spread its parts over more time (a few per session) or ask Sterling to fetch them by hand.
- **Pace.** `search_only.py` waits 12 s for each result page, OCRs it, then waits 7 to 11 s before the next search. It
  opens no part pages and downloads nothing. `nav.sh` presses Delete before Return, because Chrome's address bar
  otherwise completes a typed URL to an earlier one.
- **Afterwards.** Copy the files into `cad/vendor-cache/<vendor-slug>/<part>/` (gitignored) and list each file's name
  and sha256 in the part's `part.yaml` (`vendor_cad.files`); register its frame with
  `cad/library/register_vendor_cache.py`. Compare with `cad/library/check_fidelity.py` and `cad/library/check_mating.py`
  (issue 48's gates, merged with PR 57). [`tight_gates.py`](tight_gates.py), the by-hand check used before they merged
  (issue 48's targets; it prints differences only), is kept to reproduce the `tight_gates` records of SS-400-3 and
  the MKS 248; it also needs `rtree` (trimesh's closest-point query), which the CAD venv's install line leaves out.
  Hand the files to Sterling only as an age-encrypted archive on a pre-release. Never commit,
  upload, render or publish them: TraceParts' General Terms of Use (section 5) allow the data only "for the purposes
  of computer-aided design or viewing data", with no posting on a website or distribution on any storage medium
  without TraceParts' written consent. The same terms say each account is for the one person who registered it.

`xshot.py`, `shot.py` and `ocr.py` are the Lesker run's (`xshot.py` is byu-vcl's, unchanged). `rig.sh` is the Lesker
run's with its own profile, log and download folders. Screenshots go to `/tmp/tp-shots` and are never committed (they
show signed-in pages).
