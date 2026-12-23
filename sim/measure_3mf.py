"""Measure every mesh in an unpacked 3MF folder: python -I sim/measure_3mf.py FOLDER"""
import sys, glob, re, numpy as np, trimesh, xml.etree.ElementTree as ET
NS = "{http://schemas.microsoft.com/3dmanufacturing/core/2015/02}"
for f in sorted(glob.glob(sys.argv[1] + "/**/*.model", recursive=True)):
    r = ET.parse(f).getroot(); print("FILE", f, r.get("unit"))
    for it in r.iter(NS + "item"): print("  item", it.attrib)
    for c in r.iter(NS + "component"): print("  component", {k.split('}')[-1]: v for k, v in c.attrib.items()})
    for o in r.iter(NS + "object"):
        vs = o.findall(f"./{NS}mesh/{NS}vertices/{NS}vertex")
        if not vs: continue
        V = np.array([[float(v.get(k)) for k in "xyz"] for v in vs]); T = np.array([[int(t.get(k)) for k in ("v1", "v2", "v3")] for t in o.iter(NS + "triangle")])
        m = trimesh.Trimesh(V, T); print("  object", o.get("id"), o.get("name"), "tris", len(T), "size", m.extents.round(3), "watertight", m.is_watertight)
        if len(T) > 3000: continue
        ax = int(np.argmax(m.extents)); oth = [i for i in range(3) if i != ax]; lo, hi = m.bounds[:, ax]; n = np.eye(3)[ax]
        for q in np.r_[lo + .05, np.arange(lo + 1, hi, 1.0), hi - .05]:
            s = m.section(n, n * q)
            if s is None: continue
            p = s.vertices[:, oth]; print(f"    at {q-lo:6.2f}: {np.ptp(p[:,0]):.3f} x {np.ptp(p[:,1]):.3f}  range {p.min(0).round(3)} {p.max(0).round(3)}")
