# MKS Instruments CAD: a plain browser, OS-level mouse and keys

How issue 59 looked for MKS Instruments CAD on mks.com, signed in with Sterling's account, on 2026-12-11. The browser is
the one issues 45 (Lesker) and 50 (TraceParts) used: a normal headed Chrome on a virtual display (Xvfb), its traffic
sent through the CubXL Pi (blocked-site-search skill), driven only by `xdotool` moves, clicks and keys, and the page read
from screenshots by OCR. Nothing attaches to it: no Playwright, no CDP, no remote debugging, no stealth patches, no
captcha solving. Read CLAUDE.md, "Vendor CAD" and "MKS sign-in", first.

```bash
sudo apt-get install -y xdotool tesseract-ocr && python3 -m pip install pillow pytesseract
scripts/mks/rig.sh start           # Xvfb :99, the SOCKS tunnel, Chrome with a fresh profile in /tmp/mks-profile
scripts/mks/nav.sh "https://www.mks.com/login"   # then "Decline all optional cookies" and the header's "Sign In"
scripts/mks/signin.sh              # once: MKS_USERNAME / MKS_PASSWORD from the environment
python3 scripts/mks/ocr.py "0248D|Drawings"      # find rows and buttons; shot.py for a screenshot
scripts/mks/rig.sh stop            # in a Bash call of its own; deletes the signed-in profile
```

## What the site offers (2026-12-11)

- **Plain fetch first.** Each family page (`https://www.mks.com/f/<family>`) server-renders its product table with
  `cad2DAvailable` and `cad3DAvailable` for every part, so whether a part has CAD can be read without the Pi or a
  sign-in. Family resources that need a sign-in carry `requiresLogin: true` (a lock icon on the page).
- **Sign-in.** The header's "Sign In" opens a modal (email and password). `signin.sh` pipes each value from the
  environment into `xdotool type --file -`, so the values never appear in a command line, a log or a screenshot, and
  screenshots start only after the form is submitted. There was no captcha or code prompt. After submitting, the site
  showed "You are not authorized to perform this action" over its "New Account Registration" form (prefilled from the
  account), but the header read "Account" and gated resources opened. The run did not fill in the form or sign in
  again. The session had dropped about eight minutes later.
- **Per-part CAD.** A family table's 3D icon opens a "Drawings & CAD" modal with a viewer and a format list (STEP, IGES,
  SolidWorks, Creo, ACIS, Parasolid, 2D DXF, 3D PDF). On 2026-12-11 the viewer said "Unable to load CAD model" and
  Download answered "There was an error downloading your model. Please try again in a few minutes", signed in at
  20:46 UTC and signed out at 20:52 UTC. The run stopped there.
- **Family 3D files.** The 248D page's "248D Flow Control Valve 3D Model Files" resource (sign-in) opens a page of
  direct STEP links (`/mam/celum/celum_assets/resources/<name>.stp`). The file URL itself answered a plain fetch.

## What was found

| BOM | Part | CAD on mks.com | Got |
|---|---|---|---|
| G46 | 0248D-10000SV | none for this part (2D and 3D icons grayed); the family page links a 248A file with 1/4 in. tube compression fittings | `0248A_1-4TUBE.stp` (closest configuration) |
| G45 | AA01A13TGAS3B00000 | no 3D for any AA01A; the part's Drawings list has only the public dimensional drawing PDF | nothing new |
| (G42) | 145-0025K-24VDC, the MKS Vacuum Sentry that Lesker's ASVQF25-24DC follows | none (2D and 3D icons grayed; resources: manual and data sheet) | nothing |

**Afterwards.** Copy the files into `cad/vendor-cache/mks-instruments/<part>/` (gitignored) and list each file's
name and sha256 in the part's `part.yaml` (`vendor_cad.files`). Hand the files to Sterling only as an age-encrypted
archive on a pre-release. Never commit, upload, render or publish them: MKS's Terms of Use say all drawings on the site
are MKS's copyright material and prohibit "any reproduction or redistribution" without MKS's written consent.

`xshot.py` is byu-vcl's, unchanged; `shot.py`, `ocr.py` and `nav.sh` are the Lesker and TraceParts runs'. `rig.sh` is
TraceParts' with its own profile, log and download folders. Screenshots go to `/tmp/mks-shots` and are never committed
(they show signed-in pages).
