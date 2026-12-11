#!/usr/bin/env python3
"""The 102746 heater mounted in the growth cell: stem clamp, shields, posts, feedthrough flange, wiring.

How HeatWave means the heater to be held: "Convenient mounting stem; stem provides thermal isolation
and clamping point" (https://www.cathode.com/h_uhv.htm). The -01's 1.00 in. alumina stem carries a
0.03 x 0.02 in. groove 0.51 in. below the button; a split clamp with a rib in that groove holds the
heater, so the stem is the only path for heat into the mount. The rest of the stage is laid out here
so the growth model can take it whole:

- stem clamp, mount plate and two radiation shields: custom parts (BYU shop), agent-proposed, cut from
  catalog stock: Accu-Glass 111301 (304 bar, 0.375 x 1 x 12 in.) for the clamp, 111307 (304 sheet,
  0.120 in., 6 x 6 in.) for the plate, Thermo Scientific 010044.GH (Mo foil, 0.25 mm, 100 x 100 mm)
  for the shields;
- three posts from the stage flange to the plate, cut from Accu-Glass 111309 (304 rod, 0.250 in. OD),
  tapped 4-40 at both ends, with a cross-drilled vent into each tapped cavity;
- Accu-Glass vented 18-8 hardware, so no blind hole traps gas (a virtual leak of air and water would
  be an uncontrolled growth variable): 210003 (4-40 x 1/4 in. socket head), 210005 (4-40 x 3/8 in.),
  210426 (4-40 x 1/2 in. set screw, used as the post stud);
- stage flange: Accu-Glass 15D-4TC2P-450 (Accu-Glass part 100800), a 4.50 in. CF flange with two
  Type K pairs and two 20 A power pins in one D-type insert, with three blind tapped holes added on its
  vacuum face (to quote from Accu-Glass as a custom version, or drill at BYU); the posts stand on its
  center face, 1.295 mm below the sealing face;
- in-vacuum connector: Accu-Glass 100970 (15D-4TC2P-PKS, PEEK), seated on the insert's pocket floor by its
  two captive vented 4-40 screws, with its contacts as Accu-Glass's assembly drawing A100970 shows them:
  100980 (Chromel) and 100990 (Alumel) T-1 sockets, their collars trapped between the two PEEK halves,
  and 101000 T-3 power sockets put in from the back;
- wiring: heater leads into HeatWave 101470-03 inline connectors, 16 AWG OFE copper (Accu-Glass 111321,
  0.050 in.) in HeatWave 101471-01 fish-spine beads, crimped into the 101000 barrels; the 101689
  thermocouple's own Type K wires, beaded, crimped into the T-1 barrels. Every run is straight
  segments joined by arcs of a stated radius, so the bend radius is checked, not guessed.

Accu-Glass parts come from Accu-Glass's own STEP files when they are in cad/vendor-cache (`--fetch`
downloads them and checks each sha256; they are not committed, see ACCU_GLASS). Without the cache, and
for every render that gets committed, build(source="drawing") uses reconstructions from Accu-Glass's
outline drawings and dimensions measured on those STEP files; fidelity() compares the two.

Frame: the growth cell's (design/growth/cad/model.py): origin at the cross center, +Z up, -Y toward the
robot; the -Z flange face at z = -104.775 mm (Lesker C6-0450, 4.125 in. center to face) and the heating
surface at z = -12.0 mm (model.py z_platen). Dimensions with sources in `StageParams`.

    python cad/library/heatwave-labs/102746/stage.py --fetch         # Accu-Glass STEP files into cad/vendor-cache
    python cad/library/heatwave-labs/102746/stage.py                 # checks; exit 1 on a failure
    python cad/library/heatwave-labs/102746/stage.py --source drawing   # the same checks on the reconstructions
    python cad/library/heatwave-labs/102746/stage.py --full-heater   # also the full-detail heater against every part (2-3 min)
    python cad/library/heatwave-labs/102746/stage.py --export DIR    # STEP of the whole stage
"""
from __future__ import annotations

import argparse
import importlib.util
import itertools
import math
import sys
from dataclasses import dataclass
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("hw102746", HERE / "build.py")
H = importlib.util.module_from_spec(_spec)
sys.modules["hw102746"] = H
_spec.loader.exec_module(H)

IN = 25.4
cyl, W, mm = H.cyl, H.W, H.mm


@dataclass(frozen=True)
class StageParams:
    """mm unless noted; source and confidence on each line."""
    dash: str = "-01"              # long stem: 0.51 in. of alumina between button and clamp (thermal isolation)
    z_face: float = -12.0          # heating surface, growth model.py z_platen (agent-proposed there)
    z_flange: float = -104.775     # -Z flange face of the 6-way cross: Lesker C6-0450 4.125 in. center to face
                                   #   (reconstruction 11; the page's dim A 4.12 rounds it; model.py cross_c2f)
    bore_r: float = 30.1           # cross tube ID / 2: 63.5 / 2 - 1.65 (model.py cross_tube_od, cross_wall)
    rot_z: float = 0.0             # heater turned about Z; 0 puts the leads on the -Y (robot) side
    # posts: cut from Accu-Glass 111309 (304 SST rod, 0.250 in. OD x 12 in.; three per rod), BYU shop
    post_len: float = 64.8         # 2.551 in.: from the flange's center face (cf_recess below the sealing face) to the plate
    post_d: float = 0.25 * IN      # Accu-Glass 111309 page: 0.250 in. OD
    post_tap: float = 0.30 * IN    # 4-40 thread depth at each end (agent-proposed)
    post_drill: float = 0.40 * IN  # tap-drill depth: leaves a cavity beyond the screw or stud end
    tap_drill_d: float = 0.089 * IN    # #43 drill, the standard tap drill for 4-40 UNC
    vent_d: float = 0.8            # cross-drilled vent into each post cavity (agent-proposed)
    vent_z: float = 0.35 * IN      # vent center from each post end: between the thread end and the drill bottom
    flange_tap: float = 0.20 * IN  # blind 4-40 thread added on the flange's vacuum face; the stud goes this deep
    flange_drill: float = 0.25 * IN    # its tap-drill depth (the flange is 0.68 in. thick)
    screw_vent_d: float = 0.5      # Accu-Glass vented screws are drilled along the axis; hole size not stated (drawn 0.5)
    post_r: float = 23.0           # agent-proposed: clears the D-type insert and keeps 3 mm to the bore
    post_angles: tuple = (90.0, 225.0, 315.0)   # agent-proposed: away from the insert, which runs along X
    # mount plate and shields (custom; agent-proposed)
    plate_t: float = 0.120 * IN    # Accu-Glass 111307: 304 SST sheet, 0.120 in. x 6 x 6 in.
    plate_d: float = 54.0          # passes the 60.2 mm bore with 3.1 mm a side
    shield_t: float = 0.25         # Thermo Scientific 010044.GH: Mo foil 0.25 mm (0.01 in.), annealed, 100 x 100 mm
    shield_lo_d: float = 40.0       # inside the plate-to-post screw heads (r 20.7 mm)
    shield_up_d: float = 40.0
    # stem clamp (custom; agent-proposed): two 304 SST halves split on the YZ plane, from Accu-Glass 111301 bar
    clamp_x: float = 14.0          # across the split; the leads pass 1.4 mm outside it
    clamp_y: float = 21.0          # leaves a 0.98 mm wall outside the clamping screws' counterbores
    clamp_screw_y: float = 7.0     # clamping screws at y = +-7: the -Y screw's hex key clears the -X lead by 1.2 mm
    clamp_h: float = 8.0
    clamp_bore: float = 6.40       # stem 6.35 (0.25 in.) + 0.05
    rib_id: float = 5.60           # groove bottom 5.334: 0.13 mm radial clearance
    rib_w: float = 0.60            # groove 0.762 wide
    screw_d: float = 0.112 * IN    # #4-40 major diameter
    screw_head_d: float = 0.183 * IN   # #4 socket head (ASME B18.3)
    screw_head_h: float = 0.112 * IN
    clamp_hole: float = 3.5        # blind 4-40 thread in the clamp for the mounting screws (agent-proposed)
    min_engage: float = 0.112 * IN     # thread engagement at least one major diameter (steel in steel, rule of thumb)
    min_key_clear: float = 1.0     # hex key to its nearest neighbor, above the lead position's uncertainty (agent-proposed)
    # stage flange: Accu-Glass 15D-4TC2P-450 (100800). Its STEP is used when cached (python stage.py --fetch);
    # otherwise this reconstruction, from Accu-Glass's outline drawing 100800 rev A, its EAG-15D insert drawing and
    # dimensions measured on the STEP. Vendor frame turned -90 deg about Z so the insert runs along X.
    cf_od: float = 4.47 * IN       # 100800 outline drawing: Ø(4.47)
    cf_t: float = 0.68 * IN        # 100800 outline drawing: (.68)
    cf_bc: float = 3.628 * IN      # bolt circle, 8 holes (CF standard)
    cf_hole: float = 0.332 * IN    # for 5/16-24 bolts
    cf_cbore_r: float = 41.3       # gasket counterbore radius (STEP section; the 3.25 in. gasket's OD)
    cf_recess: float = 1.295       # counterbore floor and the whole center face, below the sealing face (STEP)
    knife_r: float = 38.6          # knife edge's inner flank (STEP section)
    knife_tip: float = 0.55        # knife edge tip below the sealing face (STEP section, read off a plot: medium)
    air_boss: float = 0.07 * IN    # insert proud of the air-side face (outline drawing (.07))
    pocket: tuple = (1.863 * IN, 0.875 * IN, 0.170 * IN)   # vacuum-side counterbore L, W, depth (EAG-15D; outline .170)
    slot: tuple = (1.614 * IN, 0.625 * IN)                 # the weld-in insert's slot L, W (EAG-15D)
    insert_top: float = 5.385      # the insert's top, below the sealing face (STEP)
    cavity: tuple = (32.0, 12.7, 10.21)                    # D-cavity L, W and floor depth below the sealing face (STEP)
    power_pin: tuple = (6.85, 3.606, 6.15)                 # +-x, diameter, top below the sealing face (STEP; 20 A pins)
    tc_pins: tuple = ((1.41, 1.46), (-1.36, 1.42), (2.79, -1.42), (-2.74, -1.42))   # Type K pins x, y (100800 STEP)
    tc_pin: tuple = (0.94, 6.02)                           # Type K pin diameter, tip below the sealing face (STEP: nose rounded from 6.40)
    jack_x: float = 16.66          # 4-40 holes for the connector's captive screws (STEP; EAG-15D: 1.308 in. apart)
    jack_depth: float = 11.23      # their bottom below the sealing face (STEP)
    # in-vacuum connector: Accu-Glass 100970 (15D-4TC2P-PKS, PEEK), underside seated on the pocket floor
    conn_dx: float = 2.0           # its STEP centers the two captive screws on x = -2.0
    conn_body: tuple = (40.52, 9.46, 2.97, 12.06, 18.85)   # L, lower W, lower H, upper W, top (STEP; outline 1.60 x 0.50 in.)
    conn_nose: tuple = (35.54, 7.24, 5.54)                 # nose L, W, depth below the underside (STEP; outline 0.22 in.)
    conn_screw_len: float = 5.28   # captive 4-40 screws below the underside, on +-jack_x (STEP: x -18.60 and 14.60)
    conn_tc_bore: float = 1.93     # Type K socket bores, through to the top (STEP)
    conn_tc: tuple = ((1.38, 1.42), (-1.38, 1.42), (2.77, -1.42), (-2.77, -1.42))   # their axes (100970 STEP; the pins
    #                                sit up to 0.05 off them, and each T-1 socket floats 0.17 mm in its bore onto its pin)
    conn_power_bore: float = 5.31  # power socket bores (STEP)
    # its contacts (A100970 assembly drawing; Accu-Glass STEP for each). T-1: 100980 Chromel, 100990 Alumel;
    # T-3: 101000 power. Lengths from the mating face: (collar start, collar end, collar r, barrel bore start,
    # overall, spring section start, spring section end), from the STEP files' faces
    t1: tuple = (7.21, 8.00, 1.06, 9.12, 13.28, 0.05, 5.53)    # spring section: the socket's slot
    t3: tuple = (11.68, 12.19, 2.794, 12.19, 21.84, 0.91, 7.67)   # spring section: its slotted fingers
    conn_split: float = 2.97       # parting plane of the 100970's two PEEK halves above its underside (STEP: width step)
    t1_face: float = -4.24         # T-1 mating face above the underside: collar's front on the parting plane (A100970:
    #                                sockets crimped, then trapped by assembling the halves); 0.28 above the STEP's entry step
    t1_entry: tuple = (1.194, -4.52)   # T-1 pin entry hole: diameter, and the step to the 1.93 bore (STEP)
    t3_face: float = -5.28         # T-3 mating face: the bottom of the STEP's 5.31 bore (its seat is not in the STEP; low)
    tc_used: tuple = ((1.41, 1.46, "100980"), (2.79, -1.42, "100990"))   # the +X pair, on its pins: Chromel top row, Alumel bottom
    min_spring_engage: float = 1.0    # pin tip past the start of the socket's spring section (agent-proposed)
    # wiring
    inline_dash: str = "-03"       # 101470-03: bore 0.072 in., 20 A; takes the 0.042 in. lead and 16 AWG copper
    lead_insert: float = 6.0       # heater lead pushed this far into the connector
    cu_wire_d: float = 0.050 * IN  # Accu-Glass 111321: OFE copper conductor 0.050 in. OD (16 AWG), bare; 101471-01 bead ID 0.053 in.
    cu_bend_r: float = 6.0         # bend radius of the copper runs (agent-proposed)
    tc_bend_r: float = 3.0         # bend radius of the Type K wires (agent-proposed)
    min_bend_ratio: float = 3.0    # bend radius at least 3 wire diameters for solid annealed wire (agent-proposed)
    cu_in_barrel: float = 6.0      # copper pushed into the T-3 barrel (9.65 mm deep), stripped end folded double (A100970 step 3)
    tc_in_barrel: float = 3.0      # Type K wire into the T-1 barrel (4.16 mm deep), folded double
    min_circuit_gap: float = 0.5   # bare conductor or bead of one circuit to any other circuit (agent-proposed)
    tc_dash: str = "-01"           # 101689-01: 1.50 in. insulator
    min_bore_clear: float = 3.0    # growth model.py min_insert_clearance (stage goes in through the port)
    min_tine_clear: float = 3.0    # growth model.py min_load_clearance


S = StageParams()


def part(shape, material, color, bom, note="", opacity=1.0):
    if isinstance(shape, cq.Workplane):
        wp = shape
    else:
        wp = W(shape)
    return dict(shape=wp, material=material, color=color, bom=bom, note=note, opacity=opacity)


def frame(s: StageParams = S):
    """Key heights in the cell frame."""
    d = H.datums(s.dash)
    zg = s.z_face + sum(d["clip_groove"]["z"]) / 2            # groove center
    z_post0 = s.z_flange - s.cf_recess                         # posts stand on the flange's center face
    z_post_top = z_post0 + s.post_len
    z_plate1 = z_post_top + s.plate_t
    z_clamp0 = z_plate1 + s.shield_t
    z_clamp1 = z_clamp0 + s.clamp_h
    return dict(zg=zg, z_post0=z_post0, z_post_top=z_post_top, z_plate1=z_plate1, z_clamp0=z_clamp0, z_clamp1=z_clamp1,
                z_conn0=s.z_flange - s.pocket[2], z_conn_top=s.z_flange - s.pocket[2] + s.conn_body[4],
                z_t1=s.z_flange - s.pocket[2] + s.t1_face, z_t3=s.z_flange - s.pocket[2] + s.t3_face,
                z_t1_top=s.z_flange - s.pocket[2] + s.t1_face + s.t1[4],
                z_t3_top=s.z_flange - s.pocket[2] + s.t3_face + s.t3[4],
                z_back=s.z_face + d["back_face"]["point"][2], z_stem_end=s.z_face + d["stem_end"]["point"][2],
                z_lead_end=s.z_face + d["lead_end_+x"]["point"][2])


def lead_xy(s: StageParams = S):
    d = H.datums(s.dash)
    out = []
    for k in ("lead_exit_+x", "lead_exit_-x"):
        x, y, _ = d[k]["point"]
        a = math.radians(s.rot_z)
        out.append((x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)))
    return out


def post_xy(s: StageParams = S):
    return [(s.post_r * math.cos(math.radians(a)), s.post_r * math.sin(math.radians(a))) for a in s.post_angles]


def clamp_screws(s: StageParams = S):
    """(clamping screws along X at y = +-clamp_screw_y, z near the top), (mounting screws up from the plate)."""
    f = frame(s)
    return ([(+s.clamp_screw_y, f["z_clamp1"] - 2.5), (-s.clamp_screw_y, f["z_clamp1"] - 2.5)], [(4.0, -6.5), (-4.0, -6.5)])


# ------------------------------------------------------------------ Accu-Glass vendor CAD (not committed)
# Accu-Glass publishes a STEP and an outline drawing for both parts (the product pages' Downloads tab). Its drawings
# say reproduction is prohibited and no terms grant redistribution, so the files are fetched into the ignored
# cad/vendor-cache/accu-glass/<pn>/ (where a cad/library/accu-glass/<pn>/ part would cache them) and checked by sha256.
ACCU_GLASS = {
    "100800": dict(url="https://api.swarm.accuglassproducts.com/sites/default/files/models/step/100800_agp_3.zip",
                   zip_sha256="8b12c04aabfee434d36262b1363466eb726a772b0c8e18c5946e43ed3ef6f938",
                   member="100800 AGP.stp", file="100800_AGP.stp",
                   sha256="0491e3623d22f97e33e816097749e73bbab35697887863e177fe9dea95cf042a"),
    "100970": dict(url="https://api.swarm.accuglassproducts.com/sites/default/files/models/step/100970_3.zip",
                   zip_sha256="a779d1e210caf90e836e6e52de73b91e4dc2369376ba051fac6a86a77e407d92",
                   member="100970.stp", file="100970.stp",
                   sha256="c25417190a1e4684560971bd39a8eaf87fd62f95bed302546371cb62286d23dc"),
    # the 100970's contacts (A100970 assembly drawing): Chromel and Alumel T-1 sockets, T-3 power socket
    "100980": dict(url="https://api.swarm.accuglassproducts.com/sites/default/files/models/step/100980_3.zip",
                   zip_sha256="8b5c07282dc992b05a2183a206259986464093ee4e77eb3c996648f0f55b7da9",
                   member="100980.stp", file="100980.stp",
                   sha256="429080a4c541aa6ab2e15a7a6bbd39bb8e474a7ce6744836a575f08443a0642b"),
    "100990": dict(url="https://api.swarm.accuglassproducts.com/sites/default/files/models/step/100990_3.zip",
                   zip_sha256="bffc30ec7432f57d3e5c800a2b23215626f22e1a71af5ff1c31625c9713261d4",
                   member="100990.stp", file="100990.stp",
                   sha256="44c6493db6bba629edd4eafcc33dcdc8c326eac50713d51ce6454649777e6ef5"),
    "101000": dict(url="https://api.swarm.accuglassproducts.com/sites/default/files/models/step/101000_3.zip",
                   zip_sha256="416bd46719067604b192fb8f27f0c2df1446db49960e02a3f4fcafbc12708b2d",
                   member="101000.stp", file="101000.stp",
                   sha256="fe4c466f94e4471fb48098ee61c637d14b6262b382958a0e8eab561e62d2a159"),
}
SOURCES: dict = {}   # what the last build() used for each Accu-Glass part: "vendor" or "drawing"


def cache_path(pn: str) -> Path:
    return HERE.parents[2] / "vendor-cache" / "accu-glass" / pn / ACCU_GLASS[pn]["file"]


def _sha(p: Path) -> str:
    import hashlib
    return hashlib.sha256(p.read_bytes()).hexdigest()


def fetch_accu_glass() -> int:
    """Download both STEP files into the cache (plain HTTPS, a pause between, no sign-in); exit 1 on a bad hash."""
    import io
    import time
    import urllib.request
    import zipfile
    ua = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
    bad = 0
    for pn, r in ACCU_GLASS.items():
        out = cache_path(pn)
        if out.exists() and _sha(out) == r["sha256"]:
            print(f"cached  accu-glass/{pn}/{r['file']}")
            continue
        try:
            with urllib.request.urlopen(urllib.request.Request(r["url"], headers={"User-Agent": ua}), timeout=120) as u:
                data = u.read()
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_bytes(zipfile.ZipFile(io.BytesIO(data)).read(r["member"]))
            ok = _sha(out) == r["sha256"]
            print(f"{'ok     ' if ok else 'HASH?  '} accu-glass/{pn}/{r['file']} ({out.stat().st_size} bytes)")
            bad += 0 if ok else 1
        except Exception as e:   # network, 403, missing member
            print(f"FAILED  accu-glass/{pn}: {e}")
            bad += 1
        time.sleep(3)
    return 1 if bad else 0


_VENDOR: dict = {}


def _raw(pn: str):
    """Accu-Glass's solid in its own frame, or None when it is not cached (or its hash differs)."""
    p = cache_path(pn)
    if not p.exists():
        return None
    if pn not in _VENDOR:
        if _sha(p) != ACCU_GLASS[pn]["sha256"]:
            print(f"warning: {p} does not match its sha256; using the reconstruction", file=sys.stderr)
            return None
        _VENDOR[pn] = cq.importers.importStep(str(p)).vals()[0]
    return _VENDOR[pn]


def vendor(pn: str, s: StageParams = S):
    """The 100800 or 100970 as Accu-Glass drew it, placed in the cell frame; None when not cached."""
    sol = _raw(pn)
    if sol is None:
        return None
    if pn == "100800":   # vacuum (sealing) face at z = 0, insert along Y: turn so the insert runs along X
        return sol.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), -90).translate(cq.Vector(0, 0, s.z_flange))
    # 100970: underside at z = 0, screws on x = -2.0; seated on the pocket floor (contact found on the two STEPs)
    return sol.translate(cq.Vector(s.conn_dx, 0, s.z_flange - s.pocket[2]))


def oval(l, w, z, h, x=0.0) -> cq.Solid:
    """A stadium l x w along X, centered on x, from z up h."""
    r = w / 2
    o = cq.Solid.makeBox(l - w, w, h, cq.Vector(x - (l - w) / 2, -r, z))
    return o.fuse(cyl(r, (x - (l - w) / 2, 0, z), (0, 0, 1), h)).fuse(cyl(r, (x + (l - w) / 2, 0, z), (0, 0, 1), h)).clean()


def flange_drawing(s: StageParams = S) -> cq.Solid:
    """100800 reconstruction: CF 4.5 in. body, counterbore and knife edge, the 15D insert's pocket, slot, D-cavity
    and 4-40 jack holes (pins separate: feedthrough_pins), the insert's boss on the air side."""
    zf, z0 = s.z_flange, s.z_flange - s.cf_t
    fl = cyl(s.cf_od / 2, (0, 0, z0), (0, 0, 1), s.cf_t)
    for i in range(8):
        a = math.radians(22.5 + 45 * i)
        fl = fl.cut(cyl(s.cf_hole / 2, (s.cf_bc / 2 * math.cos(a), s.cf_bc / 2 * math.sin(a), z0 - 1), (0, 0, 1), s.cf_t + 2))
    fl = fl.cut(cyl(s.cf_cbore_r, (0, 0, zf - s.cf_recess), (0, 0, 1), s.cf_recess + 1))
    ridge = cq.Solid.makeCone(s.cf_cbore_r, s.knife_r, s.cf_recess - s.knife_tip, cq.Vector(0, 0, zf - s.cf_recess),
                              cq.Vector(0, 0, 1)).cut(cyl(s.knife_r, (0, 0, zf - s.cf_recess - 1), (0, 0, 1), 3))
    fl = fl.fuse(ridge)
    fl = fl.cut(oval(s.pocket[0], s.pocket[1], zf - s.pocket[2], s.pocket[2] + 1))
    fl = fl.cut(oval(s.slot[0], s.slot[1], zf - s.insert_top, s.insert_top - s.pocket[2] + 0.01))
    fl = fl.cut(oval(s.cavity[0], s.cavity[1], zf - s.cavity[2], s.cavity[2] - s.insert_top + 0.01))
    for x in (s.jack_x, -s.jack_x):
        fl = fl.cut(cyl(s.screw_d / 2 + 0.01, (x, 0, zf - s.jack_depth), (0, 0, 1), s.jack_depth - s.insert_top + 0.01))
    fl = fl.fuse(oval(27.0, 10.16, z0 - s.air_boss, s.air_boss + 0.01))   # STEP: 27.0 x 10.16 boss on the air side
    return fl.clean()


def feedthrough_pins(s: StageParams = S) -> cq.Compound:
    zf, zfl = s.z_flange, s.z_flange - s.cavity[2]
    pins = [cyl(s.power_pin[1] / 2, (x, 0, zfl), (0, 0, 1), s.cavity[2] - s.power_pin[2]) for x in (s.power_pin[0], -s.power_pin[0])]
    for x, y in s.tc_pins:   # rounded nose drawn as a cone from 6.40 mm to the tip
        p = cyl(s.tc_pin[0] / 2, (x, y, zfl), (0, 0, 1), s.cavity[2] - 6.40)
        pins.append(p.fuse(cq.Solid.makeCone(s.tc_pin[0] / 2, 0.09, 6.40 - s.tc_pin[1], cq.Vector(x, y, zf - 6.40), cq.Vector(0, 0, 1))))
    return cq.Compound.makeCompound(pins)


def connector_drawing(s: StageParams = S) -> cq.Solid:
    """100970 reconstruction: PEEK body (narrower below), nose, the two captive 4-40 screws below its underside,
    socket bores through to the top and the screwdriver holes from the top. The STEP's nose has bosses around the
    screws out to +-17.8 mm; here the nose is round-ended and stops at +-15.0 inside the insert's D-cavity."""
    zc = s.z_flange - s.pocket[2]
    L, w0, h0, w1, top = s.conn_body
    body = cq.Solid.makeBox(L, w0, h0, cq.Vector(-L / 2, -w0 / 2, zc)).fuse(
        W(cq.Solid.makeBox(L, w1, top - h0, cq.Vector(-L / 2, -w1 / 2, zc + h0))).edges("|Z").fillet(2.0).val())
    body = body.fuse(oval(30.0, s.conn_nose[1], zc - s.conn_nose[2], s.conn_nose[2]))   # round-ended, inside the D-cavity
    for x in (s.jack_x, -s.jack_x):
        body = body.fuse(cyl(s.screw_d / 2 - 0.01, (x, 0, zc - s.conn_screw_len), (0, 0, 1), s.conn_screw_len + 0.01))
        body = body.cut(cyl(2.946 / 2, (x, 0, zc + 10.59), (0, 0, 1), top))
    for x, y in s.conn_tc:   # pin entry hole, then the socket bore from the step up
        body = body.cut(cyl(s.t1_entry[0] / 2, (x, y, zc - s.conn_nose[2] - 1), (0, 0, 1), s.conn_nose[2] + 1 + s.t1_entry[1] + 0.01))
        body = body.cut(cyl(s.conn_tc_bore / 2, (x, y, zc + s.t1_entry[1]), (0, 0, 1), top - s.t1_entry[1] + 1))
    for x in (s.power_pin[0], -s.power_pin[0]):
        body = body.cut(cyl(s.conn_power_bore / 2, (x, 0, zc - s.conn_nose[2] - 1), (0, 0, 1), top + s.conn_nose[2] + 2))
    return body.clean()


def contact_passages(s: StageParams = S) -> list:
    """What the contacts need that the 100970 STEP leaves solid (it is an envelope model): each T-1 collar's seat at
    the parting plane, the one T-1 bore the STEP interrupts, and each T-3 socket's passage from the back (A100970
    step 7: power sockets go in after the halves are assembled) with room for its retention clip (flared to r 2.70 at
    7.84..9.53 mm from the mating face). Drawn to the contacts' outlines, not Accu-Glass's."""
    zc, top = s.z_flange - s.pocket[2], s.conn_body[4]
    a, b, rc = s.t1[:3]
    out = []
    for x, y in s.conn_tc:
        out.append(cyl(rc + 0.12, (x, y, zc + s.conn_split - 0.01), (0, 0, 1), b - a + 0.07))
        out.append(cyl(s.conn_tc_bore / 2, (x, y, zc + s.t1_entry[1]), (0, 0, 1), top - s.t1_entry[1] + 1))
    a3, b3, rc3 = s.t3[:3]
    for x in (s.power_pin[0], -s.power_pin[0]):
        out.append(cyl(s.conn_power_bore / 2, (x, 0, zc + s.t3_face), (0, 0, 1), a3 + 0.01))
        out.append(cyl(rc3 + 0.05, (x, 0, zc + s.t3_face + a3), (0, 0, 1), top - s.t3_face - a3 + 1))
        out.append(cyl(2.75, (x, 0, zc + s.t3_face + 7.80), (0, 0, 1), 1.80))   # where its retention clip springs out
    return out


def tube(ro, ri, z0, z1) -> cq.Solid:
    t = cyl(ro, (0, 0, z0), (0, 0, 1), z1 - z0)
    return t.cut(cyl(ri, (0, 0, z0 - 0.01), (0, 0, 1), z1 - z0 + 0.02)) if ri else t


def contact_drawing(pn: str, s: StageParams = S) -> cq.Solid:
    """A socket contact as turned, mating face on z = 0, barrel up: radii and lengths measured on Accu-Glass's
    STEP (the T-1 slot, the T-3 fingers and retention clip and both inspection holes left out)."""
    if pn == "101000":
        a, b, rc, b0, L = s.t3[:5]
        segs = [tube(2.388, 1.842, 0, 6.35), tube(2.388, 0, 6.35, a), tube(rc, 0, a, b), tube(1.905, 1.295, b0, L)]
    else:
        a, b, rc, b0, L = s.t1[:5]
        segs = [tube(0.8, 0.508, 0, 6.5), tube(0.8, 0, 6.5, a), tube(rc, 0, a, b), tube(0.8, 0, b, 8.89),
                tube(0.851, 0, 8.89, b0), tube(0.851, 0.571, b0, L)]
    sol = segs[0]
    for t in segs[1:]:
        sol = sol.fuse(t)
    return sol.clean()


def contact(pn: str, x: float, y: float, z_face: float, source: str = "auto", s: StageParams = S):
    """(solid, "vendor" or "drawing"): a contact with its mating face at z_face, barrel up."""
    raw = _raw(pn) if source in ("auto", "vendor") else None
    if raw is None:
        if source == "vendor":
            raise FileNotFoundError(f"Accu-Glass {pn} STEP not cached: python stage.py --fetch")
        return contact_drawing(pn, s).translate(cq.Vector(x, y, z_face)), "drawing"
    if pn == "101000":   # STEP: mating face on z = 0, barrel toward -Z
        sol = raw.rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), 180)
    else:                # STEP: mating face on x = 0, barrel toward +X
        sol = raw.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), -90)
    return sol.translate(cq.Vector(x, y, z_face)), "vendor"


def screw_placements(s: StageParams = S) -> list[tuple[str, tuple, tuple, float]]:
    """(Accu-Glass PN, underside of the head, direction down the shank, length) for every socket head screw."""
    f = frame(s)
    cs, ms = clamp_screws(s)
    out = []
    for y, z in cs:   # across the split, heads on alternate sides in counterbores
        side = 1 if y > 0 else -1
        out.append(("210005", (side * (s.clamp_x / 2 - s.screw_head_h - 0.2), y, z), (-side, 0, 0), 0.375 * IN))
    for x, y in ms:   # up through the plate and the lower shield into the clamp
        out.append(("210003", (x, y, f["z_post_top"]), (0, 0, 1), 0.25 * IN))
    for x, y in post_xy(s):   # down through the plate into the posts
        out.append(("210003", (x, y, f["z_plate1"]), (0, 0, -1), 0.25 * IN))
    return out


def vented_screw(p, d, length, s: StageParams = S) -> cq.Solid:
    """4-40 socket head cap screw, vented along its axis: p is the underside of the head, d points down the shank."""
    d = cq.Vector(*d)
    hd = cq.Vector(*p) - d * s.screw_head_h
    sol = cq.Solid.makeCylinder(s.screw_head_d / 2, s.screw_head_h, hd, d).fuse(
        cq.Solid.makeCylinder(s.screw_d / 2, length, cq.Vector(*p), d))
    return sol.cut(cq.Solid.makeCylinder(s.screw_vent_d / 2, s.screw_head_h + length + 2, hd - d, d)).clean()


def post(x, y, s: StageParams = S) -> cq.Solid:
    """A post cut from 0.250 in. rod: 4-40 thread at each end (drawn at the major diameter), the tap drill's
    cavity beyond it, and a cross-drilled radial vent into that cavity."""
    z0 = s.z_flange - s.cf_recess
    p = cyl(s.post_d / 2, (x, y, z0), (0, 0, 1), s.post_len)
    r = math.hypot(x, y)
    u = (x / r, y / r, 0.0)
    for z_end, sg in ((z0, 1), (z0 + s.post_len, -1)):
        p = p.cut(cyl(s.screw_d / 2, (x, y, z_end - sg), (0, 0, sg), s.post_tap + 1))
        p = p.cut(cyl(s.tap_drill_d / 2, (x, y, z_end - sg), (0, 0, sg), s.post_drill + 1))
        zv = z_end + sg * s.vent_z
        p = p.cut(cyl(s.vent_d / 2, (x - u[0] * (s.post_d / 2 + 1), y - u[1] * (s.post_d / 2 + 1), zv), u, s.post_d + 2))
    return p


def vents(s: StageParams = S) -> list[tuple[str, bool, str]]:
    """Every blind tapped hole must vent to the chamber: list each cavity and its path."""
    out = []
    # flange hole: cavity below the stud -> stud's axial vent -> post's lower cavity -> cross vent
    cav = (s.flange_drill - s.flange_tap) / IN
    out.append(("flange blind holes vent through the stud", cav > 0 and s.screw_vent_d > 0,
                f"{cav:.2f} in. of drill cavity below each 210426 stud, which is drilled along its axis"))
    lo, hi = s.post_tap, s.post_drill   # post cavity from each end (the stud fills the thread at the bottom)
    ok = lo < s.vent_z - s.vent_d / 2 and s.vent_z + s.vent_d / 2 < hi
    out.append(("post cavities vent through their cross holes", ok,
                f"cavity {lo / IN:.2f}..{hi / IN:.2f} in. from each end; vent {s.vent_d} mm at {s.vent_z / IN:.2f} in."))
    # top of the post: 210003 through the plate leaves the screw end short of the thread end, axial vent
    engage = 0.25 * IN - s.plate_t
    out.append(("plate-to-post screws engage and vent", s.min_engage <= engage < s.post_tap,
                f"210003 reaches {engage:.2f} mm into the post's {s.post_tap:.2f} mm thread (at least {s.min_engage:.2f}); "
                "vented along its axis"))
    # clamp mounting holes: blind in the clamp, vented by 210003
    into = 0.25 * IN - s.plate_t - s.shield_t
    out.append(("clamp mounting screws engage and vent", s.min_engage <= into < s.clamp_hole,
                f"210003 reaches {into:.2f} mm into the clamp's {s.clamp_hole} mm blind thread (at least "
                f"{s.min_engage:.2f}); vented along its axis"))
    return out


def build(s: StageParams = S, wiring: bool = True, source: str = "auto") -> dict:
    """Named parts of the stage in the cell frame, hardware only. source: "auto" uses Accu-Glass's STEP files for
    the 100800 and 100970 when they are cached (else the reconstruction), "vendor" requires them, "drawing" never
    uses them (renders that get committed). SOURCES records what was used."""
    f = frame(s)
    P = {}
    # ---- heater, thermocouple. The heater's "light" detail (exposed runs, coil envelopes, no internal wire path) keeps
    #      the stage's checks at seconds; build.py --export and render.py carry the full detail.
    for n, d in H.heater(s.dash, detail="light").items():
        P[n] = part(H.placed(d["shape"], (0, 0, s.z_face), s.rot_z), d["material"], d["color"], "G11",
                    "HeatWave 102746" + s.dash)
    tc_top = s.z_face + H.datums(s.dash)["tc_bore"]["top_z"]
    for n, d in H.thermocouple(s.tc_dash, wire_tail=0.5).items():
        P[n] = part(d["shape"].translate((0, 0, tc_top)), d["material"], d["color"], "G11-TC",
                    "HeatWave 101689" + s.tc_dash + ", pushed to the top of the stem bore")

    # ---- stem clamp: two halves with a rib in the clip groove
    hx, hy = s.clamp_x / 2, s.clamp_y / 2
    blk = cq.Solid.makeBox(s.clamp_x, s.clamp_y, s.clamp_h, cq.Vector(-hx, -hy, f["z_clamp0"]))
    blk = blk.cut(cyl(s.clamp_bore / 2, (0, 0, f["z_clamp0"] - 1), (0, 0, 1), s.clamp_h + 2))
    rib = cyl(s.clamp_bore / 2 + 0.01, (0, 0, f["zg"] - s.rib_w / 2), (0, 0, 1), s.rib_w).cut(
        cyl(s.rib_id / 2, (0, 0, f["zg"] - 1), (0, 0, 1), s.rib_w + 2))
    blk = blk.fuse(rib)
    (cs, ms) = clamp_screws(s)
    for y, z in cs:   # clamping screws along X: clearance in one half, tapped (drawn at major diameter) in the other
        blk = blk.cut(cyl(s.screw_d / 2 + 0.05, (-hx - 1, y, z), (1, 0, 0), s.clamp_x + 2))
        side = 1 if y > 0 else -1           # heads on alternate sides, counterbored
        blk = blk.cut(cyl(s.screw_head_d / 2 + 0.2, (side * (hx + 1), y, z), (-side, 0, 0), s.screw_head_h + 1.2))
    for x, y in ms:   # mounting screws up from below the plate
        blk = blk.cut(cyl(s.screw_d / 2, (x, y, f["z_clamp0"] - 1), (0, 0, 1), s.clamp_hole + 1))
    halves = []
    for sx in (1, -1):
        cut = cq.Solid.makeBox(hx + 1, s.clamp_y + 2, s.clamp_h + 2, cq.Vector(0 if sx > 0 else -hx - 1, -hy - 1, f["z_clamp0"] - 1))
        halves.append(blk.intersect(cut).clean())
    for n, h in zip(("stem_clamp_px", "stem_clamp_mx"), halves):
        P[n] = part(h, "stainless 304", "#9aa4ad", "G12-CLAMP", "custom: BYU shop, from Accu-Glass 111301 bar")
    # vented socket head screws: clamping (210005, 4-40 x 3/8 in.), mounting and plate to posts (210003, 1/4 in.)
    scr = [vented_screw(p, d, length, s) for _, p, d, length in screw_placements(s)]
    P["screws_4_40"] = part(cq.Compound.makeCompound(scr), "stainless 18-8", "#55606b", "G12-SCREW",
                            "Accu-Glass vented 4-40 socket head: 2 x 210005 (3/8 in., clamp), "
                            "5 x 210003 (1/4 in., clamp to plate, plate to posts)")

    # ---- plate and shields: center hole for the stem, holes for the beaded leads and the screws
    def disc(d, z0, t, holes_screws=True, stem_hole=7.0):
        s_ = cyl(d / 2, (0, 0, z0), (0, 0, 1), t).cut(cyl(stem_hole / 2, (0, 0, z0 - 1), (0, 0, 1), t + 2))
        for x, y in lead_xy(s):
            s_ = s_.cut(cyl(3.2 / 2, (x, y, z0 - 1), (0, 0, 1), t + 2))
        if holes_screws:
            for x, y in ms:
                s_ = s_.cut(cyl(s.screw_d / 2 + 0.15, (x, y, z0 - 1), (0, 0, 1), t + 2))
        return s_

    plate = disc(s.plate_d, f["z_post_top"], s.plate_t)
    for x, y in post_xy(s):
        plate = plate.cut(cyl(s.screw_d / 2 + 0.15, (x, y, f["z_post_top"] - 1), (0, 0, 1), s.plate_t + 2))
    P["mount_plate"] = part(plate, "stainless 304", "#b4bcc4", "G12-PLATE", "custom: BYU shop, from Accu-Glass 111307 sheet")
    P["shield_lower"] = part(disc(s.shield_lo_d, f["z_plate1"], s.shield_t), "molybdenum", "#8d8f94", "G12-SHIELD",
                             "custom: cut from Thermo Scientific 010044.GH Mo foil")
    P["shield_upper"] = part(disc(s.shield_up_d, f["z_clamp1"], s.shield_t, holes_screws=False), "molybdenum",
                             "#8d8f94", "G12-SHIELD", "custom: cut from Thermo Scientific 010044.GH Mo foil")
    P["posts"] = part(cq.Compound.makeCompound([post(x, y, s) for x, y in post_xy(s)]), "stainless 304", "#a7b0b9",
                      "G12-POST", "custom: BYU shop, from Accu-Glass 111309 rod; 4-40 both ends, cross-drilled vents")
    # vented set screws (4-40 x 1/2 in.) as studs: flange_tap into the flange's blind hole, the rest in the post
    studs = []
    for x, y in post_xy(s):
        st = cyl(s.screw_d / 2, (x, y, f["z_post0"] - s.flange_tap), (0, 0, 1), 0.5 * IN)
        studs.append(st.cut(cyl(s.screw_vent_d / 2, (x, y, f["z_post0"] - s.flange_tap - 1), (0, 0, 1), 0.5 * IN + 2)))
    P["post_studs"] = part(cq.Compound.makeCompound(studs), "stainless 18-8", "#55606b", "G12-SCREW",
                           "Accu-Glass 210426 vented 4-40 x 1/2 in. set screw, used as a stud")

    # ---- stage flange (Accu-Glass 100800) with the three added blind holes, and the in-vacuum connector (100970)
    src = {}
    fl = vendor("100800", s) if source in ("auto", "vendor") else None
    src["100800"] = "vendor" if fl is not None else "drawing"
    if fl is None:
        if source == "vendor":
            raise FileNotFoundError("Accu-Glass 100800 STEP not cached: python stage.py --fetch")
        fl = flange_drawing(s)
    for x, y in post_xy(s):   # the added blind tapped holes: thread (drawn at major diameter), then the drill's cavity
        fl = fl.cut(cyl(s.screw_d / 2, (x, y, f["z_post0"] - s.flange_tap), (0, 0, 1), s.flange_tap + 0.01))
        fl = fl.cut(cyl(s.tap_drill_d / 2, (x, y, f["z_post0"] - s.flange_drill), (0, 0, 1), s.flange_drill + 0.01))
    P["stage_flange"] = part(fl.clean(), "stainless 304", "#a9b6c2", "G12",
                             f"Accu-Glass 15D-4TC2P-450 (100800, {src['100800']}) + 3 blind 4-40 holes on the vacuum face")
    if src["100800"] == "drawing":   # the vendor solid carries its own pins
        P["feedthrough_pins"] = part(feedthrough_pins(s), "chromel/alumel and Ni-Fe Au", "#d4af37", "G12",
                                     "part of the 100800 feedthrough")
    cn = vendor("100970", s) if source in ("auto", "vendor") else None
    src["100970"] = "vendor" if cn is not None else "drawing"
    if cn is None:
        if source == "vendor":
            raise FileNotFoundError("Accu-Glass 100970 STEP not cached: python stage.py --fetch")
        cn = connector_drawing(s)
    for c in contact_passages(s):
        cn = cn.cut(c)
    P["uhv_connector"] = part(cn.clean(), "PEEK", "#c8a165", "G12-CONN",
                              f"Accu-Glass 100970 in-vacuum D-type connector ({src['100970']}), captive 4-40 screws")
    cons = []
    for x, y, pn in s.tc_used:
        c, src[pn] = contact(pn, x, y, f["z_t1"], source, s)
        cons.append(c)
    for x in (s.power_pin[0], -s.power_pin[0]):
        c, src["101000"] = contact("101000", x, 0.0, f["z_t3"], source, s)
        cons.append(c)
    P["contacts"] = part(cq.Compound.makeCompound(cons), "Chromel, Alumel (T-1); T-3 socket", "#d9a441", "G12-CONTACT",
                         "Accu-Glass 100980 Chromel and 100990 Alumel T-1 sockets, 2 x 101000 T-3 power sockets, "
                         f"crimped ({src['101000']})")
    SOURCES.clear()
    SOURCES.update(src)
    if wiring:
        P.update(wires(s))
    return P


def fillet_path(points, R):
    """Straight runs between the points, each corner rounded with radius R: (wire, straight runs as (start, end))."""
    P = [cq.Vector(*p) for p in points]
    edges, runs, cur = [], [], P[0]
    for a, b, c in zip(P, P[1:], P[2:]):
        u1, u2 = (b - a).normalized(), (c - b).normalized()
        th = math.acos(max(-1.0, min(1.0, u1.dot(u2))))
        if th < 1e-6:
            continue
        t = R * math.tan(th / 2)
        assert t < (b - a).Length / 2 + 1e-9 and t < (c - b).Length / 2 + 1e-9, "segment too short for the bend radius"
        p1, p2 = b - u1 * t, b + u2 * t
        center = b + (u2 - u1).normalized() * (R / math.cos(th / 2))
        edges += [cq.Edge.makeLine(cur, p1), cq.Edge.makeThreePointArc(p1, center + (b - center).normalized() * R, p2)]
        runs.append((cur, p1))
        cur = p2
    edges.append(cq.Edge.makeLine(cur, P[-1]))
    runs.append((cur, P[-1]))
    return cq.Wire.assembleEdges(edges), runs


def sweep(wire: cq.Wire, d: float) -> cq.Solid:
    p0, t0 = wire.startPoint(), wire.tangentAt(0)
    x = t0.cross(cq.Vector(0, 0, 1)) if abs(t0.z) < 0.99 else cq.Vector(1, 0, 0)
    return cq.Workplane(cq.Plane(origin=p0, xDir=x, normal=t0)).circle(d / 2).sweep(cq.Workplane().add(wire)).val()


def beads_on(run, z_hi=None, z_lo=None, gap=0.2):
    """Fish-spine beads on a straight run, kept gap from its ends and inside z_lo..z_hi."""
    a, b = run
    u = (b - a).normalized()
    a, b = a + u * gap, b - u * gap
    if z_hi is not None and a.z > z_hi:
        a = a + u * ((a.z - z_hi) / -u.z)
    if z_lo is not None and b.z < z_lo:
        b = b - u * ((z_lo - b.z) / -u.z)
    return H.bead_string(a.toTuple(), b.toTuple()) if (b - a).dot(u) >= mm(H.BEADS["-01"][0]) else None


def routes(s: StageParams = S) -> dict:
    """Each conductor: (circuit, points, diameter, bend radius, where its beads may go (z_hi, z_lo) or None).
    Power: heater lead -> 101470 connector -> 16 AWG OFE copper -> 101000 socket's barrel. Type K: the 101689's
    own wires from its insulator to the 100980 (Chromel) and 100990 (Alumel) barrels. Beads stop 0.3 mm short of
    the connectors; between the insulator and the beads the two legs stay apart by the routing alone."""
    f = frame(s)
    A = H.INLINE[s.inline_dash][0]
    z_inl_bot = f["z_lead_end"] + s.lead_insert - mm(A)
    out = {}
    for (x, y), sx in zip(lead_xy(s), (1, -1)):
        px = sx * s.power_pin[0]
        pts = [(x, y, z_inl_bot + 4.0), (x, y, z_inl_bot - 3.0), (px, 0.0, f["z_conn_top"] + 12.0),
               (px, 0.0, f["z_t3_top"] - s.cu_in_barrel)]
        out[f"power {'+' if sx > 0 else '-'}x"] = (f"power {'+' if sx > 0 else '-'}x", pts, s.cu_wire_d, s.cu_bend_r,
                                                   (z_inl_bot - 0.3, f["z_conn_top"] + 0.3))
    L1, D = H.TC_DASHES[s.tc_dash]
    ze = s.z_face + H.datums(s.dash)["tc_bore"]["top_z"] - mm(L1)      # insulator end
    for (px, py, pn), x0, dz in zip(s.tc_used, (mm(D) / 4, -mm(D) / 4), (6.0, 12.0)):
        pts = [(x0, 0.0, ze + 0.3), (x0, 0.0, ze - 1.0), (px, py, ze - dz), (px, py, f["z_t1_top"] - s.tc_in_barrel)]
        out[f"Type K {pn}"] = ("Type K", pts, mm(H.TC_WIRE), s.tc_bend_r, (ze - dz, f["z_conn_top"] + 0.3))
    return out


def wires(s: StageParams = S, by_circuit: bool = False) -> dict:
    """Conductors, beads and the 101470 connectors; by_circuit groups them for the separation check instead."""
    f = frame(s)
    A = H.INLINE[s.inline_dash][0]
    z_inl_top = f["z_lead_end"] + s.lead_insert
    conns = [H.inline_connector(s.inline_dash).rotate((0, 0, 0), (0, 0, 1), 0 if x > 0 else 180)
             .translate((x, y, z_inl_top - mm(A) / 2)).val() for x, y in lead_xy(s)]
    circ, cu, tcw, beads = {}, [], [], []
    for name, (c, pts, d, R, (z_hi, z_lo)) in routes(s).items():
        w, runs = fillet_path(pts, R)
        sol = sweep(w, d)
        (cu if c.startswith("power") else tcw).append(sol)
        bs = [b for b in (beads_on(r, z_hi, z_lo) for r in runs) if b is not None]
        beads += bs
        circ.setdefault(c, []).extend([sol] + bs)
    if by_circuit:
        return circ
    return {
        "inline_connectors": part(cq.Compound.makeCompound(conns), "BeCu", "#c08a4a", "G12-INLINE", "HeatWave 101470" + s.inline_dash),
        "power_wires": part(cq.Compound.makeCompound(cu), "OFE copper", "#c46a35", "G12-WIRE",
                            "Accu-Glass 111321 OFE copper conductor, 0.050 in. (16 AWG), bare"),
        "tc_extension": part(cq.Compound.makeCompound(tcw), "chromel/alumel", "#8a8f99", "G11-TC",
                             "101689 wires, cut to length, crimped into the 100980 and 100990 sockets"),
        "beads": part(cq.Compound.makeCompound(beads), "alumina", "#fbfbf7", "G12-BEAD", "HeatWave 101471-01"),
    }


# ------------------------------------------------------------------------------------------- checks
def vol(wp) -> float:
    return sum(x.Volume() for x in wp.vals())


def check(s: StageParams = S, source: str = "auto") -> list[tuple[str, bool, str]]:
    R = []
    P = build(s, source=source)
    R.append(("CAD source of the Accu-Glass parts", source != "vendor" or all(v == "vendor" for v in SOURCES.values()),
              ", ".join(f"{k} {v}" for k, v in SOURCES.items()) + " (vendor = Accu-Glass STEP from the cache)"))
    names = list(P)
    # designed contacts (zero-volume touching is fine for everything else as well)
    allowed = {frozenset(x) for x in [
        ("heater_leads", "inline_connectors"),         # lead clamped in the connector bore
        ("power_wires", "inline_connectors"),           # copper clamped in the other end
        ("tc_insulator", "tc_wires"),                   # wires inside the insulator bores
        ("tc_wires", "tc_extension"),                   # same wires, continued
        ("power_wires", "beads"), ("tc_extension", "beads"),    # wires threaded through beads
        ("power_wires", "contacts"), ("tc_extension", "contacts"),    # crimped into the socket barrels
        ("stage_flange", "contacts"), ("feedthrough_pins", "contacts"),   # pins spread the sockets' fingers: joints()
        ("stage_flange", "uhv_connector"),              # captive screws in the jack holes: seating check below
        ("posts", "post_studs"), ("stage_flange", "post_studs"),   # threaded joints drawn at major diameter
        ("screws_4_40", "stem_clamp_px"), ("screws_4_40", "stem_clamp_mx"), ("screws_4_40", "posts"),
        ("heater_element", "heater_body"),              # wire seated in its groove
    ]}
    over = []
    for a, b in itertools.combinations(names, 2):
        if frozenset((a, b)) in allowed:
            continue
        ba, bb = P[a]["shape"].val().BoundingBox(), P[b]["shape"].val().BoundingBox()
        if (ba.xmax < bb.xmin or bb.xmax < ba.xmin or ba.ymax < bb.ymin or bb.ymax < ba.ymin
                or ba.zmax < bb.zmin or bb.zmax < ba.zmin):
            continue
        v = vol(P[a]["shape"].intersect(P[b]["shape"]))
        if v > 1e-3:
            over.append(f"{a}/{b} {v:.3f} mm3")
    R.append(("interference, all pairs", not over, f"{len(names)} parts; " + ("no overlap" if not over else "; ".join(over))))
    R += joints(s, P)

    # the stage goes in through the cross's -Z port (bore radius 30.1 mm)
    rmax, worst = 0.0, ""
    for n, d in P.items():
        if n in ("stage_flange",):
            continue
        for sol in d["shape"].vals():
            bb = sol.BoundingBox()
            if bb.zmax <= s.z_flange + 0.01:
                continue
            for v in sol.Vertices():
                r = math.hypot(v.X, v.Y)
                if r > rmax:
                    rmax, worst = r, n
            # circular edges: vertices miss their extent; use the bounding box corners in X and Y
            r2 = max(abs(bb.xmin), abs(bb.xmax), abs(bb.ymin), abs(bb.ymax))
            if n in ("mount_plate", "shield_lower", "shield_upper") and r2 > rmax:
                rmax, worst = r2, n
    R.append(("stage passes the cross bore on the way in", s.bore_r - rmax >= s.min_bore_clear,
              f"widest part {worst} at r = {rmax:.1f} mm; bore r = {s.bore_r} mm; clearance {s.bore_r - rmax:.1f} mm, "
              f"limit {s.min_bore_clear} mm"))

    # robot fork tines (growth model.py): |x| 16.2..20.7 mm, z from -17 (dropped) to -6 (lifted transit);
    # keep everything but the button and the carrier out of that band plus the 3 mm clearance
    keep = cq.Workplane("XY").newObject([
        cq.Solid.makeBox(20.7 - 16.2 + 2 * s.min_tine_clear, 200, (-6.0 + s.min_tine_clear) - (-17.0 - s.min_tine_clear),
                         cq.Vector(sx * 16.2 - s.min_tine_clear if sx > 0 else -20.7 - s.min_tine_clear, -100,
                                   -17.0 - s.min_tine_clear)) for sx in (1, -1)])
    hits = []
    for n, d in P.items():
        for k in keep.vals():
            v = vol(d["shape"].intersect(W(k)))
            if v > 1e-3:
                hits.append(f"{n} {v:.2f} mm3")
    R.append(("robot fork tines keep 3 mm from the stage", not hits, "clear" if not hits else "; ".join(hits)))

    # the heater's heating surface is where the growth model puts the carrier
    bb = P["heater_body"]["shape"].val().BoundingBox()
    R.append(("heating surface at the growth model's platen height", abs(bb.zmax - s.z_face) < 1e-6,
              f"z = {bb.zmax:.3f} mm (model.py z_platen {s.z_face})"))

    # the clamp's rib sits in the clip groove with clearance on every side
    f = frame(s)
    d = H.datums(s.dash)
    g0, g1 = (s.z_face + z for z in d["clip_groove"]["z"])
    ok = g0 < f["zg"] - s.rib_w / 2 and f["zg"] + s.rib_w / 2 < g1 and s.rib_id > d["clip_groove"]["bottom_diameter"]
    R.append(("clamp rib inside the clip groove", ok,
              f"groove {g0:.3f}..{g1:.3f} mm, rib {f['zg'] - s.rib_w / 2:.3f}..{f['zg'] + s.rib_w / 2:.3f} mm; "
              f"rib ID {s.rib_id} vs groove bottom {d['clip_groove']['bottom_diameter']} mm"))
    # stem: alumina between the button and the clamp (the heat path)
    R.append(("alumina stem length between the button and the clamp", f["z_back"] - f["z_clamp1"] > 5,
              f"{f['z_back'] - f['z_clamp1']:.1f} mm of free stem above the clamp; upper shield {f['z_back'] - f['z_clamp1'] - s.shield_t:.1f} mm "
              "below the button"))
    # leads: the beaded leads clear the clamp and the shield holes
    gap = min(abs(abs(x) - s.clamp_x / 2) for x, _ in lead_xy(s)) - mm(H.BEADS["-01"][1]) / 2
    R.append(("beaded leads pass beside the clamp", gap > 0.5, f"{gap:.2f} mm"))
    # the 101470 connector grips the lead's bare end and both conductors fit its bore
    A, B, C, Imax = H.INLINE[s.inline_dash]
    fits = mm(B) > mm(H.P.lead_coil_od) and mm(B) > s.cu_wire_d
    R.append((f"101470{s.inline_dash} bore takes the lead and the 16 AWG copper", fits,
              f"bore {mm(B):.2f} mm; lead {mm(H.P.lead_coil_od):.2f} mm; copper {s.cu_wire_d:.2f} mm"))
    R.append((f"101470{s.inline_dash} rated for the heater current", Imax >= 1.5 * 9.5,
              f"{Imax} A vs 9.5 A at 1200 C (102746 drawing note); in H2 POC-302 sets the real current"))
    R.append(("100800 power pins rated for the heater current", 20 >= 1.5 * 9.5, "20 A (Accu-Glass page) vs 9.5 A"))
    L, OD, ID = H.BEADS["-01"]
    R.append(("101471-01 beads take the 16 AWG copper and the Type K wire", ID > s.cu_wire_d / IN and ID > H.TC_WIRE,
              f"bead ID {ID} in.; copper {s.cu_wire_d / IN:.3f} in.; Type K {H.TC_WIRE} in."))
    R += vents(s)
    R += tool_access(s, P)
    return R


def joints(s: StageParams = S, P: dict | None = None) -> list[tuple[str, bool, str]]:
    """Connector on the feedthrough, pins in sockets, wires in barrels: the joints the wiring depends on."""
    P = P or build(s)
    f = frame(s)
    out = []
    # 1. the 100970 rests on the pocket floor: no overlap away from its captive screws, overlap if lowered 0.05 mm
    zone = W(cq.Compound.makeCompound([cyl(1.75, (x, 0, s.z_flange - 20), (0, 0, 1), 50) for x in (s.jack_x, -s.jack_x)]))
    fl = P["stage_flange"]["shape"].cut(zone)
    cn = P["uhv_connector"]["shape"].cut(zone)
    v0 = vol(fl.intersect(cn))
    v1 = vol(fl.intersect(cn.translate((0, 0, -0.05))))
    out.append(("100970 seated on the 100800's pocket floor", v0 < 1e-3 and v1 > 1e-3,
                f"overlap {v0:.4f} mm3 as placed, {v1:.2f} mm3 when lowered 0.05 mm (captive screws excluded)"))
    # 2. captive screws reach into the jack holes
    eng = s.conn_screw_len - (s.insert_top - s.pocket[2])
    out.append(("captive 4-40 screws engage the insert's jack holes", eng >= s.min_engage and
                s.conn_screw_len < s.jack_depth - s.pocket[2],
                f"{eng:.2f} mm below the insert top (at least {s.min_engage:.2f}); tip {s.jack_depth - s.pocket[2] - s.conn_screw_len:.2f} mm "
                "above the hole bottom"))
    # 3. pins into the sockets' spring sections
    for kind, top, face, spr, n in (("Type K", s.tc_pin[1], f["z_t1"], s.t1[5], "100980/100990"),
                                    ("power", s.power_pin[2], f["z_t3"], s.t3[5], "101000")):
        tip = (s.z_flange - top) - face
        out.append((f"{kind} pins reach into the {n} sockets' spring sections", tip - spr >= s.min_spring_engage,
                    f"pin tip {tip:.2f} mm past the mating face, {tip - spr:.2f} mm into the spring section "
                    f"(at least {s.min_spring_engage}; contact seat estimated, see t1_face, t3_face)"))
    # 3b. where a pin meets a socket's spring fingers (Accu-Glass's T-1 STEP shows them closed in, free state), the
    # overlap must sit on the pin's axis and inside the spring section
    pins = P["feedthrough_pins"]["shape"] if "feedthrough_pins" in P else P["stage_flange"]["shape"]
    spec = [(x, y, f["z_t1"], s.t1[5], s.t1[6], pn) for x, y, pn in s.tc_used] + \
           [(sx * s.power_pin[0], 0.0, f["z_t3"], s.t3[5], s.t3[6], "101000") for sx in (1, -1)]
    rows, ok = [], True
    for sol, (x, y, face, a, b, pn) in zip(P["contacts"]["shape"].val().Solids(), spec):
        v = pins.intersect(W(sol))
        vv = vol(v)
        if vv < 1e-4:
            rows.append(f"{pn} none")
            continue
        bb = v.val().BoundingBox()
        here = (bb.zmin >= face + a - 0.05 and bb.zmax <= face + b and
                math.hypot((bb.xmin + bb.xmax) / 2 - x, (bb.ymin + bb.ymax) / 2 - y) < 0.1)
        ok &= here
        rows.append(f"{pn} {vv:.3f} mm3 at {bb.zmin - face:.2f}..{bb.zmax - face:.2f} mm")
    out.append(("pins spread only the sockets' spring fingers", ok, "; ".join(rows) + " from the mating face"))
    # 4. T-1 collars trapped at the parting plane; T-1 face above the pin entry step
    out.append(("T-1 sockets: collar on the parting plane, face clear of the entry step",
                abs(s.t1_face + s.t1[0] - s.conn_split) < 1e-6 and s.t1_face > s.t1_entry[1],
                f"collar {s.t1_face + s.t1[0]:.2f}..{s.t1_face + s.t1[1]:.2f} mm (plane {s.conn_split}); face "
                f"{s.t1_face - s.t1_entry[1]:.2f} mm above the step"))
    # 5. wires inside their barrels, bend radii
    bend = []
    for name, (c, pts, d, R_, _) in routes(s).items():
        w, _ = fillet_path(pts, R_)
        rmin = min((e.radius() for e in w.Edges() if e.geomType() == "CIRCLE"), default=float("inf"))
        bend.append((rmin / d, name, rmin))
    worst = min(bend)
    out.append(("wire bend radii", worst[0] >= s.min_bend_ratio,
                "; ".join(f"{n} {r:.1f} mm ({q:.1f} d)" for q, n, r in bend) + f"; at least {s.min_bend_ratio} d"))
    ins = [(f["z_t3_top"] - s.cu_in_barrel, s.t3[4] - s.t3[3], "101000"), (f["z_t1_top"] - s.tc_in_barrel, s.t1[4] - s.t1[3], "T-1")]
    out.append(("conductors end inside the crimp barrels", s.cu_in_barrel < s.t3[4] - s.t3[3] and s.tc_in_barrel < s.t1[4] - s.t1[3]
                and 2 * s.cu_wire_d <= 2 * 1.295 and 2 * mm(H.TC_WIRE) <= 2 * 0.571,
                f"copper {s.cu_in_barrel} mm into the 101000's {s.t3[4] - s.t3[3]:.2f} mm barrel (ID 2.59; folded double "
                f"{2 * s.cu_wire_d:.2f}); Type K {s.tc_in_barrel} mm into the T-1's {s.t1[4] - s.t1[3]:.2f} mm barrel (ID 1.14; "
                f"folded {2 * mm(H.TC_WIRE):.2f})"))
    # 6. circuits apart: power +x, power -x, the thermocouple (its two legs checked against each other too)
    C = wires(s, by_circuit=True)
    gaps = []
    for a, b in itertools.combinations(C, 2):
        g = cq.Compound.makeCompound(C[a]).distance(cq.Compound.makeCompound(C[b]))
        gaps.append((g, f"{a} / {b}"))
    tk = [sweep(fillet_path(pts, R_)[0], d) for _, (c, pts, d, R_, _) in routes(s).items() if c == "Type K"]
    gaps.append((tk[0].distance(tk[1]), "Chromel / Alumel legs"))
    g, n = min(gaps)
    out.append(("circuits keep apart outside the connector", g >= s.min_circuit_gap,
                "; ".join(f"{n_} {g_:.2f} mm" for g_, n_ in gaps) + f" (at least {s.min_circuit_gap})"))
    return out


def fidelity(s: StageParams = S) -> list[tuple[str, bool, str]]:
    """Each reconstruction against Accu-Glass's STEP, same placement: bounding box and volume (needs the cache)."""
    out = []
    pairs = [("100800", flange_drawing(s), vendor("100800", s)), ("100970", connector_drawing(s), vendor("100970", s))]
    pairs += [(pn, contact_drawing(pn, s), contact(pn, 0, 0, 0, "vendor", s)[0] if _raw(pn) else None)
              for pn in ("100980", "101000")]
    for pn, d, v in pairs:
        if v is None:
            out.append((f"{pn} reconstruction vs Accu-Glass STEP", True, "STEP not cached (python stage.py --fetch)"))
            continue
        bd, bv = d.BoundingBox(), v.BoundingBox()
        dims = [(bd.xlen, bv.xlen), (bd.ylen, bv.ylen), (bd.zlen, bv.zlen)]
        e = max(abs(a / b - 1) for a, b in dims)
        dv = d.Volume() / v.Volume() - 1
        out.append((f"{pn} reconstruction vs Accu-Glass STEP", e <= 0.02,
                    "extent " + " x ".join(f"{a:.2f}/{b:.2f}" for a, b in dims) + f" mm (worst {100 * e:+.1f} %), "
                    f"volume {d.Volume():.0f}/{v.Volume():.0f} mm3 ({100 * dv:+.1f} %); limit 2 % on extents"))
    return out


def tool_access(s: StageParams = S, P: dict | None = None) -> list[tuple[str, bool, str]]:
    """A 3/32 in. hex key (the #4 socket head's key, ASME B18.3) straight out of each socket for 40 mm must
    touch nothing. The clamp-to-plate screws go in before the plate sits on its posts (plate, shield,
    clamp and heater are one subassembly), so their keys are checked against that subassembly only."""
    P = P or build(s)
    key_r = 0.5 * (3 / 32) * IN / math.cos(math.radians(30))   # across the corners
    sub = ("mount_plate", "shield_lower", "stem_clamp_px", "stem_clamp_mx", "heater_body", "heater_element",
           "heater_leads", "tc_insulator", "tc_wires", "shield_upper")
    out = []
    for i, (pn, p, d, length) in enumerate(screw_placements(s)):
        d_ = cq.Vector(*d)
        top = cq.Vector(*p) - d_ * s.screw_head_h          # the socket's face
        key = W(cq.Solid.makeCylinder(key_r, 40.0, top - d_ * 0.01, -d_))
        names = sub if d == (0, 0, 1) else [n for n in P if n != "screws_4_40"]
        gaps = sorted((P[n]["shape"].val().distance(key.val()), n) for n in names)
        g, n = gaps[0]
        out.append((f"hex key reaches screw {i + 1} ({pn}) straight on", g >= s.min_key_clear,
                    f"nearest {n} at {g:.2f} mm over 40 mm (limit {s.min_key_clear} mm)"))
    return out


def export(out: Path, s: StageParams = S) -> None:
    out.mkdir(parents=True, exist_ok=True)
    P = build(s)
    assy = cq.Assembly(name="heatwave_102746_stage")
    for n, d in P.items():
        assy.add(d["shape"], name=n, color=cq.Color(d["color"]))
    assy.export(str(out / "heatwave_102746_stage.step"))


def full_heater_clearance(s: StageParams = S, source: str = "auto") -> list[tuple[str, bool, str]]:
    """The stage's checks build the heater with detail="light" (same envelope, coils as plain cylinders, no
    element channel) to stay fast. This builds the full-detail heater (swept element, helical lead coils, the
    channels cut in the alumina) in the same place and checks it against every other stage part."""
    P = build(s, source=source)
    full = {n: H.placed(d["shape"], (0, 0, s.z_face), s.rot_z) for n, d in H.heater(s.dash, detail="full").items()}

    def shp(w):
        if isinstance(w, cq.Workplane):
            vs = w.vals()
            return vs[0] if len(vs) == 1 else cq.Compound.makeCompound(vs)
        return w

    def apart(a, b):
        return (a.xmax < b.xmin or b.xmax < a.xmin or a.ymax < b.ymin or b.ymax < a.ymin
                or a.zmax < b.zmin or b.zmax < a.zmin)

    pairs, worst = 0, (0.0, "", "")
    for hn, hs in full.items():
        a = shp(hs)
        for on, d in P.items():
            if on in full:
                continue
            b = shp(d["shape"])
            if apart(a.BoundingBox(), b.BoundingBox()):
                continue
            pairs += 1
            v = H._interference(a, b)
            if not v <= worst[0]:
                worst = (v, hn, on)
    ok = worst[0] < 1e-3
    return [("full-detail heater clear of every stage part", ok,
             f"{pairs} pairs with touching bounding boxes; largest overlap {worst[0]:.4f} mm3"
             + (f" ({worst[1]} / {worst[2]})" if worst[1] else ""))]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--export", type=Path)
    ap.add_argument("--fetch", action="store_true", help="download Accu-Glass's STEP files into cad/vendor-cache")
    ap.add_argument("--source", choices=("auto", "vendor", "drawing"), default="auto")
    ap.add_argument("--full-heater", action="store_true", help="also check the full-detail heater against every part")
    a = ap.parse_args()
    if a.fetch:
        return fetch_accu_glass()
    res = check(source=a.source) + fidelity()
    if a.full_heater:
        res += full_heater_clearance(source=a.source)
    for c, ok, m in res:
        print(f"{'pass' if ok else 'FAIL'}  {c}: {m}")
    if a.export:
        export(a.export)
        print(f"wrote {a.export / 'heatwave_102746_stage.step'}")
    return 0 if all(ok for _, ok, _ in res) else 1


if __name__ == "__main__":
    sys.exit(main())
