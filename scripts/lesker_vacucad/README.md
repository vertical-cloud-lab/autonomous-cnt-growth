# Lesker VacuCAD downloads: a plain browser, OS-level mouse and keys

How issue 45 downloaded Kurt J. Lesker's VacuCAD files (STP and DXF) for the parts library on 2026-12-11. The browser
is a normal headed Chrome on a virtual display (Xvfb), with its traffic sent through the CubXL Pi (blocked-site-search
skill). It is driven only by `xdotool` moves, clicks and keys, and the page is read from screenshots by OCR. Nothing
attaches to it: no Playwright, no CDP, no remote debugging, no stealth patches, no fingerprint changes, no captcha
solving. Read CLAUDE.md, "Vendor CAD" and "Lesker sign-in", first.

```bash
sudo apt-get install -y xdotool tesseract-ocr && python3 -m pip install pillow pytesseract
scripts/lesker_vacucad/rig.sh start          # Xvfb :99, the SOCKS tunnel, Chrome with a fresh profile in /tmp
scripts/lesker_vacucad/nav.sh "https://www.lesker.com/newweb/secure/system/account-login.cfm?alt=1"
scripts/lesker_vacucad/signin.sh             # once: LESKER_USERNAME / LESKER_PASSWORD from the environment
python3 scripts/lesker_vacucad/dl_loop.py parts.tsv C6-0450 QF40-150-6X   # one part at a time
scripts/lesker_vacucad/rig.sh stop           # in a Bash call of its own; deletes the signed-in profile
```

- **Sign-in.** `signin.sh` pipes each value from the environment into `xdotool type --file -`. The values never appear
  in a command line, a log or a screenshot, and screenshots start only after the form is submitted. On 2026-12-11 the
  form had no captcha (`recaptcha="false"`). The redirect to the account dashboard looped (`ERR_TOO_MANY_REDIRECTS`), but
  the session was signed in: part pages showed "My Viewport" and the **STP Download** and **DXF Download** buttons.
  Stop at a captcha, a code prompt or a failed sign-in; don't retry in a loop.
- **Downloads.** `dl_loop.py` types each part page's URL into the address bar, waits 9 s and finds the buttons by OCR
  in the "Product VacuCAD Files" panel. It clicks STP, waits for the file, then clicks DXF, and moves the files to
  `/tmp/lesker/<part>/`. It waits 4 to 7 s between parts. Chrome's download bubble swallows the next click, so the
  loop presses Escape before each click and re-clicks once if no file arrives. A page with no panel offers no file.
  `parts.tsv` is `part<TAB>product page` (each part's `part.yaml` `link`).
- **Afterwards.** Copy the files into `cad/vendor-cache/kurt-j-lesker/<part>/` (gitignored). Register them with
  `cad/library/register_vendor_cache.py --manifest <rows> --whole --write`, then compare with
  `cad/library/check_fidelity.py` and `cad/library/check_mating.py`. Hand the files to Sterling only as an
  age-encrypted archive. Never commit, upload, render or publish them: Lesker's Terms of Use limit the site's material to
  personal, non-commercial use, with no copying, publishing or derivative works.

`xshot.py` is byu-vcl's, unchanged. `shot.py` saves a screenshot, optionally cropped and scaled. `ocr.py` prints the
OCR words that match a pattern, with their screen coordinates.
