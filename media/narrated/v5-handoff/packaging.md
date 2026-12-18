# How the kit's large items ship (issue 84, v4 note at 0:53)

Sterling on the v4 video at 0:53: "funny to see a MiR 250 coming out of a cardboard box. Would be a crate on a
pallet." This page records what each maker says in public about how its large items ship. The kit renderer reads
these findings from [`media/parts-kit/shipping.py`](../../parts-kit/shipping.py) (`PACK`), and every v5 kit clip's
`steps.json` records the packaging it drew for each line.

Looked up 2026-12-15 from public pages and manuals only: no sign-ins, no forms, no one contacted. Where a page
refused the runner, another public source was used; those pages are listed at the end.

## What each item ships in

| BOM | Product | Drawn as | Basis | What the source says | Source |
|---|---|---|---|---|---|
| R1 | MC250 (ER-FLEX top module and UR arm on a MiR250) | Assembled, arm folded, in a crate of stacked pallet collars on a EUR pallet (1200 x 800 mm); the lid lifts off, then the collars one by one | Maker states | Enabled Robotics' unboxing video shows the whole robot on a EUR pallet inside stacked collars printed "ENABLED ROBOTICS", with foam blocks; it drives off down a ramp. MiR's crate for a bare MiR250 has the same parts: "The bottom of the box (the pallet) / The lid of the box (the ramp) / The walls of the box / Protective foam blocks", and "Remove the pallet collars and the protective foam blocks." | Enabled Robotics, [Unboxing the ER-FLEX Mobile Cobot in Under an Hour](https://www.youtube.com/watch?v=iJVw1z8hCdw); MiR250 User Guide 2.1, [Unpacking](https://supportportal.mobile-industrial-robots.com/support-files/manuals/HTML/en/mir250_user_guide_2.1/Content/manuals/getting_started/unpacking.htm) and [Packing for transportation](https://supportportal.mobile-industrial-robots.com/support-files/manuals/HTML/en/mir250_user_guide_2.1/Content/manuals/packing_for_transportation/packing_for_transportation.htm) |
| R1, if the arm ships alone | UR12e (e-Series) | Not drawn: the MC250 comes assembled | Maker states | A carton (lid, then sleeve) with foam on a wooden pallet, moved by forklift: "Transport the robot to the site using a forklift. Open the box as illustrated." This applies to the used-arm option in `sourcing/used-candidates.csv`. | [UR lifting instructions](https://www.universal-robots.com/manuals/EN/HTML/SW10_15/Content/guide-inst_man_e-series/lifting_instructions.htm); [UR12e user manual](https://www.universal-robots.com/manuals/EN/PDF/SW5_20/user-manual-UR12e-PDF_online/733-429-00_UR12e_User_Manual_en_Global.pdf), p. 214 |
| R11 | MiR Charge 48V | A carton, as in v4 | Maker states | "This section describes the content of the MiRCharge 48V box." (unit 21 kg) | MiR Charge 48V Operating Guide v1.3, pp. 10 to 11 |
| G1 | MTI OTF-1200X-S tube furnace | A plywood crate on a pallet, 40 x 30 x 35 in. outside | Size from the maker; the crate is assumed | "Shipping Package Size: 40''(L) x 30''(W) x 35''(H) Shipping Weight 110 lbs"; "Large items will be shipped by LTL Freight regardless of the shipping method selected." The package type is not stated. MTI Korea lists 48 x 24 x 28 in. and 100 lb. | [MTI product page](https://mtixtl.com/products/otf-1200x-s), read from the [2025-11-10 Wayback copy](http://web.archive.org/web/20251110032133/https://mtixtl.com/products/otf-1200x-s); [MTI shipping page](https://mtixtl.com/pages/shipping) |
| SF28 | Labconco XPert Nano 3 ft, 3887320 | A carton on a pallet | Maker states | "Carefully remove the shrink-wrap or carton on the enclosure" and "Move the unit by placing a flat, low dolly under the shipping skid, or by using a floor jack." 255 lb (116 kg). | Labconco XPert Nano enclosures manual, pp. 8 to 9 |
| SF22 | Matheson 1179F gas cabinet | A carton on a pallet | Assumed | Matheson's 1170 brochure gives only the shipping weight, 540 lb (cabinet 79 x 40 x 19 in.). A comparable USA Safety cabinet "Ships fully assembled on a pallet by freight truck." | [Matheson 1170 brochure](https://www.mathesongas.com/pdfs/gasequipment/Model-1170-Cylinder-Gas-Cabinets.pdf), p. 1 |
| G40 | Agilent IDP-3 dry scroll pump | A carton, as in v4 | Maker states | "The pump is supplied in a special protective packing. Total weight of the packing, IDP-3 pump included, is approximately 10.5 kg (23 lbs)." | Agilent IDP-3 user manual (2023), p. 143 |
| LL1, LL2 | Uline H-11220 and H-11221 benches | Not drawn (no model in the kit) | Maker states; the pallet is assumed | "SHIPS UNASSEMBLED VIA MOTOR FREIGHT"; "Hardware packs are included in tabletop and frame packaging." | [H-11220](https://www.uline.com/Product/Detail/H-11220), [H-11221](https://www.uline.com/Product/Detail/H-11221); instructions IH-9638, p. 1 |
| SF35 | Labconco base stand | Not drawn (no model in the kit) | Assumed | A carton holding the frame, with the leg extensions loose: "Slide (4) leg extensions into base stand corner posts." 100 lb (telescoping, 3746701). | Labconco brochure, p. 6; manual, p. 10 |
| MTR1 | Film Sense FS-8 ellipsometer | A carton, as in v4 (the kit draws only its head, 119 mm) | Assumed | "Compact footprint (180 x 400 mm) and light (5 kg)." | [Film Sense product page](https://film-sense.com/film-sense-multi-wavelength-ellipsometer/) |

The other drawn lines 450 mm or larger are plates, sheets, tubing, enclosures and breadboards from catalog vendors
(G2, G23, G33, G71, G71a, G72, G72a, G73, G80, M11, M24, M26, R7a, R9a, R9b, E817, E818, E820, E821, MTR6). They are
recorded in `PACK` as a carton, assumed, so the renderer's `large_unpacked` check passes only when every large item
has been looked at.

## What the clips assume

- **The MC250's crate height and the arm's packing pose are not published.** The renderer stacks as many 200 mm
  collars as clear the robot (eight) and draws the arm in the robot model's stow pose
  (`design/robotics/cad/model.py`, `STOW_Q`, UR's own link meshes, BSD-3-Clause). The foam blocks and straps are
  not drawn.
- **The furnace's crate** is drawn at MTI's published package size, on a pallet. MTI says the package goes by
  freight but not what it is.
- **Labels on screen say which is which.** Each packed item's label ends with "(as the maker ships it)", "(the
  maker's package size; the crate is assumed)" or "(assumed: ...)".

## Pages that refused the runner

mtixtl.com (HTTP 429; the Wayback copy was used), Terra Universal, laboratory-equipment.com, EquipNet and
enabled-robotics.com (403), Alibaba (captcha) and the YouTube watch page (bot check; the public thumbnail frame and
title were used). The distributor size for the Labconco crate (about 42 x 34 x 44 in.) came from search-result text
only and is not used.
