# Sources visited by helper B (2026-12-11)

Exit network for Pi traffic: Brigham Young University (Utah, US).

## Pi browser (plain Chrome, xdotool, screenshots)
| Page | Outcome |
|---|---|
| https://www.mcmaster.com/5537T902/ | "Access has been restricted" (blocked) |
| https://www.mcmaster.com/ (autocompleted to /5537T902/) | 403 Forbidden; stopped McMaster |
| https://www.thorlabs.com/item/TR6, /item/PH6, /item/BA2 | OK |
| https://www.thorlabs.com/optical-posts-half-inch-and-12-mm | OK (303 SS text) |
| https://www.thorlabs.com/half-inch-post-holders (Overview, Insights) | OK |
| https://www.thorlabs.com/slotted-bases (Overview, Insights) | OK |
| https://www.thorlabs.com/optical-post-assemblies; /1-inch-optical-post-assemblies | OK (navigation) |
| https://www.thorlabs.com/1-inch-25.0-mm-pedestal-pillar-posts | OK, qualitative only |
| https://scholar.google.com/scholar?hl=en&amp;q=aluminum+profile+frame+joint+rotational+stiffness | reCAPTCHA; stopped |
| https://www.agilent.com/en/product/vacuum-technologies/dry-scroll-pumps/idp-pumps/idp-3-dry-scroll-pump | Access Denied |

## Plain fetch (curl from the runner unless noted)
| Page | Outcome |
|---|---|
| https://www.mcmaster.com/5537T902/ | 200, JavaScript shell, no data |
| NOAA PSL MOSAiC McMaster PDF and its folder | 404; Wayback snapshot 20241218172724 fetched (used) |
| Wayback availability for mcmaster.com/5537T902, T536, T983 | no snapshots |
| https://8020.net/30-3030.html | OK (used) |
| item24: .../profile-6-30x30-light-natural-26346; us-product directlink 43944; be-product 43943 | 404; 404; redirect to home |
| https://www.item24.com/en-us/profile-6-30x30-natural-45103 and ...-light-natural-41906 | OK (used) |
| https://us.misumi-ec.com/vona2/detail/110302683830/; https://es.misumi-ec.com/vona2/detail/110302686630 | shell without data; 429 |
| Misumi PDFs: cz P2_0571-0572 (used), hu aluminiumextrusions.pdf (used), uk P2_0573-0574 | OK |
| Bosch Rexroth strut-profile-3842992888 (20x20) and strut-profile-3842990720 | OK (used) |
| https://docs.rs-online.com/c75a/0900766b816ca1a7.pdf | 403 runner, 403 curl through Pi |
| https://res.cloudinary.com/dqr43pg19/image/upload/v1747832186/s_cp-11086_attachment_1 | OK (Rexroth data sheet copy, used) |
| https://www.framingtech.com/products/metric-profiles/30mm-with-8mm-t-slot/30-x-30 | OK (used) |
| Lesker agv0250pvif and c6-0450 | certificate chain error; OK after adding Sectigo intermediate from AIA (used) |
| https://mtixtl.com/products/otf-1200x-s?variant=44631001071864 | OK (used) |
| AutomationDirect pn page; catalog page with cookie jar; cut sheet; s_wm_341213_plsdwm.pdf | redirect loop; OK; OK; OK |
| https://www.agilent.com/store/en_US/Prod-IDP3B01/IDP3B01; IDP-3 datasheet, brochure, catalog PDFs | 403 runner; datasheet and catalog 403 through Pi curl |
| Ideal Vacuum copy of IDP-3 manual 2023 | OK (used) |
| Labconco product page, specifications and manual pages, manual PDF | OK (used) |
| https://store.alicat.com/products/flow-controller?variant=36393697181849 | OK, no weight |
| Alicat DOC-SPECS-MC-MID.pdf (used), DOC-SPECS-MC-LOW.pdf | OK |
| TDK EMEA Zplus-Shortform-Datasheet.pdf | 403 runner, 403 Pi curl |
| https://static.rapidonline.com/pdf/515765_da_en_01.pdf | OK (used) |
| Thorlabs item pages by curl | JavaScript shell |
| Newport stability page and PTB PDF | OK (used) |
| Allied Vision camera-selector URL (guessed); U-319 datasheet PDF | 404; OK (used) |
| Edmund pages 42987, 17562, 18056 | OK (used) |
| MDC 407004, 406004; Nor-Cal 4C-250 | 404; OK (used) |
| Total Materia 3244147 | OK (free subset, used) |
| isl.charlotte.edu aluminum-structural-framing-theory | redirected to a program page, no content |
| OpenAlex API (5 queries), Semantic Scholar API (2), Crossref (3) | 429; 429; off-topic |

## WebFetch tool
| Page | Outcome |
|---|---|
| https://www.mcmaster.com/5537T902/ | empty |
| .../aluminum-bars/material~aluminum-2/material~6560-aluminum | OK (6560 braces) |
| .../slotted-framing/t-slotted-framing-component~rail (twice) | OK (5537T902 row, used) |
| .../products/t-slotted-framing-rails/ | filters only |
| https://www.mcmaster.com/t-slotted-framing-feet | OK (5537T983 row, used) |
| https://www.mcmaster.com/t-slotted-framing-brackets; .../corner-bracket-type~open-gusset/ | one sentence; empty |
| Lesker pages | certificate error |
| pdf.directindustry.com Rexroth strut profiles; docsity technical data | 403; 403 |
| docs.rs-online.com 4b0e/A700000009494056.pdf, d36a/A700000006655669.pdf | over 10 MB limit |

## Web search queries (WebSearch tool)
McMaster 5537T902 rail; "6560" yield strength McMaster; "5537T902"; item Profile 6 30x30 light inertia;
Misumi HFS6-3030 properties; Bosch 30x30L; Rexroth AlMgSi0.5 F25 E; "3 842 540 392"; Rexroth EN AW-6060
Rp0.2 E; Agilent IDP-3 manual rpm weight vibration; TDK Z+ Z20-10 weight fan; Alicat MC weight; Thorlabs
post rigidity resonance; Allied Vision U-319m mass; 6-way cross 4.5 in. CF weight; 6560 T6 yield; item
Angle Bracket Set 6 30x30 load.
