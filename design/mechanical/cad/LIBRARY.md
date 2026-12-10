# Vendor part library: how the mechanical module's parts are kept

Bought parts live in the shared library at the repo root, one folder per part:
`cad/library/<vendor-slug>/<part-number>/` (a `/` in a part number becomes `_`, as Thorlabs does in
its own URLs: `MTS25/M-Z8` is `MTS25_M-Z8`). The mechanical model ([`model.py`](model.py)) imports
every bought part from there through [`library.py`](library.py); custom parts (brackets, the probe
frame, specimen carriers) stay in `model.py`. Units: millimeters.

Each folder holds:

| File | What it is |
|---|---|
| `part.yaml` | vendor, part number, link, what it is for (BOM line), the CAD source and its terms, the SHA-256 of any downloaded file, the key dimensions with their source and confidence, the source of every modeled feature, named mating datums, and the fidelity check |
| `build.py` | `build(source="auto")` returns `(workplane, source used)` in the part's own frame, the shared convention of [`cad/library/libcad.py`](../../../cad/library/libcad.py) (`"vendor"` when the cached STEP was used, `"drawing"` for our reconstruction); `own()` is our reconstruction; `vendor()` loads the vendor's STEP from the cache, moved into the same frame, or returns `None`; `DATUMS` (or `datums(...)` for parts that move) names the mating features |
| `render.png` | a render of the part (our reconstruction, plus the vendor STEP beside it when it was cached), made by [`render_library.py`](render_library.py) |

**CAD source, in order:** (1) the maker's STEP; (2) our reconstruction from the maker's dimensioned
drawing; (3) photos and videos for whatever the drawing doesn't show (cited by URL, with timestamps for
videos, never committed). Every feature in `part.yaml` says which, with a confidence: `high` (dimension
read from the maker's drawing or STEP), `medium` (scaled from a drawing or photo), `low` (assumed).

**Licensing.** This repo is public. A vendor STEP is committed only if its terms allow redistribution;
none of the files fetched so far do (Thorlabs, Accu-Glass: "reproduction ... strictly prohibited" on the
drawings; Kurt J. Lesker: STEP behind a login, so not downloaded). They go to the gitignored
`cad/vendor-cache/<vendor-slug>/<part-number>/`, and `build()` falls back to our reconstruction when the
cache is missing, so the checks and renders run on any machine. Fetch the cache with the shared script, which reads each `part.yaml`'s
`vendor_cad.files` (URL, file name, SHA-256, and the member for a zip):

    python cad/library/fetch_vendor_cad.py                     # all parts; or name some: accu-glass/112056

The Panasonic HL-G103-S-J's STEP sits in a zip inside a zip, which the script does not unpack; its
`part.yaml` gives the steps (`vendor_cad.manual_fetch`).

**Which geometry the checks use.** `model.py` builds with our reconstructions by default (`--cad own`), so
CI and a fresh checkout give the same answer; `--cad vendor` swaps in every cached vendor STEP and must
pass the same checks. [`check_library.py`](check_library.py) compares each reconstruction with the
vendor STEP where it is cached (bounding box and volume) and lists the drawing-only parts with their
confidence, and writes [`out/library_fidelity.md`](out/library_fidelity.md). The target is under 2 % on mating features and
envelope dimensions; anything over is listed with the reason.

**Datums.** `DATUMS` entries are `dict(origin=(x, y, z), normal=(nx, ny, nz))` in the part frame: flange
faces, bolt circles, tube stubs, mounting holes and load points. The model places parts by mating one
part's datum to another's, so a joint (a KF clamp and centering ring, a screw in a tapped hole) is a
datum pair, not a guessed coordinate.
