# Kurt J. Lesker CF (ConFlat) hardware: ultra-high-fidelity reconstruction

Reconstruction 11 of the ultra-fidelity series (PR 40, method in [`../RECONSTRUCTION.md`](../RECONSTRUCTION.md)).
Scope: the 15 CF parts the instrument uses, C6-0450, FN-0275, F0275X000N, RF450X275, F0450XQF40,
F0450XQF63, GA-0275, GA-0450, VZCUA38, HBS25028138, HBS31224200, HCUU2528-175S4, HSS25028125P-7,
VPZL-275Q and VPZL-450. Lesker's STEP files need an account, and runs never sign in, so every part is
rebuilt as parametric CadQuery from the evidence below; the shared CF profile goes in `_cf.py` (stage 4).

Status: stage 1 (sources) of the 2026-12-10 run. This file grows with each stage.

## Sources (2026-12-10)

| Source | What it gives | Confidence |
|---|---|---|
| Lesker part pages, e.g. <https://www.lesker.com/flanges/fittings-cf-crosses/part/c6-0450> (one per part, links in each `part.yaml`) | Spec tables: nominal OD, thickness, bolt circle, hole size, tube OD, Dim A, gasket OD x ID x thickness, bolt length and thread, viewport view area and window thickness | high for the numbers they print (some are rounded, see below) |
| Lesker drawings `https://www.lesker.com/part/api/<PN>.svg` | Labeled dimensions and topology (knife edge, tapped blind holes with drill points, rotatable split, OD groove). **Not to scale**: on F0275X000N the x and y scales differ by 27 %, and the bolt and stud drawings are one generic picture with only the length label changed | high for labels, none for proportions |
| Lesker viewport drawings `https://www.lesker.com/newweb/images/product_drawings/dwg-ft-vpzl-275q.svg` and `dwg-ft-vpzl-450.svg` | Shaded face and side views: 8 holes straddling the axes, leak-check slots at 90 and 270 deg, glass, OD groove | medium |
| Lesker's web 3D viewer models `https://www.lesker.com/inline3d/<pn>.iv3d` (13 of the 15 parts; the two stud parts have none) | Tessellated geometry of Lesker's own CAD, served to every visitor without a login (FinalMesh format, decoded with a port of the viewer's public scripts). **Used only as a check reference, like a photo: kept in `/tmp`, never committed, rendered or published.** Feature sizes below are measurements of it | high for planar levels (exact) and cylinder radii (vertex clusters); medium where a model is simplified |
| Lesker renders `https://www.lesker.com/inline3D/<PN>.png` (1000 x 1000) | Reference views for silhouette fitting and camera estimation | high |
| Lesker CF technical notes <https://www.lesker.com/newweb/flanges/flanges_technicalnotes_conflat_1.cfm> | Assembly: tighten "until the flange faces meet", no torque spec; gasket and hardware practice; fixed vs rotatable construction | high |
| ISO/TS 3669-2:2007 public preview <https://cdn.standards.iteh.ai/samples/40193/23f8dd30d29c4641b876d6ca6d00f7b0/ISO-TS-3669-2-2007.pdf> (Table 1, Figures 1 to 4) | The knife-edge standard: seal recess 48.30 (+0.2/0) and 82.50, knife edge 41.90 (±0.1) and 77.20, knife tip 0.65 ±0.05 below the face, inner floor 1.2 ±0.1 below the face, outer flank 20 deg, inner flank 2 to 40 deg from the axis, tip radius 0.15 max, gasket 2 ±0.1 thick, leak-check grooves equidistant between bolt holes | high |
| ISO 3669:2017 preview <https://cdn.standards.iteh.ai/samples/65135/6631015c98ef418aab7c2df1adf51a5e/ISO-3669-2017.pdf> | Symbols (l5 seal recess, l6 knife edge, l7 inner-ring thickness, l8 inner-ring setback); its foreword says original Varian ConFlat flanges are compatible even where outside some ISO tolerances | high |

## What the evidence pins down so far

- **Knife edge** (all of Lesker's detailed models agree with ISO/TS 3669-2 Figure 2): tip 0.026 in. (0.660 mm)
  below the face; inner flank 20 deg from the axis down to an inner floor 0.046 in. (1.169 mm) below the face;
  outer flank 20 deg from the face plane out to the recess wall. 2.75 in.: tip on 1.650 in. (41.91 mm),
  recess 1.900 in. (48.26 mm), 0.0715 in. (1.816 mm) deep at the wall. 4.5 in.: tip on 3.040 in. (77.22 mm),
  recess 3.250 in. (82.55 mm), 0.0642 in. (1.631 mm) deep at the wall. The library's previous profile (a 90
  deg ridge 0.5 high in a 1.0-deep flat recess) is not the standard's.
- **Outside diameter:** Lesker models its fitting flanges at 2.720 in. (69.09 mm) and 4.470 in. (113.54 mm)
  OD, with 0.020 in. chamfers and a 0.017 in. radius groove around the OD at mid-thickness; the catalogs'
  2.75 and 4.50 in. are nominal. The viewport models (another maker's CAD) use 2.750 and 4.500 in.
- **Center to face:** C6-0450 is 4.125 in. (104.775 mm) in Lesker's model; the spec table's 4.12 in. is that
  number rounded. FN-0275 4.929 in. (125.197 mm; table 4.93), F0450XQF40 1.955 in. (49.657 mm; table 1.95),
  F0450XQF63 4.315 in. (109.601 mm; table 4.31).
- **Rotatable flanges:** an inner weld ring carries the knife edge and the bolt ring's face is the flange
  face. 2.75 in.: inner ring 1.898 in. OD x 0.275 in., in a 1.902 in. x 0.300 in. counterbore of a 0.500 in.
  bolt ring. 4.5 in.: inner ring 3.246 in. OD x 0.474 in., in a 3.250 in. x 0.500 in. counterbore of a
  0.750 in. bolt ring. The C6-0450 has one rotatable flange per axis (-x, -y, -z in Lesker's model).
- **Holes and slots:** 2.75 in. fixed flanges have 6 clearance holes 0.265 in. with 0.020 in. chamfers, one
  on +x; leak-check slots at 90 and 270 deg, 0.139 in. wide and 0.031 in. deep with a round floor, from the
  recess to the OD. The RF450X275's 2.75 in. face has 6 blind 1/4-28 holes (thread 0.375 in. deep, #3
  drill 0.4715 in. deep plus a 118 deg point, 0.020 in. entry chamfer), clocked to straddle +x, and no slots.
- **Fasteners in Lesker's model:** 1/4-28 x 1.375 in. hex bolts have a 3/8 in. hex head, 0.156 in. high,
  with 1.000 in. of thread; nuts 7/16 in. x 0.219 in.; washers 0.500 x 0.265 x 0.032 in. 5/16-24 x 2.000
  in. bolts: 1/2 in. hex, 0.203 in. head, 0.875 in. of thread; nuts 1/2 in. x 0.219 in.; washers 0.563 x
  0.328 x 0.032 in.
- **Viewports:** VPZL-450: 2.499 in. x 0.143 in. Kodial disc fused into a Kovar sleeve (2.927 in. OD, 0.042
  in. wall) welded on the air side; the glass's vacuum face is 0.189 in. (4.80 mm) below the knife face.
  VPZL-275Q: 1.745 in. x 0.125 in. fused-silica disc brazed in a thin 304L sleeve, its air face 0.024 in.
  (0.61 mm) inside the air face; 1.420 in. bore (the spec table's 1.40 in. view area); vertical inner knife
  flank.
