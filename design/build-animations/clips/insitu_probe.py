#!/usr/bin/env python3
"""In-situ probe: the quartz sheath with its sample cup, reeds and shields, the pushrod, the KF tee that houses
the load cell, the bellows feedthrough and the DRV225 drive (PR 70, ping B).

The mechanical module has no written assembly instructions yet (design/mechanical/dfx-review.md section 5:
"they come before the first build"). This order follows that review's insertion paths:
  - the sheath, spider and spool slide into the tube from the downstream end, together with the end cap;
  - the pushrod goes into the sheath from the cold end;
  - the electrical feedthrough goes straight onto the tee's branch with a KF40 clamp;
  - the shaft-to-load-cell joint is made without turning the bellows shaft (a clamp hub, two screws).
The hub, lug and cell screws are drawn driven along +y in the model (design/mechanical/cad/model.py), that is
from the tee's branch, so the clip fits the force train through the branch before the feedthrough closes it.
Reactor tube, furnace and end cap are the mechanical model's placeholders for the growth cell (overview
question 17). Custom pieces: spider (M29), sheath (M30, glass shop), heat shield, substrate post and reed
clamp (M31), reeds (M40), cell hub, cell plate, push pad and probe frame (XM1).

    xvfb-run -a -s "-screen 0 1920x1080x24" python design/build-animations/clips/insitu_probe.py [--quick]
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import engine as E  # noqa: E402

M = "mechanical"


def blanks_row(c, names, y, z, rods=(), gap=25.0, a=2.0, color="#cfd4d9"):
    """Lay the parts out in a row along x at (y, z) with a stock blank around each; return (blanks, layout)."""
    out, lay, x = [], {}, 0.0
    for n in names:
        b = np.array(c.items[n].mesh.bounds)
        w = b[1] - b[0]
        off = np.array([x + w / 2 - (b[0] + b[1]) / 2, y - (b[2] + b[3]) / 2, z - b[4]])
        lay[n] = off
        if n in rods:
            r = max(b[3] - b[2], b[5] - b[4]) / 2 + a
            nm = c.rod(f"stock_{n}", (b[0] - a, (b[2] + b[3]) / 2, (b[4] + b[5]) / 2), (1, 0, 0), r, w + 2 * a,
                       color=color)
        else:
            nm = c.box(f"stock_{n}", (b[0] - a, b[1] + a, b[2] - a, b[3] + a, b[4] - a, b[5] + a), color=color)
        lay[nm] = off
        out.append(nm)
        x += w + gap
    return out, lay


def main(quick: bool) -> dict:
    c = E.Clip("insitu-probe", "In-situ probe: sheath, pushrod, load cell and drive", quick=quick)
    c.load(M)
    reactor = c.parts(M, ["reactor_tube", "reactor_furnace"])
    cap = c.part(M, "reactor_end_cap")
    hot = c.parts(M, ["probe_sheath", "probe_substrate_post", "substrate_insitu", "reed_clamp", "reed_active",
                      "reed_reference", "probe_heat_shield", "probe_spider"])
    c.parts(M, ["probe_pushrod", "probe_tip", "probe_thermocouple", "probe_overload_cartridge",
                "probe_reducer_reactor", "probe_kf_tee", "probe_reducer_bellows", "probe_bellows",
                "probe_reducer_branch", "probe_feedthrough", "probe_vac_cable", "probe_air_cable",
                "probe_cell_hub", "probe_cell_plate", "probe_load_cell", "probe_push_pad", "probe_return_spring",
                "probe_frame", "probe_stage", "probe_tc_jack", "probe_tc_leads"])
    scr = {n: c.part(M, n) for n in ["screw_cell_insitu", "screw_hub_1", "screw_hub_2", "screw_lug_1",
                                      "screw_lug_2", "screw_collar", "screw_drv_1", "screw_drv_2"]}
    kf = {}
    for j in range(1, 7):
        kf[f"ring{j}"] = c.add(f"kf_ring{j}", E.mesh_of(c.data[M][f"kf_ring_j{j}"]["solids"]
                                                        + c.data[M][f"kf_oring_j{j}"]["solids"]),
                               c.data[M][f"kf_ring_j{j}"]["color"])
        kf[f"clamp{j}"] = c.part(M, f"kf_clamp_j{j}", f"kf_clamp{j}")
    c.ground = set()

    def drive(screws, title, line1, line2="Snug; no torque given", **kw):
        c.fasten(screws, [], c.screw_dir(screws[0]), title, line1, line2, star=False, thread=8.0, each=0.5,
                 **kw)

    def clamp(j, title, line1, line2="Wing nut hand tight", **kw):
        c.fit([kf[f"clamp{j}"]], (0, 0, -1), 40, title, line1, line2, seconds=1.0, hold=0.4, **kw)

    c.card("In-situ probe: sheath, pushrod, load cell and drive",
           ["A quartz pushrod presses an alumina punch into the forest while it grows. It runs inside a quartz "
            "sheath that carries the sample, so the two expand together. The load cell and the drive stay cold, "
            "outside the reactor.",
            "No written instructions yet: this order follows the insertion paths in the mechanical design "
            "review. The reactor is the mechanical model's placeholder."])

    # ---------------------------------------------------------------- stock
    metal = ["probe_spider", "probe_cell_hub", "probe_cell_plate", "probe_push_pad", "probe_frame"]
    bl, lay = blanks_row(c, metal, -300.0, -150.0, rods=("probe_spider", "probe_cell_hub", "probe_push_pad"))
    c.stock(metal, bl, "Turn and mill the metal parts", "Spider, hub, cell plate and push pad: 304 · frame: 6061",
            "The spider centers the sheath; the hub clamps the bellows shaft", prefer=(250, 35), layout=lay,
            keep=False)
    small = ["probe_heat_shield", "reed_clamp", "probe_substrate_post", "reed_active", "reed_reference"]
    bl, lay = blanks_row(c, small, -300.0, -150.0, rods=("probe_heat_shield",), gap=12.0, a=1.0,
                         color="#efe9dc")
    c.stock(small, bl, "Cut the ceramic parts and shear the reeds",
            "Heat shield, reed clamp and substrate post: machinable ceramic",
            "Two reeds sheared from 304 foil", prefer=(250, 35), layout=lay, keep=False)

    # ---------------------------------------------------------------- the hot end, at the bench
    c.show(["probe_sheath"], state="plain")
    c.look(["probe_sheath"], "The quartz sheath with its sample cup", "Custom glasswork from the glass shop",
           "Fused quartz, 14 mm tube, 24 mm cup at the hot end", prefer=(240, 25), seconds=1.6)
    c.fit(["probe_substrate_post", "substrate_insitu"], (0, 0, -1), 30, "Set the substrate post in the cup",
          "Ceramic post; the catalyst-coated substrate on top",
          "The forest grows here during the run", focus=["probe_substrate_post", "substrate_insitu"],
          prefer=(225, 30), margin=1.6)
    c.fit(["reed_clamp"], (1, 0, 0), 25, "Fix the reed clamp under the cup",
          "Ceramic clamp on the cup's outer bottom", "The reed readout above sees both reeds",
          focus=["reed_clamp", "probe_substrate_post"], prefer=(220, 30), margin=1.8)
    c.fit(["reed_active", "reed_reference"], (1, 0, 0), 20, "Slide the two reeds into the reed clamp",
          "304 foil reeds: one grows a forest, one stays bare", "Measured before and after growth",
          focus=["reed_active", "reed_reference", "reed_clamp"], prefer=(220, 35), margin=1.6)
    c.fit(["probe_heat_shield"], (-1, 0, 0), 160, "Slide the heat shield along the sheath",
          "Ceramic disc, just outside the furnace", "It shields the cold end from the hot zone",
          focus=["probe_heat_shield"], prefer=(235, 25), margin=1.6)
    c.fit(["probe_spider"], (-1, 0, 0), 120, "Fit the spider on the sheath's cold end",
          "Turned 304: gas holes and a thermocouple pass-through", "It holds the sheath in the end cap's bore",
          focus=["probe_spider"], prefer=(235, 25), margin=1.5)

    # ---------------------------------------------------------------- into the tube, with the cap
    c.show(reactor, state="plain")
    c.fit(hot + [cap], (-1, 0, 0), 520, "Slide the sheath into the tube, with the end cap",
          "From the downstream end, along the tube axis", "Cap and sheath go on together: the spider sits in its bore", focus=hot + [cap] + reactor, prefer=(235, 20), seconds=2.4, margin=1.05)
    c.fit(["probe_pushrod", "probe_tip"], (-1, 0, 0), 320, "Slide the pushrod into the sheath from the cold end",
          "Fused quartz rod, 6 mm, with the alumina flat punch",
          "The model checks it clears the sheath by at least 1.0 mm", focus=["probe_pushrod", cap],
          prefer=(235, 20), seconds=2.0, margin=1.1)
    c.fit(["probe_thermocouple"], (-1, 0, 0), 220, "Run the thermocouple beside the sheath",
          "Omega KMQIN-062U-24 type K, bent at 5 x its diameter", "Its junction sits beside the forest",
          focus=["probe_thermocouple", cap], prefer=(235, 25), seconds=1.8, margin=1.1)

    # ---------------------------------------------------------------- KF stack on the cap
    c.fit([kf["ring1"], "probe_reducer_reactor"], (-1, 0, 0), 80, "Put the KF50-to-KF40 reducer on the cap",
          "Centering ring with its O-ring, then the reducer (Lesker QF50XQF40)",
          "Measure the three reducers face to face on arrival", focus=["probe_reducer_reactor", cap],
          prefer=(225, 25), margin=1.4)
    clamp(1, "Close the KF40 clamp", "Hinged KF40 clamp", focus=[kf["clamp1"], "probe_reducer_reactor"],
          prefer=(225, 25), margin=1.5)
    c.fit([kf["ring2"], "probe_kf_tee"], (-1, 0, 0), 120, "Put the KF50 tee on the reducer",
          "Centering ring, then the tee (QF50-200-T)", "The load cell will sit inside it; the branch faces the front",
          focus=["probe_kf_tee"], prefer=(235, 25), margin=1.3)
    clamp(2, "Close the KF50 clamp", "Hinged KF50 clamp", focus=[kf["clamp2"], "probe_kf_tee"], prefer=(235, 25),
          margin=1.4)
    c.fit([kf["ring3"], "probe_reducer_bellows"], (-1, 0, 0), 80, "Put the second reducer on the tee",
          "Centering ring, then the reducer", focus=["probe_reducer_bellows", "probe_kf_tee"], prefer=(235, 25),
          margin=1.4)
    clamp(3, "Close its KF50 clamp", "Hinged KF50 clamp", focus=[kf["clamp3"], "probe_reducer_bellows"],
          prefer=(235, 25), margin=1.4)
    c.fit([kf["ring4"], "probe_bellows"], (-1, 0, 0), 180, "Fit the bellows push-pull feedthrough",
          "Accu-Glass PHTL-K40-1: welded bellows, 25 mm stroke", "Its shaft enters the tee",
          focus=["probe_bellows", "probe_reducer_bellows"], prefer=(235, 25), margin=1.2)
    clamp(4, "Close the KF40 clamp", "Hinged KF40 clamp", focus=[kf["clamp4"], "probe_bellows"], prefer=(235, 25),
          margin=1.4)

    # ---------------------------------------------------------------- the force train, through the branch
    c.fit(["probe_overload_cartridge"], (0, 1, 0), 90, "Put the overload cartridge on the pushrod's end",
          "Through the tee's open branch", "Its 5 mm nose will bear on the load cell",
          focus=["probe_overload_cartridge", "probe_kf_tee"], prefer=(262, 12), spread=80, margin=1.3)
    c.fit(["probe_cell_hub"], (0, 1, 0), 90, "Set the hub on the bellows shaft",
          "Custom 304 hub, through the branch", "The shaft must not turn: turning it twists the bellows",
          focus=["probe_cell_hub", "probe_kf_tee"], prefer=(262, 12), spread=80, margin=1.3)
    drive([scr["screw_hub_1"], scr["screw_hub_2"]], "Clamp the hub with two screws",
          "6-32 socket heads (92196A146) · 7/64 in. hex key", "A clamp, not a thread, so the shaft stays still",
          focus=["probe_cell_hub"], prefer=(262, 12), spread=80, margin=1.6)
    c.fit(["probe_cell_plate", "probe_load_cell", scr["screw_cell_insitu"]], (0, 1, 0), 110,
          "Bolt the load cell to its plate and set it on the hub",
          "Transducer Techniques GSO-100 (1 N) on the custom 304 cell plate",
          "One 6-32 x 3/4 in. cap screw · 7/64 in. hex key",
          focus=["probe_cell_plate", "probe_load_cell"], prefer=(262, 12), spread=80, margin=1.3)
    drive([scr["screw_lug_1"], scr["screw_lug_2"]], "Screw the plate's lug to the hub",
          "Two 6-32 socket heads (92196A148) · 7/64 in. hex key", focus=["probe_cell_plate", "probe_cell_hub"],
          prefer=(262, 12), spread=80, margin=1.6)

    # ---------------------------------------------------------------- branch: reducer and feedthrough
    c.fit([kf["ring5"], "probe_reducer_branch"], (0, 1, 0), 90, "Close the branch with a reducer",
          "Centering ring, then the reducer", focus=["probe_reducer_branch", "probe_kf_tee"], prefer=(250, -30),
          spread=80, margin=1.4)
    clamp(5, "Close its KF50 clamp", "Hinged KF50 clamp", focus=[kf["clamp5"], "probe_reducer_branch"],
          prefer=(262, 12), spread=80, margin=1.4)
    c.fit([kf["ring6"], "probe_feedthrough", "probe_vac_cable", "probe_air_cable"], (0, 1, 0), 120,
          "Fit the electrical feedthrough on the branch",
          "Accu-Glass 9D-K40: PEEK cable inside, air cable outside",
          "Leave a service loop inside for the 25 mm stroke", focus=["probe_feedthrough", "probe_reducer_branch",
          "probe_air_cable"], prefer=(235, 20), spread=80, margin=1.2)
    clamp(6, "Close the KF40 clamp", "Hinged KF40 clamp", focus=[kf["clamp6"], "probe_feedthrough"],
          prefer=(262, 12), spread=80, margin=1.4)

    # ---------------------------------------------------------------- drive end
    c.fit(["probe_push_pad"], (-1, 0, 0), 60, "Thread the push pad onto the bellows stem",
          "Custom 304 push pad", "The DRV225's ball pushes on its face", focus=["probe_push_pad", "probe_bellows"],
          prefer=(235, 25), margin=1.4)
    c.fit(["probe_return_spring"], (-1, 0, 0), 70, "Fit the return spring", "McMaster 1986K22 compression spring",
          "It returns the shaft when the drive backs off", focus=["probe_return_spring", "probe_push_pad"],
          prefer=(235, 25), margin=1.4)
    c.fit(["probe_frame"], (0, 0, 1), 80, "Set the probe frame under the bellows",
          "Custom 6061 plate with a split collar and two cheeks", focus=["probe_frame", "probe_bellows"],
          prefer=(235, 25), margin=1.2)
    drive([scr["screw_collar"]], "Close the collar on the bellows body", "M4 x 16 socket head · 3 mm hex key",
          focus=["probe_frame", "probe_bellows"], prefer=(235, 30), spread=35, margin=1.2)
    c.fit(["probe_stage"], (1, 0, 0), 80, "Set the DRV225 drive in the cheeks",
          "Thorlabs DRV225 stepper actuator, 25 mm travel", "Its tip meets the push pad",
          focus=["probe_stage", "probe_frame", "probe_bellows"], prefer=(235, 25), spread=35, margin=1.2)
    drive([scr["screw_drv_1"], scr["screw_drv_2"]], "Screw the drive to the frame",
          "Two M4 x 40 socket heads through the near cheek · 3 mm hex key",
          focus=["probe_stage", "probe_frame", "probe_bellows"], prefer=(250, 25), spread=35, margin=1.2)
    c.fit(["probe_tc_jack", "probe_tc_leads"], (0, 1, 0), 60, "Plug the thermocouple into its jack",
          "Omega SMPW-K-F jack in the tee", "Its leads run to the PEEK cable's ribbon",
          focus=["probe_tc_jack", "probe_kf_tee"], prefer=(262, 12), spread=80, margin=1.4)

    c.look(["probe_kf_tee", "probe_bellows", "probe_stage", cap], "Dry run before any heat",
           "Argon, no heat: stroke, leak and force-zero checks", "Then a helium leak check (REQ-513)",
           prefer=(235, 20), seconds=3.0, unmute=True)
    c.orbit("The in-situ probe, ready for its first dry run", "Punch, sheath and pushrod in the hot zone; "
            "load cell and drive outside", "Tips change with the reactor cold: open the cap, slide the rod out",
            seconds=6.0, degrees=90, el=20, az0=220,
            names=["probe_tip", "probe_kf_tee", "probe_bellows", "probe_stage", cap])
    return c.close(dict(source="design/mechanical/cad/model.py",
                        instructions="design/mechanical/dfx-review.md section 5 (insertion paths)"))


if __name__ == "__main__":
    main(E.args_quick())
