"""Blender scene. blender -b -P video/scene.py -- SHOT [frame ...|all]. 1 unit = 10 mm."""
import bpy, sys, math, pathlib
root = pathlib.Path(__file__).resolve().parents[1]
shot, *fr = sys.argv[sys.argv.index("--") + 1:]
FPS = 30; LEN = dict(hook=96, flat=165, round=135, build=165)[shot]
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

def hub(inner):      # cut-off lower part of a brush head, tip of the neck at z=13.5 inside the sander
    return lathe([(0, 13.5), (3.25, 13.5), (3.25, -8), (4.2, -14), (7.5, -27), (8.6, -34), (8.6, -40), (0, -40)], WHITE, inner)
def handle(outer):
    lathe([(0, -44), (2, -44), (2, -30)], STEEL, outer)
    lathe([(0, -41.5), (8.6, -41.5), (9.6, -43), (12.5, -70), (13.5, -110), (13, -190), (10, -196), (0, -196)], WHITE, outer)
    lathe([(8.75, -40.2), (9.0, -40.9), (8.75, -41.6)], GREY, outer)
    b = lathe([(0, 1.4), (4.6, 1.2), (5.2, 0)], GREY, outer); b.location = (0, 1.24, -8.6); b.rotation_euler = (-math.pi / 2, 0, 0)
def paper(inner):
    g = math.radians(5)
    s = lathe([(7.02, .8), (7.3, .8), (7.3, 19.8), (7.02, 19.8), (7.02, .8)], GRIT, inner, a0=g, a1=2 * math.pi - g)
    d = lathe([(0, 20.3), (7.0, 20.3), (7.0, 20.02), (0, 20.02)], GRIT, inner)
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
if shot == "hook":
    stl("round_head", TEAL, inner); hub(inner); paper(inner); handle(outer)
    # a curved printed part with layer lines, drum resting in its hollow
    n = 40; pts = [(-40, 0), (-40, 14)] + [(-18 + 0, 14)]
    arc = [(-14 * math.cos(a), 14 - 14 * math.sin(a) + 2) for a in [math.pi * i / n for i in range(n + 1)]]
    prof = [(-34, 0), (-34, 16)] + arc + [(34, 16), (34, 0)]
    v = [(x / 10, y, z / 10) for y in (-1.6, 1.6) for x, z in prof]; p = len(prof)
    f = [(i, (i + 1) % p, (i + 1) % p + p, i + p) for i in range(p)] + [tuple(range(p))[::-1], tuple(range(p, 2 * p))]
    me = bpy.data.meshes.new("w"); me.from_pydata(v, [], f); o = bpy.data.objects.new("w", me); C.objects.link(o)
    put(o, mat("p2", (.30, .42, .62), .55, bump=("layersZ", 5, .5)), smooth=False)
    outer.rotation_euler = (math.radians(-90), 0, 0)        # tip points to +Y ... handle towards the camera
    outer.rotation_euler = (math.radians(90), 0, 0)
    for f in range(LEN):
        a = math.radians(24 * math.sin(2 * math.pi * f / 90))  # hand sweeps around the hollow
        key(outer, "location", f, (.67 * math.sin(a), .9, 1.6 - .67 * math.cos(a) + (1 - ease(f / 14)) * 1.6))
        key(inner, "rotation_euler", f, (0, 0, theta(f, 8)))
        t = f / LEN; b = math.radians(-52 + 16 * t)
        key(cam, "location", f, (15.5 * math.sin(b), -13 * math.cos(b), 9.5 - 1.2 * t))
    tgt.location = (.1, 1.0, 1.5); cam.data.lens = 42
elif shot in ("flat", "round"):
    outer.rotation_euler = (math.radians(90), 0, 0); hub(inner)
    box((52, 60, 20), PRINT, None, (0, 6, -10), 1)
    m = box((1.1, 11 if shot == "flat" else 6, .3), MARK, inner, (0, -2 if shot == "flat" else 3.6, 20.1 if shot == "flat" else 20.4))
    if shot == "flat":
        stl("flat_pad", CORAL, inner); box((14, .3, 22), GRIT, inner, (0, -11.15, 10))
        glow = [box((1.0, 23, .45), RED, None, (sx * 6.9, -10, .15)) for sx in (-1, 1)]
    else:
        stl("round_head", TEAL, inner); paper(inner); glow = [box((1.3, 20.5, .35), GREEN, None, (0, -10, .1))]
    for f in range(LEN):
        th = theta(f, 10); drop = (1 - ease(f / 12)) * .8
        h = (11.3 * math.cos(th) + 7 * abs(math.sin(th))) / 10 if shot == "flat" else .73
        key(outer, "location", f, (0, 0, h + drop)); key(inner, "rotation_euler", f, (0, 0, th))
        for i, g in enumerate(glow):
            # turning by +th about the shaft lowers the -x edge on screen
            on = f > 12 and (shot == "round" or (th > .012 if i == 0 else th < -.012))
            key(g, "hide_render", f, not on)
            if shot == "flat": key(g, "location", f, ((7 * (-1, 1)[i] + 11.3 * math.sin(th)) / 10, -1, .015))
        t = f / LEN; key(cam, "location", f, (.5 + .9 * t, -9.3 + .5 * t, 1.25 + .5 * t))
    tgt.location = (0, -1, .5); cam.data.lens = 62
else:
    outer.location = (0, 0, 4.4); hub(inner); handle(outer)
    head = empty(inner); stl("round_head", TEAL, head); s, d = paper(head)
    # brush end that gets cut away
    old = empty(inner); lathe([(3.25, 13.6), (3.1, 24), (0, 24)], WHITE, old)
    box((11, 4, 25), WHITE, old, (0, 0, 33), 1.8)
    for ix in range(4):
        for iz in range(8): lathe([(0, 9), (1, 9), (1, 0)], mat("br", (.35, .65, .9), .6), old, 12).location = ((-3.3 + 2.2 * ix) / 10, .2, (23.5 + 2.7 * iz) / 10)
    for o in old.children:
        if o.data.materials[0].name.startswith("br"): o.rotation_euler = (-math.pi / 2, 0, 0)
    cut = box((17, 17, .25), RED, inner, (0, 0, 13.6))
    for f in range(LEN):
        a = ease((f - 30) / 25); key(old, "location", f, (a * 5.5, 0, a * 2)); key(old, "rotation_euler", f, (0, a * .9, 0)); 
        cut.hide_render = not (12 < f < 34); cut.keyframe_insert("hide_render", frame=f)
        key(head, "location", f, (0, 0, (1 - ease((f - 58) / 26)) * 4.5)); 
        for o in head.children: o.hide_render = f < 56; o.keyframe_insert("hide_render", frame=f)
        b = ease((f - 98) / 22); key(s, "location", f, ((1 - b) * 3.2, 0, 0)); s.hide_render = f < 96; s.keyframe_insert("hide_render", frame=f)
        b = ease((f - 112) / 22); key(d, "location", f, (0, 0, (1 - b) * 2.5)); d.hide_render = f < 110; d.keyframe_insert("hide_render", frame=f)
        key(inner, "rotation_euler", f, (0, 0, theta(f, 138) if f > 138 else 0))
        t = f / LEN; b = math.radians(28 + 22 * t); key(cam, "location", f, (13 * math.sin(b), -13 * math.cos(b), 8.2))
    tgt.location = (0, 0, 4.9); cam.data.lens = 46

S.render.engine = "CYCLES"; pr = bpy.context.preferences.addons["cycles"].preferences
pr.compute_device_type = "CUDA"; pr.get_devices()
for d_ in pr.devices: d_.use = d_.type == "CUDA"
S.cycles.device = "GPU"; S.cycles.samples = 40; S.cycles.use_denoising = True; S.cycles.denoiser = "OPENIMAGEDENOISE"; S.cycles.denoising_use_gpu = True; S.cycles.max_bounces = 5
S.render.use_persistent_data = True; S.render.threads_mode = "FIXED"; S.render.threads = 3
S.render.resolution_x, S.render.resolution_y = 1080, 1920; S.render.fps = FPS
S.view_settings.view_transform = "AgX"; S.render.use_motion_blur = False
S.render.image_settings.file_format = "JPEG"; S.render.image_settings.quality = 94
d_ = root / "out/frames" / shot; d_.mkdir(parents=True, exist_ok=True); S.render.filepath = str(d_ / "####")
if fr == ["all"]:
    S.frame_start, S.frame_end = 0, LEN - 1; bpy.ops.render.render(animation=True)
else:
    for f in map(int, fr):
        S.frame_set(f); S.render.filepath = str(d_ / f"test_{f:04d}.jpg"); bpy.ops.render.render(write_still=True)
