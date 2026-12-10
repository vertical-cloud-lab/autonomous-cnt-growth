"""Vaisala 225220SP: NW40 mounting flange for ISO G1/2 threaded transmitters (DMT152, DMT153).

Reconstruction from Figure 20 of the DMT152 user guide M210865EN-H (p. 30). Vaisala publishes no CAD for this
flange. Frame (mm): KF40 sealing face at z = 0, facing -Z; the hex boss and the G1/2 thread on +Z.
"""
import sys
from pathlib import Path

import cadquery as cq

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "standards"))
import vacuum_flanges as V  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import libcad  # noqa: E402

VENDOR, PN = "vaisala", "225220SP"

OAL = 21.0           # overall (Fig. 20)
BOSS_L = 14.0        # boss length (Fig. 20)
BOSS_D, BOSS_AF = 33.0, 30.0   # boss diameter and the width across its two flats (Fig. 20)
BORE = 17.8          # through-bore (Fig. 20)
THREAD_DEPTH = 13.0  # G1/2 (ISO 228-1) female, depth (Fig. 20)
G12_MAJOR = 20.955   # ISO 228-1 G1/2 major diameter: the tapped hole is drawn at this size, so the transmitter's thread,
                     # drawn at its major diameter as in Vaisala's own DMT153 model, fits it without overlap
FLANGE_OD = 55.0     # KF40 (Fig. 20; ISO-KF 55)
CB = 41.2            # centering-ring counterbore (Fig. 20)
DATUMS = dict(kf_face=dict(origin=[0, 0, 0], normal=[0, 0, -1], xref=[1, 0, 0], note="KF40 sealing face"),
              thread=dict(origin=[0, 0, OAL], normal=[0, 0, 1], xref=[1, 0, 0],
                          note="G1/2 female, 13 deep; the transmitter's copper ring seats on this face"))


def reconstruction() -> cq.Workplane:
    f0 = dict(origin=[0, 0, 0], normal=[0, 0, 1], xref=[1, 0, 0])
    from libload import place
    fl = place(V.kf_flange("KF40", BOSS_D, BORE, hub_len=0.0), f0, at=(0, 0, 0), normal=(0, 0, -1))
    z0 = OAL - BOSS_L
    boss = (cq.Workplane("XY").circle(BOSS_D / 2).extrude(BOSS_L).translate((0, 0, z0))
            .intersect(cq.Workplane("XY").box(BOSS_AF, 60, 60).translate((0, 0, z0 + 15))))
    web = cq.Workplane("XY").circle(BOSS_D / 2).extrude(z0 - V.kf_flange_depth("KF40", BOSS_D) + 0.02).translate(
        (0, 0, V.kf_flange_depth("KF40", BOSS_D) - 0.01))
    body = fl.union(web).union(boss)
    body = body.cut(cq.Workplane("XY").circle(BORE / 2).extrude(OAL + 2).translate((0, 0, -1)))
    return body.cut(cq.Workplane("XY").circle(G12_MAJOR / 2).extrude(THREAD_DEPTH + 0.01).translate((0, 0, OAL - THREAD_DEPTH)))


def build(source: str = "auto", **kw):
    if kw:
        return reconstruction(**kw), "drawing"
    return libcad.choose(Path(__file__).parent, reconstruction, source)


if __name__ == "__main__":
    print(PN, round(build()[0].val().Volume() / 1000, 2), "cm3")
