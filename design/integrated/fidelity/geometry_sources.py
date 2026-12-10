import glob, os, collections
from pathlib import Path
LIB = str(Path(__file__).resolve().parents[3] / 'cad' / 'library') + '/'
# C = maker's (or vendor's) own CAD used or used to check the reconstruction; D = dimensioned drawing, spec table or
# datasheet; P = photos, renders or video (at most one or two documented sizes); S = standard, estimate or envelope.
# Each entry: (library folder or 'nofolder:<PN>', class, source report and basis)
G = {
'Growth': """
kurt-j-lesker/C6-0450 D r1 drawing+spec table
kurt-j-lesker/F0450XQF40 D r1 spec table+standard
kurt-j-lesker/F0450XQF63 D r1 spec table+standard
kurt-j-lesker/AGV0250PVIF D r1 drawing
kurt-j-lesker/QF63-SAVR S r1 dims agent-proposed (report text)
kurt-j-lesker/QF-SSC-ALM P r1 body from photos
kurt-j-lesker/VPZL-450 D r1 spec table
kurt-j-lesker/RF450X275 D r1 drawing
kurt-j-lesker/FN-0275 D r1 drawing
kurt-j-lesker/F0275X000N D r1 drawing
kurt-j-lesker/GA-0450 D r1 drawing
kurt-j-lesker/GA-0275 D r1 drawing
kurt-j-lesker/HBS31224200 D r1 drawing
kurt-j-lesker/HSS25028125P-7 D r1 drawing
kurt-j-lesker/QF40XVC100 D r1 spec table
kurt-j-lesker/QF40-150-6X D r1 drawing
kurt-j-lesker/QF40-150-SB D r1 drawing
kurt-j-lesker/QF40XQF25 D r1 drawing
kurt-j-lesker/QF25XQF16 D r1 drawing
kurt-j-lesker/QF25-100-SRV D r1 spec table+standard
kurt-j-lesker/QF25-100-C P r1 body from photos
kurt-j-lesker/QF16-075-SRV D r1 spec table+standard
kurt-j-lesker/QF16-075-C P r1 body from photos
kurt-j-lesker/C41411000 D r1 drawing
kurt-j-lesker/SE024D3XX P r1 body from photos
kurt-j-lesker/ASVQF25-24DC D r1 drawing
kurt-j-lesker/CV0150SVQF D r1 drawing
kurt-j-lesker/KJL275808 P r1 body from photos
kurt-j-lesker/MH-QF-B24 D r1 spec table
agilent/IDP3B01 D r1 Agilent drawing S5215
vaisala/225220SP D r1 Vaisala guide figure
vaisala/DMT153A2AA1A1A0A0N C r1 checked against Vaisala STEP
mks-instruments/AA01A13TGAS3B00000 D r1 data sheet drawing (option)
mks-instruments/0248D-10000SV D r1 manual figure (option)
kurt-j-lesker/QF40-150-C D r5 shared: product page
kurt-j-lesker/QF40-150-SRV D r5 shared: product page
kurt-j-lesker/HBS25028138 S r4 shared: ASME B18.2
swagelok/SS-400-3 D r2 MS-01-140
swagelok/SS-400-4 D r2
swagelok/SS-400-61 D r2
swagelok/SS-400-1-2 D r2
swagelok/SS-4C-1_3 D r2 MS-01-176
swagelok/SS-4FW-7 D r2 MS-01-92
swagelok/SS-SS4 D r2 MS-01-142
swagelok/6LVV-DPS4-C D r2 MS-01-165
swagelok/6LVV-DPS4-O D r2
swagelok/6LVV-DPS4-CM-2 D r2 switch box estimated
swagelok/6LVV-DPLS4 D r2
alicat/MC-1SLPM-D-DB9M D r2 DOC-SPECS drawing
alicat/MC-2SLPM-D-DB9M D r2
alicat/MC-100SCCM-D-DB9M D r2
agilent/KASW025025 S r2 KF standard flange, body estimated
mcmaster-carr/5537T902 C r3 drawing checked against McMaster's 3-D mesh
mcmaster-carr/5537T536 C r3 viewer mesh
mcmaster-carr/5537T67 C r3 viewer mesh
mcmaster-carr/5537T983 C r3 viewer mesh
mcmaster-carr/92095A226 D r3 McMaster table
mcmaster-carr/92095A240 D r3
mcmaster-carr/92095A242 D r3
mcmaster-carr/92095A286 D r3
mcmaster-carr/92095A290 D r3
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
omron/E5CC-QX2ASM-800 D r3 datasheet
tdk-lambda/Z20-10-U D r3 DigiKey dimensions
labjack/T7 C r3 LabJack STEP
nofolder:92095A190 D r3 McMaster page
mti/OTF-1200X-S D r8 module drawings+page dims; photo fit for details
mti/TQ25D1000 D r8 dimensioned page
nofolder:HeatWave-102746-01 D r9 dimensioned drawing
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
'In-situ characterization': """
edmund-optics/62-932 C r4 STEP
edmund-optics/14-871 C r4 Allied Vision STEPs
edmund-optics/73-830 D r4 Edmund drawing
edmund-optics/66-855 S r4 envelope
edmund-optics/19-346 C r4 STEP
edmund-optics/65-205 C r4 STEP
thorlabs/TR6 C r4 STEP
edmund-optics/63-442 C r4 STEP
kurt-j-lesker/VPZL-275Q D r4 Lesker drawing
kurt-j-lesker/VZCUA38 S r4 ConFlat standard size
thorlabs/SM2RR C r4 STEP
thorlabs/PH6 C r4 STEP
thorlabs/BA2 C r4 STEP
thorlabs/SS25S050 C r4 STEP
thorlabs/SH25S050 S r4 ASME B18.3
thorlabs/SH25S075 S r4 ASME B18.3
thorlabs/SH6MS10 S r4 ISO 4762
mcmaster-carr/91828A251 S r4 ISO 4032
kurt-j-lesker/HBS25028138 S r4 ASME B18.2
kurt-j-lesker/HCUU2528-175S4 S r4 ASME B18.3
ci-precision/MK2-M5 S r4 assumed envelope (option)
thorlabs/CPS635R D r4 drawing (option)
thorlabs/KAD11F C r4 STEP (option)
thorlabs/PDA100A2 C r4 STEP (option)
wasatch-photonics/WP-532X-F13-C-IC C r4 STEP (option)
ocean-optics/ORP-532-B D r4 product sheet; LWD barrel assumed (option)
""",
'Mechanical testing': """
transducer-techniques/GSO-100 D r5 maker's drawing
transducer-techniques/GSO-1K D r5 maker's drawing
accu-glass/112056 C r5 drawing; STEP check 0.08 %
accu-glass/100201 C r5 STEP check 1.9 %
accu-glass/100791 C r5 STEP check (option)
accu-glass/100330 D r5 maker's drawing
accu-glass/101040 S r5 envelope
kurt-j-lesker/QF50-200-T D r5 product page
kurt-j-lesker/QF50XQF40 D r5 product page
kurt-j-lesker/QF40-150-C D r5 product page
kurt-j-lesker/QF40-150-SRV D r5 product page
kurt-j-lesker/QF50-200-C D r5 product page
kurt-j-lesker/QF50-200-SRV D r5 product page
omega/KMQIN-062U-24 D r5 product page; plug envelope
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
mcmaster-carr/92196A146 S r5 ISO/ASME screw
mcmaster-carr/92196A148 S r5
mcmaster-carr/92196A151 S r5
mcmaster-carr/91292A113 S r5
thorlabs/SH4MS06 S r5
thorlabs/SH4MS10 S r5
thorlabs/SH4MS16 S r5
thorlabs/SH4MS30 S r5
thorlabs/SH4MS40 S r5
thorlabs/SH6MS10 S r5
thorlabs/SH6MS16 S r5
thorlabs/SH6MS20 S r5
kla/G200X P r10 camera fit to brochure render, video frames; width from site guide
ta-instruments/DMA850 P r11 brochure images, videos, TA CAD images; site-guide envelope
""",
'Robotics': """
universal-robots/ur12e-1300 C r6 UR's own ROS 2 meshes
mobile-industrial-robots/mir250 D r6 MiR user guide interface; body from DFKI (third-party) mesh
enabled-robotics/102450 D r6 spec-sheet drawing
robotiq/hnd-grp C r6 Robotiq STEP check
robotiq/grp-es-cpl-077 C r6 Robotiq STEP check
intel-realsense/82635dsd405 C r6 Intel's own mesh
mobile-industrial-robots/mir-charge-48v D r6 published size
""",
'Control and safety': """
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
idec/XW1E-BV402M-R D r7 IDEC drawing
idec/FB1W-111Y D r7 IDEC drawing
idec/FB1W-111Z D r7 IDEC drawing
idec/HW1B-M1F10-S S r7 estimates from the family
macurco/GD-6 D r7 manual size line; photos for the front
macurco/OX-6 D r7 manual size line; photos for the front
dwyer/ADPS-08-2-N D r7 Dwyer drawing
matheson/1179F C r7 drawing and STEP
sherwood/807435065 D r7 drawing
mcmaster-carr/2283T1 D r7 McMaster table
mcmaster-carr/14035T22 D r7 McMaster table
mcmaster-carr/7592T663 D r7 McMaster table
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
 'netzsch/TMA512-Hyperion-Supreme':'sources only, no geometry (task 11)',
}
order=['Growth','In-situ characterization','Mechanical testing','Robotics','Control and safety']
used=set(); tab={}
for k in order:
    seen=set(); c=collections.Counter()
    for line in G[k].strip().splitlines():
        pid,cls=line.split()[:2]
        assert cls in 'CDPS', line
        assert pid not in seen, (k,pid); seen.add(pid); c[cls]+=1
        if not pid.startswith('nofolder:'):
            assert os.path.exists(LIB+pid+'/part.yaml'), pid
            used.add(pid)
    tab[k]=c
folders={os.path.dirname(f).replace(LIB,'') for f in glob.glob(LIB+'*/*/part.yaml')}
print('library folders:',len(folders),' counted:',len(used),' excluded:',len(EXCLUDED))
print('not covered and not excluded:', sorted(folders-used-set(EXCLUDED)))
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
