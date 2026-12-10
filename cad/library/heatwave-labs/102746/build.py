#!/usr/bin/env python3
"""HeatWave Labs 102746: 1.0 in. 1200 C O2/UHV button heater, reconstructed from HeatWave's drawings.

HeatWave publishes no CAD for this heater, so this is a reconstruction (source rank 2 of the fidelity
rules) from HeatWave's dimensioned drawing 102746 rev A1 (https://www.cathode.com/pdf/102746a1.pdf), the
101275 rev K family table that lists 102746-01 and -02 (https://www.cathode.com/pdf/101275K.pdf), and
HeatWave's product photo on https://www.cathode.com/h_uhv.htm for what the drawing does not show (rank
3). Every number below carries its source and a confidence; `part.yaml` repeats them with the datums.
HeatWave's drawings say they may not be reproduced, so none is committed: cite them by URL.

    python cad/library/heatwave-labs/102746/build.py               # self-check, exit 1 on a failure
    python cad/library/heatwave-labs/102746/build.py --export DIR  # also a STEP of each dash (--stl adds STL)

Part frame (mm): origin at the center of the heating surface (the top of the alumina rim, where a
carrier or sample rests), +Z out of the heating surface, the stem along -Z, the two power leads on
the -Y side, the exposed element runs parallel to Y. A subsystem model places the part with
`placed(shape, origin, ...)`: the growth cell puts the heating surface at z = -12 mm (README 4.2).

Also here, because they are what this heater plugs into: HeatWave's 101689 Type K thermocouple
(drawing 101689 rev A, https://www.cathode.com/pdf/101689a.pdf), which slides into the stem's bore,
and HeatWave's 101470 inline power connection and 101471 fish-spine bead (accessories page 7.1.1,
https://www.cathode.com/pdf/7.1.1.pdf). The stage that holds the heater in the cell, the feedthrough
flange and the wiring are in `stage.py`.
"""
from __future__ import annotations

import argparse
import math
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

import cadquery as cq

IN = 25.4  # mm per inch; HeatWave dimensions its drawings in inches


@dataclass(frozen=True)
class Dash:
    """The three dimensions that differ between the dash numbers (102746 rev A1, Table A)."""
    body_t: float      # "A": button thickness, in.
    stem_len: float    # "L": stem length below the button, in.
    groove_to_end: float  # "B": far edge of the clip groove to the end of the stem, in.


# 102746 rev A1 Table A; the 101275 rev K table agrees: dash -40 = 102746-01 (B .30, C 1.30 = .30 + 1.00)
# and dash -41 = 102746-02 (B .32, C .72 = .32 + .40).
DASHES = {"-01": Dash(0.30, 1.00, 0.46), "-02": Dash(0.32, 0.40, 0.06)}


@dataclass(frozen=True)
class Params:
    """Inches, as HeatWave dimensions them. Source and confidence on every line (high = dimensioned on
    the drawing; medium = measured off the drawing's views, which are drawn to scale 2:1; low = read
    from a photo or proposed by the agent)."""
    od: float = 1.00             # drawing "Ø1.00"; 101275 table "A" 1.00 (high)
    rim_id: float = 0.84         # measured: face view, element field is 0.839 of the OD; not dimensioned (medium)
    recess_depth: float = 0.040  # photo: the rim stands proud of the element field; not on the drawing (low)
    n_runs: int = 14             # counted: face view, 14 element runs (high: counted)
    run_pitch: float = 0.060     # measured: face view, 0.0598 between runs (medium)
    wire_d: float = 0.020        # drawing "Ø.020 Pt/Rh Wire" (high)
    run_groove_w: float = 0.026  # photo: each run lies in a groove; width = wire + clearance (low)
    run_groove_d: float = 0.015  # photo: groove depth so the wire sits 0.005 in. proud of the floor (low)
    stem_d: float = 0.25         # drawing "Ø.25"; 101275 table "D" .250 (high)
    clip_groove_w: float = 0.03  # drawing ".03" (high)
    clip_groove_d: float = 0.02  # drawing ".02", radial; groove bottom 0.21 in. measured (high)
    tc_bore_d: float = 0.11      # drawing "Ø.11 Thru" (high)
    tc_bore_top: float = 0.080   # agent-proposed: bore stops 0.08 in. under the heating surface (HeatWave's
                                 #   101491 assembly brings its thermocouple to 0.05 in.); not on the drawing (low)
    lead_len: float = 1.25       # drawing "1.25", from the back of the button to the lead end (high)
    lead_x: float = 0.38         # measured: face view, element ends dive at x = +-0.380 and +-0.378 (medium)
    lead_y: float = -0.152       # measured: face view 0.152 and side view 0.153 to the same side (medium)
    lead_core_d: float = 0.020   # measured: side view 0.018; taken as the 0.020 element wire (medium)
    lead_coil_od: float = 0.042  # measured: side view, coil-wrapped lead 0.042 (medium)
    lead_bare_end: float = 0.075  # measured: side view, the wrap stops 0.074-0.076 short of the core end (medium)
    lead_hole_d: float = 0.030   # measured: face view, wire-end holes about 0.025-0.03 (low)


P = Params()


def W(shape) -> cq.Workplane:
    return cq.Workplane("XY").newObject([shape])


def cyl(r: float, p0, d, h: float) -> cq.Solid:
    return cq.Solid.makeCylinder(r, h, cq.Vector(*p0), cq.Vector(*d))


def mm(x: float) -> float:
    return x * IN


# ----------------------------------------------------------------------------------------------- heater
def body(dash: str = "-01", p: Params = P) -> cq.Solid:
    """Alumina button and stem in one piece ("All Alumina Construction"), with the element field, the run
    grooves, the wire-end holes, the clip groove and the thermocouple bore."""
    d = DASHES[dash]
    t, L = mm(d.body_t), mm(d.stem_len)
    R = mm(p.od) / 2
    s = cyl(R, (0, 0, -t), (0, 0, 1), t)
    s = s.fuse(cyl(mm(p.stem_d) / 2, (0, 0, -t - L), (0, 0, 1), L + 0.01))
    # element field: recessed inside the rim
    rec = mm(p.recess_depth)
    s = s.cut(cyl(mm(p.rim_id) / 2, (0, 0, -rec), (0, 0, 1), rec + 1))
    # one groove per run, parallel to Y, across the field
    gw, gd = mm(p.run_groove_w), mm(p.run_groove_d)
    for x in run_x(p):
        half = math.sqrt((mm(p.rim_id) / 2) ** 2 - x ** 2)
        g = cq.Solid.makeBox(gw, 2 * half, gd + 0.5, cq.Vector(x - gw / 2, -half, -rec - gd))
        s = s.cut(g)
    # the element's two ends dive through the button to the leads
    for sx in (1, -1):
        s = s.cut(cyl(mm(p.lead_hole_d) / 2, (sx * mm(p.lead_x), mm(p.lead_y), -t - 1), (0, 0, 1), t + 1 - rec + 0.01))
    # clip groove on the stem: width .03, depth .02, its far edge "B" from the stem end
    z_end = -t - L
    z0 = z_end + mm(d.groove_to_end)
    ring = cyl(mm(p.stem_d) / 2 + 1, (0, 0, z0), (0, 0, 1), mm(p.clip_groove_w))
    ring = ring.cut(cyl(mm(p.stem_d) / 2 - mm(p.clip_groove_d), (0, 0, z0 - 1), (0, 0, 1), mm(p.clip_groove_w) + 2))
    s = s.cut(ring)
    # thermocouple bore, open at the stem end
    s = s.cut(cyl(mm(p.tc_bore_d) / 2, (0, 0, z_end - 1), (0, 0, 1), (-mm(p.tc_bore_top)) - z_end + 1))
    return s.clean()


def run_x(p: Params = P) -> list[float]:
    """x of each element run: 14 runs at 0.060 in. pitch, symmetric about the axis (half a pitch off it)."""
    n = p.n_runs
    return [mm((i - (n - 1) / 2) * p.run_pitch) for i in range(n)]


def element(dash: str = "-01", p: Params = P) -> cq.Shape:
    """The exposed Pt/Rh runs in their grooves (wire centers half a wire above the groove floor). The
    turns between runs pass inside the alumina and are not drawn."""
    rec, gd, r = mm(p.recess_depth), mm(p.run_groove_d), mm(p.wire_d) / 2
    zc = -rec - gd + r
    sols = []
    for x in run_x(p):
        half = math.sqrt((mm(p.rim_id) / 2 - 0.05) ** 2 - x ** 2)
        sols.append(cyl(r, (x, -half, zc), (0, 1, 0), 2 * half))
    return cq.Compound.makeCompound(sols)


def leads(dash: str = "-01", p: Params = P) -> cq.Shape:
    """Two power leads: a straight core wrapped with a wire coil (drawn as its envelope), bare at the end."""
    t = mm(DASHES[dash].body_t)
    L, Lc = mm(p.lead_len), mm(p.lead_len - p.lead_bare_end)
    sols = []
    for sx in (1, -1):
        x, y = sx * mm(p.lead_x), mm(p.lead_y)
        core = cyl(mm(p.lead_core_d) / 2, (x, y, -t - L), (0, 0, 1), L + 0.5)
        coil = cyl(mm(p.lead_coil_od) / 2, (x, y, -t - Lc), (0, 0, 1), Lc)
        sols.append(core.fuse(coil).clean())
    return cq.Compound.makeCompound(sols)


def heater(dash: str = "-01", p: Params = P) -> dict:
    """Named parts of the heater, each with material and color, in the part frame."""
    return {
        "heater_body": dict(shape=W(body(dash, p)), material="alumina", color="#f2efe6"),
        "heater_element": dict(shape=W(element(dash, p)), material="Pt/Rh", color="#c9c3b6"),
        "heater_leads": dict(shape=W(leads(dash, p)), material="Pt/Rh (assumed)", color="#b9b2a4"),
    }


def heater_solid(dash: str = "-01", p: Params = P) -> cq.Workplane:
    """One solid for checks and simple assemblies: body + element + leads."""
    s = body(dash, p).fuse(element(dash, p)).fuse(leads(dash, p))
    return W(s.clean())


def datums(dash: str = "-01", p: Params = P) -> dict:
    """Named mating datums in the part frame (mm). Points are [x, y, z]; directions are unit vectors."""
    d = DASHES[dash]
    t, L = mm(d.body_t), mm(d.stem_len)
    z_end = -t - L
    zg0 = z_end + mm(d.groove_to_end)
    return {
        "heating_surface": dict(point=[0, 0, 0], normal=[0, 0, 1],
                                note="top of the alumina rim; a carrier or sample rests here"),
        "element_field": dict(point=[0, 0, round(-mm(p.recess_depth), 3)], normal=[0, 0, 1],
                              diameter=round(mm(p.rim_id), 3), note="floor of the recess holding the exposed runs"),
        "button_od": dict(diameter=round(mm(p.od), 3), z=[round(-t, 3), 0]),
        "back_face": dict(point=[0, 0, round(-t, 3)], normal=[0, 0, -1]),
        "stem_axis": dict(point=[0, 0, 0], direction=[0, 0, -1], diameter=round(mm(p.stem_d), 3)),
        "stem_end": dict(point=[0, 0, round(z_end, 3)], normal=[0, 0, -1]),
        "clip_groove": dict(z=[round(zg0, 3), round(zg0 + mm(p.clip_groove_w), 3)],
                            bottom_diameter=round(mm(p.stem_d - 2 * p.clip_groove_d), 3),
                            note="mounting point: the stage clamps the stem here"),
        "tc_bore": dict(entry=[0, 0, round(z_end, 3)], direction=[0, 0, 1], diameter=round(mm(p.tc_bore_d), 3),
                        top_z=round(-mm(p.tc_bore_top), 3)),
        "lead_exit_+x": dict(point=[round(mm(p.lead_x), 3), round(mm(p.lead_y), 3), round(-t, 3)], direction=[0, 0, -1]),
        "lead_exit_-x": dict(point=[round(-mm(p.lead_x), 3), round(mm(p.lead_y), 3), round(-t, 3)], direction=[0, 0, -1]),
        "lead_end_+x": dict(point=[round(mm(p.lead_x), 3), round(mm(p.lead_y), 3), round(-t - mm(p.lead_len), 3)]),
        "lead_end_-x": dict(point=[round(-mm(p.lead_x), 3), round(mm(p.lead_y), 3), round(-t - mm(p.lead_len), 3)]),
    }


def build(source: str = "auto", dash: str = "-01"):
    """The parts library's API (cad/library/libcad.py): (Workplane, source used). HeatWave publishes no
    CAD for this heater, so the reconstruction is the only source and "vendor" raises."""
    if source == "vendor":
        raise FileNotFoundError("HeatWave publishes no CAD for the 102746; build.py's reconstruction is the source")
    if source not in ("auto", "drawing"):
        raise ValueError(source)
    return heater_solid(dash), "drawing"


def _libcad_datums(dash: str = "-01") -> dict:
    """datums() in the library's DATUMS form: 'point' becomes 'origin', lists become tuples."""
    out = {}
    for k, v in datums(dash).items():
        out[k] = {("origin" if kk == "point" else kk): (tuple(vv) if isinstance(vv, list) else vv) for kk, vv in v.items()}
    return out


def placed(shape: cq.Workplane, origin=(0.0, 0.0, 0.0), rot_z_deg: float = 0.0) -> cq.Workplane:
    """Put a part-frame shape into a subsystem frame: rotate about +Z, then move the heating surface's
    center to `origin`. The growth cell uses origin (0, 0, -12) and no rotation (leads toward the front, -Y)."""
    s = shape.rotate((0, 0, 0), (0, 0, 1), rot_z_deg) if rot_z_deg else shape
    return s.translate(cq.Vector(*origin))


DATUMS = _libcad_datums("-01")   # the library's form, for the default dash; datums(dash) for either


# ------------------------------------------------------------------------------- thermocouple 101689
# Drawing 101689 rev A, Table A: insulator "L1" in., outside diameter "D" in., insulator part, wire.
TC_DASHES = {"-01": (1.50, 0.094), "-02": (6.00, 0.094), "-03": (0.50, 0.094), "-04": (0.75, 0.125), "-06": (2.60, 0.094)}
TC_BORE = 0.025     # double-bore insulator ADB-094025: two 0.025 in. bores (part code on the drawing; medium)
TC_WIRE = 0.020     # TC-NONE-K24X60-STR: Type K, 24 AWG (0.0201 in.) bare wire, 60 in. (code read as AWG; medium)


def thermocouple(dash: str = "-01", wire_tail: float = 20.0) -> dict:
    """101689: Type K, junction potted at the insulator tip (flush or 0.015 +- 0.010 in. below it). Part
    frame: tip at the origin, insulator along -Z. `wire_tail` mm of the two wires drawn past the insulator."""
    L1, D = TC_DASHES[dash]
    ins = cyl(mm(D) / 2, (0, 0, -mm(L1)), (0, 0, 1), mm(L1))
    off = mm(D) / 4
    for sx in (1, -1):
        ins = ins.cut(cyl(mm(TC_BORE) / 2, (sx * off, 0, -mm(L1) - 1), (0, 0, 1), mm(L1) - mm(0.015) + 1))
    wires = []
    for sx in (1, -1):
        wires.append(cyl(mm(TC_WIRE) / 2, (sx * off, 0, -mm(L1) - wire_tail), (0, 0, 1), wire_tail + mm(L1) - mm(0.015)))
    return {
        "tc_insulator": dict(shape=W(ins.clean()), material="alumina", color="#ffffff"),
        "tc_wires": dict(shape=W(cq.Compound.makeCompound(wires)), material="chromel/alumel", color="#8a8f99"),
    }


# ----------------------------------------------------------------- 101470 inline power connection
# Accessories page 7.1.1 table: "A" length, "B" bore, "C" outside diameter (in.), maximum current (A).
INLINE = {"-01": (0.50, 0.041, 0.125, 10), "-02": (0.50, 0.058, 0.188, 15), "-03": (0.50, 0.072, 0.188, 20),
          "-04": (0.56, 0.120, 0.250, 25), "-05": (0.63, 0.134, 0.250, 30), "-06": (1.00, 0.260, 0.500, 100)}


def inline_connector(dash: str = "-03") -> cq.Workplane:
    """BeCu sleeve with a through bore and two slotted screws (drawn as their heads). Part frame: axis on
    Z, centered at the origin, screws on +X. Screw size and spacing read from the sketch (low)."""
    A, B, C, _ = INLINE[dash]
    s = cyl(mm(C) / 2, (0, 0, -mm(A) / 2), (0, 0, 1), mm(A)).cut(cyl(mm(B) / 2, (0, 0, -mm(A)), (0, 0, 1), 2 * mm(A)))
    head_d = 0.55 * mm(C) + 0.6
    for zs in (-0.25, 0.25):
        z = zs * mm(A)
        s = s.fuse(cyl(head_d / 2, (mm(C) / 2 - 0.2, 0, z), (1, 0, 0), 0.9))
    return W(s.clean())


# ------------------------------------------------------------------------- 101471 fish-spine bead
BEADS = {"-01": (0.110, 0.100, 0.053), "-02": (0.170, 0.156, 0.068), "-03": (0.185, 0.183, 0.087),
         "-07": (0.125, 0.125, 0.056)}   # page 7.1.1: "L", OD, ID in inches


def bead_string(p0, p1, dash: str = "-01") -> cq.Shape:
    """Fish-spine beads (95 % alumina, 450 C) strung from p0 to p1, drawn as the beads' envelope with
    one ring per bead so they read as beads."""
    Lb, OD, ID = (mm(v) for v in BEADS[dash])
    v = cq.Vector(*p1) - cq.Vector(*p0)
    n = max(1, int(v.Length // Lb))
    u = v.normalized()
    sols = []
    for i in range(n):
        a = cq.Vector(*p0) + u * (i * Lb)
        b = cyl(OD / 2, a.toTuple(), u.toTuple(), Lb * 0.92)
        sols.append(b.cut(cyl(ID / 2, (a - u).toTuple(), u.toTuple(), Lb + 2)))
    return cq.Compound.makeCompound(sols)


# ------------------------------------------------------------------------------------ self-check
def check(p: Params = P) -> list[tuple[str, bool, str]]:
    """Fidelity and sanity checks: every dimension HeatWave puts on its drawings, measured on the model,
    against the drawing (limit 2 %, the fidelity rule for mating and envelope dimensions), plus the
    datums in part.yaml against the code."""
    R = []
    for dash, d in DASHES.items():
        b = body(dash, p)
        bb = b.BoundingBox()
        t, L = mm(d.body_t), mm(d.stem_len)
        meas = {
            "button OD (drawing 1.00)": (bb.xlen, mm(p.od)),
            "button + stem length (101275 'C')": (bb.zlen, t + L),
        }
        # stem OD and groove read off the solid with sections
        sec = b.intersect(cq.Solid.makeBox(20, 20, 0.05, cq.Vector(-10, -10, -t - 2)))
        meas["stem OD (drawing .25)"] = (sec.BoundingBox().xlen, mm(p.stem_d))
        zg = -t - L + mm(d.groove_to_end) + mm(p.clip_groove_w) / 2
        sec = b.intersect(cq.Solid.makeBox(20, 20, 0.05, cq.Vector(-10, -10, zg)))
        meas["clip groove bottom (drawing .25 - 2 x .02)"] = (sec.BoundingBox().xlen, mm(p.stem_d - 2 * p.clip_groove_d))
        sec = b.intersect(cq.Solid.makeBox(20, 20, 0.05, cq.Vector(-10, -10, -t - L + 0.5)))
        hole = math.sqrt(max(0.0, (math.pi * (mm(p.stem_d) / 2) ** 2 - sec.Volume() / 0.05) / math.pi)) * 2
        meas["thermocouple bore (drawing .11)"] = (hole, mm(p.tc_bore_d))
        lb = leads(dash, p).BoundingBox()
        meas["lead length below the button (drawing 1.25)"] = (-t - lb.zmin, mm(p.lead_len))
        for k, (m_, ref) in meas.items():
            err = abs(m_ - ref) / ref * 100
            R.append((f"{dash} {k}", err <= 2.0, f"model {m_:.3f} mm, drawing {ref:.3f} mm, {err:.2f} %"))
        v = b.Volume()
        R.append((f"{dash} body volume is positive and one solid", v > 0 and len(W(b).solids().vals()) == 1,
                  f"{v / 1000:.3f} cm3, alumina 3.9 g/cm3 -> {v / 1000 * 3.9:.1f} g"))
        # the element sits below the heating surface, so a flat carrier touches only the rim
        e = element(dash, p).BoundingBox()
        R.append((f"{dash} element below the heating surface", e.zmax < 0, f"top of the runs {e.zmax:.3f} mm"))
        # nothing between the element runs and the carrier: element inside the rim
        R.append((f"{dash} element inside the rim", e.xlen < mm(p.rim_id), f"{e.xlen:.2f} mm across vs rim ID {mm(p.rim_id):.2f} mm"))
    # 14 runs at 0.060 pitch fit the field (the outermost run has a chord)
    xr = max(abs(x) for x in run_x(p)) + mm(p.run_groove_w) / 2
    R.append(("element runs fit the field", xr < mm(p.rim_id) / 2, f"outer groove edge {xr:.2f} mm, field radius {mm(p.rim_id) / 2:.2f} mm"))
    # the thermocouple fits the bore
    gap = (mm(p.tc_bore_d) - mm(TC_DASHES['-01'][1])) / 2
    R.append(("101689 insulator fits the 0.11 in. bore", gap > 0, f"radial gap {gap:.3f} mm"))
    # datums in part.yaml match the code
    R += check_yaml(p)
    return R


def check_yaml(p: Params = P) -> list[tuple[str, bool, str]]:
    import yaml
    f = Path(__file__).with_name("part.yaml")
    if not f.exists():
        return [("part.yaml present", False, "missing")]
    y = yaml.safe_load(f.read_text())
    R = []
    for dash in DASHES:
        want = datums(dash, p)
        got = (y.get("datums") or {}).get(dash) or {}
        bad = []
        for k, v in want.items():
            g = got.get(k)
            if g is None:
                bad.append(f"{k} missing")
                continue
            for kk, vv in v.items():
                if kk == "note":
                    continue
                if g.get(kk) != vv:
                    bad.append(f"{k}.{kk}: yaml {g.get(kk)} vs code {vv}")
        R.append((f"part.yaml datums match the code ({dash})", not bad, "match" if not bad else "; ".join(bad[:4])))
    return R


def export(out: Path, stl: bool = False) -> None:
    """STEP of each dash number (body, element, leads as named solids); STL of the merged solid with stl=True."""
    out.mkdir(parents=True, exist_ok=True)
    for dash in DASHES:
        assy = cq.Assembly(name=f"heatwave_102746{dash}")
        for n, d in heater(dash).items():
            assy.add(d["shape"], name=n, color=cq.Color(d["color"]))
        assy.export(str(out / f"heatwave_102746{dash}.step"))
        if stl:
            cq.exporters.export(heater_solid(dash), str(out / f"heatwave_102746{dash}.stl"), tolerance=0.02,
                                angularTolerance=0.1)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--export", type=Path, help="write a STEP of each dash number here")
    ap.add_argument("--stl", action="store_true", help="with --export, also write an STL of each dash number")
    ap.add_argument("--datums", action="store_true", help="print the datums as YAML (to paste into part.yaml)")
    a = ap.parse_args()
    if a.datums:
        import yaml
        print(yaml.safe_dump({"datums": {k: datums(k) for k in DASHES}}, sort_keys=False, default_flow_style=None))
        return 0
    res = check()
    for c, ok, m in res:
        print(f"{'pass' if ok else 'FAIL'}  {c}: {m}")
    if a.export:
        export(a.export, stl=a.stl)
        print(f"wrote STEP{' and STL' if a.stl else ''} to {a.export}")
    return 0 if all(ok for _, ok, _ in res) else 1


if __name__ == "__main__":
    sys.exit(main())
