"""Pick the cone position and length: sanding power in the worst of the unknown cases, for every shape in the sweep."""
import sys, numpy as np
from simulate import run, props, PAPER
sw = props["sweep"]; n = len(sw); J = [q["J"] * 1e-9 for q in sw]; R = [q["r_mean"] * 1e-3 + PAPER for q in sw]
cases = [(0, .3), (0, .5), (1, 2), (1, 4)]; js = float(sys.argv[1]) * 1e-9
r = run(["cone"] * n * 4, np.repeat([c[1] for c in cases], n), np.repeat([c[0] for c in cases], n), Jhead=J * 4, R=np.tile(R, 4), Jstock=js)
P = r["power_W"].reshape(4, n)
for i, q in enumerate(sw): print(int(js*1e9), q["zb"], q["zt"], q["J"], *(P[:, i] * 1e3).round(0).astype(int))
