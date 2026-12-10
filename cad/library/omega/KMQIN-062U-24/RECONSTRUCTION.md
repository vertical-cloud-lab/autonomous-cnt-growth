# KMQIN-062U-24 reconstruction (work in progress)

Ultra-high-fidelity reconstruction run for BOM M26, following
[`cad/library/RECONSTRUCTION.md`](../../RECONSTRUCTION.md). Started 2026-12-10 14:04 UTC. This file is
rewritten at the end of the run with the method, the fit and what is still guessed.

## Sources found (stage 1)

No third-party image, frame or video is committed; each is cited by URL (and timestamp for video).

| Id | Source | What it gives | Confidence |
|---|---|---|---|
| S1 | [Omega product page, KMQIN-062U-24](https://www.dwyeromega.com/en-us/thermocouple-probes-with-molded-miniature-connectors/JMQSS/p/KMQIN-062U-24) (read through the lab Pi, 2026-12-10) | type K, ungrounded, 0.062 in., 24 in., Inconel 600; miniature male connector; mating connector miniature female; cable clamp PCLM-SMP; connector 0 to 180 C; one product photo | high |
| S2 | [JMQSS data sheet](https://assets.dwyeromega.com/0/datasheets/2017_JMQSS_EN_Datasheet.pdf) (sha256 09a2cc32...) | 0.040 in. and larger probes have the connector molded to the probe; glass-filled nylon body; mating SMPW-K-F, clamp PCLM-SMP, safety clip SMCL; photos of molded plugs | high (facts), photos only |
| S3 | [Omega SMPW/HMPW data sheet](https://assets.rs-online.com/v1696590529/Datasheets/db3b36d3548ec172b6b510991ef123c6.pdf) (RS copy) | dimensioned SMPW male and female: body 16.8 x 7.9, pins 12.7 long, 7.9 apart, 0.8 thick, 2.3 and 3.3 wide; female 25.4 long | high |
| S4 | [Omega HGJMQIN data sheet](https://br.omega.com/omegaFiles/temperature/pdf/HGJMQIN.pdf) | dimensioned molded probe-side miniature connector (GMQ family): 32.486 long, 16.662 over body, 17.018 over ribs, 7.924 thick, 8.280 over ribs, 6.35 dia boss 1.397 long, pins 12.7 x 3.175 / 2.286 x 0.793 at 7.924, 2.54 through-hole | high for that connector; family evidence for the standard molded plug |
| S5 | [Omega xMQSS catalog page A-57](https://web.mst.edu/cottrell/ME240/Homework/transducers/Temperature/xMQSS.pdf) (2007) | same series; molded from 0.032 in. then; photos | medium |
| S6 | [ASTM E1684](https://store.astm.org/e1684_e1684m-19.html) (table rows from the public preview, via search) | miniature plug prongs: positive 2.28 to 2.49 wide, negative 3.07 to 3.27, 0.73 to 0.86 thick, 7.80 to 8.05 apart | medium (secondary) |
| P1 | [Lab Liquidators listing, KMQSS-125U-6](https://store.labliquidators.com/products/omega-thermocouple-junction-probe-kmqss-125u-6-type-k-6-long-rod), 4 photos at 1600 px | both faces of a real molded yellow plug, near frontal; the whole probe in its cartridge | high (shape), photos |
| P2 | RS product photos, [KMQXL-062U-6](https://us.rs-online.com/product/omega-engineering/kmqxl-062u-6/74750056/) and [KMQIN-062U-6](https://us.rs-online.com/product/omega-engineering/kmqin-062u-6/74749515/) | three-quarter views of the 0.062 in. molded plug (neck, ribs, window, hole, chisel pins) | high (shape) |
| P3 | [electrical.com, KMQSS-062U-12](https://www.electrical.com/Products/Automation-OMEGA-ENGINEERING/KMQSS-062U-12) full-length photo | plug against a known 12 in. sheath | medium |
| P4 | [Artisan Technology Group, EMQSS-062U-6/C](https://www.artisantg.com/TestMeasurement/47769-1/OMEGA-EMQSS-062U-6-C-Subminature-Quick-Disconnect-Molded-Thermocouple-Probe), 4 views at 600 px | side and end views of a 0.062 in. molded plug | medium (low resolution) |
| V1 | [YouTube 3YsysXa7tQ4](https://www.youtube.com/watch?v=3YsysXa7tQ4), 0:04.5 to 0:24.8 | SMPW-E-M male plug on a turntable, 1080p: structure from motion of the standard miniature plug (same mating face and pins) | high (geometry), not the molded body |
| V2 | [YouTube tnxK5Jr2Xwo](https://www.youtube.com/watch?v=tnxK5Jr2Xwo), 0:15 to 0:17 | DwyerOmega's own illustration of a probe with a miniature plug (side view) | low (illustration) |
| V3 | [YouTube ZKzeLKD9-Bk](https://www.youtube.com/watch?v=ZKzeLKD9-Bk), 0:36 to 0:51 | an Omega fine-wire probe with an SMPW plug in hand (screwed plug, not molded) | low |

Searched without a usable result: McMaster-Carr (product pages restricted to the lab Pi's browser on
2026-12-10), DigiKey (Cloudflare check), eBay listings (ended), YouTube searches for KMQSS, KMQIN and
KMQXL probes (no video of the molded plug itself).
