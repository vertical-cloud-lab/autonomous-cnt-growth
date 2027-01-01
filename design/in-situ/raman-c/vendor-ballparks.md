# What adding Raman would cost

**Status (2027-01-01):** Raman is an option, not part of the base instrument (DEC-424). This page collects ballpark prices
that two vendors gave Sterling by email in November 2026 for a different project (Raman on 2D materials), rounded to about
1 %. They are not quotes, and nobody has been asked to price a system for nanotube forests.

## Options and prices

| Option | What it includes | Price | Request with option C and the droplet station, if added |
|---|---|---|---|
| None (today's plan) | | $0 | $956,000 to $1,383,000 |
| Our own design, after growth only | spectrometer, laser, probe and a scan stage beside the load lock ([README](README.md)) | $37,000 to $73,000 | $993,000 to $1,456,000 |
| Our own design, after and during growth | the same, plus a head that looks into the growth tube (C22, C22a, C22b, C40 to C71, SF29) | $48,000 to $85,000 | $1,004,000 to $1,469,000 |
| HORIBA iHR320 on a microscope we supply | spectrometer, CCD, 532 nm laser and microscope adapter | about $97,000 with shipping, 2026 list | $1,053,000 to $1,480,000 |
| HORIBA standalone SMS system | the same, plus an Olympus BX-53 microscope, objectives and a motorized XY stage | about $152,000 with shipping, 2026 list | $1,108,000 to $1,535,000 |
| Renishaw Virsa or inVia, basic single-laser system | one laser and software for scripting | $150,000 to $200,000 | $1,106,000 to $1,583,000 |

Every option puts the high end over $1.4 million. The prices above add parts only, which the budget treats as outside the
indirect base.

**Our own design may be priced low.** Its spectrometer, laser and probe are estimates ($27,000 to $59,000 together), not
quotes. HORIBA's spectrometer, CCD, laser and adapter alone are about $97,000, though those are built for finer resolution
than reading the G and D bands needs.

## Specifications

| | HORIBA iHR320 / SMS |
|---|---|
| Laser | 532 nm |
| Resolution, 1800 gr/mm grating and 2048-pixel CCD | 1.3 to 1.9 cm⁻¹ at 400 cm⁻¹; 1.1 to 1.6 cm⁻¹ near the G band |
| Wide view, 300 gr/mm grating | about 580 to 870 nm in one frame |
| Lowest shift with the standard filters | 80 cm⁻¹, free-space coupling |
| Spot with a 100x objective | under 2 µm free-space; under 6 µm by fiber |
| Software control | EzSpec-SDK: Python, C++, C#, LabVIEW |
| Needs from our side (upgrade version) | an upright Olympus, Nikon, Zeiss or Leica microscope with a free left-side C-mount camera port |

Renishaw gave no detailed specifications. It said access below about 5 cm⁻¹ adds $20,000 to $50,000, and that meeting the 2D
project's full list, which included about 10 cm⁻¹, would take at least $200,000 to $250,000. Forests shouldn't need that
option: the G and D bands are near 1,580 and 1,350 cm⁻¹, and the breathing modes of thin tubes are above about 100 cm⁻¹.

## What is not known

- The price of a HORIBA system with a fiber probe in place of a microscope. Sterling asked, and the reply didn't include it.
  That version would fit a robot-loaded station or the growth tube best.
- Whether either vendor's system could be loaded and run by the robot without a person.
- What the mount, enclosure and laser safety parts would add to a vendor system. They are only in our own design's price.
