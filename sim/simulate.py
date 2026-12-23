"""Does a sanding head work on a Sonicare? Time-domain model, all cases integrated together.

Handle = driven torsional resonator. Work = compliant contact with Coulomb friction.
SOURCED : 262.5 Hz measured (Lea 2004, PMID 15575438); resonance 256.5 / drive 259 Hz (EP1696818B1);
          11 deg total swing (US7067945B2); Q 25 in air, about 4 under load (US5189751A);
          oscillating inertia 250-500 g mm2 (US8695143B2, a different Philips drive train).
ASSUMED : friction 0.6, contact stiffness, handle mass 0.15 kg, inertia of the stock brush head (155, tried 105 to 205 g mm2), fixed drive
          frequency, and the torque reserve, which is why every result is given for a weak and a strong handle.
"""
import json, pathlib
import numpy as np
root = pathlib.Path(__file__).parents[1]
props = json.load(open(root / "cad/props.json"))
W = 2 * np.pi * 259.0; W0 = 2 * np.pi * 256.5
TH0 = np.radians(5.5); QAIR, QLOAD = 25., 4.
J_STOCK = 155e-9         # complete stock brush head, estimated from its size and density
MU = 0.6; MH = 0.15
PAPER = 0.3e-3
R_CONE = (props["r_base"] + props["r_tip"]) / 2 * 1e-3 + PAPER; R_TIP = props["r_tip"] * 1e-3
H, HALF = 11e-3 + PAPER, 7e-3            # flat pad: distance from the shaft, half width


def run(heads, F, strong, Jhead=None, R=None, Jstock=J_STOCK, Jh=375e-9, mu=MU, retune=False, T=0.35, dt=2e-6, trace=False):
    """arrays of equal length: head in {stock, cone, disc, flat}, press force N, strong bool"""
    heads = np.array(heads); F = np.array(F, float); strong = np.array(strong, bool); n = len(F)
    Jt = np.select([heads == "flat", heads == "stock"], [props["flat_pad"]["J_gmm2"] * 1e-9, Jstock],
                   props["cone_head"]["J_gmm2"] * 1e-9) if Jhead is None else np.array(Jhead, float)
    R = R_CONE if R is None else np.array(R, float)
    J = Jh + Jt; Js = Jh + Jstock; k = Js * W0**2
    w = np.sqrt(k / J) * (W / W0) if retune else np.full(n, W)
    c = Js * W0 / QAIR
    need = lambda Q: TH0 * np.hypot(k - Js * W**2, Js * W0 * W / Q)
    cap = np.where(strong, need(QLOAD), need(QAIR))
    flat, cone = heads == "flat", heads == "cone"
    x = np.linspace(-HALF, HALF, 41)[:, None]
    # total normal stiffness: 2 mm soft foam under the flat pad (its best case), paper on plastic otherwise
    kn = np.where(flat, 1.5e5, 3e5); cn = 2 * 0.3 * np.sqrt(kn * MH)*0.3
    reff = np.where(cone, R, 2 / 3 * R_TIP)
    th = np.zeros(n); om = np.zeros(n); y = -F / kn; vy = np.zeros(n); T0 = np.minimum(cap, need(QAIR))
    N_steps = int(T / dt); start = int(0.7 * N_steps); per = int(round(2 * np.pi / W / dt))
    peak = np.zeros(n); ph = np.zeros(n)
    acc = {m: np.zeros(n) for m in ("P", "N", "touch", "Nmax", "thmax", "slide")}; tr = []
    for i in range(N_steps):
        ph += w * dt
        # flat pad: every strip has its own height; y = shaft offset from "just touching"
        s, co = np.sin(th), np.cos(th)
        pen = -y - H * (1 - co) - x * s
        rate = -vy - (H * s + x * co) * om
        q = np.where(pen > 0, np.maximum(0, kn * pen + cn * rate), 0) / x.size
        Nf = q.sum(0); vt = (H * co - x * s) * om
        ff = mu * q * np.tanh(vt / 0.02)
        tq_f = (q * (x * co + H * s)).sum(0) - (ff * (H * co - x * s)).sum(0)
        Nr = np.where(y < 0, np.maximum(0, -kn * y - cn * vy), 0); vr = reff * om
        fr = mu * Nr * np.tanh(vr / 0.02)
        Nn = np.where(flat, Nf, Nr)
        load = np.where(flat, tq_f, -fr * reff)
        om += dt * (T0 * np.sin(ph) + load - c * om - k * th) / J
        th += dt * om
        vy += dt * (Nn - F - 1.0 * vy) / MH
        y += dt * vy
        peak = np.maximum(peak, abs(th))
        if i % per == per - 1:    # handle holds its normal swing if it has the torque
            T0 = np.clip(T0 * np.clip(TH0 / np.maximum(peak, 1e-4), .8, 1.25) ** .3, 0, cap); peak[:] = 0
        if i >= start:
            acc["P"] += np.where(flat, (ff * vt).sum(0), fr * vr); acc["N"] += Nn; acc["touch"] += Nn > 0
            acc["Nmax"] = np.maximum(acc["Nmax"], Nn); acc["thmax"] = np.maximum(acc["thmax"], abs(th))
            acc["slide"] += abs(np.where(flat, H * om, vr))
        if trace and i >= N_steps - 3 * per and i % 5 == 0: tr.append((i * dt, *th, *Nn))
    m = N_steps - start
    out = dict(swing_deg=np.degrees(2 * acc["thmax"]), power_W=acc["P"] / m, N_mean=acc["N"] / m,
               touch=acc["touch"] / m, peak_ratio=acc["Nmax"] / np.maximum(acc["N"] / m, 1e-9),
               speed=acc["slide"] / m, f_res=np.sqrt(k / J) / 2 / np.pi, cap_mNm=cap * 1e3)
    return (out, np.array(tr)) if trace else out


if __name__ == "__main__":
    forces = [0.25, .5, 1, 1.5, 2, 3, 4, 6]
    cases = [(h, f, s) for h in ("cone", "disc", "flat") for s in (0, 1) for f in forces]
    cases += [("stock", 0, 0), ("cone", 0, 0), ("flat", 0, 0)]
    res = {}
    r = run(*zip(*cases)); base = [dict(head=c[0], F=c[1], strong=c[2], **{k: float(v[i]) for k, v in r.items()}) for i, c in enumerate(cases)]
    print(f"{'head':7}{'F N':>5}{'drive':>7}{'f_res':>7}{'swing':>7}{'m/s':>6}{'W':>7}{'touch':>7}{'peak/mean':>10}")
    for b in base:
        print(f"{b['head']:7}{b['F']:5.2f}{'strong' if b['strong'] else 'weak':>7}{b['f_res']:7.1f}{b['swing_deg']:7.2f}{b['speed']:6.2f}{b['power_W']:7.3f}{b['touch']:7.2f}{b['peak_ratio']:10.1f}")
    json.dump(base, open(root / "out/results.json", "w"), indent=1)
