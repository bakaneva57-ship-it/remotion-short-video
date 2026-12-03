# Серая болванка для Seedance 2.5: голова козла вылетает из воды,
# камера подлетает, удар головой, камера отлетает, качание как неваляшка.
# Запуск: Blender -b -P blockout.py -- <out_dir> [preview]
import bpy, math, sys
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "/tmp/goat"
PREVIEW = len(argv) > 1

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = 30
sc.frame_start, sc.frame_end = 1, 150
sc.render.resolution_x, sc.render.resolution_y = 720, 1280
sc.render.engine = "BLENDER_WORKBENCH"
sh = sc.display.shading
sh.light = "STUDIO"
sh.color_type = "OBJECT"
sh.show_shadows = True
sh.show_cavity = True
sc.world = bpy.data.worlds.new("W")
sc.world.color = (0.05, 0.07, 0.15)

def col(o, c):
    o.color = (*c, 1)

def smooth(o):
    for p in o.data.polygons:
        p.use_smooth = True

# Вода
bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, 0))
water = bpy.context.object; water.name = "Water"; col(water, (0.25, 0.45, 0.6))

# Риг: точка вращения у основания шеи (неваляшка)
rig = bpy.data.objects.new("Rig", None); sc.collection.objects.link(rig)

def add(obj, c):
    obj.parent = rig; col(obj, c); smooth(obj); return obj

GREY = (0.72, 0.72, 0.75)
bpy.ops.mesh.primitive_cylinder_add(radius=0.45, depth=1.6, location=(0, 0.15, 0.8))
add(bpy.context.object, GREY).name = "Neck"
bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=(0, 0, 2.0))
head = bpy.context.object; head.scale = (0.75, 0.95, 0.85); add(head, GREY).name = "Head"
bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=(0, -1.0, 1.55))
snout = bpy.context.object; snout.scale = (0.45, 0.75, 0.45); snout.rotation_euler = (math.radians(-20), 0, 0)
add(snout, GREY).name = "Snout"
for s in (-1, 1):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.16, location=(s * 0.55, -0.62, 2.2))
    add(bpy.context.object, (0.45, 0.28, 0.1)).name = f"Eye{s}"
    bpy.ops.mesh.primitive_cone_add(radius1=0.18, depth=0.8, location=(s * 0.95, 0.15, 2.15),
                                    rotation=(0, math.radians(90 * s), math.radians(-15 * s)))
    ear = bpy.context.object; ear.scale = (1, 0.5, 1); add(ear, GREY).name = f"Ear{s}"
    # Рог: спиральная кривая с толщиной
    cu = bpy.data.curves.new(f"Horn{s}", "CURVE"); cu.dimensions = "3D"
    cu.bevel_depth = 0.17; cu.bevel_resolution = 4
    sp = cu.splines.new("POLY"); n = 24; sp.points.add(n - 1)
    for i in range(n):
        t = i / (n - 1); a = t * math.radians(260)
        r = 0.9 * (1 - 0.45 * t)
        x = s * (0.35 + 0.35 * t); y = 0.2 + r * math.sin(a); z = 2.6 + r * (1 - math.cos(a)) * 0.9 - 0.4 * t * t
        sp.points[i].co = (x, y, z, 1)
    # сужение к кончику
    for i, p in enumerate(sp.points): p.radius = 1.0 - 0.75 * i / (n - 1)
    horn = bpy.data.objects.new(f"Horn{s}", cu); sc.collection.objects.link(horn)
    horn.parent = rig; col(horn, (0.85, 0.85, 0.9))
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.15, location=(0.45, -0.3, 2.75))
add(bpy.context.object, (1, 1, 1)).name = "Orchid"

# Струи воды под головой (стекают)
drips = []
for i, (x, y) in enumerate([(-0.4, -0.3), (0.35, -0.5), (0.0, 0.3), (-0.2, -0.9), (0.5, 0.1)]):
    bpy.ops.mesh.primitive_cylinder_add(radius=0.04, depth=1, location=(x, y, 0))
    d = bpy.context.object; d.name = f"Drip{i}"; col(d, (0.6, 0.8, 1.0)); drips.append(d)

# Кольцо всплеска
bpy.ops.mesh.primitive_torus_add(major_radius=1.2, minor_radius=0.08, location=(0, 0, 0.02))
ring = bpy.context.object; ring.name = "Splash"; col(ring, (0.85, 0.95, 1.0))

def kf(o, path, frame, val, interp="BEZIER"):
    setattr(o, path, val) if not isinstance(val, tuple) else None
    if isinstance(val, tuple):
        getattr(o, path)[:] = val
    o.keyframe_insert(path, frame=frame)

# v2: 10 с, плавно. Вылет 1→100, облёт камеры, толчок рогами 190→240, неваляшка до 300
sc.frame_end = 300
for f, z in [(1, -4.2), (100, 0.85)]:
    kf(rig, "location", f, (0, 0, z))
# Толчок рогами: замах назад, наклон макушкой (рогами) к камере, возврат
for f, y, pitch in [(180, 0, 0), (195, 0.3, -10), (215, -1.1, 40), (240, 0, 0)]:
    kf(rig, "location", f, (0, y, 0.85)); kf(rig, "rotation_euler", f, (math.radians(pitch), 0, 0))
# Неваляшка: мягкое качание с затуханием
for i, f in enumerate(range(248, 301, 13)):
    amp = 14 * math.exp(-i * 0.3) * (1 if i % 2 == 0 else -1)
    kf(rig, "rotation_euler", f, (math.radians(amp * 0.2), math.radians(amp), 0))
kf(rig, "rotation_euler", 300, (0, 0, 0))

for i, d in enumerate(drips):
    for f, sz, z in [(1, 0.01, 0), (90, 1.8, 0.9), (130, 1.0, 0.5), (170, 0.01, 0.0)]:
        kf(d, "scale", f, (1, 1, sz)); kf(d, "location", f, (d.location.x, d.location.y, z))
for f, s in [(1, 0.05), (70, 1.0), (150, 3.5), (175, 0.01)]:
    kf(ring, "scale", f, (s, s, 1))

tgt = bpy.data.objects.new("Target", None); sc.collection.objects.link(tgt)
tgt.parent = rig; tgt.location = (0, -0.4, 2.0)
cam_d = bpy.data.cameras.new("Cam"); cam_d.lens = 32
cam = bpy.data.objects.new("Cam", cam_d); sc.collection.objects.link(cam); sc.camera = cam
tc = cam.constraints.new("TRACK_TO"); tc.target = tgt; tc.track_axis = "TRACK_NEGATIVE_Z"; tc.up_axis = "UP_Y"
# Облёт: угол от фронта (0 = прямо перед мордой), радиус, высота
ORBIT = [(1, -70, 14, 1.0), (100, -25, 10, 2.0), (170, 15, 5.2, 2.6), (195, 0, 4.2, 2.8),
         (215, 0, 4.0, 2.8), (245, -10, 11, 2.2), (300, -35, 11.5, 2.0)]
def polar(a, r, h):
    a = math.radians(a); return (r * math.sin(a), -r * math.cos(a), h)
for (f0, a0, r0, h0), (f1, a1, r1, h1) in zip(ORBIT, ORBIT[1:]):
    for f in range(f0, f1, 5):
        t = (f - f0) / (f1 - f0); t = t * t * (3 - 2 * t)
        kf(cam, "location", f, polar(a0 + (a1 - a0) * t, r0 + (r1 - r0) * t, h0 + (h1 - h0) * t))
kf(cam, "location", 300, polar(*ORBIT[-1][1:]))

sc.render.image_settings.file_format = "PNG"
bpy.ops.wm.save_as_mainfile(filepath=OUT + "/goat_blockout_v2.blend")
if PREVIEW:
    for f in (1, 60, 120, 180, 205, 225, 260, 295):
        sc.frame_set(f); sc.render.filepath = f"{OUT}/prev_{f:03d}.png"
        bpy.ops.render.render(write_still=True)
else:
    sc.render.filepath = OUT + "/frames/f_"
    bpy.ops.render.render(animation=True)
