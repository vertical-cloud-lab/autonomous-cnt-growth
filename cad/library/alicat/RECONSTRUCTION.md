# Alicat MC mid-range body: ultra-high-fidelity reconstruction (no vendor CAD)

Parts: MC-100SCCM-D-DB9M (G28), MC-1SLPM-D-DB9M (G24, G25, G27) and MC-2SLPM-D-DB9M (G26). All three use
the same mid-range body (100 SCCM to 20 SLPM full scale, 1/8 in. NPT female ports), so one parametric
model, [`_mc.py`](_mc.py), draws all three; each part's `build.py` and `part.yaml` point to it. Method:
[`../RECONSTRUCTION.md`](../RECONSTRUCTION.md) (Sterling's brief of 2026-12-10). Run 18 of 18 on PR 40.

Alicat publishes no CAD: alicat.com/support/cad-files/ returned 404 on 2026-12-10, the product pages link
no STEP file, and the unsent draft [`outreach/vendors/55-alicat-scientific.txt`](../../../outreach/vendors/55-alicat-scientific.txt)
asks for one. Nothing below was downloaded behind a sign-in. Third-party photos, frames and video stay in
`/tmp` on the runner and are cited here by URL and timestamp only.

## Sources

| Id | Source | What it gives | Confidence |
|---|---|---|---|
| S1 | Alicat DOC-SPECS-MC-MID rev 6 (July 2025), p. 2, https://documents.alicat.com/specifications/DOC-SPECS-MC-MID.pdf | Dimension table (W 91.1, D 26.7, H 103.3, A 8.9, B 13.3, C 3.2, E 23.5, F 3.8, G 56.5 mm; 2 x 8-32 UNC x 0.350 in. deep; 1/8 in. NPT female for 100 SCCM to 20 SLPM). The drawing is **vector artwork**, with no raster images in it: 1808 paths in four orthographic views (top, front, left and right side, bottom) plus a vector "representative example" (10 SLPM) in axonometric view. Every circle in it is round, so the scale is uniform, and the horizontal dimensions read at exactly **1 pt = 1 mm** (within 0.2 %). | table: high; artwork: high horizontally |
| S2 | Alicat DOC-SPECS-MC-LOW rev 5, DOC-SPECS-M-MID rev 6, DOC-SPECS-MW-MID, DOC-SPECS-MC-HIGH (same URL pattern) | The meter (no valve) has the same 60.3 mm wide body: so the valve block adds 30.8 mm. LOW reuses the MID artwork at another scale, so the artwork is generic for the family. | high |
| S3 | Alicat operating manual DOC-MANUAL-MPL rev 2 (July 2026), https://documents.alicat.com/manuals/DOC-MANUAL-MPL.pdf, pp. 9, 10, 60 | Power through the power jack *or* the multi-pin connector on top; DB9M (male) pinout: 1 analog current, 2 analog out 2, 3 RX or B, 4 analog in, 5 TX or A, 6 analog out, 7 power in, 8 and 9 ground | high |
| S4 | Alicat store product image MC-1SLPM-D, https://cdn.shopify.com/s/files/1/0353/2573/9139/products/MC-1SLPM-D_7b05c109-a0cd-4b98-968c-f429457100c1.png (552 x 665 px), from store.alicat.com/products/flow-controller.json | Current housing seen from the front, right and above: inset face plate, buttons, logo, valve can and cap, FLOW label recess, outlet port and its two small holes, DC jack | reference view |
| S5 | Alicat product image MC-prod-600px, https://www.alicat.com/wp-content/uploads/2024/10/MC-prod-600px.webp (600 x 600 px) | Current MC **with the DB-9 male on top** (and the DC jack), seen from the front, left and above | reference view |
| S6 | Alicat product family image, https://www.alicat.com/wp-content/uploads/2024/11/mc-model-prod-1200px.webp (1200 x 653 px) | Several mid-body MCs with DB-9s, at other angles | reference view |
| S7 | Instrumart MC product image, https://www.instrumart.com/assets/mc-series-2020.jpg (928 x 990 px) | Nearly frontal view (locking connector variant): face, valve, flow body proportions | reference view |
| V1 | YouTube LzN7iJQWUos, Alicat Scientific, "How To - Connect Fitting and Check for Leaks" (2012-02-22, 720p) | Mid-body MC (older black housing) turned in the hand; port and flow-body views, 1:16 to 3:30 | older housing |
| V2 | YouTube J_Qvs3gdSlY, ART by ALFA, "Alicat Scientific Mass Flow Controller" (2024-08-17, 1080p) | Current housing turned in the hand (on a larger flow body): top connector plate and jack 2:51, back label 2:39, sides | current housing |
| V3 | YouTube 7kTbmwezEU8, Alicat Scientific, "Tutorial - Rolamite Valve Swap" (2017-09-21, 1080p) | Valve and electronics removal on a WHISPER body: screw types (9/64 in. hex, T-8 Torx), display board | internals only |

Videos were fetched through the lab Pi (blocked-site-search skill; the tunnel exits through Brigham Young
University's network), one at a time at 3 MB/s, into `/tmp`.
