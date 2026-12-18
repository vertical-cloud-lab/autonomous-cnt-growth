import CoolProp, CoolProp.CoolProp as CP
print("# CoolProp", CoolProp.__version__)
print("p_kPa,T_C,density_kg_m3,cp_J_kgK,k_W_mK,mu_Pa_s,nu_m2_s,Pr")
for p in (101325.0, 300000.0):
    for T in range(15, 61, 5):
        TK = T + 273.15
        d = CP.PropsSI("D", "T", TK, "P", p, "Water")
        cp = CP.PropsSI("C", "T", TK, "P", p, "Water")
        k = CP.PropsSI("L", "T", TK, "P", p, "Water")
        mu = CP.PropsSI("V", "T", TK, "P", p, "Water")
        Pr = CP.PropsSI("Prandtl", "T", TK, "P", p, "Water")
        print(f"{p/1000:.3f},{T},{d:.3f},{cp:.1f},{k:.4f},{mu:.4e},{mu/d:.4e},{Pr:.3f}")
