"""Where the geometry of each modeled bought part comes from, by subsystem, and how well it fits.

Class (one per part number):
  C = maker's (or vendor's) own CAD used, or used to check the reconstruction (a STEP, IGES or the maker's
      3-D viewer mesh, such as McMaster's or Lesker's);
  D = dimensioned drawing, spec table or datasheet (photos or video may add details);
  P = photos, renders or video (at most one or two documented sizes);
  S = standard, estimate or envelope.
Each entry: <library folder or 'nofolder:<PN>'> <class> <run tag> <basis>. Run tags: r1..r9 are the 2026-12-10
fidelity rounds (PR 38); pr40-r1..pr40-r18 are the 18 reconstruction runs of PR 40; pr40-int marks the 19
parts whose maker's STEP (IGES for the Omron) is now cached privately in cnt-vendor-cad and was compared with
the reconstruction in the PR 40 integration pass (the run that drew the part is named after the semicolon); i50 marks
a part whose maker's STEP came from TraceParts in issue 50 and was compared at issue 48's tight gates by hand; i59 the
same for MKS's 248A STEP from mks.com (issue 59).
'(option)' marks qty-0 options.

Fit uncertainty per part (fit_uncertainty_pct in sources_pr40.csv): the median of every relative
uncertainty or deviation the part's part.yaml states for its dimensions, pooling two kinds:
  a. Stated uncertainty of fitted or measured dimensions, as a percent of the dimension: a mapping with a
     value (value, value_mm, model, model_mm, fitted_mm, nominal_mm) and an uncertainty (uncertainty,
     uncertainty_mm, unc_mm, pm, pm_mm, sigma, sigma_mm, u_mm; a number or a string starting with +- or the
     plus-minus sign, in mm or with no unit) gives 100 * u / value; a fit string "A +- B" under fit_in,
     fit_mm or fit gives 100 * B / A (any length unit); rel_sd_pct, rel_unc_pct and uncertainty_pct count as
     given. An uncertainty that reads "exact", "published" or "drawn" counts as 0. Skipped: values under
     1 mm, units other than mm, and anything over 50 % (coordinates near zero, not sizes).
  b. Fidelity rows: every number under diff_pct, difference_pct, pct_diff, envelope_pct_diff, err_pct,
     error_pct, *_error_pct or model_vs_*_pct, and every "x %" under deviation or difference (the model
     against a drawing, spec value, maker's CAD or published size). Volume and mass comparisons are skipped.
     A dimension drawn from a drawing and checked against it counts as 0: the model is exact to its source.
  If part.yaml states neither, the run report's fit table is used (REPORT_UNC below, same rules, cited by
  run), or the part.yaml of a part with the same geometry (ALIAS); otherwise the value is blank and the part
  is not counted in the medians. uncertainty_source gives the kinds, the counts (a+b) and the largest value.
  The per-part value is typical, not a worst case: one small feature with a large relative error moves the
  median little. The subsystem figure is the median over the parts that have a value.
"""
import glob, os, re, csv, math, collections, statistics
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[3]
LIB = str(ROOT / 'cad' / 'library') + '/'
OUT_CSV = Path(__file__).resolve().parent / 'sources_pr40.csv'
CK = "checked against the maker's STEP (cached privately; fidelity table PR 40)"
CKI = "checked against the maker's IGES (cached privately; fidelity table PR 40)"
G = {
'Growth': f"""
kurt-j-lesker/C6-0450 C pr40-r11 Lesker drawing and spec table, ISO/TS 3669-2; checked against Lesker's 3D view (IoU 0.993)
kurt-j-lesker/F0450XQF40 C pr40-r11 Lesker spec table and ISO/TS 3669-2; checked against Lesker's 3D view
kurt-j-lesker/F0450XQF63 C pr40-r11 Lesker spec table and ISO/TS 3669-2; checked against Lesker's 3D view
kurt-j-lesker/AGV0250PVIF C pr40-r13 drawing and manual, measured on and checked against Lesker's 3D view
kurt-j-lesker/QF63-SAVR C pr40-r12 Lesker spec table and ISO note; measured on and checked against Lesker's 3D view
kurt-j-lesker/QF-SSC-ALM C pr40-r12 KF/ISO standard and Lesker spec page; checked against Lesker's 3D view
kurt-j-lesker/VPZL-450 C pr40-r11 Lesker drawing; checked against Lesker's 3D view
kurt-j-lesker/RF450X275 C pr40-r11 Lesker drawing; checked against Lesker's 3D view
kurt-j-lesker/FN-0275 C pr40-r11 Lesker drawing; checked against Lesker's 3D view
kurt-j-lesker/F0275X000N C pr40-r11 Lesker drawing; checked against Lesker's 3D view
kurt-j-lesker/GA-0450 C pr40-r11 Lesker drawing; checked against Lesker's 3D view
kurt-j-lesker/GA-0275 C pr40-r11 Lesker drawing; checked against Lesker's 3D view
kurt-j-lesker/HBS31224200 C pr40-r11 ASME B18.2 and Lesker page; checked against Lesker's 3D view
kurt-j-lesker/HSS25028125P-7 S pr40-r11 ASME B18.3 set screw at the catalog length; nut and washer from HBS25028138 (no 3D view)
kurt-j-lesker/QF40XVC100 C pr40-r12 KF standard and Lesker spec page; checked against Lesker's 3D view
kurt-j-lesker/QF40-150-6X C pr40-r12 KF standard and Lesker spec page; checked against Lesker's 3D view
kurt-j-lesker/QF40-150-SB C pr40-r12 KF standard and Lesker spec page; checked against Lesker's 3D view
kurt-j-lesker/QF40XQF25 C pr40-r12 KF standard and Lesker spec page; checked against Lesker's 3D view
kurt-j-lesker/QF25XQF16 C pr40-r12 KF standard and Lesker spec page; checked against Lesker's 3D view
kurt-j-lesker/QF25-100-SRV C pr40-r12 KF standard and Lesker spec page; checked against Lesker's 3D view
kurt-j-lesker/QF25-100-C C pr40-r12 Lesker's 3D view and turntable video; lip bounded +-0.5 by the photo test
kurt-j-lesker/QF16-075-SRV C pr40-r12 KF standard and Lesker spec page; checked against Lesker's 3D view
kurt-j-lesker/QF16-075-C C pr40-r12 Lesker's 3D view and turntable video
kurt-j-lesker/C41411000 C pr40-r13 Edwards manual Table 2, the rest measured on Lesker's 3D view
kurt-j-lesker/SE024D3XX C pr40-r13 drawing, checked against Lesker's 3D view
kurt-j-lesker/ASVQF25-24DC D pr40-r13 drawing and MKS's rebuild video
kurt-j-lesker/CV0150SVQF C pr40-r13 drawing, ports measured on and checked against Lesker's 3D view
kurt-j-lesker/KJL275808 D pr40-r13 manual and calibrated photos
kurt-j-lesker/MH-QF-B24 C pr40-r12 Lesker spec page and bend rule; checked against Lesker's 3D view
agilent/IDP3B01 C pr40-int {CK}; drawing S5215 vector paths, Figure 17 renders, COLMAP (pr40-r17)
vaisala/225220SP D r1 Vaisala guide figure
vaisala/DMT153A2AA1A1A0A0N C r1 checked against Vaisala STEP
mks-instruments/AA01A13TGAS3B00000 D pr40-r13 drawing and fitted images; MKS offers no 3D or DXF for any AA01A (checked signed in, issue 59) (option)
mks-instruments/0248D-10000SV C i59 checked against MKS's own 248A STEP (the 248D page's 3D Model Files, cached privately; body fixed from it, tight gates in part.yaml for outline='cad'); manual figure and fitted photos (pr40-r13) (option)
kurt-j-lesker/QF40-150-C C pr40-r12 shared: KF standard and Lesker spec page; checked against Lesker's 3D view
kurt-j-lesker/QF40-150-SRV C pr40-r12 shared: KF standard and Lesker spec page; checked against Lesker's 3D view
kurt-j-lesker/HBS25028138 C pr40-r11 shared: ASME B18.2 and Lesker page; checked against Lesker's 3D view
swagelok/SS-400-3 C i50 checked against Swagelok's STEP (TraceParts, cached privately; arms and thread relief fixed from it, tight gates in part.yaml); Swagelok catalog drawing MS-01-140, cutaways and photos (pr40-r14)
swagelok/SS-400-4 D pr40-r14 Swagelok catalog drawing; cutaways and photos
swagelok/SS-400-61 D pr40-r14 Swagelok catalog drawing; cutaways and photos
swagelok/SS-400-1-2 D pr40-r14 Swagelok catalog drawing; cutaways and photos
swagelok/SS-4C-1_3 D pr40-r14 Swagelok catalog MS-01-176; photos
swagelok/SS-4FW-7 D pr40-r14 Swagelok catalog MS-01-92; photos
swagelok/SS-SS4 D pr40-r14 Swagelok catalog MS-01-142; photos
swagelok/6LVV-DPS4-C D pr40-r14 Swagelok catalog MS-01-165; photos
swagelok/6LVV-DPS4-O D pr40-r14 Swagelok catalog MS-01-165; photos
swagelok/6LVV-DPS4-CM-2 D pr40-r14 Swagelok catalog MS-01-165 with its switch; photos
swagelok/6LVV-DPLS4 D pr40-r14 Swagelok catalog MS-01-165; photos
alicat/MC-1SLPM-D-DB9M D pr40-r18 vector drawing, calibrated photos and video SfM (IoU 0.994 to 0.996)
alicat/MC-2SLPM-D-DB9M D pr40-r18 vector drawing, calibrated photos and video SfM (IoU 0.994 to 0.996)
alicat/MC-100SCCM-D-DB9M D pr40-r18 vector drawing, calibrated photos and video SfM (IoU 0.994 to 0.996)
agilent/KASW025025 S pr40-r17 KF25 and Swagelok standard profiles at Agilent's listed 1.47 in. length; neck and hex estimated
mcmaster-carr/5537T902 C pr40-int {CK}; drawing and viewer mesh (r3)
mcmaster-carr/5537T536 C pr40-int {CK}; viewer mesh (r3)
mcmaster-carr/5537T67 C pr40-int {CK}; viewer mesh (r3)
mcmaster-carr/5537T983 C pr40-int {CK}; viewer mesh (r3)
mcmaster-carr/92095A226 C pr40-int {CK}; McMaster table (r3)
mcmaster-carr/92095A240 C pr40-int {CK}; McMaster table (r3)
mcmaster-carr/92095A242 C pr40-int {CK}; McMaster table (r3)
mcmaster-carr/92095A286 C pr40-int {CK}; McMaster table (r3)
mcmaster-carr/92095A290 C pr40-int {CK}; McMaster table (r3)
mcmaster-carr/91292A125 C pr40-int {CK}; ISO 4762 M5 x 12, drawn in groups/gas.py (BOM G99)
mcmaster-carr/91292A126 C pr40-int {CK}; ISO 4762 M5 x 16, drawn in groups/gas.py (BOM G58)
mcmaster-carr/91292A127 C pr40-int {CK}; ISO 4762 M5 x 18, drawn in groups/gas.py (BOM G97)
mcmaster-carr/91292A128 C pr40-int {CK}; ISO 4762 M5 x 20, drawn in groups/gas.py (BOM G96)
mcmaster-carr/92196A198 C pr40-int {CK}; ASME B18.3 8-32 x 7/8, drawn in groups/gas.py (BOM G98)
mcmaster-carr/93625A200 C pr40-int {CK}; ISO 10511 M5 locknut, drawn in groups/gas.py (BOM G79)
automationdirect/SCE-16H1208LP C r3 Saginaw STEP
automationdirect/SCE-16P12 C r3 STEP
automationdirect/DN-R35S1-2 S r3 EN 60715 profile
automationdirect/CWBS12-33-30C03 C r3 WEG STEP outline
automationdirect/FAZ-C20-2-NA-L C r3 Eaton STEP outline
automationdirect/FAZ-C6-2-NA-L C r3
automationdirect/DN-T12-A C r3 STEP outline
automationdirect/DN-EC1210MN C r3
automationdirect/DN-G10-10 C r3
automationdirect/DN-EB35MN C r3
nofolder:91116A150 D r3 page dimensions
mean-well/HDR-150-24 C r3 Mean Well STEP outline
omron/E5CC-QX2ASM-800 C pr40-int {CKI}; Omron vector drawing and video frames (pr40-r15)
tdk-lambda/Z20-10-U C pr40-int {CK}; TDK-Lambda vector drawing and video frames (pr40-r15)
labjack/T7 C r3 LabJack STEP
nofolder:92095A190 D r3 McMaster page
mti/OTF-1200X-S D pr40-r1 MTI module drawings, photos and a walk-around video (IoU 0.922 to 0.972)
mti/TQ25D1000 D pr40-r1 MTI dimensioned page
mti/FL25 D pr40-r1 MTI's two FL25 drawings
heatwave-labs/102746 D pr40-r2 HeatWave dimensioned drawing; photo and video fits, scored per view
nofolder:HeatWave-101689-01 D r9 drawing
nofolder:HeatWave-101470-03 D r9 catalog table
nofolder:HeatWave-101471-01 D r9 catalog table
nofolder:AccuGlass-100800 C r9 vendor STEP
nofolder:AccuGlass-100970 C r9 vendor STEP
nofolder:AccuGlass-100980 C r9 vendor STEP
nofolder:AccuGlass-100990 C r9 vendor STEP
nofolder:AccuGlass-101000 C r9 vendor STEP
nofolder:AccuGlass-210003 S r9 ASME B18.3
nofolder:AccuGlass-210005 S r9 ASME B18.3
nofolder:AccuGlass-210426 D r9 catalog dimensions
""",
'In-situ characterization': f"""
edmund-optics/62-932 C r4 STEP
edmund-optics/14-871 C r4 Allied Vision STEPs
edmund-optics/73-830 D r4 Edmund drawing
edmund-optics/66-855 S r4 envelope
edmund-optics/19-346 C r4 STEP
edmund-optics/65-205 C r4 STEP
thorlabs/TR6 C r4 STEP
edmund-optics/63-442 C r4 STEP
kurt-j-lesker/VPZL-275Q C pr40-r11 Lesker drawing; checked against Lesker's 3D view
kurt-j-lesker/VZCUA38 D pr40-r11 Lesker page and drawing (annealed ID 39.19); Lesker's 3D view shows a generic gasket
thorlabs/SM2RR C r4 STEP
thorlabs/PH6 C r4 STEP
thorlabs/BA2 C r4 STEP
thorlabs/SS25S050 C r4 STEP
thorlabs/SH25S050 S r4 ASME B18.3
thorlabs/SH25S075 S r4 ASME B18.3
thorlabs/SH6MS10 S r4 ISO 4762
mcmaster-carr/91828A251 C pr40-int {CK}; ISO 4032 (r4)
kurt-j-lesker/HBS25028138 C pr40-r11 ASME B18.2 and Lesker page; checked against Lesker's 3D view
kurt-j-lesker/HCUU2528-175S4 S pr40-r11 ASME B18.3 set screw at the catalog length; nut and washer from HBS25028138
ci-precision/MK2-M5 P pr40-r10 photo-fitted reconstruction (two maker's photos; published 80 mm spacing, NW10 and S35 sizes) (option)
thorlabs/CPS635R D r4 drawing (option)
thorlabs/KAD11F C r4 STEP (option)
thorlabs/PDA100A2 C r4 STEP (option)
wasatch-photonics/WP-532X-F13-C-IC C r4 STEP (option)
ocean-optics/ORP-532-B D pr40-r9 Ocean drawings CD_ORP-XXX and CD_ORP-LWD-47, plus calibrated photo fits (option)
""",
'Mechanical testing': f"""
transducer-techniques/GSO-100 D pr40-r7 maker's drawing; twelve photos of six units calibrated against it
transducer-techniques/GSO-1K D pr40-r7 maker's drawing; twelve photos of six units calibrated against it
accu-glass/112056 C r5 drawing; STEP check 0.08 %
accu-glass/100201 C r5 STEP check 1.9 %
accu-glass/100791 C r5 STEP check (option)
accu-glass/100330 D r5 maker's drawing
accu-glass/101040 S r5 envelope
kurt-j-lesker/QF50-200-T C pr40-r12 KF standard and Lesker spec page; checked against Lesker's 3D view
kurt-j-lesker/QF50XQF40 C pr40-r12 Lesker drawing (43.18 long; Lesker's CAD has 39.878, selectable in build.py); checked against Lesker's 3D view
kurt-j-lesker/QF40-150-C C pr40-r12 KF standard and Lesker spec page; checked against Lesker's 3D view
kurt-j-lesker/QF40-150-SRV C pr40-r12 KF standard and Lesker spec page; checked against Lesker's 3D view
kurt-j-lesker/QF50-200-C C pr40-r12 KF standard and Lesker spec page; checked against Lesker's 3D view
kurt-j-lesker/QF50-200-SRV C pr40-r12 KF standard and Lesker spec page; checked against Lesker's 3D view
omega/KMQIN-062U-24 D pr40-r8 Omega SMPW and HGJMQIN connector drawings; photo silhouette fits for the molded plug
thorlabs/DRV225 C r5 STEP check
thorlabs/MTS25_M-Z8 C r5
thorlabs/PAS005 C r5
thorlabs/KB25_M C r5
thorlabs/MB3060_M C r5
thorlabs/AV4_M C r5
thorlabs/CS165MU_M C r5
nofolder:SM1A10Z D r5 lumped with CS165MU/M; part.yaml: SM1A10Z drawing
thorlabs/M530L4 C r5
thorlabs/SM2F32-A C r5
edmund-optics/63-729 C r5
panasonic/HL-G103-S-J C r5
nofolder:1986K22 S r5 envelope from a search listing
mcmaster-carr/92196A146 C pr40-int {CK}; ISO/ASME screw (r5)
mcmaster-carr/92196A148 C pr40-int {CK}; ISO/ASME screw (r5)
mcmaster-carr/92196A151 C pr40-int {CK}; ISO/ASME screw (r5)
mcmaster-carr/91292A113 C pr40-int {CK}; ISO 4762 (r5)
thorlabs/SH4MS06 S r5
thorlabs/SH4MS10 S r5
thorlabs/SH4MS16 S r5
thorlabs/SH4MS30 S r5
thorlabs/SH4MS40 S r5
thorlabs/SH6MS10 S r5
thorlabs/SH6MS16 S r5
thorlabs/SH6MS20 S r5
kla/G200X P pr40-r3 joint bundle adjustment over KLA's renders, video (SfM) and NSYSU's photo, silhouette IoU 0.92 to 0.98; width from the site guide (option)
ta-instruments/DMA850 P pr40-r4 rev B: brochure images, videos and TA CAD images; site-guide envelope; validation IoU 0.945 / 0.959 (option)
netzsch/TMA512-Hyperion-Supreme P pr40-r5 NETZSCH renders and videos (camera and silhouette fits), IoU 0.92 to 0.97 closed; site-preparation sheet still wanted (option)
""",
'Robotics': """
universal-robots/ur12e-1300 C r6 UR's own ROS 2 meshes
mobile-industrial-robots/mir250 D pr40-r16 MiR user guide figures and spec; DFKI (third-party) mesh and video as checks
enabled-robotics/102450 D pr40-r16 ER-FLEX spec-sheet drawing; joint fit to brochure renders and unboxing video (tower at the rear)
robotiq/hnd-grp C r6 Robotiq STEP check
robotiq/grp-es-cpl-077 C r6 Robotiq STEP check
intel-realsense/82635dsd405 C r6 Intel's own mesh
mobile-industrial-robots/mir-charge-48v D pr40-r16 IDEC dimensioned image and operating-guide figure; MiR render calibrated by vanishing points
""",
'Control and safety': f"""
automationdirect/P1-540 C r7 maker's STEP
automationdirect/P1-16ND3 C r7
automationdirect/P1-08TD2 C r7
automationdirect/P1-04THM C r7
automationdirect/P1-08ADL-1 C r7
automationdirect/SE3-SW8U C r7
automationdirect/CWBS9-33-30C03 C r7
mean-well/SDR-240-24 C r7
mean-well/SDR-120-24 C r7
mean-well/DDR-30G-5 C r7
mean-well/DRC-100B C r7
banner/XS26-2 C r7
banner/XS16SI C r7
banner/XS2SO C r7
automationdirect/PSD25-0P-0145H C r7
automationdirect/DN-T12-A C r7
automationdirect/DN-QG12 C r7
automationdirect/DN-EB35 C r7
banner/TL50GYRAQ D r7 datasheet drawing (STEP is a sibling)
automationdirect/WMZS1C04 D r7 drawing
automationdirect/WMZT2C10 D r7 drawing
automationdirect/SCE-30P24 C r7 STEP
automationdirect/SCE-30H2408LP C r7 STEP
automationdirect/DN-R35S1 D r7 drawing
automationdirect/T1-1515W-1 C r7 STEP channel; fingers from photos
waveshare/PI5-CASE-DIN-RAIL-B D r7 dimension image
idec/XW1E-BV402M-R D pr40-r15 IDEC vector drawing; video frames
idec/FB1W-111Y D pr40-r15 IDEC vector drawing; video frames
idec/FB1W-111Z D pr40-r15 IDEC vector drawing; video frames
idec/HW1B-M1F10-S D pr40-r15 IDEC catalog drawing; video frames
macurco/GD-6 P pr40-r6 video SfM, keyboard-scaled, plus nine product photos with fitted cameras; validated per view (published height and depth)
macurco/OX-6 P pr40-r6 video SfM, keyboard-scaled, plus nine product photos with fitted cameras; validated per view (published height and depth)
dwyer/ADPS-08-2-N D r7 Dwyer drawing
matheson/1179F C r7 drawing and STEP
sherwood/807435065 D r7 drawing
mcmaster-carr/2283T1 C pr40-int {CK}; McMaster table (r7)
mcmaster-carr/14035T22 D r7 McMaster table
mcmaster-carr/7592T663 C pr40-int {CK}; McMaster table (r7)
accuform/MCHL273VA D r7 listing and family values
labconco/3887320 D r7 manual figures
labconco/3924401 D r7 manual figure
power-sonic/PS-1270F2 D r7 datasheet drawing
thorlabs/SH6MS10 S r7 ISO 4762
""",
}
EXCLUDED = {  # library folders deliberately left out, with the reason
 'swagelok/SS-400-9':'not used in the current layout (part.yaml)',
 'thorlabs/MB3030_M':'superseded by MB3060/M (task 5)',
 'swagelok/SS-CHS8-1-3':'SF25 merged into G112 (qty 0), not placed in the room model',
 # PR 40 integration pass: the gas-panel screws and nut got part numbers and a privately cached maker's STEP,
 # but no model places them yet (the growth model draws generic M5 and 8-32 stand-ins)
}
# Rule 3: fit tables in the run reports, for parts whose part.yaml states nothing usable (same rules as above).
REPORT_UNC = {  # part: ([values in %], source)
 'mti/FL25': ([0.0], "pr40-r1 report fit table: every FL25 size read off MTI's two drawings (+- column 'drawing')"),
}
ALIAS = {  # part.yaml says the geometry and its fit are in the other part's part.yaml
 'transducer-techniques/GSO-1K': 'transducer-techniques/GSO-100',
 'macurco/OX-6': 'macurco/GD-6',
}
order=['Growth','In-situ characterization','Mechanical testing','Robotics','Control and safety']

# ---- fit uncertainty from part.yaml -------------------------------------------------------------------------
DIFF_KEY = re.compile(r'^(diff_pct|difference_pct|pct_diff|envelope_pct_diff|err_pct|error_pct|\w+_error_pct|model_vs_\w+_pct)$')
PCT_TEXT_KEYS = ('deviation', 'difference')
VAL_KEYS = ('value', 'value_mm', 'model', 'model_mm', 'fitted_mm', 'nominal_mm')
UNC_KEYS = ('uncertainty', 'uncertainty_mm', 'unc_mm', 'pm', 'pm_mm', 'sigma', 'sigma_mm', 'u_mm')
FIT_KEYS = ('fit_in', 'fit_mm', 'fit')
REL_KEYS = ('rel_sd_pct', 'rel_unc_pct', 'uncertainty_pct')
NUM = re.compile(r'[-+]?\d+(?:\.\d+)?')
PCT = re.compile(r'([-+]?\d+(?:\.\d+)?)\s*%')
PM = r'(?:\+-|\+/-|\u00b1)'
FIT = re.compile(r'^\s*([-+]?\d+(?:\.\d+)?)\s*' + PM + r'\s*(\d+(?:\.\d+)?)')
SKIP_PATH = ('volume', 'mass', 'weight', 'price')

def _isnum(v): return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)

def _nums(v):
    if _isnum(v): return [abs(float(v))]
    if isinstance(v, str): return [abs(float(x)) for x in NUM.findall(v)]
    if isinstance(v, list): return [x for e in v for x in _nums(e)]
    if isinstance(v, dict): return [x for e in v.values() for x in _nums(e)]
    return []

def _unc_of(u):
    if _isnum(u): return abs(float(u))
    if isinstance(u, str):
        s = u.strip().lower()
        if s.startswith(('exact', 'published', 'drawn')): return 0.0
        m = re.match(r'^' + PM + r'\s*(\d+(?:\.\d+)?)\s*(mm)?(?![\w%\u00b0])', s)
        if m: return float(m.group(1))
    return None

def _walk(o, path, diffs, pms):
    if isinstance(o, dict):
        skip = any(s in q for q in path for s in SKIP_PATH)
        unit = str(o.get('unit', 'mm')).strip().lower()
        v = next((o[k] for k in VAL_KEYS if _isnum(o.get(k))), None)
        u = next((_unc_of(o[k]) for k in UNC_KEYS if k in o and _unc_of(o[k]) is not None), None)
        if not skip and v is not None and u is not None and unit in ('mm', '') and abs(v) >= 1 and u <= 0.5 * abs(v):
            pms.append(100 * u / abs(v))
        for k in FIT_KEYS:
            m = FIT.match(o[k]) if isinstance(o.get(k), str) and not skip else None
            if m and float(m.group(1)) != 0 and float(m.group(2)) <= 0.5 * abs(float(m.group(1))):
                pms.append(100 * float(m.group(2)) / abs(float(m.group(1))))
        for k, val in o.items():
            p = path + (str(k).lower(),)
            sk = any(s in q for q in p for s in SKIP_PATH)
            if str(k) in REL_KEYS and not sk:
                pms.extend(x for x in _nums(val) if x <= 50)
            elif DIFF_KEY.match(str(k)) and not sk:
                diffs.extend(_nums(val))
            elif str(k) in PCT_TEXT_KEYS and isinstance(val, str) and not sk:
                diffs.extend(abs(float(x)) for x in PCT.findall(val))
            else:
                _walk(val, p, diffs, pms)
    elif isinstance(o, list):
        for e in o: _walk(e, path, diffs, pms)

def fit_uncertainty(pid):
    """(median pct or None, source text) for one registry entry."""
    if pid in REPORT_UNC:
        vals, src = REPORT_UNC[pid]
        return statistics.median(vals), f"{src} (n={len(vals)}, max {max(vals):.2f})"
    if pid.startswith('nofolder:'):
        return None, 'no part.yaml; nothing stated'
    d = yaml.safe_load(open(LIB + ALIAS.get(pid, pid) + '/part.yaml'))
    diffs, pms = [], []
    _walk(d, (), diffs, pms)
    via = f" of {ALIAS[pid]} (same geometry)" if pid in ALIAS else ''
    vals = pms + diffs
    if vals:
        kinds = ' and '.join(w for w, v in (('+- of fitted dimensions', pms), ('fidelity rows', diffs)) if v)
        return statistics.median(vals), f"part.yaml{via}: {kinds} (n={len(pms)}+{len(diffs)}, max {max(vals):.2f})"
    return None, 'nothing stated in part.yaml'

# ---- class counts (unchanged printout) ----------------------------------------------------------------------
used=set(); tab={}; rows=[]; unc_by={}
for k in order:
    seen=set(); c=collections.Counter(); unc_by[k]=[]
    for line in G[k].strip().splitlines():
        pid,cls=line.split()[:2]
        assert cls in 'CDPS', line
        assert pid not in seen, (k,pid); seen.add(pid); c[cls]+=1
        if not pid.startswith('nofolder:'):
            assert os.path.exists(LIB+pid+'/part.yaml'), pid
            used.add(pid)
        u, src = fit_uncertainty(pid)
        if u is not None: unc_by[k].append(u)
        rows.append({'subsystem': k, 'part': pid, 'class': cls, 'basis': line.split(None, 2)[2],
                     'fit_uncertainty_pct': '' if u is None else f'{u:.3g}', 'uncertainty_source': src})
    tab[k]=c
folders={os.path.dirname(f).replace(LIB,'') for f in glob.glob(LIB+'*/*/part.yaml')}
print('library folders:',len(folders),' counted:',len(used),' excluded:',len(EXCLUDED))
print('not covered and not excluded:', sorted(folders-used-set(EXCLUDED)))
assert not folders-used-set(EXCLUDED), 'every part.yaml folder must be counted or excluded'
tot=collections.Counter()
for k in order:
    c=tab[k]; n=sum(c.values()); tot.update(c)
    print(f"{k:28s} n={n:3d} C={c['C']:3d} ({100*c['C']/n:4.0f}%) D={c['D']:3d} ({100*c['D']/n:4.0f}%) P={c['P']:3d} ({100*c['P']/n:4.0f}%) S={c['S']:3d} ({100*c['S']/n:4.0f}%)")
n=sum(tot.values())
print(f"{'All (part counted once per subsystem)':28s} n={n:3d} C={tot['C']} ({100*tot['C']/n:.0f}%) D={tot['D']} ({100*tot['D']/n:.0f}%) P={tot['P']} ({100*tot['P']/n:.0f}%) S={tot['S']} ({100*tot['S']/n:.0f}%)")
# distinct parts across subsystems (a shared part has the same class everywhere; assert it)
cls_of={};
for k in order:
    for line in G[k].strip().splitlines():
        pid,cls=line.split()[:2]
        if pid in cls_of: assert cls_of[pid]==cls,(pid,cls_of[pid],cls)
        cls_of[pid]=cls
d=collections.Counter(cls_of.values()); n=sum(d.values())
print('distinct', n, {k:(v, round(100*v/n,1)) for k,v in d.items()})
shared=[p for p in cls_of if sum(p in [l.split()[0] for l in G[k].strip().splitlines()] for k in order)>1]
print('shared:', shared)
est=[p for p,c in cls_of.items() if c=='S' and any(w in ' '.join(l for k in order for l in G[k].splitlines() if l.startswith(p+' ')) for w in ('estimate','envelope','assumed','agent-proposed'))]
print('S estimates/envelopes:', est)
opts=[l.split()[0] for k in order for l in G[k].strip().splitlines() if '(option)' in l or 'option' in l.split(' ',3)[-1]]
print('options:', opts)

# ---- class shares and fit uncertainty per subsystem, and the per-part table ---------------------------------
print('\nclass shares and median fit uncertainty (parts with a stated uncertainty only):')
def _med(v): return f"{statistics.median(v):5.2f} %" if v else '    -  '
for k in order:
    c=tab[k]; n=sum(c.values()); v=unc_by[k]
    top=max((r for r in rows if r['subsystem']==k and r['fit_uncertainty_pct']!=''), key=lambda r: float(r['fit_uncertainty_pct']), default=None)
    print(f"{k:28s} n={n:3d} " + ' '.join(f"{x}={100*c[x]/n:3.0f}%" for x in 'CDPS') +
          f"  median fit unc {_med(v)} (stated for {len(v)} of {n})" +
          (f"; largest {float(top['fit_uncertainty_pct']):.2f} % ({top['part']})" if top else ''))
uniq={}
for r in rows:
    if r['fit_uncertainty_pct']!='': uniq[r['part']]=float(r['fit_uncertainty_pct'])
print(f"{'All, distinct parts':28s} n={len(cls_of):3d} " + ' '.join(f"{x}={100*d[x]/len(cls_of):3.0f}%" for x in 'CDPS') +
      f"  median fit unc {_med(list(uniq.values()))} (stated for {len(uniq)} of {len(cls_of)})")
for x in 'CDPS':
    v=[uniq[p] for p,c in cls_of.items() if c==x and p in uniq]
    print(f"  class {x}: median fit unc {_med(v)} (stated for {len(v)} of {d[x]})")
with open(OUT_CSV, 'w', newline='') as f:
    w=csv.DictWriter(f, fieldnames=['subsystem','part','class','basis','fit_uncertainty_pct','uncertainty_source'], lineterminator='\n')
    w.writeheader(); w.writerows(rows)
print('wrote', OUT_CSV.relative_to(ROOT), len(rows), 'rows')
