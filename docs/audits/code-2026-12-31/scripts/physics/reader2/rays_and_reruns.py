"""fvDOM direction count and ORC reruns against the runner cases behind the video's coupon numbers (committed JSON)."""
import json
O=str(__import__('pathlib').Path(__file__).resolve().parents[6])+'/simulation/coupled-cht/out/cht/'
j=lambda n: json.load(open(O+n+'.json'))
print("case                    dirs  iters  heater_W  out_W   coupon center  range_K  glass max  conv(last 200 it, K)")
for n in ('base_byua','rays_byua_3x4','rays_byua_4x6','byua_950_sub15','coupon_15_quartz_1in','byua_950_sub10','coupon_10_quartz_1in','byua_950_coarse_bare','coupon_20_quartz_1in'):
    d=j(n); s=d['spec']; c=d['coupon_top']
    print(f"{n:23s} {4*s['nPhi']*s['nTheta']:4d} {d['time']:6} {d['heater_W']:8.2f} {d['outside_total_W']:7.2f}   {c['center_C']:7.1f}      {c['range_K']:5.1f}   {d['parts']['VP_GLASS']['max_C']:6.1f}    {d['convergence']['change_last_200_it_K']}")
