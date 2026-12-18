# Tube-section sourcing: rectangular, rounded-rectangle and fused quartz sections

Read 2026-12-16 from public pages only (no sign-ins, forms, quotes or contact). Every number is in
[`vendors.csv`](vendors.csv) with its URL. "Inference" marks my reading, not a vendor statement.

## Bottom line

- **No US or European stock list has rectangular or square fused quartz near 40-60 mm.** The largest
  stocked sizes are F&D's 25 mm ID square and 10 x 22 mm ID rectangle (1.75 mm wall; 256.09 and
  177.82 USD per foot) and TGP's 14 mm square and 8 x 12 mm rectangle (0.9 mm wall). VitroCom's large
  rectangular tubing (to 50 x 30 mm) is borosilicate; McMaster-Carr and MTI list round quartz only.
- **Only Chinese makers list 50 x 50 mm square quartz with 3-6 mm walls** (TOQUARTZ/ATCERA
  AT-QTZ-FG003/004: 40 x 40 and 50 x 50, up to 1000 mm long, +/-0.1 mm claimed, +/-0.5 mm "standard"
  on another page, corner radius custom), made to order, no price shown, 4-6 weeks. Marketplace prices
  (0.50-50 USD "per piece", same for every size) are placeholders.
- **Rounded-rectangle (flat or oval) quartz is custom only:** TGP makes it "to your specification";
  SCHOTT (which bought QSIL in January 2025) lists flat and oval tubes without sizes; Heraeus says many
  products come "in square and rectangular format" but publishes no tube sizes.
- **A section fused between round 50 mm ends is custom everywhere and unpriced.** The nearest priced
  anchor is MTI's stock TQ25FB (25 mm ends, 50 x 44 mm center section; glassblown, inference) at
  998.00 USD; the BOM placeholder of 1,000-3,000 USD looks reasonable (inference).

## Who does the custom work

Quartz glassblowing is stated by TGP (Ohio; ball and socket and flat O-ring joints, quartz-to-Pyrex
graded seals), GM Quartz (California; glassblowing, CMP polishing, 2 in. quartz pipe flange 400 USD),
Robson Scientific (UK; lathe-drawn tubing, flat, curved or stepped windows, 50 mm graded seal
GBP 218.52, 50 mm tube 2-3 working weeks), Precision Glassblowing (Colorado; rectangular
fused-silica cells on CF flanges; simple items 1-2 weeks, complex up to 4-6 weeks), Finkenbeiner,
Prism Research Glass and Aachener Quarzglas-Technologie Heinrich (Germany; hot working, polishing,
optical windows). AdValue makes parts to drawing; Quartz Plus and United Silica give no details online;
Quartz Scientific's site now redirects to SICO Technology. Starna's quartz cells are "fused into a
single homogeneous unit by heat alone", annealed, and rated to three atmospheres of pressure
difference: the plate-box method at cuvette scale. No page explicitly offers a rectangular-to-round
transition or fused-in windows; both are ordinary custom requests (inference). Aixtron's MOCVD patent
(US 4,991,540) describes a quartz vessel that widens from a round inlet to a rectangular channel,
and glassblowers shape round tubing into square sections over graphite mandrels (ASGS 2011 paper,
borosilicate).

## Polished plates for a glassblower

Esco Optics: 50.8 mm square G1 fused-quartz windows (60-40 scratch-dig, 2 waves per inch or better, parallel
within 10 arcmin, +/-0.125 mm) at 27.72 USD (3.18 mm) and 30.03 USD (4.76 mm); S1-UV fused silica 79.70 USD.
TGP: 2 x 2 x 1/8 in. ground and polished plate 25.50 USD (flat within 0.00011 in. per inch, parallel within
0.005 in.), from the shop that would also fuse it in. Edmund Optics #47-231: 50 x 50 x 4 mm Corning 7980, 1 wave,
parallel within 5 arcmin, 135.00 USD, 20+ in stock. GM Quartz: 2 x 2 x 1/8 in. plate 13.31 USD (no flatness
stated). Robson: 50 mm polished disc, 3 mm, GBP 97.41. One 2 in. plate yields both 40 x 22 mm windows. A NASA patent (US 4,614,428) fused
polished silica windows to a tube by heating the tube wall, not the window, then re-polished and annealed.

## Sealing rectangular glass

No stock O-ring coupling, flange or viewport for rectangular glass turned up. Seal on round ends fused
to the section, with the existing O-ring compression flanges (inference).

## Strength, annealing and vacuum

- GE guide: tensile strength over 48 MPa (7,000 psi) with good surfaces, but "a design stress of
  .68 x 10^7 Pa (1,000 psi) is generally recommended" (Momentive says the same); plate formulas use
  about a 7:1 factor.
- Annealing point 1215 C, strain point 1120 C; cool up to 100 C per hour for sections under 25 mm
  (Momentive); TGP warns of new strain if cooled fast from above 1120 C.
- No vendor rates rectangular quartz for vacuum. Aixtron's patent says rectangular quartz tubes "are
  not very sturdy under pressure differences" and adds an outer round tube. MTI allows vacuum in round
  tubes only up to 1000 C.
- My first estimate (inference): under 1 atm a 50 mm flat wall sees 12-19 MPa at 3 mm, 7-10 MPa at
  4 mm and 4-6 MPa at 5 mm (clamped to simply supported long plate), against 0.7 MPa in the round
  50 x 44 tube. The FEA of a long 50 x 50 mm tube with 0.5 mm inside corner radii
  (`../stress/corner_slice.py`) gives less, because the closed section's corners share the load: 7.83 MPa at
  3 mm, 3.55 MPa at 4 mm and 1.78 MPa at 5 mm. So 4 mm walls keep a 50 mm rectangle under 1,000 psi.

## Blocked or unreadable

**Second pass through the lab Pi's browser (2026-12-16, BYU network, no sign-ins):** TGP's live rectangular and
square tubing pages match the Wayback prices; TGP's polished plates, Edmund #47-231 and one Alibaba listing were
read (rows updated in `vendors.csv`). Made-in-China showed a Cloudflare "Verify you are human" check through the
Pi too; the pass stopped there and did not solve it.

First pass, from the runner: Cloudflare 403 on every technicalglass.com page (read through Wayback instead); 429 on mtixtl.com HTML
(public product data worked); Momentive property pages now 404 (Wayback); allenscientificglass.com
does not resolve; no website found for H. Baumbach & Co. Full URLs:

```
https://technicalglass.com/product-pages/fused-quartz-specialty-tubing/clear-fused-quartz-rectangular-tubing/
https://www.made-in-china.com/products-search/hot-china-products/Square_Quartz_Tube.html
https://www.made-in-china.com/products-search/hot-china-products/Rectangular_Quartz_Tube.html
https://www.alibaba.com/product-detail/_1600528960470.html
https://www.alibaba.com/product-detail/Custom-Clear-Fused-Silica-Square-Rectangular_1601274101232.html
https://www.alibaba.com/showroom/rectangular-quartz-tube.html
https://www.alibaba.com/showroom/square-quartz-glass-tube.html
https://www.edmundoptics.com/p/50-x-50mm-uncoated-1lambda-fused-silica-window/7253/
https://abachy.com/catalog/services/manufacturing-services/sawing-lapping-grinding-polishing-service/japan-cell-co-ltd
https://www.multi-lab.co.uk/
```

## URLs used

```
https://web.archive.org/web/20250710210659/https://technicalglass.com/product-pages/fused-quartz-specialty-tubing/clear-fused-quartz-rectangular-tubing/
https://web.archive.org/web/20251013161315/https://technicalglass.com/product-pages/fused-quartz-specialty-tubing/clear-fused-quartz-square-tubing/
https://web.archive.org/web/20250807120417/https://technicalglass.com/product-pages/fused-quartz-specialty-tubing/clear-fused-quartz-oval-tubing/
https://web.archive.org/web/20251011024939/https://technicalglass.com/product-pages/fused-quartz-specialty-tubing/
https://web.archive.org/web/20251011024941/https://technicalglass.com/custom-quartz-fabrication/
https://web.archive.org/web/20260907170959/https://technicalglass.com/technical-properties/
https://web.archive.org/web/20261019034005/https://technicalglass.com/pressure-calculations/
https://web.archive.org/web/20250803172408/https://technicalglass.com/usage-guide/
https://fdglass.com/product/clr-fused-qtz-rect-tubing/
https://fdglass.com/product/fd-clear-fused-quartz-square-tubing/
https://fdglass.com/product-category/fd-non-circular-quartz/
https://toquartz.com/square-quartz-tube/
https://toquartz.com/square-round-quartz-tubes-comparison-guide/
https://toquartz.com/toquartz-quartz-glass-tubes-standard-sizes-and-full-fabrication-capabilities/
https://www.atcera.com/quartz-rectangular-tube-square-tubing-transparent_p287.html
https://cnhighborn.en.made-in-china.com/product/eNVmcCMJnYWh/China-Polishing-Customize-Square-Clear-Quartz-Glass-Tube.html
https://dehuilighting0301.en.made-in-china.com/product/SQBYHvxEaRcK/China-Custom-Transparent-Polish-Square-Quartz-Glass-Tube-Rectangular-Tube-with-Different-Sizes.html
https://dehuilighting0301.en.made-in-china.com/product-group/VMSGuPDybgWA/Rectangle-Quartz-Tube-1.html
https://carl2016.en.made-in-china.com/product/wKGxpneobvRb/China-Custom-Square-Shape-Clear-Quartz-Glass-Tube-Supplier.html
https://www.quartzpacificglobal.com/showroom/high-purity-square-silica-quartz-glass-tube.html
https://www.continentaltrade.com.pl/en/our-offer/technical-glass/quartz-glass-products/quartz-special-products
https://www.vitrocom.com/
https://www.vitrocom.com/glass-products/5-rectangle-glass-tubing/
https://www.vitrocom.com/glass-products/6-square-glass-tubing/
https://www.vitrocom.com/glass-products/1-rectangle-miniature-hollow-glass-tubing-vitrotubes/
https://cmscientific.com/products/Rectangle%20Capillaries
https://www.johnmoncrieff.co.uk/quartz-square-glass-tubes
https://www.azom.com/news.aspx?newsID=13183
https://www.heraeus-covantics.com/brands/clear-fused-quartz
https://www.heraeus-covantics.com/products-and-solutions/products-by-shape/tubes
https://www.heraeus-covantics.com/products-and-solutions/products-by-shape/tubes/fused-quartz-and-silica-tubes-for-lamp-manufacturing
https://www.heraeus-covantics.com/products-and-solutions/products-by-shape/tubes/fused-quartz-and-silica-tubes-for-semiconductor-applications
https://www.heraeus-covantics.com/tools-and-services/services/custom-quartz-glass-manufacturing
https://www.schott.com/en-us/products/ilmasil-quartz-glass-p1001217
https://www.schott.com/news-and-media/media-releases/2025/successful-completion-of-qsil-gmbh-quarzschmelze-ilmenau-acquisition-marks-milestone
https://www.momentivetech.com/wp-content/uploads/2026/04/momentive-technologies-quartz-tubes.pdf
https://web.archive.org/web/20261022172530/https://www.momentivetech.com/materials/fused-quartz-materials/quartz-properties/mechanical-properties
https://web.archive.org/web/20261022172531/https://www.momentivetech.com/quartz-calculators
https://web.archive.org/web/20260719061605/https://www.momentivetech.com/materials/fused-quartz-materials/quartz-properties/usage-guidelines
https://web.archive.org/web/20260817011647/https://www.momentivetech.com/materials/fused-quartz-materials/quartz-properties/rupture-calculations
https://finkenbeiner.com/gedata.html
http://finkenbeiner.com/quartzware.php
https://mtixtl.com/products/qztube-50ge-1000
https://mtixtl.com/products/tq25fb
https://advaluetech.com/products/fused-quartz/clear-quartz-tubing-open-ends
https://advaluetech.com/custom-fused-quartz-products
https://web.archive.org/web/20240622060141/https://qsiquartz.com/custom-fused-quartz/clear-fused-quartz-tubing/
https://www.sico-tec.com/
https://gm-quartz.com/
https://gm-quartz.com/pages/fabrication
https://gm-quartz.com/products/quartz-tubing
https://gm-quartz.com/products/quartz-ground-plates
https://gm-quartz.com/products/quartz-pipe-flanges
https://www.robsonscientific.co.uk/
https://www.robsonscientific.co.uk/quartz-glass-products/quartz-tubing
https://www.robsonscientific.co.uk/reports/pricelist.php
https://escooptics.com/products/windows-commercial-quality-square-g1-commercial-grade-fused-quartz
https://escooptics.com/products/windows-commercial-quality-square-s1-uv-grade-fused-silica
https://www.mcmaster.com/products/glass/ultra-high-temperature-quartz-glass-tubes
https://www.mcmaster.com/fused-quartz
https://precisionglassblowing.com/custom-glassware/
https://precisionglassblowing.com/custom-bec-mot-cells/
https://starnacells.com/d_download/2026_Cell_Catalog.pdf
https://www.quarzglas-heinrich.de/
https://www.quarzglas-heinrich.de/materialien/quarzglas/
https://www.quarzglas-heinrich.de/loesungen/optische-zugaenge/
https://www.quarzglas-heinrich.de/verfahren/heissbearbeitung/
https://www.prismresearchglass.com/
https://www.quartzplus.com/
https://www.unitedsilica.com/
https://chemglass.com/pages/order_custom
https://www.waleapparatus.com/
https://www.accuglassproducts.com/vacuum-viewports/fused-silica-viewports
https://patents.google.com/patent/US4991540
https://patents.google.com/patent/US4614428
https://asgs-glass.org/download/155/2010-2019-proceedings/10315/asgs-proceedings-2011.pdf
```
