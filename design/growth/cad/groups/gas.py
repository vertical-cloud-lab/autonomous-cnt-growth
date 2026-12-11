"""Growth gas handling: gas panel, run/vent block and feed line, built from vendor parts (fidelity task 2).

BOM lines `growth: gas handling` (G24 to G28, G32 to G34, G52 to G56, G86 to G99). Called once from
`model.build()` after the reaction cell and preheater. Coordinates as in model.py: mm, origin at the cross
center, +X along the gas flow, -Y toward the robot, +Z up.

Layout (agent-proposed, 2026-12-10):
- Gas panel on G73's front face (y = 300), tube centerlines in the plane y = 280, six vertical columns left
  of the furnace (x -991 to -692; the split-tube furnace's base reaches y = 205 and its lid swings back to
  y = 257, so nothing sits behind it). Flow runs down each column:
  lockable manual valve (6LVV-DPLS4) -> 7 um filter (SS-4FW-7) -> Alicat MC mass flow controller ->
  normally closed DP valve (H2, C2H4, O2 mix only) -> 1/3 psig check valve (SS-4C-1/3) -> header.
  Header at z = -190: C2H4 and Ar bend into it, H2 and O2 mix join through union tees, He through the union
  cross whose fourth port takes the mixed gas down to the deck.
- Purge column (x = -692): Ar tapped after its filter -> metering valve SS-SS4 (REQ-921 restriction) ->
  V6 (NC, held open by SF1 while the room O2 is OK) -> V7 (NO purge valve) -> check valve -> deck.
- Run/vent block on the deck near the inlet: T_rv splits the mix to V8 (NC, run) and V9 (NO, vent); V7's
  purge joins downstream of V8 at P_t; the feed rises into the KF25 adapter on the inlet tee's branch.
  On loss of power or air: V8 closes, V9 vents, V7 opens and the purge flows to the reactor.
- Every tube runs stop to stop with Swagelok's insertion depth, 3/4 in. bend radius (MS-HTB-4) and at least
  13/16 in. straight at each end (MS-01-107). `python groups/gas.py` writes the cut list and runs the checks.
"""
from __future__ import annotations

import csv
import importlib.util
import math
import sys
from pathlib import Path

import cadquery as cq
import numpy as np

ROOT = Path(__file__).resolve().parents[4]
LIB = ROOT / "cad" / "library"
sys.path.insert(0, str(LIB / "swagelok"))
import _swagelok as S  # noqa: E402
import _tube as TUBE  # noqa: E402
sys.path.insert(0, str(LIB / "standards"))
import vacuum_flanges as V  # noqa: E402

# ------------------------------------------------------------------------------------------- parameters
Y_PANEL = 300.0            # G73 front face (frame.py)
PANEL_T = 6.35             # G73, 1/4 in. 6061 (frame.py plate_t_panel)
Y_L = 280.0                # tube centerline plane on the panel (DP valve flow axis 11.18 above its base)
# columns 60 mm apart (header tube 36.7 mm >= 36.5); C2H4 at -957 clears frame.py's left panel post (x -1010..-980,
# in front of G73) by 4 mm at its actuators (18.9 mm radius)
X_COL = {"C2H4": -957.0, "H2": -897.0, "O2mix": -837.0, "He": -777.0, "Ar": -717.0, "purge": -658.0}
Z_H = -188.0               # header centerline
T_LINK = 42.0              # stop-to-stop tube between in-line parts in a column (>= 2 x 20.6)
PANEL_TOP_NEEDED = 280.0   # G73 reaches this z (groups/frame.py panel_top, integration pass 2026-12-10; the interim
                           #   extension plate G95 is gone)
X_INLET_TEE = X_COL["He"]  # assumed center of the inlet KF25 tee (G36), inside the inlet cap's x span; branch points -Z
Z_INLET_FACE = -50.04      # tee center to KF25 face, Lesker QF25-100-T listing "A 1.97 in." (medium)
KF_RING_GAP = V.KF_GAP     # face-to-face gap across a KF25 centering ring: the Lesker rings' 3.937 web (was 4.0)
Y_TRV = 210.0              # run/vent tee on the deck (V9's actuator, pointing +Y, ends 15 mm short of G73)
STUB = 100.0               # supply-tube stub drawn above each manual valve (field run continues)
GAS_ORDER = ["C2H4", "H2", "O2mix", "He", "Ar"]
MFC_PART = {"C2H4": ("mfc_c2h4", "G24", "MC-1SLPM-D-DB9M"), "H2": ("mfc_h2", "G25", "MC-1SLPM-D-DB9M"),
            "Ar": ("mfc_ar", "G26", "MC-2SLPM-D-DB9M"), "He": ("mfc_he", "G27", "MC-1SLPM-D-DB9M"),
            "O2mix": ("mfc_o2mix", "G28", "MC-100SCCM-D-DB9M")}
NC_TAG = {"H2": "V1", "C2H4": "V2", "O2mix": "V3"}          # interlocks.md / io-list.csv naming
HAND_TAG = {"H2": "HV1", "C2H4": "HV2", "O2mix": "HV3", "He": "HV4", "Ar": "HV5"}
GAS_NUM = {"H2": 1, "C2H4": 2, "O2mix": 3, "He": 4, "Ar": 5}

# custom parts (agent-proposed, 6061-T6, drawn here)
DP_SPACER_T = Y_PANEL - Y_L - 11.18          # 8.82
MFC_SPACER_T = Y_PANEL - Y_L - 8.9           # 11.1
BRACKET_T = 3.175                            # 1/8 in. 5052 sheet for the metering-valve bracket
ANGLE_T = 6.35                               # 1/4 in. 6061 angle for the vent bulkhead
DECK_SPACER_T = DP_SPACER_T                  # V8 base plate (G93b), same thickness as the G93 spacers: deck-block nuts 20 mm off the deck (wrench room, V9 clears)
V8_PLATE_HX = 33.0                           # V8 base plate half-length in X (66 x 26.9 x 8.82 mm, 6061)
V8_PLATE_SCREW_X = 24.5                      # deck screws +-24.5 mm from V8's center: heads 6.8 mm clear of its body
V8_CBORE = 5.2                               # counterbores from below for V8's M5 x 8 heads (head 0.2 mm inside the plate)
V9_LEG_T = 12.7                              # V9 bracket leg, 1/2 in. 6061: nuts 23.9 mm off it; M5 x 18 engages 5.3 mm

_LIB: dict = {}
_SHAPES: dict = {}


def lib(vendor: str, pn: str):
    """cad/library/<vendor>/<pn>/build.py as a module (loaded once)."""
    key = f"{vendor}/{pn}"
    if key not in _LIB:
        path = LIB / vendor / pn / "build.py"
        name = "gaslib_" + "".join(c if c.isalnum() else "_" for c in key)
        spec = importlib.util.spec_from_file_location(name, path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        _LIB[key] = mod
    return _LIB[key]


def lib_shape(vendor: str, pn: str) -> cq.Shape:
    key = f"{vendor}/{pn}"
    if key not in _SHAPES:
        w, _used = lib(vendor, pn).build("auto")
        objs = w.vals() if hasattr(w, "vals") else [w]
        _SHAPES[key] = objs[0] if len(objs) == 1 else cq.Compound.makeCompound(objs)
    return _SHAPES[key]


# ------------------------------------------------------------------------------------------- placement
def frame(ex, ez) -> np.ndarray:
    """Rotation whose columns are the images of local x, y, z (y = z x x)."""
    ex, ez = np.asarray(ex, float), np.asarray(ez, float)
    return np.column_stack([ex, np.cross(ez, ex), ez])


def place(shape: cq.Shape, R: np.ndarray, t) -> cq.Shape:
    """Rigid transform x' = R x + t (copy of the shape)."""
    from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
    from OCP.gp import gp_Trsf
    tr = gp_Trsf()
    tr.SetValues(*[float(v) for v in (*R[0], t[0], *R[1], t[1], *R[2], t[2])])
    return cq.Shape.cast(BRepBuilderAPI_Transform(shape.wrapped, tr, True).Shape())


class Item:
    """One placed catalog or custom part: library key, pose, global ports."""

    def __init__(self, tag, vendor, pn, R, t, group, bom):
        self.tag, self.vendor, self.pn, self.R, self.t = tag, vendor, pn, np.asarray(R, float), np.asarray(t, float)
        self.group, self.bom = group, bom
        dat = lib(vendor, pn).DATUMS if vendor else {}
        self.ports = {}
        for k, v in dat.get("ports", {}).items():
            pt = v.get("stop", v.get("point"))
            self.ports[k] = (self.R @ np.asarray(pt, float) + self.t, self.R @ np.asarray(v["axis"], float))
        self.datums = dat

    def p(self, name):
        return self.ports[name][0]

    def shape(self) -> cq.Shape:
        return place(lib_shape(self.vendor, self.pn), self.R, self.t)


# rotations used on the panel (flow down the column, actuator/stem/top toward -Y, i.e. away from the panel)
R_DOWN_DP = frame((0, 0, -1), (0, -1, 0))   # DP valves, metering valve: local x (flow) -> -Z, local z -> -Y
R_DOWN_AX = frame((1, 0, 0), (0, 0, -1))    # filter, check valve: local z (flow) -> -Z
R_MFC = frame((0, 0, -1), (0, -1, 0))       # MFC: x_m (flow) -> -Z, y_m -> +X, z_m (top) -> -Y
R_ID = np.eye(3)


def stop_span(vendor, pn, a, b) -> float:
    d = lib(vendor, pn).DATUMS["ports"]
    pa = np.asarray(d[a].get("stop", d[a].get("point")), float)
    pb = np.asarray(d[b].get("stop", d[b].get("point")), float)
    return float(np.linalg.norm(pa - pb))


def layout(p) -> dict:
    """Place every part and return {'items': [...], 'routes': [...], 'customs': [...]} (no geometry)."""
    items, routes = [], []
    L_DP = stop_span("swagelok", "6LVV-DPS4-C", "inlet", "outlet")
    L_F = stop_span("swagelok", "SS-4FW-7", "inlet", "outlet")
    L_CV = stop_span("swagelok", "SS-4C-1_3", "inlet", "outlet")
    L_NV = stop_span("swagelok", "SS-SS4", "inlet", "outlet")
    tee_s = lib("swagelok", "SS-400-3").STOP
    mc = lib("alicat", "MC-1SLPM-D-DB9M")
    conn = lib("swagelok", "SS-400-1-2")
    c_stop = conn.STOP - conn.ENGAGE            # tube stop beyond the MFC port face (10.14)
    W_MFC = 91.1
    L_MFC = W_MFC + 2 * c_stop

    # top of the column: manual-valve inlet stop, set so the tallest (NC) columns use T_LINK everywhere
    z_top = (Z_H + tee_s) + 5 * T_LINK + L_CV + L_DP + L_MFC + L_F + L_DP
    z_cv_out = Z_H + tee_s + T_LINK              # check valves aligned in one row
    z_c = p.z_deck + 11.18 + DECK_SPACER_T       # deck block: V8's flow axis 11.18 above its 7 mm spacer

    def dp(tag, pn, x, z_in, group, bom, R=R_DOWN_DP):
        """DP valve with flow down the column, inlet stop at z_in."""
        it = Item(tag, "swagelok", pn, R, (x, Y_L, z_in - L_DP / 2), group, bom)
        items.append(it)
        return it

    def axial(tag, pn, x, z_in, group, bom):
        L = stop_span("swagelok", pn, "inlet", "outlet")
        it = Item(tag, "swagelok", pn, R_DOWN_AX, (x, Y_L, z_in - L / 2), group, bom)
        items.append(it)
        return it

    def line(rid, pts, what):
        routes.append({"id": rid, "points": [tuple(float(c) for c in q) for q in pts], "what": what})

    col_bottom = {}
    for gas in GAS_ORDER:
        x = X_COL[gas]
        n = GAS_NUM[gas]
        hv = dp(HAND_TAG[gas], "6LVV-DPLS4", x, z_top, "gas_manual_valves", "G87")
        line(f"S{n}", [(x, Y_L, z_top + STUB), hv.p("inlet")], f"{gas} supply stub (field run to the gas cabinet)")
        z = hv.p("outlet")[2] - T_LINK
        f = axial(f"F{n}", "SS-4FW-7", x, z, "gas_filters", "G56")
        line(f"L{n}a", [hv.p("outlet"), f.p("inlet")], f"{gas}: {hv.tag} to {f.tag}")
        prev = f
        z = f.p("outlet")[2] - T_LINK
        if gas == "Ar":   # purge tee: run vertical, branch +X
            tp = Item("TP", "swagelok", "SS-400-3", frame((0, 0, 1), (1, 0, 0)), (x, Y_L, z - tee_s), "gas_tees", "G52")
            items.append(tp)
            line(f"L{n}t", [f.p("outlet"), tp.p("b")], f"{gas}: {f.tag} to purge tee")
            prev, z = tp, tp.p("a")[2] - T_LINK
        mname, mbom, mpn = MFC_PART[gas]
        z_face_in = z - c_stop
        mfc = Item(mname, "alicat", mpn, R_MFC, (x - 13.35, Y_L + 8.9, z_face_in), mname, mbom)
        items.append(mfc)
        cons = []
        for port in ("inlet", "outlet"):
            pf, ax = mfc.ports[port]
            # connector frame: thread end at z = 0 pointing -Z; place its +Z along the port's outward axis
            Rc = frame(_perp(ax), ax)
            tc = pf - ax * conn.ENGAGE
            c = Item(f"{mname}-{port}", "swagelok", "SS-400-1-2", Rc, tc, "gas_mfc_connectors", "G53")
            items.append(c)
            cons.append(c)
        line(f"L{n}b", [prev.p("outlet") if prev is f else prev.p("a"), cons[0].p("tube")],
             f"{gas}: {prev.tag} to MFC")
        prev = cons[1]
        if gas in NC_TAG:
            pn, grp, bom = (("6LVV-DPS4-CM-2", "gas_valves_sw", "G86") if gas in ("H2", "C2H4")
                            else ("6LVV-DPS4-C", "gas_valves", "G32"))
            v = dp(NC_TAG[gas], pn, x, prev.p("tube")[2] - T_LINK, grp, bom)
            line(f"L{n}c", [prev.p("tube"), v.p("inlet")], f"{gas}: MFC to {v.tag}")
            prev, pkey = v, "outlet"
        else:
            pkey = "tube"
        cv = axial(f"CV{n}", "SS-4C-1_3", x, z_cv_out + L_CV, "gas_check_valves", "G55")
        line(f"L{n}d", [prev.p(pkey), cv.p("inlet")], f"{gas}: {prev.tag} to {cv.tag}")
        col_bottom[gas] = cv

    # header: C2H4 bends +X in, H2 and O2 mix tees, He cross (mix out the bottom), Ar bends -X in
    th2 = Item("T-H2", "swagelok", "SS-400-3", R_ID, (X_COL["H2"], Y_L, Z_H), "gas_tees", "G52")
    to2 = Item("T-O2mix", "swagelok", "SS-400-3", R_ID, (X_COL["O2mix"], Y_L, Z_H), "gas_tees", "G52")
    xc = Item("X-He", "swagelok", "SS-400-4", R_ID, (X_COL["He"], Y_L, Z_H), "gas_cross", "G88")
    items += [th2, to2, xc]
    line("H1", [col_bottom["C2H4"].p("outlet"), (X_COL["C2H4"], Y_L, Z_H), th2.p("a")], "C2H4 into the header")
    line("H2", [col_bottom["H2"].p("outlet"), th2.p("c")], "H2 check valve to header tee")
    line("H3", [th2.p("b"), to2.p("a")], "header H2 tee to O2-mix tee")
    line("H4", [col_bottom["O2mix"].p("outlet"), to2.p("c")], "O2 mix check valve to header tee")
    line("H5", [to2.p("b"), xc.p("a")], "header O2-mix tee to cross")
    line("H6", [col_bottom["He"].p("outlet"), xc.p("c")], "He check valve to cross")
    line("H7", [col_bottom["Ar"].p("outlet"), (X_COL["Ar"], Y_L, Z_H), xc.p("b")], "Ar into the header")

    # purge column: Ar purge tee branch (+X) -> bend down at the purge column
    xp = X_COL["purge"]
    tp = next(i for i in items if i.tag == "TP")
    z_nv_in = tp.p("c")[2] - TUBE.R_BEND - 24.0
    nv = Item("NV6", "swagelok", "SS-SS4", R_DOWN_DP, (xp, Y_L, z_nv_in - L_NV / 2), "gas_metering_valve", "G89")
    items.append(nv)
    line("P1", [tp.p("c"), (xp, Y_L, tp.p("c")[2]), nv.p("inlet")], "purge tee to metering valve")
    v6 = dp("V6", "6LVV-DPS4-C", xp, nv.p("outlet")[2] - T_LINK, "gas_valves", "G32")
    line("P2", [nv.p("outlet"), v6.p("inlet")], "metering valve to V6")
    v7 = dp("V7", "6LVV-DPS4-O", xp, v6.p("outlet")[2] - T_LINK, "gas_valves_no", "G34")
    line("P3", [v6.p("outlet"), v7.p("inlet")], "V6 to V7")
    cv6 = axial("CV6", "SS-4C-1_3", xp, v7.p("outlet")[2] - T_LINK, "gas_check_valves", "G55")
    line("P4", [v7.p("outlet"), cv6.p("inlet")], "V7 to CV6")

    # deck block: T_rv (run along Y, branch -X) -> V8 (flow -Y) -> P_t (run along Y, branch +X) -> feed
    R_DECK_Y = frame((0, -1, 0), (0, 0, 1))       # DP flow along -Y, actuator up
    R_V9 = frame((-1, 0, 0), (0, 1, 0))           # V9: flow along -X, actuator +Y (low, under the header's wrench plane)
    xm = X_COL["He"]
    trv = Item("T-RV", "swagelok", "SS-400-3", frame((0, -1, 0), (-1, 0, 0)), (xm, Y_TRV, z_c), "gas_tees_deck", "G52")
    items.append(trv)
    line("M1", [xc.p("d"), (xm, Y_L, z_c), trv.p("a")], "mixed gas: cross down to the deck and run/vent tee")
    v8_in = trv.p("b")[1] - T_LINK
    v8 = Item("V8", "swagelok", "6LVV-DPS4-C", R_DECK_Y, (xm, v8_in - L_DP / 2, z_c), "gas_valves_deck", "G32")
    items.append(v8)
    line("M2", [trv.p("b"), v8.p("inlet")], "run/vent tee to V8 (run)")
    pt_y = v8.p("outlet")[1] - T_LINK - tee_s
    pt = Item("T-P", "swagelok", "SS-400-3", frame((0, -1, 0), (1, 0, 0)), (xm, pt_y, z_c), "gas_tees_deck", "G52")
    items.append(pt)
    line("M3", [v8.p("outlet"), pt.p("a")], "V8 to purge-join tee")
    v9_in = trv.p("c")[0] - T_LINK
    v9 = Item("V9", "swagelok", "6LVV-DPS4-O", R_V9, (v9_in - L_DP / 2, Y_TRV, z_c), "gas_valves_no_deck", "G34")
    items.append(v9)
    line("M4", [trv.p("c"), v9.p("inlet")], "run/vent tee to V9 (vent)")
    bh = lib("swagelok", "SS-400-61")
    # bulkhead axis along X, 'top' (field side) toward -X, hex on the +X side of the bracket
    R_BH = frame((0, 1, 0), (-1, 0, 0))
    vb = Item("VB", "swagelok", "SS-400-61", R_BH, (v9.p("outlet")[0] - T_LINK - bh.STOP, Y_TRV, z_c), "gas_bulkhead", "G54")
    items.append(vb)
    line("M5", [v9.p("outlet"), vb.p("bottom")], "V9 to vent bulkhead")
    line("M6", [vb.p("top"), vb.p("top") + np.array([-60.0, 0, 0])], "vent stub (field run to the exhaust)")
    # along the back to x = -720 before turning forward: a furnace-riser post stands at x -672.9..-642.9 under the
    # platform, so the forward leg runs between it and V8 (x <= -758); 23.9 mm of straight between the back bends
    x_p5 = -720.0
    line("P5", [cv6.p("outlet"), (xp, Y_L, z_c), (x_p5, Y_L, z_c), (x_p5, pt_y, z_c), pt.p("c")],
         "purge: CV6 down to the deck, along the back, forward and into P_t")

    # inlet: KF25 adapter hanging from the inlet tee's branch, feed rises into it
    ad = lib("agilent", "KASW025025")
    z_face = Z_INLET_FACE - KF_RING_GAP
    adp = Item("KF-AD", "agilent", "KASW025025", frame((1, 0, 0), (0, 0, 1)), (X_INLET_TEE, 0.0, z_face), "gas_kf_adapter", "G90")
    items.append(adp)
    line("M7", [pt.p("b"), (xm, 0.0, z_c), adp.p("tube")], "feed: purge-join tee to the inlet tee's KF25 branch")
    ring = Item("KF-RING", "kurt-j-lesker", "QF25-100-SRV", frame((1, 0, 0), (0, 0, 1)),
                (X_INLET_TEE, 0.0, Z_INLET_FACE - KF_RING_GAP / 2), "gas_kf_ring", "G91")
    clamp = Item("KF-CLAMP", "kurt-j-lesker", "QF25-100-C", frame((1, 0, 0), (0, 0, 1)),
                 (X_INLET_TEE, 0.0, Z_INLET_FACE - KF_RING_GAP / 2), "gas_kf_clamp", "G92")
    items += [ring, clamp]
    return {"items": items, "routes": routes, "z_top": z_top, "z_c": z_c, "nv": nv, "vb": vb, "v8": v8, "v9": v9}


def _perp(ax) -> np.ndarray:
    ax = np.asarray(ax, float)
    ref = np.array([1.0, 0, 0]) if abs(ax[0]) < 0.9 else np.array([0, 1.0, 0])
    v = ref - np.dot(ref, ax) * ax
    return v / np.linalg.norm(v)


# ------------------------------------------------------------------------------------------- custom parts
def _box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0))


def _hole_y(x, z, d, y0, y1):
    return cq.Solid.makeCylinder(d / 2, y1 - y0, cq.Vector(x, y0, z), cq.Vector(0, 1, 0))


def customs(L: dict, p) -> dict:
    """Spacers, brackets and fasteners, from the placed items."""
    out = {"gas_spacers": [], "gas_brackets": [], "screws_m5x20": [], "screws_m5x18": [],
           "screws_832": [], "screws_m5x16": [], "nuts_m5": [], "gas_brackets_deck": [], "screws_m5x12_deck": [], "gas_spacers_mfc": [], "gas_spacers_hv": [],
           "gas_spacers_deck": [], "screws_m5x8": [], "screws_m5x16_deck": []}
    holes = []      # (where, x, y or z, z, d, purpose)
    for it in L["items"]:
        if it.pn.startswith("6LVV") and abs(it.R[1, 2] + 1) < 1e-6:          # panel-mounted DP (local z -> -Y)
            cx, cz = it.t[0], it.t[2]
            sp = _box(cx - 13.46, cx + 13.46, Y_PANEL - DP_SPACER_T, Y_PANEL, cz - 13.46, cz + 13.46)
            for hx, hy in _dp_holes():
                g = it.R @ np.array([hx, hy, 0.0]) + it.t
                sp = sp.cut(_hole_y(g[0], g[2], 5.5, Y_PANEL - DP_SPACER_T - 1, Y_PANEL + 1))
                out["screws_m5x20"].append(_shcs_y(g[0], g[2], 20.0, 4.1, 8.5, 5.0, Y_PANEL + PANEL_T))
                holes.append(("panel", round(g[0], 2), round(g[2], 2), 5.5, f"{it.tag} M5 clearance"))
            out["gas_spacers_hv" if it.tag.startswith("HV") else "gas_spacers"].append(sp)
        if it.vendor == "alicat":
            for hx, hy in lib("alicat", it.pn).__dict__["_mc"].HOLES:
                g = it.R @ np.array([hx, hy, 0.0]) + it.t
                out["screws_832"].append(_shcs_y(g[0], g[2], 22.2, 3.3, 6.858, 4.166, Y_PANEL + PANEL_T))   # 92196A198 (head 6.858)
                holes.append(("panel", round(g[0], 2), round(g[2], 2), 4.5, f"{it.tag} 8-32 clearance"))
            c = it.R @ np.array([60.75, 13.35, 0.0]) + it.t      # spacer under x_m 30.4..91.1
            sp = _box(c[0] - 13.35, c[0] + 13.35, Y_PANEL - MFC_SPACER_T, Y_PANEL, c[2] - 30.35, c[2] + 30.35)
            for hx, hy in lib("alicat", it.pn).__dict__["_mc"].HOLES:
                g = it.R @ np.array([hx, hy, 0.0]) + it.t
                sp = sp.cut(_hole_y(g[0], g[2], 4.5, Y_PANEL - MFC_SPACER_T - 1, Y_PANEL + 1))
            out["gas_spacers_mfc"].append(sp)
        if it.pn.startswith("6LVV") and abs(it.R[2, 2] - 1) < 1e-6:          # deck-mounted DP (V8, actuator up)
            # V8 base plate: V8 is screwed to it from below at the bench (M5 x 8 in counterbores), then the plate is
            # screwed to the deck from above (M5 x 16 into tapped holes). Nothing goes in from under the deck, where
            # the controls enclosure sits 92 mm below it.
            z0, z1 = p.z_deck, p.z_deck + DECK_SPACER_T
            sp = _box(it.t[0] - V8_PLATE_HX, it.t[0] + V8_PLATE_HX, it.t[1] - 13.46, it.t[1] + 13.46, z0, z1)
            for hx, hy in _dp_holes():
                g = it.R @ np.array([hx, hy, 0.0]) + it.t
                sp = sp.cut(cq.Solid.makeCylinder(2.75, DECK_SPACER_T + 2, cq.Vector(g[0], g[1], z0 - 1), cq.Vector(0, 0, 1)))
                sp = sp.cut(cq.Solid.makeCylinder(4.75, V8_CBORE + 1, cq.Vector(g[0], g[1], z0 - 1), cq.Vector(0, 0, 1)))
                # (8.82 plate - 5.2 counterbore) + 4.38 thread (of the valve's 6.4 tapped depth) = M5 x 8
                out["screws_m5x8"].append(_shcs_z(g[0], g[1], 8.0, z0 + V8_CBORE))
            for dx in (-V8_PLATE_SCREW_X, V8_PLATE_SCREW_X):
                xs_, ys_ = it.t[0] + dx, it.t[1]
                sp = sp.cut(cq.Solid.makeCylinder(2.75, DECK_SPACER_T + 2, cq.Vector(xs_, ys_, z0 - 1), cq.Vector(0, 0, 1)))
                # 8.82 plate + 7.18 thread in the 1/2 in. deck = M5 x 16 from above
                out["screws_m5x16_deck"].append(_shcs_z_top(xs_, ys_, 16.0, z1))
                holes.append(("deck", round(xs_, 2), round(ys_, 2), 4.2, f"{it.tag} base plate M5, tapped in the deck"))
            out["gas_spacers_deck"].append(sp)
    # metering-valve bracket: front flange (panel nut side), web on -X, base flange on the panel
    nv = L["nv"]
    xv, zv = nv.t[0], nv.t[2]
    yb = Y_L - lib("swagelok", "SS-SS4").N            # bracket's back face = valve's panel face
    fr = _box(xv - 19.2, xv + 14, yb - BRACKET_T, yb, zv - 16, zv + 16).cut(_hole_y(xv, zv, 11.4, yb - 5, yb + 1))
    web = _box(xv - 19.2, xv - 19.2 + BRACKET_T, yb - BRACKET_T, Y_PANEL - BRACKET_T, zv - 16, zv + 16)
    base = _box(xv - 19.2, xv + 14, Y_PANEL - BRACKET_T, Y_PANEL, zv - 16, zv + 16)
    for dz in (-9.0, 9.0):
        base = base.cut(_hole_y(xv + 4.0, zv + dz, 5.5, Y_PANEL - 5, Y_PANEL + 1))
        # M5 x 16: panel 6.35 + channel 3.175 + nylon-insert nut 5.0 (93625A200, McMaster's file) + 1.5 protruding
        out["screws_m5x16"].append(_shcs_y(xv + 4.0, zv + dz, 16.0, 5.0, 8.5, 5.0, Y_PANEL + PANEL_T))
        out["nuts_m5"].append(_nut_y(xv + 4.0, zv + dz, Y_PANEL - BRACKET_T - 5.0, Y_PANEL - BRACKET_T))
        holes.append(("panel", round(xv + 4.0, 2), round(zv + dz, 2), 5.5, "metering-valve bracket M5"))
    out["gas_brackets"].append(fr.fuse(web).fuse(base).clean())
    # vent bulkhead angle on the deck: vertical leg holds SS-400-61 (axis X), horizontal leg screwed down
    vb = L["vb"]
    bhm = lib("swagelok", "SS-400-61")
    x_leg1 = vb.t[0] - bhm.PANEL_FACE           # local z -> -X: panel side from PANEL_FACE (x) toward -X
    leg = _box(x_leg1 - ANGLE_T, x_leg1, Y_TRV - 19, Y_TRV + 19, p.z_deck, vb.t[2] + 19)
    # feet: two tabs beside the bulkhead (its hex reaches 2 mm above the deck), leg widened to carry them
    leg = leg.fuse(_box(x_leg1 - ANGLE_T, x_leg1, Y_TRV - 34, Y_TRV + 34, p.z_deck, p.z_deck + 20))
    feet = [_box(x_leg1 - ANGLE_T - 24, x_leg1, Y_TRV + 14, Y_TRV + 34, p.z_deck, p.z_deck + ANGLE_T),
            _box(x_leg1 - ANGLE_T - 24, x_leg1, Y_TRV - 34, Y_TRV - 14, p.z_deck, p.z_deck + ANGLE_T)]
    foot = feet[0].fuse(feet[1])
    for dy in (-24.0, 24.0):
        xs_ = x_leg1 - ANGLE_T - 12
        foot = foot.cut(cq.Solid.makeCylinder(2.75, 20, cq.Vector(xs_, Y_TRV + dy, p.z_deck - 1), cq.Vector(0, 0, 1)))
        out["screws_m5x12_deck"].append(_shcs_z_top(xs_, Y_TRV + dy, 12.0, p.z_deck + ANGLE_T))
        holes.append(("deck", round(xs_, 2), round(Y_TRV + dy, 2), 4.2, "vent bracket M5, tapped in the deck"))
    br = leg.fuse(foot).clean().cut(cq.Solid.makeCylinder(bhm.PANEL_HOLE / 2, 20, cq.Vector(x_leg1 - 10, Y_TRV, vb.t[2]), cq.Vector(1, 0, 0)))
    out["gas_brackets_deck"].append(br)
    # V9 bracket: 1/2 in. leg on V9's mounting face (normal -Y), foot on the deck toward -Y; screws from the front
    v9 = L["v9"]
    yf = v9.t[1] - 11.18                       # V9 mounting face
    y0 = yf - V9_LEG_T                         # leg front face: screw heads
    xv9 = v9.t[0]
    leg = _box(xv9 - 20, xv9 + 20, y0, yf, p.z_deck, v9.t[2] + 20)   # 40 wide: clear of the wrench planes at +-21.4
    foot = _box(xv9 - 20, xv9 + 20, y0 - 34, yf, p.z_deck, p.z_deck + ANGLE_T)
    br9 = leg.fuse(foot).clean()
    for hx, hy in _dp_holes():
        g = v9.R @ np.array([hx, hy, 0.0]) + v9.t
        br9 = br9.cut(_hole_y(g[0], g[2], 5.5, y0 - 1, yf + 1))
        out["screws_m5x18"].append(_shcs_yp(g[0], g[2], 18.0, y0))
    for dx in (-12.0, 12.0):
        xs_, ys_ = xv9 + dx, y0 - 17.0
        br9 = br9.cut(cq.Solid.makeCylinder(2.75, 20, cq.Vector(xs_, ys_, p.z_deck - 1), cq.Vector(0, 0, 1)))
        out["screws_m5x12_deck"].append(_shcs_z_top(xs_, ys_, 12.0, p.z_deck + ANGLE_T))
        holes.append(("deck", round(xs_, 2), round(ys_, 2), 4.2, "V9 bracket M5, tapped in the deck"))
    out["gas_brackets_deck"].append(br9)
    return {k: v for k, v in out.items() if v}, holes


def _dp_holes():
    import math as _m
    r = 25.4 / 2
    return [(r * _m.cos(_m.radians(a)), r * _m.sin(_m.radians(a))) for a in (45, 135, 225, 315)]


def _shcs_y(x, z, length, d, head_d, head_h, y_head_face):
    """Socket head cap screw inserted along -Y from behind the panel; head bears on y = y_head_face."""
    head = cq.Solid.makeCylinder(head_d / 2, head_h, cq.Vector(x, y_head_face, z), cq.Vector(0, 1, 0))
    head = head.cut(cq.Solid.makeCylinder(head_d * 0.22, head_h * 0.6, cq.Vector(x, y_head_face + head_h * 0.4 + 0.01, z), cq.Vector(0, 1, 0)))
    shank = cq.Solid.makeCylinder(d / 2, length, cq.Vector(x, y_head_face, z), cq.Vector(0, -1, 0))
    return head.fuse(shank)


def _shcs_yp(x, z, length, y_head_face):
    """M5 SHCS inserted along +Y from the front; head bears on y = y_head_face."""
    head = cq.Solid.makeCylinder(4.25, 5.0, cq.Vector(x, y_head_face, z), cq.Vector(0, -1, 0))
    head = head.cut(cq.Solid.makeCylinder(4.25 * 0.44, 3.0, cq.Vector(x, y_head_face - 5.01, z), cq.Vector(0, 1, 0)))
    shank = cq.Solid.makeCylinder(2.05, length, cq.Vector(x, y_head_face, z), cq.Vector(0, 1, 0))
    return head.fuse(shank)


def _shcs_z(x, y, length, z_head_face):
    """M5 SHCS inserted upward, head below z_head_face (V8's screws into it from under its base plate)."""
    head = cq.Solid.makeCylinder(4.25, 5.0, cq.Vector(x, y, z_head_face), cq.Vector(0, 0, -1))
    shank = cq.Solid.makeCylinder(2.05, length, cq.Vector(x, y, z_head_face), cq.Vector(0, 0, 1))
    return head.fuse(shank)


def _shcs_z_top(x, y, length, z_head_face):
    head = cq.Solid.makeCylinder(4.25, 5.0, cq.Vector(x, y, z_head_face), cq.Vector(0, 0, 1))
    shank = cq.Solid.makeCylinder(2.05, length, cq.Vector(x, y, z_head_face), cq.Vector(0, 0, -1))
    return head.fuse(shank)


def _nut_y(x, z, y0, y1):
    n = cq.Workplane("XZ").polygon(6, 8.0 / math.cos(math.pi / 6)).extrude(-(y1 - y0)).val()
    n = n.translate(cq.Vector(x, y0, z))
    return n.cut(_hole_y(x, z, 5.0, y0 - 1, y1 + 1))


# ------------------------------------------------------------------------------------------- build
GROUP_STYLE = {   # model part -> (material, color, BOM, step)
    "gas_manual_valves": ("316 SS, blue handle", "#2a5db0", "G87", 16),
    "gas_filters": ("316L SS", "#b9c2ca", "G56", 17),
    "gas_mfc_connectors": ("316 SS", "#c8cdd2", "G53", 17),
    "gas_valves": ("316L SS, aluminum actuator", "#9aa5b1", "G32", 16),
    "gas_valves_sw": ("316L SS, actuator with switch", "#8c99a6", "G86", 16),
    "gas_valves_no": ("316L SS, NO actuator (green ring)", "#7f9c84", "G34", 16),
    "gas_valves_deck": ("316L SS, aluminum actuator", "#9aa5b1", "G32", 17),
    "gas_valves_no_deck": ("316L SS, NO actuator (green ring)", "#7f9c84", "G34", 17),
    "gas_tees_deck": ("316 SS", "#c8cdd2", "G52", 17),
    "gas_brackets_deck": ("aluminum 6061", "#c9ced3", "G94", 17),
    "screws_m5x12_deck": ("18-8 SS", "#5a5f64", "G99", 17),
    "gas_check_valves": ("316 SS", "#aeb7bf", "G55", 17),
    "gas_tees": ("316 SS", "#c8cdd2", "G52", 17),
    "gas_cross": ("316 SS", "#c8cdd2", "G88", 17),
    "gas_metering_valve": ("316 SS", "#b0b8c0", "G89", 16),
    "gas_bulkhead": ("316 SS", "#c8cdd2", "G54", 17),
    "gas_kf_adapter": ("304L SS", "#a9b6c2", "G90", 17),
    "gas_kf_ring": ("SS ring, FKM O-ring", "#7d8790", "G91", 17),
    "gas_kf_clamp": ("aluminum", "#d3d7da", "G92", 17),
    "gas_lines": ("316 SS tube 1/4 x 0.035 in.", "#d9dde0", "G33", 17),
    "gas_spacers": ("aluminum 6061", "#c9ced3", "G93", 16),
    "gas_spacers_mfc": ("aluminum 6061", "#c9ced3", "G77", 16),
    "gas_spacers_hv": ("aluminum 6061", "#c9ced3", "G93", 16),
    "gas_brackets": ("aluminum 5052 / 6061", "#c9ced3", "G94", 16),
    "screws_m5x20": ("18-8 SS", "#5a5f64", "G96", 16),
    "screws_m5x18": ("18-8 SS", "#5a5f64", "G97", 17),
    "screws_m5x8": ("18-8 SS", "#5a5f64", "G59", 17),
    "screws_m5x16_deck": ("18-8 SS", "#5a5f64", "G58", 17),
    "gas_spacers_deck": ("aluminum 6061", "#c9ced3", "G93b", 17),
    "screws_832": ("18-8 SS", "#5a5f64", "G98", 16),
    "screws_m5x16": ("18-8 SS", "#5a5f64", "G58", 16),
    "nuts_m5": ("18-8 SS", "#5a5f64", "G79", 16),
}
EXPLODE = {"gas_lines": (0, -140, 0), "gas_mfc_connectors": (0, -90, 0), "gas_tees": (0, -110, 0)}


def build(p, P: dict, part) -> dict:
    """Return the gas parts. p: model Params; P: parts built so far; part: model.part()."""
    L = layout(p)
    groups: dict = {}
    for it in L["items"]:
        groups.setdefault(it.group, []).append(it.shape())
    groups["gas_lines"] = [TUBE.solid(r["points"]) for r in L["routes"]]
    cust, _ = customs(L, p)
    for k, v in cust.items():
        groups.setdefault(k, []).extend(v)
    out = {}
    # The fasteners pass through G73 (frame.py) and the deck (G71): drill them here so the model stays
    # consistent; panel_holes() lists the same holes for the integration pass to move into frame.py.
    _, holes = customs(L, p)
    drill = {"panel": [], "deck": []}
    for where, a1, a2, d, _why in holes:
        if where == "panel":
            drill["panel"].append(_hole_y(a1, a2, d, Y_PANEL - 1, Y_PANEL + 7))
        else:
            drill["deck"].append(cq.Solid.makeCylinder(d / 2, 15.0, cq.Vector(a1, a2, p.z_deck - 14.0), cq.Vector(0, 0, 1)))
    for key, cutters in (("gas_panel", drill["panel"]), ("deck", drill["deck"])):
        if key in P and cutters:
            d0 = P[key]
            sh = d0["shape"].val() if hasattr(d0["shape"], "val") else d0["shape"]
            for c in cutters:
                sh = sh.cut(c)
            out[key] = part(sh, d0["material"], d0["color"], d0["bom"], d0["step"], explode=d0["explode"],
                            opacity=d0.get("opacity", 1.0))
    for name, shapes in groups.items():
        comp = cq.Compound.makeCompound([s for sh in shapes for s in (sh.Solids() if hasattr(sh, "Solids") else [sh])])
        if name in MFC_GROUPS:
            mat, col, bom, step = "stainless flow body", "#20639b", MFC_GROUPS[name], 16   # Alicat S1 (reconstruction 18)
        else:
            mat, col, bom, step = GROUP_STYLE[name]
        ex = EXPLODE.get(name, (0, -70, 0) if not name.startswith("screws") else (0, 60, 0))
        out[name] = part(comp, mat, col, bom, step, explode=ex)
        if name in MFC_GROUPS:
            out[name]["mass_g"] = MFC_MASS_G    # the model is solid inside, so its volume would overstate the mass
    return out


MFC_MASS_G = 544    # Alicat MC 100 SCCM to 20 SLPM body: about 1.2 lb (S1 p. 2; cad/library/alicat/*/part.yaml mass_g)


def room_checks(p, parts: dict) -> list[tuple[str, bool, str]]:
    """Cable room the reconstructions ask for, as solids that must stay clear of every other part:
    - each MFC's DB-9: a 40 x 18 mm column 60 mm out from the connector shell (hood and cable bend; reconstruction
      18 found 173 mm free on the worst column);
    - the -CM-2 indicator switches on V1 and V2 (G86): a 20 mm column from the actuator top, 56 mm of switch, boot
      and cable stub plus a 40 mm cable bend (about 6 x its 6 mm cable; reconstruction 14 asks for about 60 mm plus
      the bend)."""
    L = layout(p)
    rows = []

    def hits(solid, skip):
        bb = solid.BoundingBox()
        out = []
        for n, d in parts.items():
            if n in skip:
                continue
            sh = d["shape"].val() if hasattr(d["shape"], "val") else d["shape"]
            b = sh.BoundingBox()
            if b.xmax < bb.xmin or bb.xmax < b.xmin or b.ymax < bb.ymin or bb.ymax < b.ymin or b.zmax < bb.zmin or bb.zmax < b.zmin:
                continue
            v = solid.intersect(sh).Volume()
            if v > 1e-3:
                out.append(f"{n} ({v:.0f} mm3)")
        return out

    def column(it, x0, x1, y0, y1, z0, z1):
        """Box in the item's own frame, placed like the item."""
        b = cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0))
        return place(b, it.R, it.t)

    bad = []
    for it in L["items"]:
        if it.vendor == "alicat":
            g = lib(it.vendor, it.pn)._mc                      # cad/library/alicat/_mc.py: the DB-9 on the top face
            x, y, top = g.DB9_X, g.DB9_Y, g.H + g.DB9_SHELL_TOP
            h = hits(column(it, x - 20, x + 20, y - 9, y + 9, top, top + 60.0), {it.group})
            if h:
                bad.append(f"{it.tag} DB-9: {', '.join(h)}")
    n_mfc = sum(1 for it in L["items"] if it.vendor == "alicat")
    rows.append((f"MFC DB-9 hood and cable bend room, 60 mm ({n_mfc} MFCs)", not bad, "clear" if not bad else "; ".join(bad)))
    bad = []
    sw = [it for it in L["items"] if it.pn.endswith("-CM-2")]
    for it in sw:
        d = it.datums["switch"]
        ax = np.asarray(d["axis_point"], float)
        c = cq.Solid.makeCylinder(10.0, 56.0 + 40.0, cq.Vector(*ax), cq.Vector(*d["axis"]))
        c = place(c, it.R, it.t)
        h = hits(c, {it.group})
        if h:
            bad.append(f"{it.tag}: {', '.join(h)}")
    rows.append((f"-CM-2 switch, boot and cable bend room above V1 and V2 (96 mm, {len(sw)} valves)", bool(sw) and not bad,
                 "clear" if (sw and not bad) else ("no -CM-2 valve found" if not sw else "; ".join(bad))))
    return rows


MFC_GROUPS = {v[0]: v[1] for v in MFC_PART.values()}


# ------------------------------------------------------------------------------------------- outputs and checks
def cut_list(L: dict) -> list[dict]:
    rows = []
    for r in L["routes"]:
        ok, msgs, m = TUBE.check(r["points"])
        rows.append({"id": r["id"], "what": r["what"], "cut_mm": math.ceil(m["developed"]),
                     "bends": len(m["bends_deg"]), "bend_angles_deg": " ".join(f"{b:.0f}" for b in m["bends_deg"]),
                     "straights_mm": " ".join(f"{s:.1f}" for s in m["straights"]),
                     "check": "ok" if ok else "FAIL: " + "; ".join(msgs), "notes": "; ".join(x for x in msgs if x.startswith("warning"))})
    return rows


def panel_holes(p) -> list[tuple]:
    """Holes the frame needs for the gas parts: (plate, x, z-or-y, diameter, purpose). For task 3 / G73, G71."""
    return customs(layout(p), p)[1]


def stick_count(lengths, stick=1828.8, kerf=3.0) -> int:
    """First-fit decreasing: number of 6 ft sticks for the panel's cut list."""
    bins = []
    for L in sorted(lengths, reverse=True):
        for i, b in enumerate(bins):
            if b + L + kerf <= stick:
                bins[i] += L + kerf
                break
        else:
            bins.append(L + kerf)
    return len(bins)


# ------------------------------------------------------------------------------------------- wrench access
# 9/16 in. combination wrench on a 1/4 in. Swagelok nut (SS-402-1, 14.29 mm across flats): open-end head
# about 34 mm wide and 7 mm thick, jaw tips about 10 mm past the nut axis, throat 16 mm behind it, handle
# 16 mm wide and 160 mm long (agent estimates for a 7 in. combination wrench; the head size sets the check).
WRENCH = {"head_w": 34.0, "tips": 10.2, "throat": 16.2, "t": 7.0, "handle_w": 16.0, "handle_l": 160.0}
# fallback where the standard wrench lacks the arc: a stubby 9/16 in. combination wrench (about 4.7 in. overall,
# so 110 mm from the jaw to the end of the box end; the box end is about 22 mm across, drawn 20 wide over the
# whole handle). Typical catalog lengths, agent-proposed; no specific tool part number yet.
WRENCH_STUBBY = {**WRENCH, "handle_w": 20.0, "handle_l": 110.0}


def _wrench_local(w: dict | None = None) -> cq.Shape:
    w = w or WRENCH
    head = cq.Solid.makeBox(w["tips"] + w["throat"], w["head_w"], w["t"], cq.Vector(-w["tips"], -w["head_w"] / 2, -w["t"] / 2))
    handle = cq.Solid.makeBox(w["handle_l"] - w["throat"], w["handle_w"], w["t"],
                              cq.Vector(w["throat"] - 0.1, -w["handle_w"] / 2, -w["t"] / 2))
    return head.fuse(handle)


def wrench_access(L: dict, others: dict, step_deg: int = 15, need_deg: int = 60) -> list[dict]:
    """For each Swagelok nut on a tube, the angles about the tube axis at which the wrench (WRENCH, its plane
    through the middle of the nut) clears every other part: all other items, all other tubes and the rest of
    the model (others: name -> shape). The fitting itself and the tube in the nut are not obstacles. Pass if
    a contiguous clear arc is at least need_deg (a 30 deg swing plus flipping the wrench over). A nut that fails
    with the standard wrench is checked again with WRENCH_STUBBY, and the row says which wrench it needs."""
    import _swagelok as SW
    items = L["items"]
    shapes = [it.shape() for it in items]
    tubes = [TUBE.solid(r["points"]) for r in L["routes"]]
    obst = [(f"item {it.tag}", sh) for it, sh in zip(items, shapes)] + \
           [(f"tube {r['id']}", t) for r, t in zip(L["routes"], tubes)] + list(others.items())
    obst = [(n, sh, sh.BoundingBox()) for n, sh in obst]
    base = _wrench_local()
    stubby = _wrench_local(WRENCH_STUBBY)
    rows = []
    for ri, r in enumerate(L["routes"]):
        for end in (0, -1):
            q = np.asarray(r["points"][end], float)
            hit = None
            for it in items:
                if it.vendor != "swagelok" and it.vendor != "agilent":
                    continue
                for pname, (pt, ax) in it.ports.items():
                    if np.linalg.norm(pt - q) < 0.05:
                        hit = (it, pname, ax)
            if hit is None:
                continue                       # free end (field run) or an NPT port
            it, pname, ax = hit
            c = q + ax * (SW.NUT_FRONT + SW.NUT_L / 2)
            e1 = _perp(ax)
            e2 = np.cross(ax, e1)

            def sweep(wbase):
                clear, why = [], set()
                for k in range(0, 360, step_deg):
                    a = math.radians(k)
                    ex = math.cos(a) * e1 + math.sin(a) * e2
                    R = np.column_stack([ex, np.cross(ax, ex), ax])
                    wr = place(wbase, R, c)
                    bb = wr.BoundingBox()
                    blocked = []
                    for n, sh, ob in obst:
                        if n == f"item {it.tag}" or n == f"tube {r['id']}":
                            continue
                        if ob.xmin > bb.xmax or ob.xmax < bb.xmin or ob.ymin > bb.ymax or ob.ymax < bb.ymin or \
                                ob.zmin > bb.zmax or ob.zmax < bb.zmin:
                            continue
                        if wr.intersect(sh).Volume() > 1.0:
                            blocked.append(n)
                            break
                    clear.append(not blocked)
                    why.update(blocked)
                n = len(clear)
                best = 0
                if all(clear):
                    best = 360
                else:
                    run = 0
                    for i in range(2 * n):
                        run = run + 1 if clear[i % n] else 0
                        best = max(best, min(run, n) * step_deg)
                return sum(clear) * step_deg, best, why

            clear_deg, best, why = sweep(base)
            std_best, std_why, tool = best, why, "9/16 in. combination"
            if best < need_deg:
                clear_deg, best, _ = sweep(stubby)
                tool = "9/16 in. stubby"
            rows.append({"joint": f"{it.tag}.{pname}", "tube": r["id"], "wrench": tool, "standard_arc_deg": std_best,
                         "clear_deg": clear_deg, "largest_arc_deg": best,
                         "blocked_by": "; ".join(sorted(std_why)) if std_best < need_deg else "",
                         "check": "ok" if best >= need_deg else "FAIL"})
    return rows

if __name__ == "__main__":
    import argparse
    import time

    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--cut-list", type=Path, default=None, help="write the tube cut list CSV here")
    ap.add_argument("--wrench", type=Path, default=None, help="run the wrench-access check, write its CSV here")
    a = ap.parse_args()
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    spec = importlib.util.spec_from_file_location("growth_model", Path(__file__).resolve().parents[1] / "model.py")
    M = importlib.util.module_from_spec(spec)
    sys.modules["growth_model"] = M
    spec.loader.exec_module(M)
    t0 = time.time()
    L = layout(M.Params())
    rows = cut_list(L)
    bad = [r for r in rows if r["check"] != "ok"]
    for r in rows:
        print(f"{r['id']:4s} {r['cut_mm']:5d} mm  bends {r['bend_angles_deg'] or '-':12s} {r['check']} {r['notes']}")
    panel = [r["cut_mm"] for r in rows if not r["id"].startswith("S") and r["id"] != "M6"]
    print(f"panel and deck tubing {sum(panel)} mm in {len(panel)} pieces -> {stick_count(panel)} x 6 ft sticks")
    if a.cut_list:
        with a.cut_list.open("w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)
        print(f"wrote {a.cut_list}")
    wbad = []
    if a.wrench:
        parts = M.build(M.Params())
        mine = set(GROUP_STYLE) | set(MFC_GROUPS)
        others = {}
        for k, v in parts.items():
            if k in mine and not k.startswith(("gas_spacers", "gas_brackets", "gas_panel_ext", "screws_", "nuts_")):
                continue                     # gas items and tubes are checked one by one above
            shp = v["shape"]
            others[k] = shp if isinstance(shp, cq.Shape) else cq.Compound.makeCompound([x for x in shp.vals() if isinstance(x, cq.Shape)])
        wr = wrench_access(L, others)
        wbad = [w for w in wr if w["check"] != "ok"]
        with a.wrench.open("w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(wr[0].keys()))
            w.writeheader()
            w.writerows(wr)
        stub = [x for x in wr if x["wrench"] != "9/16 in. combination"]
        print(f"wrench access: {len(wr)} nuts, {len(wbad)} fail, {len(stub)} need the stubby wrench; "
              f"smallest arc {min(x['largest_arc_deg'] for x in wr)} deg")
        for x in stub:
            print(f"  stubby: {x['joint']} ({x['tube']}): standard {x['standard_arc_deg']} deg, stubby {x['largest_arc_deg']} deg; "
                  f"standard wrench blocked by {x['blocked_by']}")
        for x in wbad:
            print(f"  FAIL {x['joint']} ({x['tube']}): largest clear arc {x['largest_arc_deg']} deg")
    print(f"{time.time() - t0:.1f} s; route failures: {len(bad)}")
    sys.exit(1 if bad or wbad else 0)
