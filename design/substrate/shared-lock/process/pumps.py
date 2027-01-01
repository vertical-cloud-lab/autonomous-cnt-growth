#!/usr/bin/env python3
"""Pumps and cooling for the shared load lock and the sputter chamber (issue 119, 2027-01-01): Rob's proposals checked.

(a) HiCube 300 Neo on the sputter chamber: argon load, the turbo's argon rating with the HiCube's drive, foreline
    pressure on the MVP 030-3's curve, base pressure and pump-down, air cooling.
(b) A small oil-free pump for the lock only: pump-down to about 4 mbar, soft start, the bypass's orifices and the
    time to the gate-opening pressure without overloading the running turbo.
(c) No growth chiller: does anything in option C still need G57's water?
(d) Building chilled water for the gun and the crystal monitor: what the gun needs and what to ask about the water.

Agent-proposed hand estimates. Vendor values carry the page and the date read (2027-01-01) or "not re-read" where a
site blocked the runner and Rob's value of 2026-12-31 is used. Writes out/pumps.{json,md}.

    python3 design/substrate/shared-lock/process/pumps.py
"""
from __future__ import annotations

import csv
import json
import math

import common as c

# --- vendor values ---------------------------------------------------------------------------------------------------
LEAFLET = "https://www.pfeiffervacuum.com/us/en/product-leaflet/iso/product-leaflets-iso_864.pdf"
HIPACE300 = dict(  # Pfeiffer product leaflet (read 2027-01-01); TC 110 is the HiCube 300 Neo's drive (AJVS listing)
    s_ar=255.0, s_n2=260.0,
    q_ar={"TC 110": 2.0, "TC 400": 7.0}, q_n2={"TC 110": 5.0, "TC 400": 14.0},      # hPa l/s at final speed
    fore_max_n2={"TC 110": 15.0, "TC 400": 20.0},                                   # hPa
    basis="Pfeiffer HiPace 300 leaflet, read 2027-01-01 (" + LEAFLET + ")",
    manual_notes=["gas throughput values are for 'water cooling; backing pump = rotary vane pump (10 m3/h)'",
                  "ambient '+5 C to +35 C with air cooling' at the maximum fore-vacuum pressure or gas throughput",
                  "'more than 50 % of the maximum gas throughput, sealing gas must be used' (12 to 15 sccm)"],
    manual="HiPace 300 operating instructions PT 0200 BEN/I (TC 400 version), read 2027-01-01, "
           "https://www.boisestate.edu/wp-content/uploads/sites/551/2022/10/Pfeiffer-HiPace300-Turbopump-Manual.pdf")
HICUBE = dict(
    name="Pfeiffer HiCube 300 Neo, DN 100 CF-F, MVP 030-3, air cooled (PM Q121 013 00)",
    drive="TC 110 (AJVS listing, read 2027-01-01: 'HiPace 300 Turbo Pump (DN 100 CF-F) with TC-110 Controller, MVP 030-3')",
    final_mbar=(1e-8, 1e-7), power_w=235, ambient_c=(5, 40),
    prices=[("Ideal Vacuum (Rob's link)", 10562, "Rob, 2026-12-31; not re-read (403); a snippet shows $10,560",
             "https://www.idealvac.com/en-us/HiCube-300-NEO/pl/44-229-2077"),
            ("AJVS", 11250, "read 2027-01-01 (list $18,100)", "https://www.ajvs.com/product_info.php?products_id=41239&category_id=2025"),
            ("Marshall Scientific (Rob's link)", 11995, "Rob, 2026-12-31; not re-read (429); snippet: sale $11,995, list $17,200",
             "https://new.marshallscientific.com/Pfeiffer-HiCube-300-Neo-100-CFF-MVP-030-3-Turbo-p/2000117445.htm")])
# MVP 030-3 DC (PK T01 190) data sheet, read 2027-01-01: 1.8 m3/h, 2.5 hPa without gas ballast (3 with).
# Speed curve points read by eye from the sheet's plot (approximate): (hPa, m3/h)
MVP030_CURVE = [(2.1, 0.0), (5.0, 1.05), (10.0, 1.3), (100.0, 1.7), (1000.0, 1.8)]
MVP030_URL = "https://highvacdepot.com/wp-content/uploads/2018/10/Pfeiffer-MVP-030-3-DC-Diaphragm-Pump-Data-Sheet.pdf"

# Lock pump options: (name, L/min, ultimate mbar, price low, price high, currency note, price basis, flammable words, source)
LOCK_PUMPS = [
    ("Oil-free piston pump (Rob's first link)", None, 10.0, 1307, 1307,
     "Rob, 2026-12-31; not re-read (403). A snippet for the same site's Terra 7906-51 reads '115 V 25 L/min 12 mbar ... $2,488'",
     "not found", "https://www.laboratory-equipment.com/diaphragm-vacuum-pump.html"),
    ("Pfeiffer MVP 020-3 AC (PK T01 110 B)", 20.0, 2.0, 3380, 3995,
     "AJVS $3,995 read 2027-01-01; Marshall $3,380 (Rob; snippet, 7 to 10 weeks)",
     "MVP manual: improper use includes 'Pumping of explosive media'", "https://www.ajvs.com/pfeiffer-vacuum-mvp-020-3-ac-diaphragm-pump-7540"),
    ("Pfeiffer MVP 030-3 DC (PK T01 190)", 30.0, 2.5, None, None, "not priced alone (it is the HiCube's backing pump)",
     "manual V2 2021: improper use includes 'Pumping of explosive media' and 'Pumping vapors from combustible liquids'; "
     "install 'in a non-explosive, dry environment'", MVP030_URL),
    ("Agilent IDP-3 (G40 today)", 60.0, 0.33, 3609, 3718, "bom/bom.csv G40, fetched 2026-12-10",
     "older manual: 'absolutely forbidden to use it with potentially explosive or inflammable substances'; newer "
     "Instructions for Use: flammable gas allowed only 'at less than one quarter of the gases' published lower explosive limit (LEL)'",
     "https://cdn.digivac.com/wp-content/uploads/2020/07/Agilent-IDP-3-Dry-Scroll-vacuum-Pump-Manual.pdf"),
    ("Vacuubrand MD 4C EX (20696930), ATEX", 3.7 * 1000 / 60, 3.0, None, None, "EUR 9,110 list, read 2027-01-01 (230 V 50 Hz motor listed)",
     "pumping chamber 'II 2G Ex h IIC T3 Gb X'; surroundings 'II 2G Ex h IIB T4 Gb X' with inert purge gas, 'II 3G Ex h IIB T4 Gc X' "
     "without; 'The ATEX approval includes the interior of the pump'",
     "https://shop.vacuubrand.com/en/chemistry-diaphragm-pump-md-4c-ex-20696930.html"),
    ("KNF LABOPORT N 820 G, ATEX inside only", 20.0, 6.0, None, None, "no price shown (read 2027-01-01)",
     "'(Ex) II 2/-G IIB+H2 T3 internal atmosphere only'", "https://knf.com/en/us/solutions/laboratory-equipment/details/laboport-n-820-g"),
]
EUR_USD = (1.05, 1.15)      # assumption for converting the MD 4C EX's euro price (not a quoted rate)

P_OPEN_CHOICES = (1.0, 0.1, 0.05, 0.01)
Q_CHOICES = (0.5, 0.69, 1.0, 2.0)
# Bypass line sizes (stainless tube bores at common walls: 3/8 in. x 0.035 in., 1/2 in. x 0.035 in., 3/4 in. x 0.049 in.)
LINE_SIZES = [("3/8 in. tube (as drawn)", 0.775), ("1/2 in. tube", 1.09), ("3/4 in. tube", 1.66)]
FORELINE_L = 1.0            # L between the turbo's outlet and the diaphragm pump (estimate)


def mvp030_speed(p_hpa: float) -> float:
    """L/s on the read curve (piecewise linear in log p between the read points)."""
    pts = MVP030_CURVE
    if p_hpa <= pts[0][0]:
        return 0.0
    for (p0, s0), (p1, s1) in zip(pts, pts[1:]):
        if p_hpa <= p1:
            f = (math.log(p_hpa) - math.log(p0)) / (math.log(p1) - math.log(p0))
            return (s0 + f * (s1 - s0)) / 3.6
    return pts[-1][1] / 3.6


def foreline_on_curve(q: float) -> float:
    lo, hi = MVP030_CURVE[0][0] + 1e-6, 1000.0
    for _ in range(80):
        mid = math.sqrt(lo * hi)
        if mvp030_speed(mid) * mid < q:
            lo = mid
        else:
            hi = mid
    return hi


def part_a(res):
    q_sput = res["geometry"]["argon_sccm_upper"] * c.MBAR_L_S_PER_SCCM
    frac = {k: q_sput / v for k, v in HIPACE300["q_ar"].items()}
    fore = dict(curve=foreline_on_curve(q_sput), model=c.foreline_pressure(q_sput, 0.5, 2.5))
    fore_max_q = dict(curve=foreline_on_curve(HIPACE300["q_ar"]["TC 110"]),
                      model=c.foreline_pressure(HIPACE300["q_ar"]["TC 110"], 0.5, 2.5))
    # base pressure: outgassing of an unbaked chamber (estimate 7,000 cm2 with parts) over about 200 L/s for water
    area, s_w = 7000.0, 200.0
    base = {f"{h:g} h": [q * 3600 / (h * 3600) * area / s_w for q in c.Q1H] for h in (1, 10, 24)}
    rough = c.pump_time(c.V_SPUTTER, 0.5, 2.5, c.P_ROOM, 10.0) / 60
    return dict(q_sputter=q_sput, sccm=res["geometry"]["argon_sccm_upper"], fraction_of_rating=frac, foreline=fore,
                foreline_at_rating=fore_max_q, base=base, rough_to_10_min=rough)


def part_b():
    rows = []
    for name, lpm, pu, lo, hi, basis, flam, url in LOCK_PUMPS:
        r = dict(name=name, lpm=lpm, p_ult=pu, price=(lo, hi), basis=basis, flammable=flam, url=url)
        if lpm is None:
            r.update(t4={}, cross=None, reach4=False)
        else:
            s0 = lpm / 60.0
            r["t4"] = {f"{v:g} L": c.pump_time(v, s0, pu, c.P_ROOM, 4.0) / 60 for v in (6.0, 7.5, 13.0)}
            cross = max(4.0, 1.5 * pu)
            r["cross"] = cross
            r["t_cross"] = c.pump_time(c.V_LOCK, s0, pu, c.P_ROOM, cross) / 60
            r["reach4"] = pu < 4.0
            r["cycle"] = (c.V_LOCK * 100 / 1013.25 / 3.0 * 60 + c.pump_time(c.V_LOCK, s0, pu, 100.0, cross)) / 60
            by = c.bypass(c.V_LOCK, cross, 0.05, 1.0, c.Q1H[0], t_start=300, line=c.BYPASS_LINE)
            r["bypass_min"] = by["seconds"] / 60
            r["step3_min"] = r["t_cross"] + 3 * r["cycle"] + r["bypass_min"]
        rows.append(r)
    # crossover for the MVP 030-3: first pump-down plus bypass (q_lim 1.0, to 0.05 mbar)
    cross = []
    for px in (3.0, 4.0, 5.0, 6.0, 8.0, 10.0, 15.0, 20.0):
        t1 = c.pump_time(c.V_LOCK, 0.5, 2.5, c.P_ROOM, px) / 60
        by = c.bypass(c.V_LOCK, px, 0.05, 1.0, c.Q1H[0], t_start=300, line=c.BYPASS_LINE)
        cross.append(dict(p_cross=px, pump_min=t1, bypass_min=by["seconds"] / 60, total=t1 + by["seconds"] / 60,
                          gas=px * c.V_LOCK, orifice_mm=c.orifice_diameter_mm(1.0 / px)))
    # bypass: time to the gate-opening pressure by flow limit and stages, and the burst at the gate
    byp = []
    for q in Q_CHOICES:
        for stages in (1, 2):
            t = {f"{po:g}": c.bypass(c.V_LOCK, 4.0, po, q, c.Q1H[0], t_start=300, stages=stages,
                                      line=c.BYPASS_LINE)["seconds"] / 60
                 for po in P_OPEN_CHOICES}
            byp.append(dict(q_lim=q, stages=stages, minutes=t, s1=q / 4.0, d1=c.orifice_diameter_mm(q / 4.0),
                            d2=c.orifice_diameter_mm(q / 0.4), foreline=foreline_on_curve(q),
                            pct_rating=100 * q / HIPACE300["q_ar"]["TC 110"]))
    burst = []
    for po in P_OPEN_CHOICES:
        gas = po * c.V_LOCK
        burst.append(dict(p_open=po, gas=gas, p_eq=gas / (c.V_LOCK + c.V_SPUTTER),
                          seconds_of_rating=gas / HIPACE300["q_ar"]["TC 110"], foreline_rise=gas / FORELINE_L))
    # soft start: gas speed in the lock and at the KF40 port at the pump's speed; the valve-opening pulse
    soft = dict(v_lock_m_s=0.5e-3 / (math.pi * 0.05 ** 2), v_port_m_s=0.5e-3 / (math.pi * 0.0205 ** 2),
                pulse_mbar=0.2 * c.P_ROOM / c.V_LOCK)
    # the bypass line's size: 4 to 0.05 mbar at 1 hPa l/s, two stages, with the line in series
    lines = []
    for name, d_cm in LINE_SIZES:
        for l_cm in (40.0, 80.0, 130.0):
            t = [c.bypass(c.V_LOCK, 4.0, 0.05, 1.0, q1h, t_start=300, line=(d_cm, l_cm))["seconds"] / 60 for q1h in c.Q1H]
            lines.append(dict(name=name, bore_mm=10 * d_cm, length_m=l_cm / 100, minutes=t,
                              c_l_s={f"{pm:g}": c.line_conductance(d_cm, l_cm, pm) for pm in (2.0, 0.2, 0.025)}))
    t_free = [c.bypass(c.V_LOCK, 4.0, 0.05, 1.0, q1h, t_start=300)["seconds"] / 60 for q1h in c.Q1H]
    return dict(pumps=rows, crossover=cross, bypass=byp, burst=burst, soft=soft, lines=lines, line_free=t_free)


def part_c():
    rows = {r["id"]: r for r in csv.DictReader(open(c.ROOT / "bom" / "bom.csv"))}
    ids = ["G57", "G57a", "G50", "G50a", "G50e", "G50f", "G51"]
    out = []
    for i in ids:
        r = rows.get(i)
        if r:
            q = float(r["qty"] or 0)
            out.append(dict(id=i, item=r["item"], qty=q, low=q * float(r["unit_low_usd"] or 0), high=q * float(r["unit_high_usd"] or 0)))
    delta = (c.ROOT / "design/growth/options/bom_delta.py").read_text()
    removed = [i for i in ids if f'"{i}"' in delta]
    return dict(lines=out, removed_by_option_c=removed)


# (d) water: the gun (Lesker TORUS 3 in., TMK3) and the crystal sensor (Inficon front-load single, SB30)
GUN_LPM = 3.8           # about 1 gal/min: an older TORUS 3 (TRS3) listing (search snippet, page now 404); not confirmed for the TMK3
GUN_W = (200.0, 1000.0) # W: the highest film power in the plan (README) and the PD500X2's 1 kW output (site-requirements.md)
QCM_LPM = (0.15, 0.20)  # 'Minimum water flow 150-200 cc/min, 30 C max' (Inficon datasheet 2026 and manual 074-156O, read 2027-01-01)
HOSE_ID_M = 6.35e-3     # 1/4 in. ID hose (assumption)


def part_d():
    dt = [w / (GUN_LPM / 60.0 * 4186.0) for w in GUN_W]
    area = math.pi * (HOSE_ID_M / 2) ** 2
    hoses = []
    for k in (20.0, 200.0, 500.0, 2000.0):           # conductivity, uS/cm
        rho = 1e4 / k                                 # ohm m
        r_per_m = rho / area
        hoses.append(dict(uS_cm=k, mohm_per_m=r_per_m / 1e6, length_for_2mohm_m=2e6 / r_per_m,
                          leak_ma_600v_2m=600.0 / (r_per_m * 2.0 / 2) * 1e3))
    return dict(gun_lpm=GUN_LPM, qcm_lpm=QCM_LPM, total_lpm=(GUN_LPM + QCM_LPM[0], GUN_LPM + QCM_LPM[1]),
                gun_dt_k=dt, hoses=hoses)


def main():
    c.OUT.mkdir(exist_ok=True)
    res = c.load(c.SPUTTER_OUT / "results.json")
    A, B, C = part_a(res), part_b(), part_c()
    Dw = part_d()
    data = dict(hipace300=HIPACE300, hicube=HICUBE, a=A, b=B, c=C, d=Dw, eur_usd=EUR_USD)
    (c.OUT / "pumps.json").write_text(json.dumps(data, indent=1, default=str) + "\n")
    write_md(data)
    print(f"argon {A['q_sputter']:.2f} mbar L/s = {100 * A['fraction_of_rating']['TC 110']:.0f} % of TC 110; foreline "
          f"{A['foreline']['curve']:.1f} hPa (curve), {A['foreline']['model']:.1f} (model)")


def write_md(d):
    A, B, C, H = d["a"], d["b"], d["c"], d["hipace300"]
    f, r = c.fmt, c.rng
    M = ["# Pumps and cooling for the shared lock and the sputter chamber", "",
         "Generated by [`pumps.py`](../pumps.py). Rob's proposals (issue 119, 2026-12-31) checked against the makers' pages; "
         "agent-proposed hand estimates otherwise. Vendor values were read on 2027-01-01 unless marked \"not re-read\" (the site "
         "blocked the runner; Rob's value of 2026-12-31 is used).", "",
         "## (a) HiCube 300 Neo on the sputter chamber", "",
         f"- **The drive is the TC 110,** not the TC 400 of today's SB34 ({d['hicube']['drive']}). That sets the argon rating: "
         f"{H['q_ar']['TC 110']:g} hPa l/s with the TC 110 against {H['q_ar']['TC 400']:g} with the TC 400, and a foreline limit of "
         f"{H['fore_max_n2']['TC 110']:g} hPa (N2) against {H['fore_max_n2']['TC 400']:g} ({H['basis']}). Rob's 2 hPa l/s and 15 mbar are right.",
         f"- **Argon load:** up to {A['sccm']:.0f} sccm (2 mTorr at the turbo's full speed, sputter-module/out/results.md) is "
         f"{A['q_sputter']:.2f} hPa l/s, **{100 * A['fraction_of_rating']['TC 110']:.0f} % of the TC 110's rating.** The manual asks for "
         "sealing gas above 50 %, so at this load none is needed. The rating is stated for water cooling; no air-cooled number is "
         "published. The manual's air-cooled ambient limit (5 to 35 C) applies at the full rating, and 'by reducing the fore-vacuum "
         "pressure or gas throughput, the turbopump can be operated at higher ambient temperatures'. At about a third of the "
         "rating in a 20 to 25 C room the air-cooled HiCube has margin (agent's reading; a question for the Pfeiffer quote).",
         f"- **Foreline:** on the MVP 030-3's curve (data sheet, points read by eye) the foreline sits at about "
         f"**{A['foreline']['curve']:.1f} hPa** while sputtering ({A['foreline']['model']:.1f} hPa on the simple S0 (1 - p_ult/p) model), "
         f"against the 15 hPa limit. At the full 2 hPa l/s it would be about {A['foreline_at_rating']['curve']:.1f} hPa. Rob's 4 mbar holds.",
         f"- **Base pressure:** the station is listed at {d['hicube']['final_mbar'][0]:g} to {d['hicube']['final_mbar'][1]:g} mbar. The "
         "unbaked chamber's own water sets it in practice: about " + ", ".join(f"{r(*v)} mbar after {k}" for k, v in A["base"].items()) +
         " (7,000 cm2 of unbaked steel, 200 L/s for water; estimate). With the lock's water arriving every run, transfer.py "
         "assumes 1e-7 to 1e-6 mbar while a coated coupon waits.",
         f"- **Pump-down after a target change:** the MVP 030-3 roughs 27 L to 10 hPa in about {A['rough_to_10_min']:.1f} min while the "
         "turbo runs up; then about 10 to 20 min to 1e-5 mbar and an hour or more to 1e-6 (estimate). Vent with dry argon or "
         "nitrogen to keep water off the walls.",
         "- **Mounting:** the HiCube is a floor or shelf station, not a pump that hangs from the flange like today's turbo. Its "
         "inlet must meet the cross's bottom port (0.58 m above the floor in the sputter CAD) through a spool or bellows, and "
         "its fan needs free air: a question for the quote and the CAD.", "",
         "| Seller | Price (USD) | Basis |", "|---|---|---|"]
    for seller, price, basis, url in d["hicube"]["prices"]:
        M.append(f"| [{seller}]({url}) | {price:,} | {basis} |")
    M += ["", "Against SB34 to SB39 ($23,106 in bom/bom.csv: HiPace 300 with TC 400, OmniControl, cables, IDP-7) the HiCube saves about "
          "$11,000 to $12,500. It keeps one HiPace 300; the IDP-7 that also roughed the old load lock goes, and the new lock "
          "has its own pump.", "",
          "## (b) A small oil-free pump for the lock", "",
          f"Lock {c.V_LOCK:g} L (CONCEPT.md's estimate; the 6 L and 13 L columns show how times scale). Time from the room's "
          f"{c.P_ROOM:g} mbar to 4 mbar on the S0 (1 - p_ult/p) curve; step 3 = first pump-down, three dilution cycles to 100 mbar "
          "(filled at 3 slpm, the purifiers' maximum) and the two-stage bypass to 0.05 mbar at 1 hPa l/s (transfer.py's sequence).", "",
          "| Pump | L/min | Ultimate (mbar) | To 4 mbar, 6 / 7.5 / 13 L (min) | Step 3 (min) | Price (USD) | Flammable gas, maker's words |",
          "|---|---|---|---|---|---|---|"]
    for p in B["pumps"]:
        t4 = " / ".join(f(v) for v in p["t4"].values()) if p["t4"] else "cannot reach 4 mbar"
        if p["t4"] and not p["reach4"]:
            t4 = "cannot reach 4 mbar"
        st3 = f"{p['step3_min']:.1f}" + ("" if p.get("cross", 4) == 4 else f" (crossover {p['cross']:g} mbar)") if p.get("step3_min") else "-"
        lo, hi = p["price"]
        if lo is None:
            price = p["basis"]
        else:
            price = (f"{lo:,}" if lo == hi else f"{lo:,} to {hi:,}") + f" ({p['basis']})"
        M.append(f"| [{p['name']}]({p['url']}) | {f(p['lpm']) if p['lpm'] else 'not found'} | {p['p_ult']:g} | {t4} | {st3} | {price} | {p['flammable']} |")
    md4 = next(p for p in B["pumps"] if "MD 4C" in p["name"])
    M += ["", f"The MD 4C EX's EUR 9,110 is about ${9110 * d['eur_usd'][0]:,.0f} to ${9110 * d['eur_usd'][1]:,.0f} at 1.05 to 1.15 USD/EUR "
          "(assumed rate), before shipping and a US-voltage motor.", "",
          "- **The 10 mbar piston pump cannot reach Rob's 4 mbar** (nor can the KNF ATEX pump at 6 mbar): the bypass would have to "
          "start at 15 to 20 mbar and carry four or five times the gas, which is slower for the same turbo load (table below) "
          "and, with the coated coupon waiting in the sputter chamber, puts more of the lock's gas past it.",
          "- **Proposed (agent): keep the IDP-3 (G40) as the lock pump**, unless BYU EHS asks for a pump rated for flammable gas "
          "inside, then **the MD 4C EX**. The lock pump's time is on the tube's critical path every run: step 3 takes about 4.4 min "
          "with the IDP-3 and 4.9 with the MD 4C EX against 7.2 with an MVP 030-3, which is about three runs a day in B as drawn "
          "(transfer.md section 5). The IDP-3 is already in the BOM, and its newer instructions allow flammable gas below a "
          "quarter of the lower explosive limit, which the flush provides; its scroll tip seals shed dust on the exhaust side, so "
          "its valve closes before the lock vents. Rob's MVP 020-3 class works, a few minutes slower a run.",
          f"- **Soft start:** at {0.5 * 60:g} L/min the gas moves at about {B['soft']['v_lock_m_s'] * 100:.1f} cm/s in the lock and "
          f"{B['soft']['v_port_m_s'] * 100:.0f} cm/s at the KF40 port; opening the valve onto an evacuated 0.2 L line drops the lock by "
          f"about {B['soft']['pulse_mbar']:.0f} mbar in a fraction of a second. The small pump is its own soft start; a 2 mm orifice "
          "in parallel with the roughing valve (open first, for 10 s) removes the pulse. A flow-actuated soft-start valve "
          "(MKS 225-0040, NW40, $287, read 2027-01-01) suits a larger pump such as the IDP-3. The vent needs more care than the "
          "pump: a sintered diffuser and a slow first 10 mbar (transfer.py's 0.15 min).", "",
          "**Crossover from the lock pump to the bypass** (MVP 030-3, bypass at 1 hPa l/s, two stages, to 0.05 mbar):", "",
          "| Crossover (mbar) | Lock pump (min) | Bypass (min) | Total (min) | Gas through the bypass (mbar L) | First orifice (mm) |",
          "|---|---|---|---|---|---|"]
    for x in B["crossover"]:
        M.append(f"| {x['p_cross']:g} | {x['pump_min']:.2f} | {x['bypass_min']:.2f} | {x['total']:.2f} | {x['gas']:.0f} | {x['orifice_mm']:.1f} |")
    best = min(B["crossover"], key=lambda x: x["total"])
    four = next(x for x in B["crossover"] if x["p_cross"] == 4.0)
    M += ["", f"The total rises slowly with the crossover: {best['total']:.2f} min at {best['p_cross']:g} mbar, {four['total']:.2f} at Rob's "
          "4 mbar, and about a minute more at 8 mbar, which also sends twice the gas past the waiting coupon. 4 mbar is close to "
          "the best and keeps the pump off its ultimate pressure.", "",
          "**Bypass from 4 mbar to the gate-opening pressure** (minutes), by the flow the turbo is asked to take:", "",
          "| Flow limit (hPa l/s) | Share of the TC 110's argon rating | Stages | to 1 mbar | 0.1 | 0.05 | 0.01 | Orifices (mm) | Foreline (hPa) |",
          "|---|---|---|---|---|---|---|---|---|"]
    for x in B["bypass"]:
        t = x["minutes"]
        orf = f"{x['d1']:.1f}" + (f" then {x['d2']:.1f}" if x["stages"] == 2 else "")
        M.append(f"| {x['q_lim']:g} | {x['pct_rating']:.0f} % | {x['stages']} | {t['1']:.2f} | {t['0.1']:.2f} | {t['0.05']:.2f} | {t['0.01']:.2f} | {orf} | {x['foreline']:.1f} |")
    half2 = next(x for x in B["bypass"] if x["q_lim"] == 1 and x["stages"] == 2)
    M += ["", "Rob's 15 s would need about 8 hPa l/s at the start, four times the TC 110's argon rating. With the flow held to half "
          "the rating (no sealing gas) and a second, larger orifice opened at 0.4 mbar, the bypass takes about "
          f"{half2['minutes']['0.05']:.1f} min to 0.05 mbar through a {10 * c.BYPASS_LINE[0]:.1f} mm bore, {c.BYPASS_LINE[1] / 100:g} m line. "
          f"The foreline stays near {half2['foreline']:.0f} hPa, under a third of its limit. Below about 0.1 mbar the line, then the "
          "wall water from the freshly vented lock, set the pace.", "",
          f"**The bypass line's size** (4 mbar to 0.05 mbar at 1 hPa l/s, two stages, the line in series; argon conductance by "
          "Knudsen's formula for a long tube, common.py). The CAD draws a 3/8 in. tube about 0.7 to 0.8 m long:", "",
          "| Line | Bore (mm) | Length (m) | Conductance at 2 / 0.2 / 0.025 mbar mean (L/s) | 4 to 0.05 mbar (min) |",
          "|---|---|---|---|---|"]
    for x in B["lines"]:
        cl = " / ".join(f"{v:.2g}" for v in x["c_l_s"].values())
        M.append(f"| {x['name']} | {x['bore_mm']:.1f} | {x['length_m']:g} | {cl} | {c.rng(*x['minutes'])} |")
    M.append(f"| no line (orifices only) | - | - | - | {c.rng(*B['line_free'])} |")
    thin = next(x for x in B["lines"] if x["bore_mm"] < 8 and x["length_m"] == 0.8)
    fat = next(x for x in B["lines"] if x["bore_mm"] > 16 and x["length_m"] == 1.3)
    M += ["", f"**The bypass line should be 3/4 in., not 3/8 in.** (agent-proposed). At 0.8 m a 3/8 in. tube takes "
          f"{c.rng(*thin['minutes'])} min to reach 0.05 mbar; the 3/4 in. tube now drawn, 1.3 m long to the far multiport's "
          f"lower port, takes {c.rng(*fat['minutes'])}: the thin line would add about "
          f"{thin['minutes'][0] - fat['minutes'][0]:.0f} min to step 3 and to step 5's lock work, both before a gate opens. KF16 "
          "valves (16 mm bore) match 3/4 in. tube. transfer.py uses the 3/4 in., 1.3 m line.", "",
          "**The burst when the sputter gate opens:**", "",
          "| Lock at (mbar) | Gas (mbar L) | Lock and chamber after mixing (mbar) | Seconds of the TC 110's argon rating | Foreline rise if it all arrived at once (hPa) |",
          "|---|---|---|---|---|"]
    for x in B["burst"]:
        M.append(f"| {x['p_open']:g} | {x['gas']:.2f} | {f(x['p_eq'])} | {x['seconds_of_rating']:.2f} | {x['foreline_rise']:.2f} |")
    M += ["", "**Proposed gate-opening pressure: 0.05 mbar** (agent-proposed). The burst is then a fifth of a second of the turbo's "
          "rating and the chamber reads about 1e-2 mbar for a moment; at 1 mbar it would be nearly 4 s of the rating, the foreline "
          "would jump toward half its limit, and gas rushing through the open gate at 1 mbar can still lift loose tubes. At 4 mbar "
          "(Rob's point) the gate must not open. A pressure switch or the gauge controller's relay at 0.05 mbar is the hardwired "
          "permit (safety.md).", ""]
    # (c)
    M += ["## (c) No growth chiller", ""]
    rm = C["removed_by_option_c"]
    M += ["| Line | Item | Qty now | Parts now (USD) | In option C |", "|---|---|---|---|---|"]
    for x in C["lines"]:
        status = "removed by bom_delta.py" if x["id"] in rm else "still counted"
        money = f"${x['low']:,.0f}" if abs(x['low'] - x['high']) < 0.5 else f"${x['low']:,.0f} to ${x['high']:,.0f}"
        M.append(f"| {x['id']} | {x['item'][:70]} | {x['qty']:g} | {money} | {status} |")
    keep = [x for x in C["lines"] if x["id"] in ("G57", "G57a", "G50a", "G50e", "G50f")]
    lo, hi = sum(x["low"] for x in keep), sum(x["high"] for x in keep)
    M += ["", f"**Nothing in option C uses water.** The hot-wall tube has no cooled cell: bom_delta.py removes the coil (G50) and the "
          f"flow switch (G51), but the chiller (G57), its couplings (G57a) and the coil's fittings and hose (G50a, G50e, G50f), "
          f"${lo:,.0f} to ${hi:,.0f}, are still in option C's total. They should go to zero there (records-proposals.md). Nothing in "
          "design/growth/options/ draws a water line; the MTI furnaces are air cooled and the KF50 end seals sit outside the "
          "heated zones. If a cooled block is ever added under the sled in the lock to speed the cool-down (cycle-time.md), "
          "water comes back; lifting the carrier off the sled (transfer.md) does the same job without water.", "",
          "The sputter side loses its chiller too: SB45 (1.4 kW) was sized for the e-beam source and the water-cooled turbo. "
          "The HiCube is air cooled, so only the gun and the crystal monitor need water.", ""]
    # (d)
    W = d["d"]
    M += ["## (d) Building chilled water for the gun and the crystal monitor", "",
          f"- **The gun (TMK3):** Lesker's page and datasheet give no water numbers (read 2027-01-01). An older TORUS 3 listing gave "
          f"1.0 gal/min with the inlet no warmer than 25 C (search snippet); Lesker's linear TORUS guns ask for a 20 C inlet, at "
          f"most 25 psi, and '1 megohm of resistance between the cathode and earth ground' (read 2027-01-01). Taken here as about "
          f"{W['gun_lpm']:g} L/min, **unconfirmed** (the Lesker draft in outreach/ asks). At that flow the water warms "
          f"{W['gun_dt_k'][0]:.1f} K at 200 W and {W['gun_dt_k'][1]:.1f} K at the supply's 1 kW.",
          f"- **The crystal sensor (SB30):** 'Minimum water flow 150-200 cc/min, 30 C max'; 'monitor the flow leaving the sensor'; keep "
          "the water '5 to 10 C above the dew point in the room during a vent'; 'Coolant should not contain chlorides' (Inficon "
          "datasheet 2026 and manual 074-156O, read 2027-01-01).",
          f"- **Together about {W['total_lpm'][0]:.1f} L/min (about 1 gal/min).** The flow switch SP06 stays in the gun's hardwired "
          "chain; Telemark's page gives an 'adjustable trip point' but no range (read 2027-01-01), so its set point is checked "
          "against the gun's minimum flow when Lesker answers.",
          "- **If the gun's water is at the cathode's potential** (the usual case for a DC magnetron, and what Lesker's 1 megohm "
          "rule implies; to confirm), the water in the hoses conducts to the grounded building pipes. Hose length needed for "
          "2 megohm in each of the two hoses (1 megohm in parallel), and the current at 600 V through 2 m of each hose:", "",
          "| Water conductivity (uS/cm) | Megohm per meter of 1/4 in. hose | Hose length for 2 megohm (m) | Leakage at 600 V, 2 m hoses (mA) |",
          "|---|---|---|---|"]
    for h in W["hoses"]:
        M.append(f"| {h['uS_cm']:g} | {h['mohm_per_m']:.2g} | {h['length_for_2mohm_m']:.2g} | {h['leak_ma_600v_2m']:.2g} |")
    M += ["", "Polished process water (20 uS/cm, as some university fabs run) needs only short hoses; treated building chilled water "
          "in the thousands of uS/cm would need coils of ten meters or more, or a small water-to-water heat exchanger with its "
          "own clean loop. The water's conductivity is therefore the first question for BYU Facilities ([`../README.md`](../README.md) "
          "section 4).", ""]
    (c.OUT / "pumps.md").write_text("\n".join(M) + "\n")


if __name__ == "__main__":
    main()
