#!/usr/bin/env python3
"""Swagelok SS-400-3: union tee, 316 SS, 1/4 in. Swagelok tube fitting on all three ends.

Reconstruction from MS-01-140 rev AJ (read 2026-12-10). Table ('Tees', p. 40): A 2.12 in. end to end, Ax
1.06 in. center to branch nut back face, D 0.60 in., E 0.19 in., F 1/2 in. body flats; nuts finger-tight.
Body from the p. 40 tee cutaway (vector art, axial scale 2.335 pt/mm fitted to Ax): forged T of 1/2 x 1/2 in.
section, 1.5 mm inner fillets, 0.4 mm edge chamfers. Joint (nut, ferrules, mouth, stop, threads) from _swagelok.py.
Checked against Swagelok's own STEP (TraceParts, issue 50, cached for checks only), which the catalog does not
contradict here, so these are taken from the file: each arm ends 9.144 mm from the center (2.54 mm behind the tube
stop; the p. 40 art read 8.3, +-0.5), the thread relief is 4.477 mm in radius and runs to the tube stop's plane,
and the thread starts with a 45 deg lead-in there (the shared joint's relief, 4.65 mm to 0.98 mm behind the stop,
is the p. 17 art's). Where the file contradicts the catalog, the default keeps the catalog: the nut is SS-402-1's
9/16 in. hex (the file's hex is 0.064 mm smaller across flats, its collar matches its hex and its chamfers are
shorter). drawing(nut="cad") is the CAD-true variant the fidelity checks compare (part.yaml build_kwargs); the
assembly uses the default. drawing(threads=True) draws the body's and the nuts' 7/16-20 threads as helices
(cad/library/standards/threads.py) on the same diameters and 60 deg form as the shared joint's rings; the checks keep
the rings, since Swagelok's file draws each thread as a plain cylinder.
Frame: run along X (ports 'a' at -X, 'b' at +X), branch 'c' along +Z, body flats normal to Y. Units: mm.

    python build.py --step /tmp/SS-400-3.step --render render.png
"""
from __future__ import annotations

import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parents[1] / "standards"))
import _swagelok as S  # noqa: E402
import threads as TH  # noqa: E402

A = 2.12 * S.IN          # end to end, nuts finger-tight
AX = 1.06 * S.IN         # center to branch nut back face
F = 0.50 * S.IN          # body thickness across the flats (Y), and the arms' height
STOP = AX - S.INSERT_D   # center to each tube stop: 11.68
ARM = 9.144              # center to each arm's end face (Swagelok's STEP, issue 50; the p. 40 art read 8.3)
FACE = ARM - STOP        # arm end face relative to the stop: -3.38
FILLET = 1.5             # inner fillet at the T (art, +-0.5)
RELIEF_R = 4.477         # thread relief radius (Swagelok's STEP, issue 50; the shared joint's is 4.65, from the art)
RUNOUT = 0.3             # the relief runs to the stop's plane (z = RUNOUT - 0.3 = 0) and the thread starts here
LEAD_IN = 0.0            # 45 deg thread lead-in rising from the relief at the stop's plane (Swagelok's STEP)
AXES = {"a": (-1, 0, 0), "b": (1, 0, 0), "c": (0, 0, 1)}

# threads=True: the rings' own profile carried along a helix (right hand). Crest flat P/8 and 60 deg flanks, crest on
# the UNF-2A major and root on the 2A minor (body), crest on the 2B minor and root on the 2B major (nut), as
# _swagelok.thread_profile draws them. Phase: the rings' crests (EXT_PHASE from the stop) where each port's helix
# crosses its local +X; the nut's root flats sit on the same helix, so the nut's ridges stay half a pitch from the
# body's crests wherever it is turned to.
EXT_FORM = TH.Form(S.PITCH, 2 * S.EXT_MAJOR_R, S.PITCH / 8, S.PITCH / 8).with_depth(S.EXT_MAJOR_R - S.EXT_MINOR_R)
INT_FORM = TH.Form(S.PITCH, 2 * S.INT_MAJOR_R, S.PITCH / 8, S.PITCH / 8, external=False).with_depth(
    S.INT_MAJOR_R - S.INT_MINOR_R)
PHASE = round((STOP + S.EXT_PHASE) % S.PITCH, 6)


def _body():
    h, a, r = F / 2, ARM, FILLET
    m = r * (1 - 2 ** -0.5)                       # inset of a 90 deg fillet's midpoint from the corner
    path = [(-a, -h), (a, -h), (a, h), (h + r, h), ((h + m, h + m), (h, h + r)), (h, a), (-h, a), (-h, h + r),
            ((-h - m, h + m), (-h - r, h)), (-a, h)]
    return S.forged_body(path, F, [("x", -a), ("x", a), ("z", a)])


def ports():
    return {k: S.port_datum(STOP, ax, face=FACE) for k, ax in AXES.items()}


def _stub_helix(s: float) -> cq.Shape:
    """S.port_body(s, FACE, RELIEF_R, RUNOUT, LEAD_IN) with a helical thread in place of the rings: the stub drawn at
    the major diameter from the thread's start, the groove cut, then the same 45 deg end chamfer and lead-in clips."""
    big, r_end = 12.0, S.EXT_MINOR_R - 0.1
    z_end = s + S.SOCKET_L
    plain = S.revolve([(s + FACE - 0.6, 0.0), (s + FACE - 0.6, RELIEF_R), (s + RUNOUT - 0.3, RELIEF_R),
                       (s + RUNOUT, S.EXT_MINOR_R), (s + RUNOUT, S.EXT_MAJOR_R), (z_end, S.EXT_MAJOR_R), (z_end, 0.0)])
    # the groove reaches no deeper than the minor radius, so running it on past both ends cuts nothing more there
    out = plain.cut(TH.external_cutter(EXT_FORM, s + RUNOUT, z_end, PHASE, "right", limit=False))
    out = out.intersect(S.revolve([(s + FACE - 1.0, 0.0), (s + FACE - 1.0, big), (z_end - (big - r_end), big),
                                   (z_end, r_end), (z_end, 0.0)]))
    z0, r0 = s + LEAD_IN, RELIEF_R + 1e-3
    return out.intersect(S.revolve([(s + FACE - 1.0, 0.0), (s + FACE - 1.0, r0), (z0, r0), (z0 + big - r0, big),
                                    (z_end + 1.0, big), (z_end + 1.0, 0.0)])).clean()


def _nut_helix(n: cq.Shape, s: float, advance: float) -> cq.Shape:
    """S.nut's solid with its rings filled back to the minor diameter, the entry countersink cut again, and the
    helical groove cut from the front face to the last ridge (S.NUT_THREAD_END)."""
    f, z_end = s + S.NUT_FRONT - advance, s + S.NUT_THREAD_END - advance
    out = n.fuse(TH.annulus(S.INT_MINOR_R, S.INT_MAJOR_R + 0.05, f, z_end))
    out = out.cut(S.zcone(2 * S.INT_MAJOR_R + 0.2, 2 * S.INT_MINOR_R, f - 0.01, 0.55))
    return out.cut(TH.internal_cutter(INT_FORM, round(f - 1.0, 6), round(z_end, 6), PHASE, "right")).clean()


def _port_helix(ax, advance: float, kw: dict | None, depth: float):
    """S.tube_port(...) for this part, with helical threads on the stub and the nut."""
    n = S.nut(STOP, advance, **(kw or {}))
    nf = cq.Compound.makeCompound([_nut_helix(n, STOP, advance)] + S.ferrules(STOP, advance, n))
    parts = [_stub_helix(STOP), S.port_bore(STOP, depth_below=depth), nf]
    return [S._rot_to(p, ax) for p in parts]


def drawing(advance: float = 0.0, nut: str = "catalog", threads: bool = False) -> cq.Workplane:
    """nut: "catalog" (SS-402-1, 9/16 in. hex; the default and what the assembly uses) or "cad" (as Swagelok's
    STEP draws it, for the fidelity checks). threads: helical 7/16-20 threads on the body and the nuts instead of
    the default 60 deg rings (much heavier; for close-ups and fit checks)."""
    kw = {"catalog": None, "cad": S.NUT_CAD}[nut]
    # the branch bore stops at the run's axis: the far wall under it is solid (p. 40 cutaway)
    if threads:
        ps = [_port_helix(ax, advance, kw, STOP if k == "c" else 30.0) for k, ax in AXES.items()]
    else:
        ps = [S.tube_port(STOP, ax, face=FACE, advance=advance, depth=STOP if k == "c" else 30.0,
                          relief_r=RELIEF_R, runout=RUNOUT, lead_in=LEAD_IN, nut_kw=kw)
              for k, ax in AXES.items()]
    return cq.Workplane().add(S.assemble(_body(), ps))


def datums() -> dict:
    return {"ports": ports(), "center": (0.0, 0.0, 0.0)}


def build(source: str = "auto", **kw):
    """(cadquery.Workplane, source used) in the part frame, per cad/library/libcad.py; `kw` goes to drawing()
    (part.yaml's build_kwargs: nut="cad" for the fidelity checks)."""
    return S.lib_build(HERE, lambda: drawing(**kw), source)


DATUMS = datums()


if __name__ == "__main__":
    S.cli(drawing, "Swagelok SS-400-3 union tee, 1/4 in. (reconstruction from MS-01-140)", datums)
