"""Accu-Glass Products 100330 (KAP-R9-19SC): PEEK 9D female connector with contact sockets on a 9-wire
Kapton-insulated 28 AWG ribbon with PEEK braid, 19 in long; plugs onto the vacuum-side pins of the 9D-K40
(100201) or 9D-8TC-K40 (100791) and is held by two vented 4-40 socket head screws.

Source: Accu-Glass outline drawing 100330_3.pdf (rev A, 2/3/2010, "KAP-R9-19SC / PEEK 9D FEMALE, KAPTON
RIBBON 19 in LG"), fetched 2026-12-10 from the product page's Downloads tab and not committed (the drawing
prohibits reproduction). No STEP is offered. Drawing dimensions (in.): body 1.26 tall x .48 wide, screw
pitch .980, the D shell .22 beyond the body's front face, the body .50 from its front face to its back,
ribbon 19.0 (title-block tolerances .X +-.030, .XX +-.010, .XXX +-.005). The side view is drawn 1:1: the two
studs in front of the body are the 4-40 screws' threaded ends (0.1125 in. across, 0.186 in. proud of the
body; the heads are inside the body, reached from the back), not their heads (corrected 2026-12-11, issue 48:
the model had .37 of shell, 0.15 in. "heads" and a .35 body). The shell's outline and the ribbon's width are
scaled from the drawing (medium).

Frame: axis z, z = 0 the connector's mating face (the face that seats on the feedthrough's pin recess),
the body toward -z, the ribbon leaving the back toward -z; the D's long axis along x.
own(ribbon) draws that much ribbon straight (the rest is coiled or cut in the assembly).
"""
from __future__ import annotations

import cadquery as cq

IN = 25.4
BODY_H, BODY_W = 1.26 * IN, 0.48 * IN       # drawing (front view .48, side view 1.26)
SCREW_PITCH = 0.980 * IN                    # drawing
SHELL_LEN = 0.22 * IN                       # drawing: the D shell protrudes .22 past the body's front face
SCREW_D, SCREW_PROUD = 0.112 * IN, 0.186 * IN  # 4-40 threaded ends (ASME B1.1 major dia.), proud of the body (scaled 1:1)
BODY_T = 0.50 * IN                          # drawing .50 from the body's front face to its back
SHELL_A, SHELL_B, SHELL_T = 16.9, 14.4, 8.4  # DE-9 female shell outline (scaled, medium)
RIBBON_W, RIBBON_T = 9 * 1.27, 0.6          # 9 wires at 0.05 in pitch (scaled, medium)
RIBBON_LEN = 19.0 * IN                      # drawing
SOCKET_D, SOCKET_DEPTH = 1.2, 4.0           # contact socket entry for the 1.0 mm pins (assumed, low)


def own(ribbon: float = 60.0):
    z_front = -SHELL_LEN                     # the body's front face sits behind the shell
    # 1 mm corner chamfers assumed (not on the drawing, low): with square corners the body's diagonal
    # (34.2 mm) would not pass the 33.9 mm bore of a KF40 reducer behind the 9D-K40
    body = cq.Workplane("XY").rect(BODY_H, BODY_W).extrude(-BODY_T).edges("|Z").chamfer(1.0).translate((0, 0, z_front))
    trap = cq.Workplane("XY").polyline([(-SHELL_A / 2, SHELL_T / 2), (SHELL_A / 2, SHELL_T / 2),
                                        (SHELL_B / 2, -SHELL_T / 2), (-SHELL_B / 2, -SHELL_T / 2)]).close()
    shell = trap.extrude(-SHELL_LEN)
    shell = shell.cut(cq.Workplane("XY").polyline([(-SHELL_A / 2 + 1.2, SHELL_T / 2 - 1.0), (SHELL_A / 2 - 1.2, SHELL_T / 2 - 1.0),
                                                    (SHELL_B / 2 - 1.2, -SHELL_T / 2 + 1.0), (-SHELL_B / 2 + 1.2, -SHELL_T / 2 + 1.0)])
                      .close().extrude(-4.0).translate((0, 0, 0.01)))
    # contact sockets in the D's face, at the 9D-K40 pin positions of both rows (so either way up mates)
    xs = [-5.54, -4.16, -2.77, -1.39, 0.0, 1.39, 2.77, 4.16, 5.54]
    shell = shell.cut(cq.Workplane("XY").pushPoints([(x, y) for x in xs for y in (-1.42, 1.42)])
                      .circle(SOCKET_D / 2).extrude(-SOCKET_DEPTH).translate((0, 0, 0.01)))
    part = body.union(shell)
    for x in (-SCREW_PITCH / 2, SCREW_PITCH / 2):    # the 4-40 screws' threaded ends, proud of the body's front face
        end = cq.Workplane("XY").center(x, 0).circle(SCREW_D / 2).extrude(SCREW_PROUD).translate((0, 0, z_front))
        part = part.union(end)
    if ribbon > 0:
        rib = cq.Workplane("XY").rect(RIBBON_W, RIBBON_T).extrude(-ribbon).translate((0, 0, z_front - BODY_T))
        part = part.union(rib)
    return part


def vendor():
    return None                              # no STEP offered (drawing only)


def build(source: str = "auto", **kw):
    """(workplane, source used), the cad/library/libcad.py convention: the maker's CAD from the cache
    for "auto" or "vendor" when it is there, otherwise own(), the reconstruction ("drawing")."""
    if source in ("auto", "vendor"):
        v = vendor()
        if v is not None:
            return v, "vendor"
        if source == "vendor":
            raise FileNotFoundError("vendor CAD not cached: run cad/library/fetch_vendor_cad.py")
    return own(**kw), "drawing"


DATUMS = {
    "mating_face": dict(origin=(0.0, 0.0, 0.0), normal=(0, 0, 1), note="seats on the feedthrough's vacuum-side pin recess"),
    "screws": dict(origin=(0.0, 0.0, -SHELL_LEN), normal=(0, 0, 1), points=[(-SCREW_PITCH / 2, 0, 0), (SCREW_PITCH / 2, 0, 0)],
                   note="2 x 4-40 vented SHCS, 3/32 in hex key from the back; origin on the body's front face, where the "
                        "threaded ends come out (same z as before the 2026-12-11 correction)"),
    "ribbon_exit": dict(origin=(0.0, 0.0, -SHELL_LEN - BODY_T), normal=(0, 0, -1)),
}
