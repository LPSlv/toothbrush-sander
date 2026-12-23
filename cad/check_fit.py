"""Does the shaft go into the head, and does the head clear the collar? Interference volumes in mm3."""
import numpy as np, trimesh
from trimesh.creation import cylinder, box
def cyl(d, a, b): m = cylinder(d / 2, b - a, sections=96); m.apply_translation([0, 0, (a + b) / 2]); return m
def slab(y0, y1, a, b): return trimesh.creation.box(bounds=[[-9, y0, a], [9, y1, b]])
I = lambda *m: trimesh.boolean.intersection(m, engine="manifold")
head = trimesh.load("cad/cone_head.stl"); d, L = 3.0, 22.0
low = lambda y0, y1: I(cyl(d, 0, L - 8), slab(y0, y1, -1, 40)); tip = lambda y0, y1: I(cyl(d, L - 8, L), slab(y0, y1, -1, 40))
U = lambda *m: trimesh.boolean.union(m, engine="manifold")
shafts = {"as measured": U(low(-1.1, 1.1), tip(-1.1, .6)), "no flat at the back": U(low(-9, 1.1), tip(-9, .6)), "no tip cut": U(low(-1.1, 1.1), tip(-1.1, 1.1)), "4.0 mm, too big": cyl(4, 0, L)}
print("head watertight", head.is_watertight, "| collar 8.4 x 7 mm overlap", round(abs(I(head, cyl(8.4, 0, 7)).volume), 3))
for n, s in shafts.items(): print(f"{n:22} shaft {s.volume:6.1f} mm3, overlap with head {abs(I(head, s).volume):.2f} mm3")
# Each pair of ribs sits either side of the axis, so twisting loads one and unloads the other.
# Spring estimate per rib: E * width / height * length * squeeze, with a soft E of 1000 MPa for a printed rib.
def torque(play, deg, x=0.77, L=11, E=1000, w=0.4, h=0.175):   # N mm; play = how much thicker the hole printed, in mm
    s0, k, t = 0.075 - play / 2, E * w / h * L, np.radians(deg)
    return 2 * k * x * (max(0, s0 + x * t) - max(0, s0 - x * t))
for play in (0, .1, .15, .2, .3):
    a = np.linspace(0, 12, 2401); rock = a[np.argmax([torque(play, q) >= 33.5 for q in a])]
    print(f"hole {play:.2f} mm too thick: head rocks +-{rock:.2f} deg before it carries the strongest drive (33.5 N mm); the shaft swings +-5.5")
z = np.arange(11, 22, .5); w = [abs(I(head, shafts["as measured"], box(bounds=[[-9, -9, a], [9, 9, a + .5]])).volume) for a in z]; print("ribs grip from z =", z[np.nonzero(w)[0][0]], "to", z[np.nonzero(w)[0][-1]] + .5, "mm")
