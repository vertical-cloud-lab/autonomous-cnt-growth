"""The arrangements fit.py checks, the search for the smallest room, and the report (run through fit.py).

Arrangements (all agent-proposed; the lab plan's stations keep their own rules and sizes):

- today: the lab plan as it is (design/lab-layout, ping A's 1.8 x 0.75 m growth enclosure), for reference;
- c_alone: option C replaces ping A's growth enclosure on the north wall, 20 mm east of the hood; the gas cabinet
  45 mm east of C (layout.py's rule); everything else as in the lab plan;
- south_mid: c_alone plus the evaporator on the south wall between bench S1 (hotel, balance) and bench S2 (at-line
  indenter), robot side north, its rack between it and S2, its chiller on the west wall; S2, the door and the
  extinguisher move east; the waste bin moves beside the consumables cabinet; the charger's docking line moves
  north of the travel line, so the robot's turn at the at-line entry passes under it.

Positions are set from the rules that bind them (each noted where it is set), so the search can shrink the room one
side at a time as check_layout.py --search does.
"""
from __future__ import annotations

import json
import time

import fit as FT
from fit import CL, LY, OUT, R, ROBOT

YC = 2397.0     # travel line: 725 mm (half MiR's 1,450 mm corridor) above the at-line marker's top (y = 1,670.7)
C_GAP = 20.0    # agent-proposed: option C's enclosure 20 mm east of the hood's cabinet


def c_alone(L, W):
    """Option C in the lab plan, nothing else changed."""
    hood_x1 = LY.DEFAULTS["hood_x"] + LY.PRODUCTS["hood"]["w"]
    return dict(L=L, W=W, yc=YC, evap=False, xg=hood_x1 + C_GAP + (FT.C_XLL - FT.C_X0))


def south_mid(L, W, y_ch=3050.0, turbo_side="robot", dock_dx=0.0, rack_out_of_zone=False):
    """Option C plus the evaporator between benches S1 and S2 (the arrangement that passes)."""
    p = c_alone(L, W)
    E = FT.evap_parts()
    loc = FT.evap_local(E, turbo_side)
    lx = E["tray_load_x"]
    # the evaporator's VL-marker must stay out of the hotel's 2,400 mm zone (it ends at x = 2,460 at the hotel's
    # marker strip, y 632 to 1,543, which the evaporator's marker at y 407 to 1,018 overlaps): marker west edge
    # = x_ev - dock_dx - 837 >= 2,500
    hotel_zone_x1 = LY.marker_front_zone((LY.DEFAULTS["x_h"] + ROBOT["arm_x"], 762.0 + 210.0 + 290.0, 180.0)).bounds[2]
    x_ev = hotel_zone_x1 + 40.0 + 837.0 + dock_dx
    east = x_ev + lx - loc["x_min"]                  # the evaporator's east end (south wall: x = X0 - x_e)
    rack_x0 = east + 41.0                            # rack 41 mm east of the frame (as the door from bench S2)
    if rack_out_of_zone:                             # variant: the rack east of the evaporator's VL-marker zone, which
        rack_x0 = max(rack_x0, x_ev - dock_dx + R["lane_len"] + ROBOT["arm_x"] + 1.0)   # ends at the lane's entry
    rack = (rack_x0, 0.0, rack_x0 + FT.RACK["w"], FT.RACK["d"], "N")
    # bench S2: its VL-marker (x_a - 837 ... x_a - 720) and bench (x_a - 820) clear the rack's 914 mm front space
    x_a = rack[2] + 838.0
    door = x_a - LY.DEFAULTS["s2_west"] + LY.PRODUCTS["bench_72x36"]["w"] + 41.0
    p.update(evap=True, evap_wall="S", x_ev=x_ev, turbo_side=turbo_side, dock_dx=dock_dx, x_a=x_a, door_x=door,
             rack=rack, chiller=(0.0, 1900.0, FT.CHILLER["w"], 1900.0 + FT.CHILLER["d"], "y"), y_ch=y_ch,
             cons=(L - 520.0, W - 900.0, L, W), bin=(L - 520.0 - 460.0, W - 340.0, L - 520.0 - 60.0, W - 20.0))
    # the chiller on the west wall (x 0 to 559) must stay out of the 1,800 mm turn circle at option C's lane entry
    # (dock x - 1,850 = xg - arm_x - 1,850 = xg - 1,603, on the travel line): C moves east until the circle's west
    # edge clears the chiller by 1 mm
    p["xg"] = max(p["xg"], FT.CHILLER["w"] + 1.0 + R["mir_pivot"] / 2 + R["lane_len"] + ROBOT["arm_x"])
    return p


ARR = {"c_alone": c_alone, "south_mid": south_mid}


def evaluate(fn, L, W, quick=False):
    pl, res = FT.run(fn(L, W), quick=quick)
    return pl, res, [r for r in res if not r["ok"]]


def shrink(fn, L, W, dim, step=25.0, span=3000.0):
    v, last_ok, fails = (W if dim == "W" else L), None, []
    start = v
    while v > start - span:
        _, _, fails = evaluate(fn, v if dim == "L" else L, v if dim == "W" else W, quick=True)
        if fails:
            break
        last_ok = v
        v -= step
    return dict(dim=dim, start=start, min_pass=last_ok, fails_at=v,
                rules=sorted({f"{r['rule']}: {r['detail']}" for r in fails}))


def search(fn, L0, W0):
    """Shrink W at L0, then L at W0, then confirm (L_min, W_min) together (growing 25 mm at a time if needed)."""
    sw = shrink(fn, L0, W0, "W")
    sl = shrink(fn, L0, W0, "L")
    L, W = sl["min_pass"], sw["min_pass"]
    for _ in range(40):
        _, _, f = evaluate(fn, L, W)
        if not f:
            break
        L, W = L + 25.0, W + 25.0
    return dict(shrink_W=sw, shrink_L=sl, L=L, W=W, area_m2=round(L * W / 1e6, 2))


# ---------------------------------------------------------------------------------------------------------------
# Report
# ---------------------------------------------------------------------------------------------------------------
def masses(E):
    """Evaporator mass: vacuum shells and made parts from the CAD's volumes; catalog parts from their sheets."""
    dens = E["density_g_cm3"]
    cad = {"cross", "source_cross", "ext_nipple", "ext_blank", "source_flange", "src_port_py", "src_port_ny",
           "src_blank_px", "src_blank_nx", "top_flange", "view_flange", "turbo_reducer", "gv_reducer", "gv_spool",
           "gun_pedestal", "aperture_plate", "rail_n", "rail_s", "rail_ll_n", "rail_ll_s", "load_lock", "ll_lid",
           "tray"} | {f"dc{k}" for k in range(1, 9)}
    m_cad = sum(E["volume_mm3"][k] * dens[E["material"][k]] / 1e6 for k in cad if E["material"].get(k) in dens)
    catalog = {"gate valve SG0400PVCF": (15.0, "Lesker valve catalog Fig. 2 (evaporator_parts_notes.md)"),
               "turbo HiPace 300": (8.7, "Pfeiffer manual (evaporator_parts_notes.md)"),
               "transfer arm, 36 in., motorized": (12.0, "assumption (no mass on the Nor-Cal or UHV Design pages read)"),
               "e-beam gun Telemark 244": (8.0, "assumption (drawing gives the envelope only)"),
               "feedthroughs, indexer and shutter drives, QCM head": (6.0, "assumption"),
               "T-slot frame (SB53)": (45.0, "assumption: about 12 m of 40 x 40 mm extrusion with plates and feet"),
               "dry scroll pump IDP-7 under the frame": (25.0, "assumption (to read on Agilent's sheet)")}
    total = m_cad + sum(v[0] for v in catalog.values())
    return round(m_cad, 1), catalog, round(total, 1)


GROUP_FIXTURE = {"hood": "hood", "gas_cabinet": "gas_cabinet", "charger": "charger", "panel": "panel",
                 "extinguisher_330_wall": "extinguisher", "extinguisher_sign": "extinguisher",
                 "cnt_waste_bin": "waste_bin", "consumables_cabinet": "consumables", "bench_s1": "bench_s1",
                 "bench_s2": "bench_s2", "hotel": "bench_s1", "balance": "bench_s1", "atline": "bench_s2"}


def coords(poly):
    geoms = list(poly.geoms) if hasattr(poly, "geoms") else [poly]
    return [[[round(x, 1), round(y, 1)] for x, y in g.exterior.coords] for g in geoms]


def kpa(kg, area_mm2):
    return kg * 9.81 / (area_mm2 / 1e6) / 1000.0


def plan_json(pl, path):
    """plan_lab.json's format (layout, L, W, door, groups, docks, entries), plus zones, trips and the rectangles the
    checks used. Groups the lab plan already has keep its CAD outlines (design/lab-layout/out/plan_lab.json), moved
    with their fixture; option C, the VL-markers and the evaporator's three groups are this plan's own."""
    lab = json.loads((FT.ROOT / "design" / "lab-layout" / "out" / "plan_lab.json").read_text())
    old = LY.build().fixtures
    groups = {}
    for g, polys in lab["groups"].items():
        f = GROUP_FIXTURE.get(g)
        if f is None or f not in pl.fixtures:
            continue
        dx = pl.fixtures[f].poly.bounds[0] - old[f].poly.bounds[0]
        dy = pl.fixtures[f].poly.bounds[1] - old[f].poly.bounds[1]
        groups[g] = [[[round(x + dx, 1), round(y + dy, 1)] for x, y in poly] for poly in polys]
    groups["growth"] = coords(pl.fixtures["growth_enclosure"].poly)
    groups["markers"] = [c for n, f in pl.fixtures.items() if n.startswith("vl_") for c in coords(f.poly)]
    for n in ("evap_hardware", "evap_rack", "evap_chiller"):
        groups[n] = coords(pl.fixtures[n].poly)
    zones = {n: coords(z) for n, z in pl.zones.items()}
    for n, d in pl.docks.items():
        if n != "charger":
            zones[f"vl_zone_{n}"] = coords(LY.marker_front_zone(d))
    trips = [dict(frm=a, to=b, hubs=[[round(v, 1) for v in q] for q in LY.hub_points(h)],
                  poses=[[round(v, 1) for v in q] for q in poses[::3] + [poses[-1]]])
             for a, b, h, poses in pl.trips]
    docks = {k: [round(v, 1) for v in d] for k, d in pl.docks.items()}
    entries = {k: [round(v, 1) for v in d] for k, d in pl.entries.items()}
    docks["balance"], entries["balance"] = docks["hotel"], entries["hotel"]     # as plan_lab.json lists them
    out = dict(layout="fit_option_c_evaporator", L=pl.L, W=pl.W, door=list(pl.door), groups=groups, docks=docks,
               entries=entries, yc=pl.yc, zones=zones, trips=trips,
               checked_rectangles={n: coords(f.poly) for n, f in pl.fixtures.items()},
               labels={n: f.label for n, f in pl.fixtures.items()},
               note="Frame: x east, y north, origin at the room's south-west inside corner, mm. groups as in "
                    "design/lab-layout/out/plan_lab.json: its CAD outlines moved with their fixtures (bench S2, the "
                    "at-line, the door's extinguisher and sign shift east; the hood, gas cabinet and consumables "
                    "move with the north wall and option C; the waste bin moves beside the consumables); growth is "
                    "option C's module with its shelf; evap_* are the evaporator (hardware from its CAD, rack and "
                    "chiller as boxes). zones: clearance zones and each dock's VL-marker zone; trips: the robot's "
                    "drives (every third pose, x, y, heading) for the sample-flow figure; checked_rectangles: what "
                    "the rules were checked against. Agent-proposed arrangement.")
    path.write_text(json.dumps(out))
    return out


def plan_png(pl, plan, path, title):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(11, 11 * pl.W / pl.L + 0.6), dpi=110)
    ax.add_patch(plt.Rectangle((0, 0), pl.L, pl.W, fill=False, lw=2.0, ec="0.2"))
    for n, z in pl.zones.items():
        for g in (list(z.geoms) if hasattr(z, "geoms") else [z]):
            xs, ys = g.exterior.xy
            ax.plot(xs, ys, ls=(0, (3, 3)), lw=0.9 if n == "hv_keepout" else 0.7,
                    color="#c0392b" if n == "hv_keepout" else "0.6")
    for g, polys in plan["groups"].items():
        for poly in polys:
            xs, ys = zip(*poly)
            ax.fill(xs, ys, color="0.55" if g == "markers" else "0.86", ec="0.3", lw=0.8)
        if g in ("markers", "extinguisher_sign"):
            continue
        xs = [x for poly in polys for x, _ in poly]
        ys = [y for poly in polys for _, y in poly]
        ax.text((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, g.replace("_", " "), ha="center", va="center",
                fontsize=6.5, color="0.1")
    for a, b, h, poses in pl.trips:
        ax.plot([q[0] for q in poses], [q[1] for q in poses], lw=0.6, color="#1f77b4", alpha=0.6)
    for n, d in pl.docks.items():
        xs, ys = LY.footprint(*d).exterior.xy
        ax.plot(xs, ys, lw=1.0, color="#1f77b4")
        ax.text(d[0], d[1], f"dock\n{n}", ha="center", va="center", fontsize=6, color="#1f77b4")
    ax.axhline(pl.yc, lw=0.5, ls=":", color="0.4")
    ax.plot([pl.door[0], pl.door[1]], [0, 0], lw=4, color="white")
    ax.text((pl.door[0] + pl.door[1]) / 2, -170, "door", ha="center", fontsize=7)
    ax.text(pl.L / 2, -330, "gray: fixtures; dashed: clearance zones; red dashed: HV keep-out; blue: the robot's docks "
            "and drives; dotted: travel line", ha="center", fontsize=7, color="0.3")
    ax.set_xlim(-300, pl.L + 300)
    ax.set_ylim(-450, pl.W + 300)
    ax.set_aspect("equal")
    ax.set_title(title, fontsize=10)
    ax.set_xlabel("x (mm, east)")
    ax.set_ylabel("y (mm, north)")
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def rows_md(res):
    out = ["| Rule | Value | Limit | Result | Detail |", "|---|---|---|---|---|"]
    for r in res:
        v = "" if r.get("value") is None else f"{r['value']:,}"
        lim = "" if r.get("limit") is None else f"{r['limit']:,.0f}"
        out.append(f"| {r['rule']} | {v} | {lim} | {'pass' if r['ok'] else 'FAIL'} | {r['detail']} |")
    return out


def main(quick=False) -> int:
    t0 = time.time()
    OUT.mkdir(exist_ok=True)
    E = FT.evap_parts()
    loc = FT.evap_local(E)
    # (0) the lab plan as it is, for reference
    pl0 = LY.build()
    res0 = CL.check(pl0)
    today = dict(n_pass=sum(r["ok"] for r in res0), n=len(res0))
    # (a) today's 6.0 x 4.65 m room
    a = {}
    for name, fn in ARR.items():
        pl, res, f = evaluate(fn, 6000.0, 4650.0)
        a[name] = dict(n_pass=len(res) - len(f), n=len(res), fails=[f"{r['rule']}: {r['detail']}" for r in f])
    if quick:       # check only: today's room and the sizes the last full search found; nothing written
        print(f"today's lab plan {today['n_pass']}/{today['n']}; in 6.0 x 4.65 m: "
              + "; ".join(f"{k} {v['n_pass']}/{v['n']}" for k, v in a.items()))
        n_bad = 0
        for name, fn, L_, W_ in (("c_alone", c_alone, 6000.0, 5100.0), ("south_mid", south_mid, 8375.0, 5100.0)):
            _, res_, f_ = evaluate(fn, L_, W_)
            n_bad += len(f_)
            print(f"{name} at {L_:.0f} x {W_:.0f}: {len(res_) - len(f_)}/{len(res_)}"
                  + "".join(f"\n  FAIL {r['rule']}: {r['detail']}" for r in f_))
        return 0 if n_bad == 0 else 1
    # (b) the smallest room, one side at a time
    found = {"c_alone": search(c_alone, 6600.0, 5400.0), "south_mid": search(south_mid, 8800.0, 5400.0)}
    L, W = found["south_mid"]["L"], found["south_mid"]["W"]
    pl, res, fails = evaluate(south_mid, L, W)
    plc, resc, failsc = evaluate(c_alone, found["c_alone"]["L"], found["c_alone"]["W"])
    s = FT.summary(pl, res)
    # variants (the README's table): charger on the lab plan's docking line, turbo on the back port, rack out of the
    # evaporator's VL-marker zone
    alt = {}
    alt["charger_on_lab_line"] = search(lambda L_, W_: south_mid(L_, W_, y_ch=2000.0), L + 400.0, W)
    alt["turbo_on_wall_side"] = search(lambda L_, W_: south_mid(L_, W_, turbo_side="wall"), L + 200.0, W)
    alt["rack_out_of_its_vl_zone"] = search(lambda L_, W_: south_mid(L_, W_, rack_out_of_zone=True), L + 800.0, W)
    for k, fn in (("charger_on_lab_line", lambda L_, W_: south_mid(L_, W_, y_ch=2000.0)),
                  ("turbo_on_wall_side", lambda L_, W_: south_mid(L_, W_, turbo_side="wall")),
                  ("rack_out_of_its_vl_zone", lambda L_, W_: south_mid(L_, W_, rack_out_of_zone=True))):
        pla, _, fa = evaluate(fn, alt[k]["L"], alt[k]["W"])
        alt[k]["n_fail"] = len(fa)
        alt[k]["own_body_in_vl_zone_mm"] = FT.own_depths(pla)
    # utilities and safety
    m_cad, catalog, m_total = masses(E)
    frame_area = (loc["parts"]["frame_crosses"][2] - loc["parts"]["frame_crosses"][0]) * \
                 (loc["parts"]["frame_crosses"][3] - loc["parts"]["frame_crosses"][1]) + \
                 (loc["parts"]["frame_loadlock"][2] - loc["parts"]["frame_loadlock"][0]) * \
                 (loc["parts"]["frame_loadlock"][3] - loc["parts"]["frame_loadlock"][1])
    rack_area = FT.RACK["w"] * FT.RACK["d"]
    ch_area = FT.CHILLER["w"] * FT.CHILLER["d"]
    reach = json.loads((OUT / "reach.json").read_text()) if (OUT / "reach.json").exists() else None
    notes = {k: v for q in pl.notes for k, v in q.items()}
    ft = notes["feedthrough_world"]
    ch = pl.fixtures["evap_chiller"].poly.centroid
    hose = abs(ch.x - ft[0]) + abs(ch.y - ft[1]) + 1000.0
    hv = [r for r in res if r["rule"].startswith("HV and filament")][0]
    utilities = [
        dict(need="208 V three-phase power for the e-beam supply", value="198-220 VAC 3-phase, 23 A, 10 AWG 4-wire",
             room_must_provide="one 208 V 3-phase circuit sized for 23 A continuous (30 A breaker, agent's reading of "
                               "the 125 % continuous-load rule; BYU Facilities sizes it), receptacle at the rack",
             source="Telemark ST manual sec. 2.2 via design/substrate/research/ebeam_source_raw.md; BOM SB17"),
        dict(need="120 V power", value="chiller (100-120 VAC), scroll pump IDP-7 (100-240 VAC 1-phase), turbo "
                                       "OmniControl, sweep (0.4 A), gauges, QCM, interlock box",
             room_must_provide="two 120 V 20 A circuits at the evaporator (chiller alone on one; amps not read)",
             source="BOM SB45, SB39, SB35, SB18 (TEquipment, Ideal Vacuum, Telemark pages)"),
        dict(need="cooling water", value="gun 2 gpm (7.6 L/min) plus QCM and turbo; chiller 1.4 kW at 20 C, up to "
                                         "9.8 L/min",
             room_must_provide=f"none from the building at catalyst-film powers (about 1 kW beam): the chiller stands "
                               f"on the west wall, about {hose / 1000:.1f} m of hose each way to the gun; a sustained "
                               "6 kW beam would need building process water",
             source="BOM SB16, SB45; design/substrate/research/evaporator_parts_notes.md finding 5"),
        dict(need="exhaust", value="no process gas (Al2O3 and Fe only); the load lock and chamber vent with dry N2",
             room_must_provide="no hood or gas exhaust; the scroll pump's exhaust into the room exhaust (agent-"
                               "proposed), dry N2 (house or cylinder) for the two vent valves, compressed air for "
                               "the pneumatic gate valve, lid and shutter",
             source="design/substrate/README.md section 5 (no flammable gas); BOM SB44, SB33, SB48, SB23"),
        dict(need="floor load", value=f"evaporator about {m_total:.0f} kg ({m_cad:.0f} kg of it from the CAD's "
                                      f"volumes) on a {frame_area / 1e6:.2f} m2 frame: {kpa(m_total, frame_area):.1f} "
                                      f"kPa ({kpa(m_total, frame_area) * 20.885:.0f} psf) under the frame; rack about "
                                      f"{FT.RACK['mass_kg']:.0f} kg, {kpa(FT.RACK['mass_kg'], rack_area):.1f} kPa; "
                                      f"chiller about {FT.CHILLER['mass_kg']:.0f} kg, "
                                      f"{kpa(FT.CHILLER['mass_kg'], ch_area):.1f} kPa",
             room_must_provide="about the design live load of a typical lab floor (100 psf, 4.8 kPa: an assumption, "
                               "not BYU's figure), over the 0.6 m2 under the frame only: BYU Facilities to confirm "
                               "the room's rating. The evaporator does not need the growth bench's slab on grade "
                               "(IF-08)",
             source="CAD volumes (design/substrate/cad/model.py) x density; catalog and assumed masses in fit.json"),
        dict(need="HV and X-ray zone", value="10 kV gun and feedthroughs under the source cross (RISK-201); soft "
                                             "X-rays from the hearth (RISK-205)",
             room_must_provide="the HV keep-out (500 mm around the evaporator, red dashed in plan_fit.png) where the "
                               "robot goes only to dock at the evaporator with HV off; HV enabled only through the "
                               "hardware chain (chamber closed, below 1e-4 Torr, water flowing, enclosure shut) plus "
                               "a robot-clear input (agent-proposed: a safety light curtain across the evaporator's "
                               "dock); the source viewport faces the wall with its leaded cover; dose survey at "
                               "first power-up with BYU Radiation Safety",
             source="design/substrate/README.md section 5; RISK-201, RISK-205; BOM SB15, SB21, SB54"),
        dict(need="HV and filament cable run", value=hv["detail"],
             room_must_provide="a covered cable tray along the south wall from the rack to the frame (agent-proposed)",
             source=FT.HV_CABLE[1]),
    ]
    out = dict(
        generated_by="design/substrate/catalyst-module/fit/fit.py (with arrangements.py)",
        seconds=round(time.time() - t0),
        sources=dict(option_c=str(FT.INFO_C_PATH.relative_to(FT.ROOT)), option_c_footprint=dict(
            length_mm=FT.C_X1 - FT.C_X0, depth_behind_face_mm=FT.C_BEHIND, shelf_mm=FT.C_SHELF,
            note="info_c.json's module_extent: 3,130 x 1,401 mm with the shelf; the shelf (140 mm wide with its "
                 "bracket) is drawn as its own strip, so the 150 mm in front of the face is free beside it"),
            evaporator=dict(model="design/substrate/cad/model.py", sha256=E["model_sha256"],
                            plan_extent_local_mm=[round(v, 1) for v in loc["hardware"].bounds],
                            parts=loc["parts"], face_local_mm=round(loc["face"], 2),
                            frame=f"agent-proposed T-slot frame {FT.POST:.0f} mm outside the hardware (BOM SB53)",
                            tc400=FT.TC400, arm_support=FT.ARM_SUPPORT),
            rack=FT.RACK, rack_front=FT.RACK_FRONT, chiller=FT.CHILLER, chiller_air=FT.CHILLER_AIR,
            hv_cable=FT.HV_CABLE, hv_zone=FT.HV_ZONE, evap_dock_gap=FT.EVAP_DOCK_GAP,
            lab_rules={k: dict(value=v[0], source=v[1]) for k, v in LY.RULES.items()}),
        answer=dict(
            fits_today_room=False,
            today_lab_plan=today,
            today_room_6000x4650=a,
            smallest_room=dict(c_alone=found["c_alone"], south_mid=found["south_mid"]),
            alternatives=alt),
        arrangement=dict(name="south_mid", params={k: v for k, v in pl.params.items() if k != "trips"},
                         room_mm=[L, W], area_m2=round(L * W / 1e6, 2), travel_line_y=pl.yc,
                         evaporator=notes, own_body_in_vl_zone_mm=FT.own_depths(pl),
                         n_checks=s["n_checks"], n_fail=s["n_fail"], checks=s["checks"],
                         docks=s["docks"], entries=s["entries"], hubs=s["hubs"]),
        c_alone=dict(room_mm=[plc.L, plc.W], n_checks=len(resc), n_fail=len(failsc), docks=FT.summary(plc, resc)["docks"]),
        reach=reach and {k: reach[k] for k in ("dock_in_evaporator_frame", "handoff_z_above_floor", "slots",
                                               "reach_ok", "max_wrist_dist_mm", "reach_limit_mm", "joint_margin_deg",
                                               "joint_ok", "motion_min_mm", "motion_ok", "motion_threshold_mm",
                                               "wrist_yaw", "tried", "closest") if k in reach},
        finger_detail=(json.loads((OUT / "finger_detail.json").read_text())["reading"]
                       if (OUT / "finger_detail.json").exists() else None),
        utilities_and_safety=utilities,
        masses=dict(cad_kg=m_cad, catalog_and_assumed={k: dict(kg=v[0], source=v[1]) for k, v in catalog.items()},
                    total_kg=m_total, frame_area_m2=round(frame_area / 1e6, 3)))
    (OUT / "fit.json").write_text(json.dumps(out, indent=1, default=str))
    plan = plan_json(pl, OUT / "plan_fit.json")
    plan_png(pl, plan, OUT / "plan_fit.png",
             f"Option C and the catalyst evaporator fit a {L / 1000:.3f} x {W / 1000:.3f} m room with all "
             f"{s['n_checks']} plan rules passing (agent-proposed)")
    write_md(out, res)
    print(f"today's lab plan {today['n_pass']}/{today['n']}; in 6.0 x 4.65 m: "
          + "; ".join(f"{k} {v['n_pass']}/{v['n']}" for k, v in a.items()))
    print(f"smallest: c_alone {found['c_alone'].get('L')} x {found['c_alone'].get('W')}, south_mid {L} x {W}; "
          f"south_mid at that size {s['n_checks'] - s['n_fail']}/{s['n_checks']}")
    return 0 if s["n_fail"] == 0 else 1


def write_md(out, res):
    A = out["answer"]
    arr = out["arrangement"]
    L, W = arr["room_mm"]
    sm, ca = A["smallest_room"]["south_mid"], A["smallest_room"]["c_alone"]
    md = ["# Does the catalyst evaporator fit option C's lab layout? (plan view, agent-proposed)", "",
          f"Generated by `fit.py` ({out['seconds']} s). Units mm. Every rule, value and source is in "
          "[`fit.json`](fit.json); the plan's polygons, zones and the robot's trips are in "
          "[`plan_fit.json`](plan_fit.json), drawn roughly in [`plan_fit.png`](plan_fit.png).", "",
          "## Answer", "",
          f"- **Today's 6.0 x 4.65 m room: no.** The lab plan as drawn passes {A['today_lab_plan']['n_pass']} of "
          f"{A['today_lab_plan']['n']} rules. With option C in place of ping A's enclosure it passes "
          f"{A['today_room_6000x4650']['c_alone']['n_pass']} of {A['today_room_6000x4650']['c_alone']['n']}; with "
          f"C and the evaporator, {A['today_room_6000x4650']['south_mid']['n_pass']} of "
          f"{A['today_room_6000x4650']['south_mid']['n']}.",
          f"- **Option C alone** needs about {ca['L'] / 1000:.3f} x {ca['W'] / 1000:.3f} m "
          f"({ca['L'] * ca['W'] / 1e6:.1f} m2).",
          f"- **C and the evaporator** (arrangement `south_mid`) need about {L / 1000:.3f} x {W / 1000:.3f} m "
          f"({L * W / 1e6:.1f} m2): {arr['n_checks'] - arr['n_fail']} of {arr['n_checks']} rules pass there.", ""]
    if "shrink_W" in sm:
        md += ["## What sets the size (shrinking one side at a time, 25 mm steps)", "",
               "| Arrangement | Side | Passes down to | Fails at | Rules that fail one step below |", "|---|---|---|---|---|"]
        for nm, srch in (("option C alone", ca), ("C + evaporator", sm)):
            for k in ("shrink_W", "shrink_L"):
                r = srch[k]
                md.append(f"| {nm} | {r['dim']} | {r['min_pass']} | {r['fails_at']} | "
                          f"{'; '.join(r['rules'][:3])} |")
        for nm, srch in A["alternatives"].items():
            dep = ", ".join(f"{k.split(': ')[1]} {v:.0f}" for k, v in srch.get("own_body_in_vl_zone_mm", {}).items()
                            if k.startswith("evaporator"))
            md.append(f"| C + evaporator, {nm.replace('_', ' ')} | both | {srch['L']} x {srch['W']} | | "
                      f"{srch['area_m2']} m2; evaporator's own body in its VL-marker zone: {dep or 'none'} mm |")
        md.append("")
    md += ["## The arrangement's rules", ""] + rows_md(res) + [""]
    rc = out.get("reach")
    if rc:
        md += ["## The robot at the evaporator's load lock ([`reach.md`](reach.md))", "",
               "| Check | Result | Value | Limit |", "|---|---|---|---|",
               f"| reach, near and far slot, also at 3x MiR's docking tolerance | "
               f"{'pass' if rc['reach_ok'] else 'FAIL'} | shoulder to wrist at most {rc['max_wrist_dist_mm']:.0f} | "
               f"{rc['reach_limit_mm']:.0f} |",
               f"| joint limits | {'pass' if rc['joint_ok'] else 'FAIL'} | nearest "
               + ", ".join(f"{k} {v:.0f} deg" for k, v in rc["joint_margin_deg"].items()) + " | > 0 |",
               f"| clearance, place replay (hub, over the slot, down, release, up, stow) | "
               f"{'pass' if rc['motion_ok'] else 'FAIL'} | "
               + ", ".join(f"{k} {v:.1f}" for k, v in rc["motion_min_mm"].items())
               + f" | {rc['motion_threshold_mm']} |", ""]
        if out.get("finger_detail"):
            md += [f"What the 1.3 mm is ([`finger_detail.json`](finger_detail.json)): {out['finger_detail']}.", ""]
        md += ["The rest of the place clears: the hand rises to a hub 300 mm out from the load lock at 1,250 mm before "
               "turning toward the slot (without it, the wrist hit the gate valve's body), the fingers clear the "
               "placed carrier by 3.3 mm going up, the held carrier clears its neighbors by 8.7 mm, and the docked "
               "base stays 308 mm or more from the frame's hardware.", ""]
    md += ["## What the room must provide", "", "| Need | Value | Room must provide | Source |", "|---|---|---|---|"]
    for u in out["utilities_and_safety"]:
        md.append(f"| {u['need']} | {u['value']} | {u['room_must_provide']} | {u['source']} |")
    (OUT / "fit.md").write_text("\n".join(md) + "\n")
