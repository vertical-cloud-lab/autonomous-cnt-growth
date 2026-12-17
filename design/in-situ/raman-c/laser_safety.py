"""Laser safety numbers for the in-situ and at-line Raman laser (issue 84, RISK-915, REQ-915). Agent-computed.

Question: what eyewear and what enclosure does a 50 mW, 532 nm continuous laser (C22a) need, and how far is each
beam the head can make hazardous (nominal ocular hazard distance, NOHD)?

Method: ANSI Z136.1-2014 intrabeam maximum permissible exposure (MPE) for visible continuous light, the same formula
as design/safety/safety_calcs.py (which used 100 mW as a placeholder):
- 0.25 s (aversion response): MPE = 1.8 t^0.75 mJ/cm2 over t, i.e. 2.546 mW/cm2;
- 10 s (deliberate viewing during alignment): 1.8 t^0.75 mJ/cm2 over t, i.e. 1.012 mW/cm2;
- eyewear optical density OD = log10(E / MPE), with E the power through a 7 mm pupil (the whole beam, as every beam
  here is no wider than 7 mm where it could reach an eye, or is evaluated at its narrowest);
- NOHD = (sqrt(4 P / (pi MPE)) - a) / phi for a beam of exit diameter a and full divergence phi;
- alignment at reduced power: the power at which the beam is Class 2 (1 mW).

Beams considered: the delivery fiber's bare end (disconnected; 105 um core, NA 0.22), the collimated beam inside the
head, the focused line beyond its focus (the only beam that leaves the head), and the at-line probe's spot.

Run:  python design/in-situ/raman-c/laser_safety.py     (writes out/laser_safety.json)
"""
from __future__ import annotations

import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
P_MW = 50.0
PUPIL_CM = 0.7


def mpe_mw_cm2(t_s: float) -> float:
    return 1.8 * t_s ** 0.75 / t_s          # mJ/cm2 over t, in mW/cm2 (0.25 s to 10 s, 400 to 700 nm)


def od_needed(P_mw: float, t_s: float, beam_cm: float | None = None) -> float:
    area = math.pi * (PUPIL_CM / 2) ** 2 if beam_cm is None or beam_cm < PUPIL_CM else math.pi * (beam_cm / 2) ** 2
    return max(0.0, math.log10(P_mw / area / mpe_mw_cm2(t_s)))


def nohd_m(P_mw: float, a_cm: float, phi_rad: float, t_s: float = 0.25) -> float:
    r = math.sqrt(4 * P_mw / (math.pi * mpe_mw_cm2(t_s)))
    return max(0.0, (r - a_cm) / phi_rad) / 100.0


def main() -> int:
    beams = {
        "fiber_end": dict(what="delivery fiber's bare end (105 um core, NA 0.22), disconnected with the laser on",
                          a_cm=0.0105, phi=2 * 0.22),
        "collimated_in_head": dict(what="collimated beam inside the head (6 mm, 105 um core over a 35 mm collimator)",
                                   a_cm=0.6, phi=0.0105 / 3.5),
        "line_beyond_focus": dict(what="the focused line beyond its focus (6 mm beam on the 185 mm objective: 0.032 rad "
                                       "across the line; the line's 2 mm length spreads it further)",
                                  a_cm=0.0, phi=0.6 / 18.5),
        "atline_spot": dict(what="at-line probe beyond its 47 mm focus (NA 0.20 objective, filled to about NA 0.05)",
                            a_cm=0.0, phi=2 * 0.05),
    }
    out = dict(power_mW=P_MW, wavelength_nm=532, standard="ANSI Z136.1-2014 (as REQ-915 requires)",
               mpe_mw_cm2={"0.25 s": round(mpe_mw_cm2(0.25), 3), "10 s": round(mpe_mw_cm2(10.0), 3)},
               od_needed={"0.25 s": round(od_needed(P_MW, 0.25), 2), "10 s": round(od_needed(P_MW, 10.0), 2)},
               class_2_power_mW=1.0, alignment_attenuation_OD=round(math.log10(P_MW / 1.0), 2), beams={})
    for k, b in beams.items():
        out["beams"][k] = dict(what=b["what"], nohd_m_0p25s=round(nohd_m(P_MW, b["a_cm"], b["phi"]), 2),
                               nohd_m_10s=round(nohd_m(P_MW, b["a_cm"], b["phi"], 10.0), 2))
    out["proposal"] = [
        "Class 1 in operation: the beam lives in the head, a closed dichroic box on the furnace's front face and the "
        "growth zone; a tube closes the camera side's gap between the shell and the lens (a beam that crosses an empty "
        "tube would otherwise leave through the camera's slot)",
        "laser emission enabled only when every cover switch is closed, the furnace lid is shut, and the transfer arm "
        "reports the sled at the growth position; a fail-closed shutter in the head; the laser's own interlock loop "
        "through the hard-wired safety chain",
        "eyewear: OD 3 or more at 532 nm (above the OD 2.1 the 10 s exposure needs) for service with covers off; align "
        "at 1 mW or less (Class 2 level), which takes OD 1.7 of attenuation in the beam",
        "register with BYU's Laser Safety Officer before first light (REQ-915)",
    ]
    (HERE / "out").mkdir(exist_ok=True)
    (HERE / "out" / "laser_safety.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
