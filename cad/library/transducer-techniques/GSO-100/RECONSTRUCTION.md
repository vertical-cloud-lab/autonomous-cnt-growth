# GSO-100 and GSO-1K: reconstruction record (in progress)

Transducer Techniques publishes no CAD for the GSO series. This folder rebuilds the body from the
maker's drawing, product photos of nine different units (GSO-10 to GSO-250, one body for all
capacities), seller caliper readings and one short video, following
[`../../RECONSTRUCTION.md`](../../RECONSTRUCTION.md). Third-party images and video are cited by URL
and never committed.

## Sources (stage 1, 2026-12-10)

| Id | Source | What it gives | Confidence |
|---|---|---|---|
| D1 | Maker's drawing, [gso-series-load-cell-specifications.png](https://www.transducertechniques.com/images/gso-series-load-cell-specifications.png) on the [GSO page](https://www.transducertechniques.com/gso-load-cell.aspx) (sha256 a2511def...) | L 1.350, W 0.900, H 0.630 in.; bolt-down 0.175 in. from the cable end; load point 1.050 in. further; ".080 TYP" on the end view; cable at the bolt-down end | high (published) |
| D2 | Older copy of the same drawing on a Korean distributor's page ([caskorea item 1615962469](https://www.caskorea.co.kr/shop/item.php?it_id=1615962469&ca_id=50), image sha256 fad3a57c...) | the same views, but H 0.625 in. | high that the drawing changed or was rounded |
| S1 | Maker's specifications on the GSO page | weight 1 oz all ranges; deflection 0.004 in. at rated output; ringing 610 Hz (GSO-100), 2000 Hz (GSO-1K); 6-32 tapped through; anodized aluminum | high |
| P1 | Maker's product photo [gso-series-gram-load-cell.png](https://www.transducertechniques.com/images/gso-series-gram-load-cell.png) (378 x 205 px) and press photos [Gs0-pr.jpg](https://www.transducertechniques.com/images/Gs0-pr.jpg), [Dpm-3-GS0-ALS-06-pr.jpg](https://www.transducertechniques.com/images/Dpm-3-GS0-ALS-06-pr.jpg) | load-end window with lock-up pins, U-notch with the load stem, labels on both long faces | high (views), low resolution |
| P2 | GSO-30 S/N 116890 ([Seabird Industrial listing](https://seabirdindustrial.com/product/transducer-techniques-gso-30-precision-gram-load-cell-30-grams/), two 1600 x 1200 photos) | load end, both long faces, top; the frame and the free inner block, the bottom-plate joint | high |
| P3 | GSO-25 "unit B" ([eBay 174250270425](https://www.ebay.com/itm/174250270425), 1034 x 1034 photos) | near-orthographic top and bottom faces, load end and cable end, cable exit | high |
| P4 | GSO-25 "unit A" ([eBay 184256882638](https://www.ebay.com/itm/184256882638)) | top face, side elevation | high |
| P5 | GSO-250 S/N 119746 ([eBay 322110672396](https://www.ebay.com/itm/322110672396)) | straight-down top face (ball plugs instead of set screws on this older unit) | high |
| P6 | GSO-10 S/N 243101-HTI ([eBay 164314357671](https://www.ebay.com/itm/164314357671)) | both long faces with the load stem, end views | high |
| P7 | GSO-25 S/N 6622 and unit B with digital calipers ([eBay 186118234404](https://www.ebay.com/itm/186118234404), [174250270425](https://www.ebay.com/itm/174250270425)) | seller's readings: length 1.35, height 0.62, width 0.89 in. (plastic caliper, about +-0.008 in.) | medium |
| P8 | GSO-30 ([eBay 293209948674](https://www.ebay.com/itm/293209948674)), GSO-50-C ([eBay 316730444884](https://www.ebay.com/itm/316730444884)), GSO-10 ([eBay catalog 1065977617](https://www.ebay.com/p/1065977617)), GSO-250 ([eBay 222119964108](https://www.ebay.com/itm/222119964108)) | further views, cable exit, load buttons | medium |
| V1 | YouTube [qnTizOj1Zik](https://www.youtube.com/watch?v=qnTizOj1Zik) "GSO Load Cell" (2013, 720 x 480, 22 s), fetched through the lab Pi | a GSO on a bench at 17 to 20 s; the cell is about 50 px wide, so it confirms the cable end and the lock-up pins only | low |
| X1 | Older black-anodized "GSO-30" bodies (51 x 25.5 mm, "Rancho California" label, [eBay 311997470621](https://www.ebay.com/itm/311997470621), [Next Day Automation](https://www.nextdayautomation.com/products/used-transducer-techniques-gso-30-load-cell-30-grams-dimensions-51mm-x-25-5mm)) | a different, pre-1989 body; not modeled | high that it is a different design |

The maker's YouTube channel has three videos, none showing a GSO. eBay item pages return error pages
through both the runner and the lab Pi, so listing photos were found through a Bing image search run
in a browser through the Pi (exit network: Brigham Young University) and fetched from the image CDN.
