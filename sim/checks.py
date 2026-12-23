"""Checks on simulate.py: hand formula, time step, settling, and how much the assumed numbers matter."""
import sys, numpy as np
from simulate import run, R, MU
which = sys.argv[1]
if which == "formula":
    # At resonance the drive stalls against dry friction when 4/pi * mu*F*r = T0
    F = np.linspace(.2, 1.2, 21); r = run(["barrel"]*21, F, [0]*21, T=.6)
    F_sim = F[r["swing_deg"] > 1.1].max(); F_th = np.pi/4 * r["cap_mNm"][0]*1e-3 / (MU * R)
    print(f"weak-drive stall force, barrel: sim {F_sim:.2f} N, formula {F_th:.2f} N; torque caps weak {r['cap_mNm'][0]:.1f} mNm")
    F = np.linspace(3, 8, 21); r = run(["barrel"]*21, F, [1]*21, T=.6)
    print(f"strong-drive stall force, barrel: sim {F[r['swing_deg']>1.1].max():.2f} N, formula {np.pi/4*r['cap_mNm'][0]*1e-3/(MU*R):.2f} N; cap {r['cap_mNm'][0]:.1f} mNm")
if which == "step":
    c = [("barrel",.5,0),("disc",.5,0),("barrel",2,1),("disc",2,1),("flat",1,1),("flat",2,1)]
    for dt,T in ((2e-6,.35),(1e-6,.35),(2e-6,1.0)):
        r = run(*zip(*c), dt=dt, T=T); print(f"dt={dt:.0e} T={T}", "swing", r["swing_deg"].round(2), "touch", r["touch"].round(2), "W", r["power_W"].round(3))
if which == "assume":
    c = [("barrel",.5,0),("disc",.5,0),("flat",.5,0),("barrel",2,1),("disc",2,1),("flat",2,1)]
    print("cases", c)
    for kw in ({}, dict(Jh=250e-9), dict(Jh=500e-9), dict(mu=.4), dict(mu=.8), dict(retune=True)):
        r = run(*zip(*c), **kw); print(f"{str(kw):22} swing", r["swing_deg"].round(1), "touch", r["touch"].round(2), "peak/mean", r["peak_ratio"].round(1))
