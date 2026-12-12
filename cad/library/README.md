# Parts library

One folder per bought part, `cad/library/<vendor-slug>/<part-number>/`, shared by every subsystem
model. Started by the in-situ fidelity task (PR 38, fidelity task 4); other subsystems add their own
folders the same way.

| File | What it holds |
|---|---|
| `part.yaml` | vendor, part number, the exact product link, price with basis and date, the part's frame, the vendor CAD record (URL, sha256, terms, the transform into the part frame), every reconstructed feature and key dimension with its source and a confidence, and the named mating datums |
| `build.py` | `build(source="auto")` returns `(cadquery.Workplane, source used)` in the part frame; `DATUMS` gives the same datums as numbers |
| `render.png` | a render of the committed reconstruction (`render_library.py`) |

**Vendor CAD is not committed** unless its terms allow redistribution (none found so far). Fetch it
into the ignored cache, checked against the sha256 in `part.yaml`:

```bash
python cad/library/fetch_vendor_cad.py                       # all parts, or name some: edmund-optics/62-932
```

`build("auto")` uses the cached vendor file when its hash matches and otherwise the reconstruction
that `build.py` draws from the maker's dimensioned drawing (`build("drawing")` forces it), so checks
and renders run on a fresh checkout. `check_fidelity.py` compares the two wherever the vendor file is
cached and writes a markdown table with `--out` and every reading with `--json`. Its gates, also the defaults
of `check_mating.py`, are absolute (issue 48, [`fidelity_gates.py`](fidelity_gates.py)): mating features
(bores, holes, bolt circles, flange and tube diameters, knife edges, grooves, port axes, datum faces) within
0.025 mm in diameter, 0.05 mm in position and 0.1 deg in direction; every bounding-box length within 0.1 mm
or 0.1 %, whichever is larger; the maker's faces sampled densely, each point within 0.1 mm of our surface on
mating faces and 0.25 mm elsewhere (RMS reported); volume within 0.5 %. What is honestly cosmetic (thread
helices, knurls, lettering) or where the maker's file contradicts its own drawing goes in `part.yaml`'s
`fidelity.exceptions`, each with what it is, its kind and a reason; a part whose every miss is excepted is
"explained". Where file and drawing disagree, the drawing stays the default and `vendor_cad.files[].build_kwargs`
names the CAD-true variant the file is compared with. Parts with no vendor file are checked dimension by
dimension against their drawing (`check_dimensions.py`, `fidelity.dimension_checks` with a source for each).
A `fidelity_note` in `part.yaml` records why a part may differ. `render_library.py` writes each part's `render.png`; with `--vendor <dir outside the repo>`
it also renders the maker's file beside it for checking by eye (never commit those).

Vendor files that may not be published (McMaster-Carr, Omron, Agilent, Vaisala and, by default, any other
maker) are cached privately in `cad/vendor-cache/` and registered in `part.yaml` (`vendor_cad.files`: file,
sha256 and the transform into our part frame) with `register_vendor_cache.py --write <vendor/pn>`. libcad keeps
them out of everything published: `build("auto")` never uses them in a process that renders (script name or
arguments say render, anim, orbit, sheet, video, still, frames or turntable) or under `CNT_VENDOR_CAD=off`, and
once a process has loaded one, any write of an image, video, CAD file or archive into the repo is refused
(CadQuery's exporters, `open()`, copies and subprocess outputs such as ffmpeg). `check_vendor_guard.py` plants
those writes and must report PASS (`--plant-gap` turns the guard off and must FAIL). Run anything that writes
renders or exports into the repo with `CNT_VENDOR_CAD=off`.

```python
import sys; sys.path.insert(0, "cad/library"); import libcad
lens, datums, used = libcad.part("edmund-optics/62-932")      # used: "vendor" or "drawing"
```

Units are millimeters. Each part's own frame is stated in its `part.yaml`; for optics, +Z is the
optical axis toward the object. Custom (drawn) parts live with their subsystem, for example
`design/in-situ/cad/parts/`, with the same three files.
