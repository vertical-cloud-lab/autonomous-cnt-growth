#!/usr/bin/env python3
"""Hand estimates behind design/in-situ/options.md (simulation skill: hand estimates at the concept).

Each section answers one question the ranking or the top option's design depends on:

  1. Side-view telecentric imaging: object pixel, field, depth of field, diffraction limit, edge
     precision, frame rate and data rate for the candidate lenses on the chosen camera.
  2. Thermal glow from the hot stage and forest against a 470 nm backlight, with and without the
     filters: why the light is blue and the camera is filtered.
  3. In-situ mass: the balance noise a density measurement needs, per forest layer.
  4. Time-resolved reflectivity: height per fringe and the usable range.
  5. In-situ Raman from above: how deep into the forest the laser reaches (so which material it sees).
  6. Viewport heating by the hot stage.

    python insitu_numbers.py [--out out]

Writes out/numbers.md and out/numbers.json. Inputs are datasheet values (cited inline) or stated
assumptions; every assumption is listed in the output. Standard library only.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

H, C, KB, SIGMA = 6.62607015e-34, 2.99792458e8, 1.380649e-23, 5.670374419e-8

# Camera: Allied Vision Alvium 1800 U-319m (Sony IMX265), Edmund #14-871, fetched 2026-12-09:
# 3.45 um pixels, 53 fps, 1/1.8" sensor. IMX265 active array 2064 x 1544 (Sony IMX265 datasheet).
CAM = {"name": "Alvium 1800 U-319m", "px_um": 3.45, "nx": 2064, "ny": 1544, "fps": 53, "bits": 12}
# Lenses: Edmund SilverTL pages fetched 2026-12-09 (DoF at f/10, 20 % @ 20 lp/mm; object-side NA).
LENSES = [
    {"name": "0.50X SilverTL #63-074", "mag": 0.50, "wd_mm": 120.0, "dof_mm": 2.1, "na": 0.041, "usd": 1295},
    {"name": "0.75X SilverTL #67-731", "mag": 0.75, "wd_mm": None, "dof_mm": 0.8, "na": 0.062, "usd": 1295},
    {"name": "1.0X SilverTL #58-430", "mag": 1.00, "wd_mm": None, "dof_mm": 0.5, "na": 0.082, "usd": 1295},
]
LAMBDA_NM = 470.0          # backlight: Advanced Illumination BX2 collimated 470 nm (Edmund #73-830)
SUBPIX = 0.1               # assumed edge-fit precision per column, pixels (typical for a sharp shadow)
EDGE_COLUMNS = 200         # assumed number of columns averaged along a forest top edge (about 1.4 mm wide at 0.5X)


def planck(lam_nm: float, t_k: float) -> float:
    """Spectral radiance, W m^-2 sr^-1 nm^-1."""
    lam = lam_nm * 1e-9
    return 2 * H * C**2 / lam**5 / math.expm1(H * C / (lam * KB * t_k)) * 1e-9


def band_radiance(lo: float, hi: float, t_k: float, step: float = 1.0) -> float:
    n = int((hi - lo) / step)
    return sum(planck(lo + (i + 0.5) * step, t_k) for i in range(n)) * step


def imaging() -> list[dict]:
    rows = []
    for L in LENSES:
        obj_px = CAM["px_um"] / L["mag"]
        fov_x = CAM["nx"] * obj_px / 1000
        fov_y = CAM["ny"] * obj_px / 1000
        diff = 0.61 * LAMBDA_NM / 1000 / L["na"]
        edge = SUBPIX * obj_px / math.sqrt(EDGE_COLUMNS)
        rows.append({
            "lens": L["name"], "object_pixel_um": round(obj_px, 2), "fov_mm": f"{fov_x:.1f} x {fov_y:.1f}",
            "dof_mm": f"+/-{L['dof_mm']}", "diffraction_um_470nm": round(diff, 1),
            "edge_precision_um": round(edge, 2),
            "max_rate_um_s_at_1px_per_frame": round(obj_px * CAM["fps"], 0),
            "fps_for_1um_steps_at_10um_s": 10,
        })
    return rows


def glow() -> dict:
    out = {}
    led_radiance = 6.0  # W m^-2 sr^-1 nm^-1: assumed for a blue LED backlight of ~1e4 cd/m^2 over a 25 nm band
    for t_c in (700, 750, 800, 900):
        t = t_c + 273.15
        out[t_c] = {
            "glow_465_475_W_m2_sr": band_radiance(465, 475, t),
            "glow_400_1000_W_m2_sr": band_radiance(400, 1000, t),
            "led_465_475_W_m2_sr": led_radiance * 10,
        }
        out[t_c]["ratio_led_to_glow_filtered"] = out[t_c]["led_465_475_W_m2_sr"] / out[t_c]["glow_465_475_W_m2_sr"]
        out[t_c]["ratio_led_to_glow_unfiltered"] = out[t_c]["led_465_475_W_m2_sr"] / out[t_c]["glow_400_1000_W_m2_sr"]
    return out


def mass() -> list[dict]:
    rows = []
    for rho in (0.01, 0.03, 0.1):              # g/cm^3 (10 to 100 mg/cm^3, forest densities)
        for area in (1.0, 4.0):                # cm^2 (10 x 10 mm chip, 20 x 20 mm chip)
            for dh_um in (10, 50, 100):
                dm_ug = rho * area * dh_um * 1e-4 * 1e6
                rows.append({"rho_mg_cm3": rho * 1000, "area_cm2": area, "layer_um": dh_um,
                             "layer_mass_ug": round(dm_ug, 1),
                             "noise_for_10pct_ug": round(dm_ug * 0.1, 2)})
    return rows


def trr() -> dict:
    return {f"{lam} nm": {"height_per_fringe_nm": round(lam / 2 / 1.0, 0)} for lam in (405, 470, 633)}


def raman_depth() -> dict:
    # Effective absorption of a forest ~ volume fraction x absorption coefficient of graphite.
    alpha_graphite = 5e5        # cm^-1 near 532 nm (order of magnitude; graphite k ~ 1.3-2)
    out = {}
    for phi in (0.005, 0.01, 0.05):
        depth_um = 1 / (phi * alpha_graphite) * 1e4
        out[f"phi={phi}"] = {"penetration_um": round(depth_um, 1),
                             "raman_probe_depth_um (round trip, 1/(2 alpha))": round(depth_um / 2, 1)}
    return out


def window_heat() -> dict:
    t = 800 + 273.15
    stage_area = 0.030 * 0.030       # m^2, 30 x 30 mm hot stage face (assumed)
    emitted = 0.9 * SIGMA * t**4 * stage_area     # W into the hemisphere
    a_win = math.pi * 0.019**2       # Ø38 mm clear aperture
    out = {}
    for d in (0.06, 0.09, 0.12):
        f = a_win / (math.pi * d**2)  # view factor, small window facing a small diffuse source (side view: cos terms < 1)
        out[f"{int(d*1000)} mm"] = {"intercepted_W": round(emitted * f, 2)}
    out["stage_emitted_W"] = round(emitted, 1)
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(Path(__file__).with_name("out")))
    a = ap.parse_args()
    res = {"camera": CAM, "imaging": imaging(), "glow": glow(), "mass": mass(), "trr": trr(),
           "raman_depth": raman_depth(), "window_heat": window_heat(),
           "assumptions": {"edge_subpixel_px": SUBPIX, "edge_columns": EDGE_COLUMNS,
                           "led_spectral_radiance_W_m2_sr_nm": 6.0, "forest_index_for_trr": 1.0,
                           "alpha_graphite_cm-1": 5e5, "stage_face_mm": "30 x 30", "stage_emissivity": 0.9}}
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "numbers.json").write_text(json.dumps(res, indent=1) + "\n")
    md = ["# Hand estimates for the in-situ options (generated by insitu_numbers.py; do not edit)\n"]
    md.append("## 1. Side-view telecentric imaging on the Alvium 1800 U-319m (3.45 um, 2064 x 1544, 53 fps)\n")
    md.append("| Lens | Object pixel (um) | Field (mm) | Depth of field | Diffraction limit at 470 nm (um) | Statistical floor of the edge fit (um) | Fastest growth at 1 px/frame (um/s) |")
    md.append("|---|---|---|---|---|---|---|")
    for r in res["imaging"]:
        md.append(f"| {r['lens']} | {r['object_pixel_um']} | {r['fov_mm']} | {r['dof_mm']} mm | {r['diffraction_um_470nm']} | {r['edge_precision_um']} | {r['max_rate_um_s_at_1px_per_frame']:.0f} |")
    md.append(f"\nThe floor assumes a {SUBPIX} px edge fit per column averaged over {EDGE_COLUMNS} columns. It is not the precision to expect: forest-top roughness (micrometers), vibration and heat shimmer in the gas will dominate. POC-001 measures the real number; REQ-IS-01 asks for 2 um.\n")
    md.append("## 2. Thermal glow against a 470 nm backlight (blackbody, emissivity 1)\n")
    md.append("| Stage or forest at (C) | Glow 465-475 nm (W/m2/sr) | Glow 400-1000 nm, no filter (W/m2/sr) | Backlight / glow, filtered | Backlight / glow, unfiltered |")
    md.append("|---|---|---|---|---|")
    for t_c, g in res["glow"].items():
        md.append(f"| {t_c} | {g['glow_465_475_W_m2_sr']:.2e} | {g['glow_400_1000_W_m2_sr']:.2e} | {g['ratio_led_to_glow_filtered']:.1e} | {g['ratio_led_to_glow_unfiltered']:.1e} |")
    md.append("\nThe backlight radiance is an assumption (about 1e4 cd/m2 at 470 nm); the ratios move with it.\n")
    md.append("## 3. In-situ mass: balance noise needed for a 10 % density on each layer\n")
    md.append("| Density (mg/cm3) | Area (cm2) | Layer (um) | Layer mass (ug) | Noise for 10 % (ug) |")
    md.append("|---|---|---|---|---|")
    for r in res["mass"]:
        md.append(f"| {r['rho_mg_cm3']:.0f} | {r['area_cm2']:.0f} | {r['layer_um']} | {r['layer_mass_ug']} | {r['noise_for_10pct_ug']} |")
    md.append("\n## 4. Time-resolved reflectivity: height per fringe (effective index 1.0)\n")
    for k, v in res["trr"].items():
        md.append(f"- {k}: {v['height_per_fringe_nm']:.0f} nm per fringe")
    md.append("\n## 5. Raman from above: how deep the laser reaches into the forest\n")
    for k, v in res["raman_depth"].items():
        md.append(f"- volume fraction {k.split('=')[1]}: 1/e penetration {v['penetration_um']} um; probe depth about {v['raman_probe_depth_um (round trip, 1/(2 alpha))']} um")
    md.append("\nForests grow from the base, so a top-down probe sees the first-grown material, not the newest.\n")
    md.append("## 6. Viewport heating by a 30 x 30 mm stage at 800 C (emissivity 0.9)\n")
    md.append(f"Stage emits {res['window_heat']['stage_emitted_W']} W into the hemisphere.\n")
    for k, v in res["window_heat"].items():
        if k.endswith("mm"):
            md.append(f"- Ø38 mm window at {k}: at most {v['intercepted_W']} W intercepted")
    (out / "numbers.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
