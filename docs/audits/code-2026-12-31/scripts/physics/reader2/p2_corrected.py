"""Stage power for a 950 C and a 750 C substrate: T2's hand correction against the coupled models' factors (committed JSON)."""
import json, math
R=str(__import__('pathlib').Path(__file__).resolve().parents[6])+'/'
j=lambda p: json.load(open(R+p))
h=j('simulation/integration/xcheck-thermal-flow-power/out/crosscheck.json')['hand_calculations']
t2=h['run2_convection_on_run1_stage']; i750=h['run1_interpolated_750C_substrate']
run1_950=j('simulation/thermal-fea/out/cell/coarse/h2ar60_950_bare.json')['result']['energy_W']['heater']
c=lambda n: j(f'simulation/coupled-cht/out/cht/{n}.json')['heater_W']
ray=(c('rays_byua_3x4')+c('rays_byua_4x6'))/2/c('base_byua')
two=j('simulation/coupled-cht/out/coupled/coupled_h2ar60_1800.json')
two_W=[r for r in two['history']][-1]['heater_W'] if isinstance(two.get('history'),list) else None
f=[c('base_h2ar60')/run1_950, c('base_h2ar60')*ray/run1_950, c('base_byua')*ray/run1_950]
print(f"T2 factor at the 950 C set point: {t2['run1_heater_if_run2_convection_950_W']/run1_950:.2f}; coupled H2/Ar (24 dirs) {f[0]:.2f}; "
      f"with the 48/96-direction correction x{ray:.3f}: H2/Ar {f[1]:.2f}, BYU A {f[2]:.2f}; two-way at 1800 s {135.27/run1_950:.2f}")
R950=t2['run1_heater_if_run2_convection_950C_substrate_W']/t2['current_950C_substrate_A']**2
R750=t2['run1_heater_if_run2_convection_750C_substrate_W']/t2['current_750C_substrate_A']**2
lo,hi=min(f[0],f[1]),max(f[2],135.27/run1_950)
for name,P1,Rr,T2P,T2I in (("950 C substrate",t2['run1_heater_for_950C_substrate_W'],R950,t2['run1_heater_if_run2_convection_950C_substrate_W'],t2['current_950C_substrate_A']),
                           ("750 C substrate",i750['heater_W'],R750,t2['run1_heater_if_run2_convection_750C_substrate_W'],t2['current_750C_substrate_A'])):
    print(f"{name}: run 1 {P1:.1f} W; T2 {T2P:.0f} W, {T2I:.1f} A; coupled factors {lo:.2f}-{hi:.2f}: {P1*lo:.0f}-{P1*hi:.0f} W, "
          f"{math.sqrt(P1*lo/Rr):.1f}-{math.sqrt(P1*hi/Rr):.1f} A (R {Rr:.3f} ohm); margin on 20 A {100*(1-math.sqrt(P1*hi/Rr)/20):.0f}-{100*(1-math.sqrt(P1*lo/Rr)/20):.0f} %")
sh=h['coil_share_run1_950']; s_lo,s_hi=min(sh.values()),max(sh.values())
P=t2['run1_heater_for_950C_substrate_W']
print(f"water at a 950 C substrate (run 1 coil shares {s_lo:.2f}-{s_hi:.2f}): T2 {s_lo*t2['run1_heater_if_run2_convection_950C_substrate_W']:.0f}-{s_hi*t2['run1_heater_if_run2_convection_950C_substrate_W']:.0f} W; coupled {s_lo*P*lo:.0f}-{s_hi*P*hi:.0f} W")
