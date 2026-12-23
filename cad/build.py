"""Parametric CAD for the Sonicare sanding head. Units: mm. Shaft axis = Z.

Measure the neck of YOUR cut-off brush head with calipers and pass it:
    python cad/build.py --neck 6.5
"""
import argparse, json, pathlib
import cadquery as cq
import trimesh

ap = argparse.ArgumentParser()
ap.add_argument("--neck", type=float, default=6.5, help="neck diameter of the cut brush head (MEASURE IT)")
ap.add_argument("--clearance", type=float, default=0.2, help="added to the bore diameter for glue")
ap.add_argument("--out", default=str(pathlib.Path(__file__).parent))
a = ap.parse_args()
R, L = 7.0, 20.0             # barrel radius, length
DEPTH = 14.0                 # neck insertion depth
SLOT_W, SLOT_D = 1.2, 2.2    # slot that takes both ends of the sandpaper strip
bore = a.neck + a.clearance
if R - SLOT_D - bore / 2 < 0.8:
    raise SystemExit(f"neck {a.neck} mm is too thick for a {2*R:.0f} mm barrel: raise R")
out = pathlib.Path(a.out)


def round_head():
    b = cq.Workplane("XY").circle(R).extrude(L).faces("<Z").chamfer(0.6)
    b = b.cut(cq.Workplane("XY").circle(bore / 2).extrude(DEPTH))
    b = b.cut(cq.Workplane("XY").workplane(offset=DEPTH - 1.5).circle(bore / 2 + 0.4).extrude(0.8))  # glue key
    b = b.cut(cq.Workplane("XY").workplane(offset=3).circle(bore / 2 + 0.4).extrude(0.8))
    b = b.cut(cq.Workplane("XY").center(R - SLOT_D / 2 + 0.5, 0).rect(SLOT_D + 1, SLOT_W).extrude(L))
    # vent: lets trapped air and extra glue out into the slot
    return b.cut(cq.Workplane("YZ").center(0, DEPTH - 3).circle(0.5).extrude(R))


def flat_pad():
    """Straight transplant of the OneBlade idea: flat plate held off to one side."""
    b = cq.Workplane("XY").circle(bore / 2 + 1.4).extrude(L)
    b = b.union(cq.Workplane("XY").center(0, -6).rect(6, 7).extrude(L))
    b = b.union(cq.Workplane("XZ", origin=(0, -8.5, 0)).center(0, L / 2).rect(14, 22).extrude(2.5))
    return b.cut(cq.Workplane("XY").circle(bore / 2).extrude(DEPTH))


def gauge():
    sizes = [5 + 0.25 * i for i in range(15)]
    b = cq.Workplane("XY").box(62, 38, 4, centered=(False, False, False))
    for i, d in enumerate(sizes):
        x, y = 7 + 12 * (i % 5), 7 + 12 * (i // 5)
        b = b.cut(cq.Workplane("XY").center(x, y).circle(d / 2).extrude(4))
    return b.edges("|Z and <X and <Y").chamfer(3)   # cut corner marks the 5.0 mm hole


props = {}
for name, wp in dict(round_head=round_head(), flat_pad=flat_pad(), neck_gauge=gauge()).items():
    assert wp.val().isValid() and wp.solids().size() == 1, name
    cq.exporters.export(wp, str(out / f"{name}.stl"), tolerance=0.02, angularTolerance=0.1)
    cq.exporters.export(wp, str(out / f"{name}.step"))
    m = trimesh.load(out / f"{name}.stl")
    m.density = 1.24e-3  # g/mm3, solid PLA
    m_axis = m.moment_inertia[2, 2] + m.mass * (m.center_mass[0] ** 2 + m.center_mass[1] ** 2)
    props[name] = dict(watertight=bool(m.is_watertight), mass_g=round(float(m.mass), 3),
                       J_shaft_gmm2=round(float(m_axis), 1), size=[round(float(v), 2) for v in m.extents])
    print(name, props[name])
json.dump(props, open(out / "props.json", "w"), indent=1)
