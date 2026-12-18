"""Gas path of the growth module's preheater, from the committed CAD parameters (no geometry is typed in
twice: each number below names the file it comes from, read on 2026-12-11 at commit e55567d).

Coordinate s runs along the quartz tube from its inlet end face (s = 0) to its outlet (s = 750 mm). In the
growth model's frame (design/growth/cad/model.py, origin at the center of the 6-way cross, +X along the gas
flow) the tube spans x = -782 to -32 mm, so x = s - 782.
"""
from __future__ import annotations

import math

# design/growth/cad/model.py, Params
TUBE_ID_MM = 20.5            # MTI TQ25D1000, 25 OD x 20.5 ID (cad/library/mti/TQ25D1000/part.yaml: id +/-0.75)
TUBE_OD_MM = 25.0
TUBE_LEN_MM = 750.0          # cut from 1000 mm (agent-proposed; BOM X1)
TUBE_GAP_TO_CARRIER_MM = 10.0  # tube outlet to the carrier's upstream edge (POC-301 variable)
FURNACE_TO_SEAL_MM = 100.0   # cool length of tube from the furnace's cell-side end cap to the O-ring
CARRIER_WX_MM = 44.0         # carrier along X (its upstream edge at x = -22)
SUB_W_MM = 20.0              # Si coupon 20 x 20 mm, centered on the stage

# cad/library/mti/OTF-1200X-S/build.py and part.yaml
HEATED_L_MM = 200.0          # heating zone (MTI product page)
UNIFORM_L_MM = 60.0          # +/-2 C at 600 C (MTI product page)
LINER_L_MM = 280.0           # liner halves 280 long (MTI module drawing)
CHAMBER_L_MM = 330.0         # end-cap faces at +/-165 from the heated-zone center
BLOCK_L_MM = 60.0            # thermal blocks (19.5 mm dia., inside the tube) centered at +/-140; length agent-proposed
BLOCK_X_MM = 140.0

# Cell side, design/growth/cad/groups/cell.py and the library parts it uses
CROSS_C2F_MM = 104.775       # Lesker C6-0450, center to CF face (report.md parameters: cross_c2f)
ADAPTER_A_MM = 49.657        # Lesker F0450XQF40, CF face to KF40 face (exh_adapter_len; same part at the inlet)
KF_GAP_MM = 3.937            # cad/library/standards/vacuum_flanges.py KF_GAP
COUPLING_B_MM = 50.267       # Lesker QF40XVC100, KF face to the nut's end

# Derived positions in the growth model's x (mm); the design's own check reports the seal 100.1 mm from the
# furnace's end cap (design/growth/cad/out/report.md), which these reproduce.
X_TUBE_END = -CARRIER_WX_MM / 2 - TUBE_GAP_TO_CARRIER_MM                 # -32
X_TUBE_START = X_TUBE_END - TUBE_LEN_MM                                   # -782
X_KF = -CROSS_C2F_MM - ADAPTER_A_MM
X_CPL = X_KF - KF_GAP_MM
X_SEAL0 = X_CPL - COUPLING_B_MM                                           # -208.6
X_CAP_FACE = X_SEAL0 - FURNACE_TO_SEAL_MM                                 # -308.6
X_FURNACE_CENTER = X_CAP_FACE - CHAMBER_L_MM / 2                          # -473.6


def s_of_x(x: float) -> float:
    return x - X_TUBE_START


S_CENTER = s_of_x(X_FURNACE_CENTER)               # 308.4 mm from the tube inlet
S_HEAT0 = S_CENTER - HEATED_L_MM / 2              # 208.4
S_HEAT1 = S_CENTER + HEATED_L_MM / 2              # 408.4
S_CAP_IN = S_CENTER - CHAMBER_L_MM / 2            # 143.4, inlet-side end-cap face
S_CAP_OUT = S_CENTER + CHAMBER_L_MM / 2           # 473.4, cell-side end-cap face
S_SEAL = s_of_x(X_SEAL0)                          # 573.4, tube enters the O-ring coupling
S_CF_FACE = s_of_x(-CROSS_C2F_MM)                 # 677.2, tube enters the cross's -x arm
S_OUT = TUBE_LEN_MM                               # 750.0, tube outlet, 10 mm from the carrier edge

AREA_M2 = math.pi / 4 * (TUBE_ID_MM * 1e-3) ** 2
HOT_VOLUME_CM3 = AREA_M2 * 1e4 * HEATED_L_MM / 10.0     # 66.0 cm3, the figure in REQ-302's result note


def landmarks() -> dict:
    return {k: round(v, 2) for k, v in {
        "S_CAP_IN": S_CAP_IN, "S_HEAT0": S_HEAT0, "S_CENTER": S_CENTER, "S_HEAT1": S_HEAT1,
        "S_CAP_OUT": S_CAP_OUT, "S_SEAL": S_SEAL, "S_CF_FACE": S_CF_FACE, "S_OUT": S_OUT,
        "X_FURNACE_CENTER": X_FURNACE_CENTER, "X_SEAL0": X_SEAL0, "X_CAP_FACE": X_CAP_FACE,
        "HOT_VOLUME_CM3": HOT_VOLUME_CM3}.items()}


if __name__ == "__main__":
    import json
    print(json.dumps(landmarks(), indent=1))
