"""Geometry of the preheat tube and the cell along the gas path, in the growth model's frame.

Origin at the center of the 4.5 in. CF six-way cross (the cell); +x along the tube, toward the exhaust;
z up. Every number is read from design/growth/cad/model.py (Params), design/growth/cad/groups/cell.py and the
library parts it loads (cad/library/), on branch claude/simulation-wave at commit e55567d (2026-12-11).
Lengths in mm.
"""
from __future__ import annotations

# --- cell: Lesker C6-0450 six-way cross (Params.cross_c2f, cross_tube_od, cross_wall)
CROSS_C2F = 104.775          # center to CF flange face, all six ports
CROSS_ID = 63.5 - 2 * 1.65   # 60.2 mm bore of the 2.5 in. tubes
# --- carrier and substrate on the HeatWave 102746-01 button (Params)
Z_PLATEN = -12.0             # heater top face; carrier sits on it
CARRIER = (44.0, 32.0, 1.6)  # x, y, thickness; fused quartz
SUBSTRATE = (20.0, 20.0, 0.5)  # Si coupon, centered at y = +4 mm on the carrier
SUB_Y0 = 4.0
HEATER_D = 25.4              # 1 in. button
# --- preheat tube: MTI TQ25D1000, 25 x 20.5 mm fused quartz, cut to 750 mm (Params)
TUBE_OD, TUBE_ID, TUBE_LEN = 25.0, 20.5, 750.0
GAP_TO_CARRIER = 10.0
X_TUBE_END = -CARRIER[0] / 2 - GAP_TO_CARRIER      # -32.0: tube outlet
X_TUBE_START = X_TUBE_END - TUBE_LEN                # -782.0: gas enters here (inlet cap, room temperature)
# --- -x port: F0450XQF40 (CF to KF40, A = 49.657, bore 33.909), KF gap 3.937, QF40XVC100 coupling (B = 50.267,
#     bore 25.781); cad/library/kurt-j-lesker/*/build.py, cad/library/standards/vacuum_flanges.py
ADAPTER_A, ADAPTER_BORE = 49.657, 33.909
KF_GAP = 3.937
COUPLING_B, COUPLING_BORE = 50.267, 25.781
X_FLANGE = -CROSS_C2F                               # -104.775: CF face of the -x port
X_KF = X_FLANGE - ADAPTER_A                         # -154.432: adapter's KF face
X_CPL = X_KF - KF_GAP                               # -158.369: coupling's KF face
X_SEAL0 = X_CPL - COUPLING_B                        # -208.636: tube enters the coupling (O-ring end)
# --- MTI OTF-1200X-S (cad/library/mti/OTF-1200X-S/part.yaml): heated zone +-100, uniform zone +-30 at 600 C
#     (+-2 C), liner +-140, end-cap faces +-165 about the heated-zone center; furnace_to_seal = 100 (Params)
FURNACE_TO_SEAL = 100.0
X_FURNACE_C = X_SEAL0 - FURNACE_TO_SEAL - 165.0     # -473.636: heated-zone center
HEATED_HALF, UNIFORM_HALF, LINER_HALF, CAP_HALF = 100.0, 30.0, 140.0, 165.0


def zones():
    """(name, x0, x1) along the tube from inlet to outlet, cell frame, mm."""
    xc = X_FURNACE_C
    return [
        ("inlet_air", X_TUBE_START, xc - CAP_HALF),
        ("furnace_cap_in", xc - CAP_HALF, xc - LINER_HALF),
        ("furnace_liner_in", xc - LINER_HALF, xc - HEATED_HALF),
        ("furnace_heated", xc - HEATED_HALF, xc + HEATED_HALF),
        ("furnace_liner_out", xc + HEATED_HALF, xc + LINER_HALF),
        ("furnace_cap_out", xc + LINER_HALF, xc + CAP_HALF),
        ("outlet_air", xc + CAP_HALF, X_SEAL0),
        ("kf_coupling", X_SEAL0, X_CPL),
        ("kf_gap", X_CPL, X_KF),
        ("cf_adapter", X_KF, X_FLANGE),
        ("cell_arm", X_FLANGE, X_TUBE_END),
    ]


if __name__ == "__main__":
    for z in zones():
        print(f"{z[0]:18s} {z[1]:9.2f} {z[2]:9.2f}  ({z[2]-z[1]:.1f} mm)")
    print("heated-zone end to tube outlet:", X_TUBE_END - (X_FURNACE_C + HEATED_HALF), "mm")
