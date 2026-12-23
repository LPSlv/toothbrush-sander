"""Checks on simulate.py: hand formula, time step, settling, and how much the assumed numbers matter."""
import sys, numpy as np
from simulate import run, R_CONE as R, MU
which = sys.argv[1]
if which == "formula":
    # At resonance the drive stalls against dry friction when 4/pi * mu*F*r = T0
    F = np.linspace(.2, 1.2, 21); r = run(["cone"]*21, F, [0]*21, T=.6)
    F_sim = F[r["swing_deg"] > 1.1].max(); F_th = np.pi/4 * r["cap_mNm"][0]*1e-3 / (MU * R)
    print(f"weak-drive stall force, cone: sim {F_sim:.2f} N, formula {F_th:.2f} N; torque caps weak {r['cap_mNm'][0]:.1f} mNm")
    F = np.linspace(3, 8, 21); r = run(["cone"]*21, F, [1]*21, T=.6)
    print(f"strong-drive stall force, cone: sim {F[r['swing_deg']>1.1].max():.2f} N, formula {np.pi/4*r['cap_mNm'][0]*1e-3/(MU*R):.2f} N; cap {r['cap_mNm'][0]:.1f} mNm")
if which == "step":
    c = [("cone",.5,0),("disc",.5,0),("cone",2,1),("disc",2,1),("flat",1,1),("flat",2,1)]
    for dt,T in ((2e-6,.35),(1e-6,.35),(2e-6,1.0)):
        r = run(*zip(*c), dt=dt, T=T); print(f"dt={dt:.0e} T={T}", "swing", r["swing_deg"].round(2), "touch", r["touch"].round(2), "W", r["power_W"].round(3))
if which == "assume":
    c = [("cone",.5,0),("disc",.5,0),("flat",.5,0),("cone",2,1),("disc",2,1),("flat",2,1)]
    print("cases", c)
    for kw in ({}, dict(Jh=250e-9), dict(Jh=500e-9), dict(mu=.4), dict(mu=.8), dict(Jstock=105e-9), dict(Jstock=205e-9), dict(retune=True)):
        r = run(*zip(*c), **kw); print(f"{str(kw):22} swing", r["swing_deg"].round(1), "touch", r["touch"].round(2), "peak/mean", r["peak_ratio"].round(1))
if which == "stall":
    F = np.array([.25,.35,.5,.65,.8,1,1.2,1.4,1.7,2,2.5,3,3.5,4,4.5,5,6,7,8,9,10,12]); n = len(F)
    for h in ("cone", "disc", "flat"):
        for s in (0, 1):
            r = run([h]*n, F, [s]*n); ok = r["swing_deg"] > 1.1; print(f"{h:5} {'strong' if s else 'weak':6} still moving at {F[ok].max() if ok.any() else 0} N, stalled at {F[~ok].min()} N")
