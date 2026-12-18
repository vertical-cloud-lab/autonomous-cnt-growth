"""Reaction cell of the growth module from library parts (cad/library/), with every joint made up.

Called once from model.py's build(). Returns the parts (same dict format as model.part()) and the
positions the rest of the model needs (tube seal end for the preheater, stage face for the heater).

Joints (all at the 6-way cross's six DN63CF ports, Lesker C6-0450; its rotatable flanges are on -x, -y and -z,
19.05 mm bolt rings, the fixed ones 17.272 mm, so each port's bolts take the grip of its own flange, C6-0450 BOLT_T):
- -x  inlet:   GA-0450 gasket, F0450XQF40 (CF to KF40), 8 x HBS31224200; KF40 centering ring QF40-150-SRV and
               clamp QF40-150-C; QF40XVC100 (KF40 to 1 in. O-ring coupling) seals the quartz tube, which passes
               through the coupling's 25.8 mm bore, the ring's bore and the adapter's 33.9 mm bore.
- -y  load:    GA-0450, F0450XQF63 (CF to ISO63-K, 109.601 mm), 8 x HBS31224200; QF63-SAVR centering ring (its
               3.914 mm web sets the ISO63 face gap) and 4 x QF-SSC-ALM claws (M8 into the valve's tapped ISO63-F
               face); AGV0250PVIF gate valve.
- +y  window:  GA-0450, VPZL-450 zero-length viewport, 8 x HBS31224200.
- +z  top:     GA-0450, RF450X275 zero-length reducer, 8 x HBS31224200; GA-0275, FN-0275 nipple (rotatable
               flange down) on 6 studs (HSS25028125P-7) in the reducer's blind tapped holes; GA-0275,
               F0275X000N blank with 6 x HBS25028138.
- -z  stage:   GA-0450 and 8 x HBS31224200 to the stage flange (Accu-Glass 15D-4TC2P-450, G12), which the heater
               task draws with the heater (G11) in cad/library/heatwave-labs/102746/stage.py.
- +x  exhaust: GA-0450 and 8 x HBS31224200 here; the exhaust group (groups/exhaust.py) carries on from there.
CF joints are drawn made up (Lesker: tighten until the faces meet): the gasket is pressed by the two flanges' own
knife edges (GA-0450 / GA-0275 build(installed=True, kinds=...), kurt-j-lesker/_cf.py), and every bolt set carries
Lesker's 0.032 in. washers.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import cadquery as cq

LIB = Path(__file__).resolve().parents[4] / "cad" / "library"
sys.path.insert(0, str(LIB / "standards"))
import vacuum_flanges as V  # noqa: E402
from libload import get, place, place_point  # noqa: E402

KJL = "kurt-j-lesker"
T45, T275 = V.CF["DN63CF"]["t"], V.CF["DN40CF"]["t"]
F0 = dict(origin=[0, 0, 0], normal=[0, 0, 1], xref=[1, 0, 0])
STUD_ENGAGE = 9.0    # stud thread into the reducer's 9.5 mm blind holes (agent-proposed)


def _water():
    """groups/water.py, loaded by path under the key model.load_group uses, so every caller shares one module."""
    import importlib.util
    key = "growth_cad_group_water"
    if key not in sys.modules:
        spec = importlib.util.spec_from_file_location(key, Path(__file__).resolve().parent / "water.py")
        mod = importlib.util.module_from_spec(spec)
        sys.modules[key] = mod
        spec.loader.exec_module(mod)
    return sys.modules[key]


def _neg(v):
    return tuple(-a for a in v)


def _compound(wps) -> cq.Workplane:
    solids = [s for w in wps for s in w.solids().vals()]
    return cq.Workplane("XY").newObject([cq.Compound.makeCompound(solids)])


def cf_joint_hardware(size, origin, normal, xref, head_side_t, nut_side_t, pn_bolt, kinds=("fixed", "fixed")):
    """Gasket and through-bolt sets for a made-up CF joint whose faces meet at `origin`; `normal` points
    from the head side to the nut side. head_side_t, nut_side_t: each flange's thickness at its bolt holes (a
    rotatable flange's bolt ring, 19.05 mm on DN63CF, is thicker than a fixed flange). kinds: the knife faces of the
    nut-side and the head-side flange ('fixed', 'rotatable' or a viewport's, _cf.KNIVES), which press the gasket.
    Every set is Lesker's, with its two 0.032 in. washers. Returns (gasket, bolts, worst nut protrusion in mm)."""
    gpn = "GA-0450" if size == "DN63CF" else "GA-0275"
    gasket = place(get(KJL, gpn).build(installed=True, kinds=tuple(kinds))[0], F0, at=origin, normal=normal, xref=xref)
    bm = get(KJL, pn_bolt)
    grip = head_side_t + nut_side_t
    one = bm.build(grip=grip)[0]
    datum = bm.DATUMS["washer_seat" if pn_bolt == "HBS25028138" else "head_seat"]   # the head-side flange's back face
    protrusion = bm.protrusion(grip)
    sets = []
    n = cq.Vector(*normal)
    for (hx, hy) in V.cf_hole_points(size):
        p = place_point(F0, (hx, hy, 0), at=origin, normal=normal, xref=xref)
        seat = p - n * head_side_t                  # back face of the head-side flange
        sets.append(place(one, datum, at=tuple(seat), normal=tuple(-n), xref=xref))
    return gasket, _compound(sets), protrusion


def kf_joint(size: str, mid, axis, wing):
    """Centering ring and clamp of a KF joint whose mid-plane is at `mid`, faces normal to `axis`, the clamp's
    wing nut toward `wing`. Every size uses Lesker's reconstructed ring and clamp (kurt-j-lesker/_kf.py); the KF40
    ring QF40-150-SRV's 40.895 mm lip fits the 41.402 mm counterbore (reconstruction 12)."""
    pn = {"KF16": ("QF16-075-SRV", "QF16-075-C"), "KF25": ("QF25-100-SRV", "QF25-100-C"),
          "KF40": ("QF40-150-SRV", "QF40-150-C")}[size]
    a, w = cq.Vector(*axis), cq.Vector(*wing)
    xref = tuple(w.cross(a))                       # clamp +y (wing) -> wing, +z -> axis
    ring_wp = V.kf_centering_ring(size) if pn[0] is None else get(KJL, pn[0]).build()[0]
    ring = place(ring_wp, F0, at=mid, normal=axis, xref=xref)
    clamp = place(get(KJL, pn[1]).build()[0], F0, at=mid, normal=axis, xref=xref)
    return ring, clamp


def stud_hardware(origin, normal, xref, grip):
    """Studs in a blind-tapped DN40CF face at `origin` (normal points out of the tapped flange), through a
    flange `grip` thick, with washers and nuts. The engaged thread is drawn at the tap-drill diameter the tapped
    flange is drawn with (5.367 mm, #3 drill, kurt-j-lesker/_cf.py), so the thread fills the hole."""
    sm = get(KJL, "HSS25028125P-7")
    one = sm.build(engage=STUD_ENGAGE, grip=grip)[0]
    eng = cq.Workplane("XY").circle(sm.CF.SIZES["DN40CF"]["tap_drill"] / 2 - 0.01).extrude(-STUD_ENGAGE)
    one = one.cut(cq.Workplane("XY").circle(4.0).extrude(-STUD_ENGAGE - 0.01)).union(eng)
    sets = []
    for (hx, hy) in V.cf_hole_points("DN40CF"):
        p = place_point(F0, (hx, hy, 0), at=origin, normal=normal, xref=xref)
        sets.append(place(one, F0, at=tuple(p), normal=normal, xref=xref))
    return _compound(sets), sm.protrusion(STUD_ENGAGE, grip)


def planted_faults(p) -> list[tuple[str, bool, str]]:
    """The joints this group makes up, each rebuilt with a known fault, to show the interference check sees it
    (a check that never fails checks nothing). Each row passes when the fault is found:
    - bolt grip: the -x port's bolts drawn on the fixed flange's 17.272 mm instead of its 19.05 mm rotatable bolt ring
      (the heads sink into the ring);
    - stud: the engaged thread drawn at the 5.41 mm standards tap drill instead of the 5.367 mm hole (it cuts the
      reducer);
    - KF gap: the inlet KF40 ring and clamp drawn 0.3 mm toward the adapter (the web digs into its face);
    - gasket: the +y viewport joint's gasket pressed with the two knives swapped (the VPZL-450's knife is 0.48 mm
      smaller than the cross's, so the grooves land beside the knives).
    """
    rows = []
    cross = get(KJL, "C6-0450")
    body = cross.build()[0]
    d = cross.DATUMS["port_-x"]

    def overlap(a, b):
        return sum(s.Volume() for s in a.intersect(b).vals())

    _, bolts, _ = cf_joint_hardware("DN63CF", tuple(d["origin"]), tuple(d["normal"]), tuple(d["xref"]), T45, T45,
                                    "HBS31224200", kinds=("fixed", "rotatable"))
    v = overlap(bolts, body)
    rows.append(("planted fault found: -x bolts on a 17.272 grip through the 19.05 rotatable ring", v > 1.0,
                 f"{v:.0f} mm3 bolt/cross overlap"))
    sm = get(KJL, "HSS25028125P-7")
    rf = get(KJL, "RF450X275")
    red = place(rf.build()[0], rf.DATUMS["large_face"], at=tuple(cross.DATUMS["port_+z"]["origin"]), normal=(0, 0, -1))
    z_s = cross.C + rf.T
    wrong = cq.Workplane("XY").circle(5.41 / 2 - 0.01).extrude(-STUD_ENGAGE)
    pts = [place_point(F0, (hx, hy, 0), at=(0, 0, z_s), normal=(0, 0, 1)) for hx, hy in V.cf_hole_points("DN40CF")]
    studs = _compound([wrong.translate(tuple(q)) for q in pts])
    v = overlap(studs, red)
    right = _compound([cq.Workplane("XY").circle(sm.CF.SIZES["DN40CF"]["tap_drill"] / 2 - 0.01).extrude(-STUD_ENGAGE)
                       .translate(tuple(q)) for q in pts])
    v0 = overlap(right, red)
    rows.append(("planted fault found: studs drawn at a 5.41 tap drill in the 5.367 holes", v > 1.0 and v0 < 1e-3,
                 f"{v:.1f} mm3 with the fault, {v0:.3f} mm3 as built"))
    ad = get(KJL, "F0450XQF40")
    x_kf = -cross.C - ad.A
    adapter = place(ad.build()[0], ad.DATUMS["cf_face"], at=tuple(d["origin"]), normal=(1, 0, 0))
    ring, clamp = kf_joint("KF40", (x_kf - V.KF_GAP / 2 + 0.3, 0, 0), (-1, 0, 0), (0, 1, 0))   # 0.3 mm toward it
    v = overlap(ring, adapter) + overlap(clamp, adapter)
    ring0, clamp0 = kf_joint("KF40", (x_kf - V.KF_GAP / 2, 0, 0), (-1, 0, 0), (0, 1, 0))
    v0 = overlap(ring0, adapter) + overlap(clamp0, adapter)
    rows.append(("planted fault found: inlet KF40 ring and clamp 0.3 mm into the adapter's face", v > 1e-3 and v0 < 1e-3,
                 f"{v:.2f} mm3 with the fault, {v0:.3f} mm3 as built"))
    dv = cross.DATUMS["port_+y"]
    o, n, x = tuple(dv["origin"]), tuple(dv["normal"]), tuple(dv["xref"])
    vp = get(KJL, "VPZL-450")
    flange = place(vp.build(part="flange")[0], vp.DATUMS["cf_face"], at=o, normal=_neg(n), xref=x)
    res = []
    for kinds in (("fixed", "VPZL-450"), ("VPZL-450", "fixed")):          # swapped, then as built
        g = place(get(KJL, "GA-0450").build(installed=True, kinds=kinds)[0], F0, at=o, normal=n, xref=x)
        res.append(overlap(g, body) + overlap(g, flange))
    rows.append(("planted fault found: +y viewport gasket pressed with the knives swapped", res[0] > 1.0 and res[1] < 1e-3,
                 f"{res[0]:.1f} mm3 with the fault, {res[1]:.3f} mm3 as built"))
    return rows


def _part(wp, material, color, bom, step, explode=(0, 0, 0), opacity=1.0):
    return dict(shape=wp, material=material, color=color, opacity=opacity, bom=bom, step=step, explode=explode)


_CACHE: dict = {}


def build(p, config: str = "run", stage_joint: bool = True) -> tuple[dict, dict]:
    """Hardware of the reaction cell. config 'load' opens the gate valve. Joint hardware (gaskets, bolts,
    studs) is grouped by the assembly step that makes the joint: hw_stage (step 8), hw_top (9), hw_ports (10),
    hw_gate (13). stage_joint: draw the -Z joint's gasket and bolts (needs a stage flange with CF bolt holes).
    Results are cached per (parameters, config): model.check() rebuilds the model some 60 times."""
    key = (repr(p), config, stage_joint)
    if key not in _CACHE:
        _CACHE[key] = _build(p, config, stage_joint)
    P, info = _CACHE[key]
    return dict(P), dict(info)


def _build(p, config: str, stage_joint: bool) -> tuple[dict, dict]:
    P, info = {}, {}
    cross = get(KJL, "C6-0450")
    c = cross.C
    D = cross.DATUMS
    P["cell_cross"] = _part(cross.build()[0], "stainless 304", "#b8c4ce", "G10", 7)
    hw = {k: [] for k in ("hw_stage", "hw_top", "hw_ports", "hw_gate")}
    prot, grips = {}, {}

    def port(name):
        d = D[f"port_{name}"]
        return tuple(d["origin"]), tuple(d["normal"]), tuple(d["xref"])

    def mate(pn, datum, name, **kw):
        """Place a library part's CF face on a cross port (faces meet, normals opposed)."""
        o, n, x = port(name)
        m = get(KJL, pn)
        return place(m.build(**kw)[0], m.DATUMS[datum], at=o, normal=_neg(n), xref=x)

    def cf45(name, group, mate_kind="fixed", mate_t=T45):
        """The joint at a cross port: bolt heads on the cross side, through the port's own flange (the rotatable
        ports' 19.05 mm bolt rings, C6-0450 BOLT_T) and the mating flange (mate_t, knife face mate_kind)."""
        o, n, x = port(name)
        own = "rotatable" if name in cross.ROTATABLE else "fixed"
        g, b, pr = cf_joint_hardware("DN63CF", o, n, x, cross.BOLT_T[name], mate_t, "HBS31224200",
                                     kinds=(mate_kind, own))
        hw[group] += [g, b]
        prot[f"DN63CF port {name}"] = round(pr, 2)
        grips[f"DN63CF port {name}"] = round(cross.BOLT_T[name] + mate_t, 3)

    # -x inlet: CF to KF40 adapter, centering ring, clamp, KF40 to 1 in. O-ring coupling
    P["inlet_adapter"] = _part(mate("F0450XQF40", "cf_face", "-x"), "stainless 304", "#a9b6c2", "G13", 10,
                               explode=(-160, 0, 0))
    cf45("-x", "hw_ports")
    ad = get(KJL, "F0450XQF40")
    x_kf = -c - ad.A                                           # adapter's KF40 face
    x_mid = x_kf - V.KF_GAP / 2
    P["hw_inlet_kf"] = _part(_compound(list(kf_joint("KF40", (x_mid, 0, 0), (-1, 0, 0), (0, 1, 0)))),
                             "aluminum 6061", "#9fb0bf", "G49; G114", 14,
                             explode=(-200, 0, 0))
    cpl = get(KJL, "QF40XVC100")
    x_cpl = x_kf - V.KF_GAP
    P["tube_seal"] = _part(place(cpl.build()[0], cpl.DATUMS["kf_face"], at=(x_cpl, 0, 0), normal=(1, 0, 0)),
                           "stainless 304", "#8fa0ae", "G14", 14, explode=(-240, 0, 0))
    info["x_seal0"] = x_cpl - cpl.B                           # the quartz tube enters the coupling here
    info["seal_bore"] = cpl.BORE

    # -y load port: CF to ISO63-K nipple, centering ring, claws, gate valve
    P["gate_adapter"] = _part(mate("F0450XQF63", "cf_face", "-y"), "stainless 304", "#a9b6c2", "G35", 13,
                              explode=(0, -200, 0))
    cf45("-y", "hw_gate")
    na = get(KJL, "F0450XQF63")
    iso = V.ISO["ISO63"]
    y_k = -c - na.A                                            # ISO-K face
    y_mid = y_k - iso["gap"] / 2
    P["gate_ring"] = _part(place(get(KJL, "QF63-SAVR").build()[0], F0, at=(0, y_mid, 0), normal=(0, -1, 0)),
                           "aluminum 6061", "#c4ccd4", "G37", 13, explode=(0, -260, 0))
    gv = get(KJL, "AGV0250PVIF")
    y_fb = y_k - iso["gap"]                                    # valve's cell-side face
    at_b = (0, y_fb, 0)
    P["gate_valve"] = _part(place(gv.build(part="body")[0], gv.DATUMS["face_b"], at=at_b, normal=(0, 1, 0)),
                            "aluminum", "#7f8c99", "G16", 13, explode=(0, -330, 0))
    P["gate_valve_gate"] = _part(place(gv.build(part="gate", open=(config == "load"))[0], gv.DATUMS["face_b"],
                                       at=at_b, normal=(0, 1, 0)), "aluminum", "#5e6b78", "G16", 13,
                                 explode=(0, -330, 0))
    claw = get(KJL, "QF-SSC-ALM")
    reach = iso["f_bc"] / 2 - iso["k_od"] / 2
    one = claw.build(gap=iso["gap"], k_t=iso["k_t"], reach=reach)[0]
    claws = []
    for k in range(4):
        a = math.radians(45 + 90 * k)
        u = (math.cos(a), 0.0, math.sin(a))                    # radial, in the valve face (x-z plane)
        hole = (iso["f_bc"] / 2 * u[0], y_fb, iso["f_bc"] / 2 * u[2])
        claws.append(place(one, claw.DATUMS["f_face"], at=hole, normal=(0, 1, 0), xref=u))
    P["gate_claws"] = _part(_compound(claws), "aluminum 6061", "#b0b8c0", "G38", 13, explode=(0, -300, 0))
    info["y_valve_front"] = y_fb - gv.F2F
    # the valve's position-switch cables and plugs (build(part="connectors"), drawn straight out along the valve's -x
    # as Lesker's CAD has them; real routing not given): model.check() keeps them clear of everything else
    info["gate_valve_connectors"] = place(gv.build(part="connectors")[0], gv.DATUMS["face_b"], at=at_b, normal=(0, 1, 0))

    # +y window: zero-length viewport
    P["viewport_flange"] = _part(mate("VPZL-450", "cf_face", "+y", part="flange"), "stainless 304", "#a9b6c2",
                                 "G17", 9, explode=(0, 220, 0))
    P["viewport_glass"] = _part(mate("VPZL-450", "cf_face", "+y", part="glass"), "Kodial glass", "#bfe3f0", "G17", 9,
                                explode=(0, 220, 0), opacity=0.3)
    cf45("+y", "hw_top", mate_kind="VPZL-450", mate_t=get(KJL, "VPZL-450").T)

    # +z top port: reducer, nipple on studs, blank
    rf = get(KJL, "RF450X275")
    P["top_reducer"] = _part(mate("RF450X275", "large_face", "+z"), "stainless 304", "#a9b6c2", "G18", 9,
                             explode=(0, 0, 160))
    cf45("+z", "hw_top")
    z_s = c + rf.T                                             # reducer's 2.75 in. face (tapped)
    nip = get(KJL, "FN-0275")
    P["top_nipple"] = _part(place(nip.build()[0], nip.DATUMS["rotatable_face"], at=(0, 0, z_s), normal=(0, 0, -1)),
                            "stainless 304", "#b8c4ce", "G19", 9, explode=(0, 0, 230))
    studs, prot["studs top"] = stud_hardware((0, 0, z_s), (0, 0, 1), (1, 0, 0), T275)
    hw["hw_top"] += [studs, place(get(KJL, "GA-0275").build(installed=True, kinds=("rotatable", "fixed"))[0], F0,
                                  at=(0, 0, z_s), normal=(0, 0, 1))]
    z_n = z_s + nip.L                                          # nipple's fixed face
    blank = place(get(KJL, "F0275X000N").build()[0], F0, at=(0, 0, z_n), normal=(0, 0, -1))
    # concept placeholder kept from the concept model: a probe_hole_d hole on the axis until the mechanical-
    # testing task's feedthrough replaces the blank (G20 "drilled or replaced by the probe feedthrough")
    blank = blank.cut(cq.Workplane("XY").circle(p.probe_hole_d / 2).extrude(T275 + 2).translate((0, 0, z_n - 1)))
    P["top_blank"] = _part(blank,
                           "stainless 304", "#8fa0ae", "G20", 9, explode=(0, 0, 300))
    g, b, pr = cf_joint_hardware("DN40CF", (0, 0, z_n), (0, 0, -1), (1, 0, 0), T275, T275, "HBS25028138")
    hw["hw_top"] += [g, b]
    prot["DN40CF top blank"] = round(pr, 2)
    info["z_top_blank"] = z_n + T275

    # -z stage: the stage flange itself (Accu-Glass 15D-4TC2P-450, G12) and the heater (G11) come from the
    # heater task (cad/library/heatwave-labs/102746/stage.py); this group supplies the joint: GA-0450 and
    # 8 x HBS31224200 through both 0.68 in. flanges, heads up on the cross side
    if stage_joint:
        cf45("-z", "hw_stage")
    info["z_stage_face"] = -c

    # +x exhaust port: its gasket and bolts are made up with the adapters (step 10); groups/exhaust.py
    # carries on from the cross's +x face
    cf45("+x", "hw_ports")
    info["x_exhaust_face"] = c

    boms = {"hw_stage": "G63; G64", "hw_top": "G63; G64; G65; G66; G110", "hw_ports": "G63; G64",
            "hw_gate": "G63; G64"}
    steps = {"hw_stage": 8, "hw_top": 9, "hw_ports": 10, "hw_gate": 13}
    for k, v in hw.items():
        if v:
            P[k] = _part(_compound(v), "stainless 304", "#6b7781", boms[k], steps[k])
    info["bolt_protrusion_mm"] = prot
    info["bolt_grip_mm"] = grips

    # water-cooling coil (G50): one continuous 1/4 in. copper tube from a deck pass-through, two turns on each side
    # arm, two and a half on the top arm, back down through the deck (v4 note 2:15; groups/water.py routes and checks
    # it; the concept's ten separate rings were not connected to anything)
    water = _water()
    assert abs(water.ARM_R - cross.TUBE_OD / 2) < 1e-6, "water.ARM_R must match the cross's arm tube"
    coil, coil_info = water.coil_solids()
    P["cooling_coil"] = _part(cq.Workplane("XY").newObject([cq.Compound.makeCompound(coil)]), "copper", "#c8794a",
                              "G50", 11)
    info["coil"] = coil_info
    return P, info
