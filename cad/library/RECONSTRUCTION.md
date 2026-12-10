# Ultra-high-fidelity reconstruction (no vendor CAD)

For parts whose makers publish no CAD (or none we can get), rebuild them from every public source until the
model is indistinguishable from the real part at the views that matter. Sterling's brief (2026-12-10): plan
ahead so the full 6 h of the run is used, don't skimp on compute, install state-of-the-art packages, get
YouTube video through the lab Pi, estimate camera intrinsics, and aim for ultra-high fidelity.

## Plan the 6 hours up front

Write the plan as your first tracking-comment checklist, with a time box per stage, and push after each
stage. A typical split: sources 45 min, frames and calibration 60 min, reconstruction 90 min, parametric CAD
and fitting 90 min, validation and renders 45 min, report 30 min. Run long jobs in the foreground with long
Bash timeouts (no background processes: the runner dies when you finish). If a stage runs long, cut scope
in the next one, not in validation.

## Sources (all of them)

- The maker's drawings, datasheets, manuals, installation and site guides, brochures, spec tables;
  distributor pages; patents; papers and theses that photograph the instrument.
- Photos: product pages, press kits, lab websites, papers.
- Video: YouTube demos, unboxings, installation, service and teardown videos, conference booths. Fetch
  through the lab Pi (blocked-site-search skill: `rig.sh start`, then `yt-dlp --proxy
  socks5h://127.0.0.1:1080 --limit-rate 3M -f "bv*[height<=1080]"`), one video at a time. Keep video and
  frames in `/tmp` only; cite each by URL and timestamp in `part.yaml`.
- Record every source with what it gives (a dimension, a view, a feature) and a confidence.

## Methods (install what helps; the runner is CPU only: about 4 vCPU, 16 GB RAM, 14 GB disk)

- **Frames:** pick sharp, varied views (`ffmpeg` scene detection, a Laplacian-variance blur filter);
  dedupe.
- **Camera intrinsics:** no EXIF, so estimate them: from vanishing points of the part's own orthogonal
  edges, from objects of known size in the frame (a standard flange, a 19 in. rack, a known screen), or by
  self-calibration in SfM. Record the focal length and distortion with uncertainty.
- **Structure from motion and dense geometry:** COLMAP or `pycolmap` (or GLOMAP) on each video's frames;
  learned matchers (LightGlue, LoFTR) or feed-forward multi-view models (MASt3R or DUSt3R, VGGT) if they run
  on CPU in time; monocular depth (Depth Anything V2) only as a prior. Scale the reconstruction with a
  known dimension from a drawing.
- **Segmentation:** SAM 2 (CPU) or classical methods to get the part's silhouettes per frame.
- **Parametric CAD:** model the part in CadQuery from its features (not a mesh dump): the case, panels,
  doors and hinges with real pivot axes, fasteners, connectors, labels' positions, ports and mating faces.
- **Fit and verify:** project the CAD through each calibrated camera and fit its dimensions to the
  silhouettes and SfM points (least squares or differentiable rendering). Report per-dimension values with
  uncertainty, the silhouette IoU per view and the reprojection error in pixels. Target: mating features and
  envelope within 1 %, visible features within 2 %, every published dimension matched exactly.
- **Renders:** a side-by-side of our render and each reference view, at the same estimated camera, kept in
  `/tmp` (third-party images are never committed); commit our own renders and a turntable.

## Deliverables

`cad/library/<vendor-slug>/<part-number>/`: `build.py`, `part.yaml` (sources, per-feature provenance and
confidence, the fitted dimensions with uncertainty, intrinsics used, IoU and error per view, mating
datums), `render.png`, and a short `RECONSTRUCTION.md` for the part (method, what the evidence pins down,
what is still guessed). Upload one unlisted clip with `youtube/yt_service.py --privacy unlisted`, and list
its video ID for the playlist "Autonomous CNT growth instrument: design progression".
