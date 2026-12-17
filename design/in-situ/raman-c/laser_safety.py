"""Laser safety numbers for the in-situ and at-line Raman laser (issue 84, RISK-915, REQ-915). Agent-computed.

Question: what eyewear and what enclosure does the 100 mW, 532 nm continuous laser (C22a, single-mode fiber output,
params.yaml) need, and how far is each beam the head can make hazardous (nominal ocular hazard distance, NOHD)?

Method: ANSI Z136.1-2014 intrabeam maximum permissible exposure (MPE) for visible continuous light, the same formula
as design/safety/safety_calcs.py (which used 100 mW as a placeholder):
- 0.25 s (aversion response): MPE = 1.8 t^0.75 mJ/cm2 over t, i.e. 2.546 mW/cm2;
- 10 s (deliberate viewing during alignment): 1.8 t^0.75 mJ/cm2 over t, i.e. 1.012 mW/cm2;
- eyewear optical density OD = log10(E / MPE), with E the power through a 7 mm pupil (the whole beam, as every beam
  here is no wider than 7 mm where it could reach an eye, or is evaluated at its narrowest);
- NOHD = (sqrt(4 P / (pi MPE)) - a) / phi for a beam of exit diameter a and full divergence phi;
- alignment at reduced power: the power at which the beam is Class 2 (1 mW).

Beams considered, each at the most power it can carry: the laser's own output with its fiber disconnected (100 mW);
the single-mode delivery fiber's bare end (60 mW after coupling, NA 0.12); the collimated beam inside the head (2 mm,
f = 11 mm collimator); the focused line beyond its focus (the only beam that leaves the head; at most the 37 mW the
head delivers); and the at-line probe beyond its focus (the laser through the probe's 105 um fiber at full power).

Run:  python design/in-situ/raman-c/laser_safety.py     (writes out/laser_safety.json)
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
PAR = yaml.safe_load((HERE / "params.yaml").read_text())
P_MW = PAR["laser"]["power_mW"]                                  # at the laser
P_FIBER = P_MW * PAR["laser"]["sm_fiber_coupling"]               # out of the single-mode delivery fiber
P_HEAD = json.loads((HERE / "out" / "snr.json").read_text())["placements"]["backlight_side_1in"]["high"]["P_cap_mW"]
P_PROBE = P_MW * 0.8 * PAR["atline"]["probe_T"]                  # full power into the probe's 105 um fiber (coupling 0.8)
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
    lam_cm = 532e-7
    beams = {
        "laser_output": dict(what="the laser's own output with its fiber disconnected (collimated, about 1 mm, 1 mrad)",
                             P=P_MW, a_cm=0.1, phi=1.0e-3),
        "fiber_end": dict(what="single-mode delivery fiber's bare end (NA 0.12), disconnected with the laser on",
                          P=P_FIBER, a_cm=0.00035, phi=2 * 0.12),
        "collimated_in_head": dict(what="collimated beam inside the head (2 mm from the f = 11 mm collimator)",
                                   P=P_FIBER, a_cm=0.2, phi=4 * lam_cm / (math.pi * 0.2)),
        "line_beyond_focus": dict(what="the line beyond its focus (30 um half-width waist: 11 mrad across; 2 mm over 190 mm "
                                       "along; geometric mean of the two)",
                                  P=P_HEAD, a_cm=0.0, phi=math.sqrt(2 * lam_cm / (math.pi * 0.003) * 0.2 / 19.0)),
        "atline_spot": dict(what="at-line probe beyond its 47 mm focus (NA 0.20 objective, filled to about NA 0.05)",
                            P=P_PROBE, a_cm=0.0, phi=2 * 0.05),
    }
    out = dict(power_mW=P_MW, power_after_fiber_mW=round(P_FIBER, 1), power_after_head_max_mW=round(P_HEAD, 1),
               wavelength_nm=532, standard="ANSI Z136.1-2014 (as REQ-915 requires)",
               mpe_mw_cm2={"0.25 s": round(mpe_mw_cm2(0.25), 3), "10 s": round(mpe_mw_cm2(10.0), 3)},
               od_needed={"0.25 s": round(od_needed(P_MW, 0.25), 2), "10 s": round(od_needed(P_MW, 10.0), 2)},
               class_2_power_mW=1.0, alignment_attenuation_OD=round(math.log10(P_MW / 1.0), 2), beams={})
    for k, b in beams.items():
        out["beams"][k] = dict(what=b["what"], power_mW=round(b["P"], 1), nohd_m_0p25s=round(nohd_m(b["P"], b["a_cm"], b["phi"]), 2),
                               nohd_m_10s=round(nohd_m(b["P"], b["a_cm"], b["phi"], 10.0), 2))
    out["proposal"] = [
        "Class 1 in operation: the beam lives in the head, a closed dichroic box on the furnace's front face and the "
        "growth zone; a tube closes the camera side's gap between the shell and the lens (a beam that crosses an empty "
        "tube would otherwise leave through the camera's slot)",
        "laser emission enabled only when every cover switch is closed, the furnace lid is shut, and the transfer arm "
        "reports the sled at the growth position; a fail-closed shutter in the head; the laser's own interlock loop "
        "through the hard-wired safety chain",
        f"eyewear: OD 3 or more at 532 nm (above the OD {od_needed(P_MW, 10.0):.1f} a 10 s exposure to the full "
        f"{P_MW:.0f} mW needs) for service with covers off; align at 1 mW or less (Class 2 level), which takes OD "
        f"{math.log10(P_MW):.1f} of attenuation in the beam",
        "register with BYU's Laser Safety Officer before first light (REQ-915)",
    ]
    (HERE / "out").mkdir(exist_ok=True)
    (HERE / "out" / "laser_safety.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
