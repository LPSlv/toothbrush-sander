"""Blender scene. blender -b -P video/scene.py -- SHOT [frame ...|all]. 1 unit = 10 mm."""
import bpy, sys, math, pathlib
root = pathlib.Path(__file__).resolve().parents[1]
shot, *fr = sys.argv[sys.argv.index("--") + 1:]
FPS = 30; LEN = dict(hook=96, flat=165, round=135, build=190, hero=1)[shot]
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene; C = bpy.context.collection

def mat(name, col, rough=.45, metal=0, emit=0, bump=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if emit: b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = emit
    if bump:
        kind, scale, strength = bump
        tc = nt.nodes.new("ShaderNodeTexCoord")
        t = nt.nodes.new("ShaderNodeTexNoise" if kind == "grit" else "ShaderNodeTexWave")
        t.inputs["Scale"].default_value = scale
        if kind == "layersY": t.bands_direction = "Y"
        if kind == "layersZ": t.bands_direction = "Z"
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = strength; bp.inputs["Distance"].default_value = .02
        nt.links.new(tc.outputs["Object"], t.inputs["Vector"])
        nt.links.new(t.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs[0], b.inputs["Normal"])
    return m
TEAL = mat("head", (.0, .36, .34), .5, bump=("layersZ", 16, .25))
CORAL = mat("flat", (.75, .12, .07), .5, bump=("layersZ", 16, .25))
GRIT = mat("grit", (.23, .10, .045), .95, bump=("grit", 110, 1))
WHITE = mat("white", (.8, .82, .84), .28); GREY = mat("grey", (.12, .13, .15), .4); STEEL = mat("steel", (.7, .7, .72), .25, 1)
PRINT = mat("print", (.30, .42, .62), .55, bump=("layersY", 5, .5)); FLOOR = mat("floor", (.045, .055, .075), .7)
RED = mat("red", (1, .05, .02), emit=9); GREEN = mat("green", (.05, 1, .25), emit=5); MARK = mat("mark", (1, .85, .2), emit=1.5)

def empty(parent=None):
    o = bpy.data.objects.new("e", None); C.objects.link(o); o.parent = parent; return o
def put(o, m, parent=None, loc=(0, 0, 0), smooth=True):
    o.data.materials.clear(); o.data.materials.append(m); o.parent = parent; o.location = loc
    if smooth: o.data.shade_auto_smooth(angle=.6) if hasattr(o.data, "shade_auto_smooth") else [setattr(p, "use_smooth", True) for p in o.data.polygons]
    return o
def lathe(profile, m, parent, n=96, a0=0, a1=2 * math.pi):
    """profile = [(r,z)...] in mm"""
    full = abs(a1 - a0 - 2 * math.pi) < 1e-6; k = n if full else n + 1; v = []; f = []
    for i in range(k):
        a = a0 + (a1 - a0) * i / n
        v += [(r * math.cos(a) / 10, r * math.sin(a) / 10, z / 10) for r, z in profile]
    p = len(profile)
    for i in range(n):
        for j in range(p - 1):
            q = (i + 1) % k; f.append((i * p + j, q * p + j, q * p + j + 1, i * p + j + 1))
    me = bpy.data.meshes.new("l"); me.from_pydata(v, [], f); o = bpy.data.objects.new("l", me); C.objects.link(o)
    put(o, m, parent)
    for pl in me.polygons: pl.use_smooth = True
    md = o.modifiers.new("e", "EDGE_SPLIT"); md.split_angle = .6
    return o
def box(size, m, parent=None, loc=(0, 0, 0), bevel=0):
    bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.scale = [s / 10 for s in size]
    bpy.ops.object.transform_apply(scale=True); put(o, m, parent, [l / 10 for l in loc], False)
    if bevel: b = o.modifiers.new("b", "BEVEL"); b.width = bevel / 10; b.segments = 4
    return o
def stl(name, m, parent):
    bpy.ops.wm.stl_import(filepath=str(root / "cad" / f"{name}.stl")); o = bpy.context.object
    o.scale = (.1,) * 3; bpy.ops.object.transform_apply(scale=True)
    md = o.modifiers.new("e", "EDGE_SPLIT"); md.split_angle = .5
    return put(o, m, parent, smooth=False)

TILT = math.radians(10); RC = lambda z: 10.3 - z * math.tan(TILT)
def handle(outer, inner):
    # steel shaft, sizes from mirabatek's copy: 3.0 wide, 2.2 over the flats, last 8 mm cut to 1.7, 22 tall
    def bar(front, z0, z1):
        ring = [(x, max(-1.1, min(front, y))) for x, y in ((1.5 * math.cos(a), 1.5 * math.sin(a)) for a in (2 * math.pi * i / 72 for i in range(72)))]
        v = [(x / 10, y / 10, z / 10) for z in (z0, z1) for x, y in ring]; n = len(ring); me = bpy.data.meshes.new("s")
        me.from_pydata(v, [], [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)] + [tuple(range(n))[::-1], tuple(range(n, 2 * n))])
        o = bpy.data.objects.new("s", me); C.objects.link(o); put(o, STEEL, inner, smooth=False)
    bar(1.1, -3, 14); bar(.6, 14, 22)
    lathe([(1.6, .3), (4, .1), (9.0, 0), (9.5, -.6), (13.2, -21.6), (14, -40), (14.2, -110), (13, -190), (10, -196), (0, -196)], WHITE, outer)
    lathe([(1.5, .3), (3.0, .6), (3.4, .1)], GREY, outer)
    lathe([(13.3, -21.5), (13.55, -22), (13.4, -22.5)], GREY, outer)
    b = lathe([(0, 1.4), (4.6, 1.2), (5.2, 0)], GREY, outer); b.location = (0, 1.36, -6.5); b.rotation_euler = (-math.pi / 2, 0, 0)
def paper(inner):
    g = math.radians(5); e = .3
    s = lathe([(RC(5.8) + .02, 5.8), (RC(5.8) + e, 5.8), (RC(24.9) + e, 24.9), (RC(24.9) + .02, 24.9), (RC(5.8) + .02, 5.8)], GRIT, inner, a0=g, a1=2 * math.pi - g)
    d = lathe([(0, 25.3), (RC(25), 25.3), (RC(25), 25.02), (0, 25.02)], GRIT, inner)
    return s, d
def key(o, path, f, v):
    setattr(o, path, v); o.keyframe_insert(path, frame=f)
ease = lambda t: (lambda t: t * t * (3 - 2 * t))(max(0, min(1, t)))
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("c")); C.objects.link(cam); S.camera = cam
tgt = empty(); tc = cam.constraints.new("TRACK_TO"); tc.target = tgt; tc.track_axis = "TRACK_NEGATIVE_Z"; tc.up_axis = "UP_Y"
def area(loc, size, power, col=(1, 1, 1), at=(0, 0, 0)):
    l = bpy.data.lights.new("a", "AREA"); l.size = size; l.energy = power; l.color = col
    o = bpy.data.objects.new("a", l); C.objects.link(o); o.location = loc
    from mathutils import Vector
    o.rotation_euler = (Vector(at) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.05, .065, .09, 1)
nt = w.node_tree; lp = nt.nodes.new("ShaderNodeLightPath"); mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
mx.inputs[6].default_value = (.05, .065, .09, 1); mx.inputs[7].default_value = (.006, .0085, .0125, 1)
nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0]); nt.links.new(mx.outputs[2], nt.nodes["Background"].inputs[0])
area((-6, -5, 9), 5, 900); area((7, -3, 5), 3, 450, (.75, .87, 1)); area((0, 8, 6), 5, 700, (1, .85, .7))
box((9000, 9000, 2), FLOOR, None, (0, 0, -21 if shot in ("flat", "round") else -1.2))

outer = empty(); inner = empty(outer); TH = math.radians(5.5)
theta = lambda f, start=0: TH * math.sin(2 * math.pi * 2 * f / FPS) * ease((f - start) / 12)     # 2 Hz on screen = 259/2 = 130x slower
REST = (10.3 * math.cos(TILT) + .3) / 10      # height of the shaft at z = 0 when the cone lies flat
if shot == "hook":
    stl("cone_head", TEAL, inner); paper(inner); handle(outer, inner)
    box((90, 46, 24), mat("p2", (.30, .42, .62), .55, bump=("layersZ", 5, .5)), None, (0, 0, 0), .8)
    outer.rotation_euler = (math.pi / 2 + TILT, 0, 0)
    for f in range(LEN):
        x = 1.5 * math.sin(2 * math.pi * f / 80)
        key(outer, "location", f, (x, 1.6, 1.2 + REST + (1 - ease(f / 14)) * 1.4)); key(inner, "rotation_euler", f, (0, 0, theta(f, 8)))
        t = f / LEN; b = math.radians(-50 + 14 * t); key(cam, "location", f, (17.5 * math.sin(b), -14 * math.cos(b), 9.5 - t))
    tgt.location = (-.2, .5, 1.5); cam.data.lens = 42
elif shot in ("flat", "round"):
    handle(outer, inner); tip = 27 if shot == "flat" else 25
    outer.rotation_euler = (math.pi / 2 + (TILT if shot == "round" else 0), 0, 0)
    # the flat pad needs the edge of the part: its handle is wider than the pad is tall
    box((52, 26.5, 20) if shot == "flat" else (52, 60, 20), PRINT, None, (0, -16.25, -10) if shot == "flat" else (0, .5, -10), 1)
    if shot == "flat":
        box((1.1, 11, .3), MARK, inner, (0, -4, 27.1)); stl("flat_pad", CORAL, inner); box((14, .3, 22), GRIT, inner, (0, -11.15, 16))
        glow = [box((1.0, 23, .45), RED, None, (0, 0, 0)) for sx in (-1, 1)]
    else:
        box((1.1, 5, .3), MARK, inner, (0, 2.9, 25.4))
        stl("cone_head", TEAL, inner); paper(inner); glow = [box((1.2, 20.5, .35), GREEN, None, (0, -14.8, .1))]
    for f in range(LEN):
        th = theta(f, 10); drop = (1 - ease(f / 12)) * .8
        h = (11.3 * math.cos(th) + 7 * abs(math.sin(th))) / 10 if shot == "flat" else REST
        key(outer, "location", f, (0, 0, h + drop)); key(inner, "rotation_euler", f, (0, 0, th))
        for i, g in enumerate(glow):
            on = f > 12 and (shot == "round" or (th > .012 if i == 0 else th < -.012))   # +th lowers the -x edge
            key(g, "hide_render", f, not on)
            if shot == "flat": key(g, "location", f, ((7 * (-1, 1)[i] + 11.3 * math.sin(th)) / 10, -1.6, .015))
        t = f / LEN; key(cam, "location", f, (.5 + 1.1 * t, -11.2 + .5 * t, 1.5 + .7 * t))
    tgt.location = (0, -1.6, .75 if shot == "flat" else 1.25); cam.data.lens = 56 if shot == "flat" else 48
elif shot == "hero":      # exploded still for the page, transparent background
    outer.rotation_euler = (0, math.pi / 2, 0); outer.location = (-4.4, 0, 0); inner.rotation_euler = (0, 0, math.radians(-125)); handle(outer, inner)
    head = empty(inner); head.location = (0, 0, 2.5); stl("cone_head", TEAL, head)
    s, d = paper(inner); s.location = (0, 0, 5.35); d.location = (0, 0, 6.5)
    for o in list(C.objects):
        if o.type == "LIGHT": bpy.data.objects.remove(o)
    area((-2, -3, 12), 9, 1500); area((9, -8, 4), 5, 420); area((-2, 9, 7), 6, 600)
    for o in [o for o in C.objects if o.type == "LIGHT"][1:]: o.data.use_shadow = False; o.visible_shadow = False
    w.node_tree.links.remove(w.node_tree.nodes["Background"].inputs[0].links[0]); w.node_tree.nodes["Background"].inputs[0].default_value = (.75, .8, .82, 1)
    for o in C.objects:
        if o.type == "MESH" and o.data.materials and o.data.materials[0] == FLOOR: o.is_shadow_catcher = True; o.location = (0, 0, -2.6)
    cam.location = (9.5, -17.5, 5.5); tgt.location = (-.2, 0, -.5); cam.data.lens = 50
else:
    outer.location = (0, 0, 6.5); handle(outer, inner)
    head = empty(inner); h0 = stl("cone_head", TEAL, head); s, d = paper(head)
    grow = box((40, 40, 40), TEAL, head); grow.hide_render = True
    bo = h0.modifiers.new("grow", "BOOLEAN"); bo.operation = "INTERSECT"; bo.object = grow; bo.solver = "EXACT"
    noz = lathe([(.3, 0), (2.2, 3), (3.2, 3), (3.2, 8), (0, 8)], mat("brass", (.75, .5, .15), .3, 1), head)
    jaws = [box((1.2, 3, 9), MARK, outer, (0, 0, 0)) for _ in (0, 1)]
    def show(o, f, on): o.hide_render = not on; o.keyframe_insert("hide_render", frame=f)
    for f in range(LEN):
        a = ease((f - 6) / 14) * (1 - ease((f - 40) / 8))
        for sx, o in zip((-1, 1), jaws): key(o, "location", f, (sx * (2.15 + 12 * (1 - a)) / 10, 0, 1.0)); show(o, f, 4 < f < 48)
        g = max(0, min(1, (f - 50) / 48)); zt = 5 + 20.05 * g
        key(grow, "location", f, (0, 0, (zt - 20) / 10)); show(h0, f, f > 50)
        an = f * 1.9; rr = (RC(zt) - .6) / 10; key(noz, "location", f, (rr * math.cos(an), rr * math.sin(an), zt / 10)); show(noz, f, 50 < f < 99)
        key(head, "location", f, (0, 0, (1 - ease((f - 104) / 20)) * 1.9))
        b = ease((f - 128) / 16); key(s, "location", f, ((1 - b) * 3.2, 0, 0)); show(s, f, f > 126)
        b = ease((f - 140) / 14); key(d, "location", f, (0, 0, (1 - b) * 2)); show(d, f, f > 138)
        key(inner, "rotation_euler", f, (0, 0, theta(f, 158) if f > 158 else 0))
        t = f / LEN; b = math.radians(24 + 24 * t); key(cam, "location", f, (14 * math.sin(b), -14 * math.cos(b), 10.6))
    tgt.location = (0, 0, 7.8); cam.data.lens = 46

S.render.engine = "CYCLES"; pr = bpy.context.preferences.addons["cycles"].preferences
pr.compute_device_type = "CUDA"; pr.get_devices()
for d_ in pr.devices: d_.use = d_.type == "CUDA"
S.cycles.device = "GPU"; S.cycles.samples = 40; S.cycles.use_denoising = True; S.cycles.denoiser = "OPENIMAGEDENOISE"; S.cycles.denoising_use_gpu = True; S.cycles.max_bounces = 5
S.render.use_persistent_data = True; S.render.threads_mode = "FIXED"; S.render.threads = 3
S.render.resolution_x, S.render.resolution_y = 1080, 1920; S.render.fps = FPS
S.view_settings.view_transform = "AgX"; S.render.use_motion_blur = False
S.render.image_settings.file_format = "JPEG"; S.render.image_settings.quality = 94
d_ = root / "out/frames" / shot; d_.mkdir(parents=True, exist_ok=True); S.render.filepath = str(d_ / "####")
if shot == "hero":
    S.render.film_transparent = True; S.render.resolution_x, S.render.resolution_y = 2400, 1000; S.cycles.samples = 200; S.view_settings.view_transform = "Standard"
    S.render.image_settings.file_format = "PNG"; S.render.image_settings.color_mode = "RGBA"; S.view_settings.exposure = -.5
    S.render.filepath = str(root / "out/hero.png"); bpy.ops.render.render(write_still=True)
elif fr == ["all"]:
    S.frame_start, S.frame_end = 0, LEN - 1; bpy.ops.render.render(animation=True)
else:
    for f in map(int, fr):
        S.frame_set(f); S.render.filepath = str(d_ / f"test_{f:04d}.jpg"); bpy.ops.render.render(write_still=True)