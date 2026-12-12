#!/usr/bin/env python3
"""Robot fixtures, carriers and racks: the custom Hand-E fingers with PEEK V-inserts, the camera bracket, the
sample hotel and transport pod, the quartz carrier, the AprilTag fiducial plates and the MiR VL-marker (PR 70,
ping B).

Parts are the robotics task's drawn parts (design/robotics/cad/parts/*/build.py), with the end effector placed
in UR's tool-flange frame exactly as the robotics model places it (design/robotics/cad/model.py, Robot). The
joints, screws and tools are the ones each part's build.py states:
  - fingers: two M3 x 8 cap screws and two dowels on each Hand-E rack (the blade's web stands over the middle
    hole); V-insert: one M3 flat head from the back of the blade;
  - camera bracket: two M4 x 8 cap screws into the Hand-E flat's accessory holes; the D405 on two M3 x 6;
  - Hand-E on its coupling: Robotiq's four M5 x 25 screws;
  - hotel and pod: four M6 x 20 socket head cap screws in counterbores each; lids on two hinges;
  - fiducial plate: two M4 flat heads; VL-marker: two M6 floor anchors.
The model draws none of these screws, so the clip names them on screen and does not draw them.

    xvfb-run -a -s "-screen 0 1920x1080x24" python design/build-animations/clips/robot_fixtures.py [--quick]
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import engine as E  # noqa: E402

M = "robotics"
ROOT = Path(__file__).resolve().parents[3]
HOTEL_AT = np.array([380.0, 0.0, 0.0])       # where the clip lays out the hotel and the pod (bench frame, mm)
POD_AT = np.array([-330.0, 0.0, 0.0])


def _mod(rel: str, key: str):
    spec = importlib.util.spec_from_file_location(key, ROOT / rel)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def placed(c, part: str, name: str, off, rot_z: float = 0.0, opacity=None) -> str:
    d = c.data[M][part]
    m = E.mesh_of(d["solids"])
    if rot_z:
        m = m.rotate_z(rot_z, inplace=False)
    m = m.translate(tuple(float(v) for v in off), inplace=False)
    return c.add(name, m, d["color"], d["opacity"] if opacity is None else opacity)


def main(quick: bool) -> dict:
    hotel = _mod("design/robotics/cad/parts/hotel_rack/build.py", "bt_hotel")
    pod = _mod("design/robotics/cad/parts/transport_pod/build.py", "bt_pod")
    fing = _mod("design/robotics/cad/parts/fingers/build.py", "bt_fingers")
    c = E.Clip("robot-fixtures", "Robot fixtures, carriers and racks", quick=quick)
    c.load(M)
    ee = c.parts(M, ["coupling", "hand_e", "finger_px", "finger_mx", "insert_px", "insert_mx", "camera_bracket",
                     "d405"])
    floor = hotel.H["t"] - hotel.H["pocket_depth"]
    h_plate = placed(c, "hotel_plate", "hotel_plate", HOTEL_AT)
    h_lid = placed(c, "hotel_lid", "hotel_lid", HOTEL_AT)
    p_plate = placed(c, "pod_plate", "pod_plate", POD_AT)
    p_lid = placed(c, "pod_lid", "pod_lid", POD_AT)
    h_carr = [placed(c, "carrier", f"carrier_h{k}", HOTEL_AT + np.array([x, y, floor]))
              for k, (x, y) in enumerate(hotel.pockets()[:12])]
    p_carr = [placed(c, "carrier", f"carrier_p{k}", POD_AT + np.array([x, y, floor]))
              for k, (x, y) in enumerate(pod.pockets())]
    # the carrier in the fingers: its notches (y in its own frame) on the stroke axis, V apexes at mid-thickness
    zc = 11.0 + fing.F["tip_z"] - fing.F["insert_h"] / 2 - 1.0
    grip = placed(c, "carrier", "carrier_grip", (0.0, 0.0, zc - 1.5), rot_z=90.0)
    fid = placed(c, "fiducial", "fiducial", (0.0, -260.0, 0.0))
    c.items[fid].color = E.hex2rgb("#2b2f33")          # black anodized (the 0.02 mm tag etch is too fine to draw)
    vlm = placed(c, "vl_marker", "vl_marker", (0.0, 0.0, 0.0))
    c.ground = set()

    def blank(n, a=2.0, color="#cfd4d9", flat=False):
        b = np.array(c.items[n].mesh.bounds)
        if flat:                                 # sheet blank: the part's largest face, the sheet's thickness
            ext = b[1::2] - b[0::2]
            k = int(np.argmin(ext))
            lo, hi = b[0::2].copy() - a, b[1::2].copy() + a
            lo[k], hi[k] = b[2 * k], b[2 * k + 1]
            return c.box(f"stock_{n}", (lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]), color=color)
        return c.box(f"stock_{n}", (b[0] - a, b[1] + a, b[2] - a, b[3] + a, b[4] - a, b[5] + a), color=color)

    c.card("Robot fixtures, carriers and racks",
           ["What the robotics cell makes for itself: fingers with PEEK V-inserts and a camera bracket for the "
            "Robotiq Hand-E, the quartz sample carrier, the 24-pocket hotel and the 6-pocket transport pod, and "
            "the markers the robot finds its stations by.",
            "Screws are named on screen; the model does not draw them."])

    # ---------------------------------------------------------------- stock: fingers, inserts, bracket
    lay = {}
    parts = ["finger_px", "finger_mx", "insert_px", "insert_mx", "camera_bracket"]
    blanks = [blank("finger_px"), blank("finger_mx"), blank("insert_px", 1.0, "#c8a165"),
              blank("insert_mx", 1.0, "#c8a165"), blank("camera_bracket", 3.0, "#b9c0c7")]
    for k, (n, b) in enumerate(zip(parts, blanks)):
        off = np.array([-150.0 + 75.0 * k, -220.0, 0.0]) - np.array(c.center([n])) * np.array([1, 1, 0])
        lay[n] = lay[b] = off
    c.stock(parts, blanks, "Mill the fingers and inserts; bend the camera bracket",
            "Fingers: 1-1/2 in. square 6061 bar · inserts: PEEK", "Bracket: 1/8 in. 5052 sheet, laser-cut and bent",
            prefer=(250, 35), layout=lay, keep=False)

    # ---------------------------------------------------------------- end effector
    # From the fingers on, each shot frames the whole end effector so nothing runs off the frame.
    c.fit(["coupling"], (0, 0, -1), 60, "Bolt the coupling to the UR12e's tool flange",
          "Robotiq coupling GRP-ES-CPL-077, from the Hand-E kit", "Screws and pins from Robotiq's kit",
          prefer=(235, 25), margin=1.6)
    c.fit(["hand_e"], (0, 0, -1), 80, "Set the Hand-E on the coupling", "Robotiq Hand-E: four M5 x 25 screws "
          "from its kit", "Its base sits on the coupling's seat, 11.0 mm out from the flange",
          focus=["hand_e", "coupling"], prefer=(235, 25), margin=1.3)
    c.fit(["finger_px", "finger_mx"], (0, 0, -1), 45, "Screw a finger onto each rack",
          "Two M3 x 8 cap screws and two dowels each · 2.5 mm hex key",
          "Two screws, not three: the blade stands over the middle hole", focus=["finger_px", "finger_mx", "hand_e", "coupling"],
          prefer=(240, 30), margin=1.15)
    c.fit(["insert_px", "insert_mx"], {"insert_px": (1, 0, 0), "insert_mx": (-1, 0, 0)}, 25,
          "Fix a PEEK V-insert in each finger", "One M3 flat head from the back of the blade · 2 mm hex key",
          "The V seats in the carrier's 90° side notch", focus=["insert_px", "insert_mx", "finger_px", "finger_mx", "hand_e", "coupling"],
          prefer=(250, 20), margin=1.15)
    c.fit(["camera_bracket"], (0, -1, 0), 45, "Screw the camera bracket to the Hand-E",
          "Bent 5052 bracket: two M4 x 8 cap screws · 3 mm hex key",
          "Into the flat's accessory holes, 4.8 mm of thread", focus=["camera_bracket", "finger_px", "finger_mx", "hand_e", "coupling"],
          prefer=(60, 25), spread=80, margin=1.15)
    c.fit(["d405"], (0, 0, -1), 50, "Screw the depth camera onto the bracket",
          "Intel RealSense D405: two M3 x 6 cap screws · 2.5 mm hex key",
          "Looking past the fingertips; its USB-C exits away from the fingers", focus=["d405", "camera_bracket", "finger_px", "finger_mx", "hand_e", "coupling"],
          prefer=(60, 30), spread=80, margin=1.15)
    c.fit([grip], (0, 0, 1), 70, "Grip a carrier by its side notches",
          "Quartz carrier, 60 x 30 x 3 mm: one V-insert in each notch",
          "The fingers never touch the forest (DEC-704)", focus=[grip, "insert_px", "insert_mx", "finger_px", "finger_mx", "d405", "camera_bracket", "hand_e", "coupling"],
          prefer=(240, 20), margin=1.12)

    # ---------------------------------------------------------------- hotel and pod
    c.hide([grip] + ee)                     # the end effector comes back for the closing orbit
    c.stock([h_plate, p_plate], [blank(h_plate, 3.0), blank(p_plate, 3.0)],
            "Machine the hotel and pod plates", "1/2 in. 6061 plate: CNC pockets and finger reliefs",
            "Same pocket and relief sizes in both", prefer=(250, 40), keep=False)
    c.fit([h_plate], (0, 0, -1), 80, "Bolt the sample hotel to the bench",
          "Four M6 x 20 cap screws in counterbores · 5 mm hex key",
          "24 pockets, 1.5 mm deep, 1.5 mm clear on each side", focus=[h_plate], prefer=(240, 40), margin=1.15)
    c.fit([h_lid], (0, 0, -1), 60, "Hang the hotel's lid on its hinges",
          "1/4 in. polycarbonate, two hinges at the back edge", "Drawn open, as the robot finds it for a pick",
          focus=[h_lid, h_plate], prefer=(240, 25), margin=1.1)
    c.fit(h_carr, (0, 0, -1), 50, "Load carriers into the hotel",
          "One carrier per pocket, long axis along the rows",
          "The finger reliefs let the V-inserts reach each notch", focus=h_carr + [h_plate, h_lid],
          prefer=(240, 45), margin=1.12)
    c.fit([p_plate], (0, 0, -1), 80, "Bolt the transport pod to the ER-FLEX deck",
          "Four M6 x 20 cap screws into the deck's 100 mm M6 grid · 5 mm hex key",
          "Six pockets: a batch rides between stations", focus=[p_plate], prefer=(240, 40), margin=1.3)
    c.fit(p_carr, (0, 0, -1), 50, "Load carriers into the pod", "Same pockets and reliefs as the hotel",
          focus=p_carr + [p_plate], prefer=(240, 45), margin=1.3)
    c.fit([p_lid], (0, 0, -1), 60, "Hinge the pod's lid on its long edge",
          "1/4 in. polycarbonate on two hinges; shut by its own weight",
          "The arm swings it open with the fingers' outer face", focus=[p_lid, p_plate], prefer=(240, 30),
          margin=1.2)

    # ---------------------------------------------------------------- markers
    for n in c.shown():
        c.items[n].shown = False
    c.stock([fid], [blank(fid, 3.0, flat=True)], "Etch an AprilTag fiducial for each station",
            "1/8 in. 6061, black anodized; the tag laser-etched through it",
            "Two M4 flat heads fix it where the station's CAD records", prefer=(250, 55))
    c.hide([fid])
    vb = np.array(c.items[vlm].mesh.bounds)               # the flat blank: developed length x height x 1/8 in.
    vl_blank = c.box("stock_vl_marker", (-3.2, 0.0, (vb[2] + vb[3]) / 2 - 325.0, (vb[2] + vb[3]) / 2 + 325.0,
                                         0.0, vb[5]), color="#b9c0c7")
    c.stock([vlm], [vl_blank], "Cut and bend a VL-marker for each docking spot",
            "1/8 in. 5052 sheet, laser-cut, three bends", "The MiR250's scanners find the V; two M6 floor anchors",
            prefer=(235, 25))
    c.hide([vlm])
    for n in ee + [h_plate, h_lid, p_plate, p_lid] + h_carr + p_carr:
        c.items[n].shown = True
    c.orbit("Fixtures, carriers and racks, ready for the cell", "Hand-E with fingers and camera; hotel and pod "
            "with carriers", "The carrier's size is still open with the growth cell (IF-01)", seconds=6.0,
            degrees=100, el=30, az0=220)
    return c.close(dict(source="design/robotics/cad/parts/*/build.py; design/robotics/cad/model.py (end effector)",
                        instructions="joints and screws as each part's build.py states them"))


if __name__ == "__main__":
    main(E.args_quick())
