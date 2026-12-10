"""P5: the near-side-on probe photo in the Oct 2025 brochure (page 6), as a coarse independent check.

The embedded JPEG is 391 x 88 px (56 ppi), so the probe body spans about 43 px (1.25 mm/px). That is too
coarse to fit a camera, but it is the only view taken side-on, so it checks the drawn proportions and the
plug layout without any pose fit: the body's length (54.0, drawn) sets the scale, and the other lengths
are read along the axis at the 50 % level of each edge.

The photo is not committed (Ocean's). Usage:
    python recon/p5_side_check.py /path/to/TB-RamanProbesAccessories-VersionA-Oct2025.pdf
Extracts page 6's image with pdfimages into /tmp/work-orp/p5 and writes recon/p5_side_check.json.
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from mesh import load_build  # noqa: E402

WORK = Path("/tmp/work-orp/p5")


def edge(prof, lo, hi, level):
    """First crossing of `level` in prof[lo:hi], linearly interpolated (pixel units)."""
    for c in range(lo, hi):
        a, b = prof[c], prof[c + 1]
        if (a - level) * (b - level) <= 0 and a != b:
            return c + (level - a) / (b - a)
    return None


def main(pdf):
    WORK.mkdir(parents=True, exist_ok=True)
    subprocess.run(["pdfimages", "-f", "6", "-l", "6", "-j", pdf, str(WORK / "p5")], check=True)
    g = np.asarray(Image.open(WORK / "p5-000.jpg").convert("RGB")).astype(float).mean(2)
    b = load_build()
    v = b.v

    # body: its dark side face, rows below the boss and the shaft
    pb = 255 - g[73:77].mean(0)
    pk = float(np.median(pb[75:105]))
    body_front, body_rear = edge(pb, 55, 80, pk / 2), edge(pb, 100, 120, pk / 2)
    mm_px = v("body_len") / (body_rear - body_front)
    # shaft (light gray) and boss (black), rows through the axis
    ps = 255 - g[66:71].mean(0)
    sp = float(np.median(ps[30:55]))
    tip = edge(ps, 15, 30, sp / 2)
    dark = float(np.median(ps[70:100]))
    boss_front = edge(ps, 55, 70, (sp + dark) / 2)

    # Behind the body the two plugs overlap (the far one projects about 3 px higher), so the union's height
    # is confounded. The top edge is the far plug's outline alone: fit it with three levels (nut, sleeve,
    # armor) and two steps. The cable coil drops into the same rows from the first column with foreground
    # in rows 50-57; nothing is read beyond it.
    coil_px = next(c for c in range(int(body_rear) + 1, g.shape[1]) if (g[50:58, c] < 205).any())
    cols = np.arange(int(body_rear) + 2, coil_px + 3)     # the armor's top edge runs on below the coil's rows
    top = []
    for c in cols:
        col = g[60:72, c]
        r = next((i for i in range(len(col) - 1) if col[i] >= 190 > col[i + 1]), None)
        top.append(np.nan if r is None else 60 + r + (col[r] - 190) / (col[r] - col[r + 1]))
    top = np.array(top)
    ok = np.isfinite(top)
    best = (np.inf, None, None)
    for i in range(3, len(cols) - 4):
        for j in range(i + 3, len(cols) - 1):
            err = 0.0
            for seg in (slice(0, i), slice(i, j), slice(j, None)):
                t = top[seg][ok[seg]]
                err += ((t - t.mean()) ** 2).sum() if len(t) else 0.0
            if err < best[0]:
                best = (err, i, j)
    _, i, j = best
    nut_step_px, armor_px = float(cols[i]) - 0.5, float(cols[j]) - 0.5
    levels = [round(float(np.nanmean(top[s_])), 2) for s_ in (slice(0, i), slice(i, j), slice(j, None))]
    heights = [[int(c), round(float(t), 2)] for c, t in zip(cols, top)]
    # the knurl: the longest run in the nut segment whose top edge sits above the halfway level between the
    # segment's two plateaus (the knurl's crests stand 0.4 px above the front band and receptacle here)
    seg = top[:i]
    thr = 0.5 * (np.nanpercentile(seg, 20) + np.nanpercentile(seg, 80))
    runs, start = [], None
    for k, t in enumerate(seg):
        if t < thr and start is None:
            start = k
        if (t >= thr or k == len(seg) - 1) and start is not None:
            end = k if t >= thr else k + 1
            runs.append((start, end))
            start = None
    k0, k1 = max(runs, key=lambda r: r[1] - r[0])
    knurl_px = (float(cols[k0]) - 0.5, float(cols[k1 - 1]) + 0.5)

    loc = json.load(open(HERE / "plug_detail.json"))["per_plug_steps_local"]["P1"]
    p1_ring = (-76.5 - loc["collection"]["nut_step"]["z"], -80.0 - loc["excitation"]["nut_step"]["z"])  # knurl ends, P1
    p1_sleeve = loc["collection"]["nut_step"]["z"] - loc["collection"]["armor_start"]["z"]
    z_nut_front = b.Z_THREAD_END + v("fc_thread_len") + 0.2      # as in build.fc_plug_and_cable
    z_nut_rear = z_nut_front - v("plug_nut_len")
    z_armor = z_nut_rear - v("plug_sleeve_len")
    model = {
        "shaft_tip_to_boss_front": v("shaft_len"),
        "boss_len": v("boss_len"),
        "rear_face_to_knurl": [[round(b.Z_REAR - z_nut_front + v("plug_nut_front_len") + d, 2),
                                round(b.Z_REAR - z_nut_front + v("plug_nut_front_len") + v("plug_knurl_len") + d, 2)]
                               for d in (0.0, 1.6)],
        "rear_face_to_nut_step": [round(b.Z_REAR - z_nut_rear, 2), round(b.Z_REAR - z_nut_rear + 1.6, 2)],
        "rear_face_to_armor": [round(b.Z_REAR - z_armor, 2), round(b.Z_REAR - z_armor + 1.6, 2)],
        "sleeve_len": v("plug_sleeve_len"),
        "step_radii_drop": [round((v("plug_nut_d") - v("plug_sleeve_d")) / 2, 2), round((v("plug_sleeve_d") - v("cable_d")) / 2, 2)],
    }
    mm = lambda px: round((px - body_rear) * mm_px, 2)  # noqa: E731
    read = {
        "shaft_tip_to_boss_front": round((boss_front - tip) * mm_px, 2),
        "boss_len": round((body_front - boss_front) * mm_px, 2),
        "rear_face_to_knurl": [mm(knurl_px[0]), mm(knurl_px[1])],
        "rear_face_to_nut_step": mm(nut_step_px),
        "rear_face_to_armor": mm(armor_px),
        "sleeve_len": round((armor_px - nut_step_px) * mm_px, 2),
        "step_radii_drop": [round((levels[1] - levels[0]) * mm_px, 2), round((levels[2] - levels[1]) * mm_px, 2)],
    }
    out = {
        "source": "TB-RamanProbesAccessories-VersionA-Oct2025.pdf, page 6, the only image (391 x 88 px JPEG, 56 ppi)",
        "image_px": list(g.shape[::-1]),
        "edges_px": {"shaft_tip": round(tip, 2), "boss_front": round(boss_front, 2), "body_front": round(body_front, 2),
                     "body_rear": round(body_rear, 2), "far_plug_nut_step": nut_step_px, "far_plug_armor": armor_px,
                     "coil": coil_px - 0.5},
        "far_plug_top_edge_levels_px": levels,
        "mm_per_px": round(mm_px, 4),
        "scale_from": "body length 54.0 (drawn)",
        "model_mm": model,
        "model_note": "pairs are [collection, excitation]; the excitation connector sits 1.6 mm further back (P1)",
        "read_mm": read,
        "far_plug_top_edge_row_by_column": heights,
        "reading": (f"Side-on at {mm_px:.2f} mm/px with no pose fit, the body's drawn length setting the scale: the shaft "
                    f"reads {read['shaft_tip_to_boss_front']:.1f} (drawn {v('shaft_len'):.1f}) and the boss "
                    f"{read['boss_len']:.1f} (drawn {v('boss_len'):.2f}), within what perspective and a 1 px edge blur allow. "
                    f"The far plug's knurl spans {read['rear_face_to_knurl'][0]:.1f} to {read['rear_face_to_knurl'][1]:.1f} mm "
                    f"behind the rear face (model {model['rear_face_to_knurl'][0][0]:.1f} to {model['rear_face_to_knurl'][0][1]:.1f} "
                    f"collection, {model['rear_face_to_knurl'][1][0]:.1f} to {model['rear_face_to_knurl'][1][1]:.1f} excitation). "
                    f"Its outline steps onto the sleeve at {read['rear_face_to_nut_step']:.1f} (model "
                    f"{model['rear_face_to_nut_step'][0]:.1f}, {model['rear_face_to_nut_step'][1]:.1f}), "
                    f"{read['rear_face_to_nut_step'] - read['rear_face_to_knurl'][1]:.1f} mm after the knurl (P1: "
                    f"{p1_ring[0]:.1f} and {p1_ring[1]:.1f}), and onto the armor at {read['rear_face_to_armor']:.1f}. Between "
                    f"the two step centers the sleeve is {read['sleeve_len']:.1f} long, against {p1_sleeve:.1f} for P1's "
                    "collection plug, so this unit's connector body may be shorter. One pixel is 1.25 mm, the body's rear "
                    "edge is itself uncertain by a pixel (its rear face may show as a sliver), and the unit and its "
                    "connector set are not known: a consistency check, which agrees on the knurl, the nut's step and the "
                    "short plain ring. The outline's radius drops at the two steps "
                    f"({read['step_radii_drop'][0]:.2f} and {read['step_radii_drop'][1]:.2f}; model {model['step_radii_drop'][0]:.2f} "
                    f"and {model['step_radii_drop'][1]:.2f}) are one or two pixels each, too coarse to check the diameters. "
                    "Not used to change the model."),
    }
    (HERE / "p5_side_check.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: out[k] for k in ("edges_px", "mm_per_px", "model_mm", "read_mm")}, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
