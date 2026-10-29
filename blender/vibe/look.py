# Образ как на референсе «моя внешность/3д»: золотой свет, растрёпанные волнистые волосы
# с тёмными корнями, чёрная оверсайз-футболка. Запуск: Blender -b ph.blend -P look.py -- out_prefix
import sys, os, math
import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else os.path.expanduser("~/Movies/vibe-work/char/look")
scene = bpy.context.scene
objs = list(scene.objects)
hair = next(o for o in objs if o.type == "MESH" and o.name.split(".")[-1] in
            ("long01", "o4saken_long01", "culturalibre_hair_01", "sonntag78_junglebook_hair", "faydaen_hair_1"))
shirt = next(o for o in objs if "shirt" in o.name)
body = next(o for o in objs if o.name.endswith(".body"))
eyes = next(o for o in objs if o.name.endswith(".high-poly"))
ez = sum((eyes.matrix_world @ v.co).z for v in eyes.data.vertices) / len(eyes.data.vertices)

# ---- волосы: волна + тёмные корни, светлые пряди ---------------------------
zs = [(hair.matrix_world @ v.co).z for v in hair.data.vertices]
top, bottom = max(zs), min(zs)
tex = bpy.data.textures.new("hair_wave", "CLOUDS")
tex.noise_scale = 0.035
disp = hair.modifiers.new("wave", "DISPLACE")
disp.texture = tex
disp.strength = 0.012
disp.mid_level = 0.5
# волна сильнее к кончикам: группа вершин с весом по высоте
vg = hair.vertex_groups.new(name="tips")
for v in hair.data.vertices:
    z = (hair.matrix_world @ v.co).z
    vg.add([v.index], min(1.0, max(0.0, (top - 0.08 - z) / 0.2)), "REPLACE")
disp.vertex_group = "tips"
# модификатор волны до скелета, чтобы волосы двигались с головой
bpy.context.view_layer.objects.active = hair
while hair.modifiers[0].name != "wave":
    bpy.ops.object.modifier_move_up(modifier="wave")

m = hair.active_material
nt = m.node_tree
bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
texn = next(n for n in nt.nodes if n.name == "diffuseTexture")
# высота точки -> цвет: корни у макушки тёмно-русые, длина медово-светлая
geo = nt.nodes.new("ShaderNodeNewGeometry")
sep = nt.nodes.new("ShaderNodeSeparateXYZ")
nt.links.new(geo.outputs["Position"], sep.inputs[0])
rng = nt.nodes.new("ShaderNodeMapRange")
rng.inputs["From Min"].default_value = top - 0.01
rng.inputs["From Max"].default_value = top - 0.09
nt.links.new(sep.outputs["Z"], rng.inputs["Value"])
ramp = nt.nodes.new("ShaderNodeValToRGB")
ramp.color_ramp.elements[0].color = (0.11, 0.065, 0.03, 1)
ramp.color_ramp.elements[1].color = (0.62, 0.44, 0.2, 1)
nt.links.new(rng.outputs[0], ramp.inputs[0])
# светлые пряди: шум вдоль прядей
noise = nt.nodes.new("ShaderNodeTexNoise")
noise.inputs["Scale"].default_value = 18.0
noise.inputs["Detail"].default_value = 2.0
nt.links.new(geo.outputs["Position"], noise.inputs["Vector"])
hl = nt.nodes.new("ShaderNodeMapRange")
hl.inputs["From Min"].default_value, hl.inputs["From Max"].default_value = 0.45, 0.7
nt.links.new(noise.outputs["Fac"], hl.inputs["Value"])
mixhl = nt.nodes.new("ShaderNodeMix")
mixhl.data_type = "RGBA"
mixhl.blend_type = "SCREEN"
nt.links.new(hl.outputs[0], mixhl.inputs[0])
nt.links.new(ramp.outputs[0], mixhl.inputs[6])
mixhl.inputs[7].default_value = (0.75, 0.6, 0.35, 1)
# фактура прядей из исходной текстуры
bw = nt.nodes.new("ShaderNodeRGBToBW")
nt.links.new(texn.outputs["Color"], bw.inputs[0])
lum = nt.nodes.new("ShaderNodeMapRange")
lum.inputs["To Min"].default_value, lum.inputs["To Max"].default_value = 0.55, 1.5
nt.links.new(bw.outputs[0], lum.inputs["Value"])
mul = nt.nodes.new("ShaderNodeMix")
mul.data_type, mul.blend_type = "RGBA", "MULTIPLY"
mul.inputs[0].default_value = 1.0
nt.links.new(mixhl.outputs[2], mul.inputs[6])
nt.links.new(lum.outputs[0], mul.inputs[7])
nt.links.new(mul.outputs[2], bsdf.inputs["Base Color"])
bsdf.inputs["Roughness"].default_value = 0.42
bsdf.inputs["Coat Weight"].default_value = 0.15

# ---- чёрная футболка ---------------------------------------------------------
sm = shirt.active_material
sb = next(n for n in sm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
for l in list(sb.inputs["Base Color"].links):
    sm.node_tree.links.remove(l)
sb.inputs["Base Color"].default_value = (0.018, 0.016, 0.015, 1)
sb.inputs["Roughness"].default_value = 0.85
sb.inputs["Sheen Weight"].default_value = 0.4

# ---- свет: тёплое «закатное» солнце сбоку + мягкий отражённый ----------------
for o in list(scene.objects):
    if o.name == "Floor":
        o.hide_render = True
    elif o.type == "LIGHT":
        bpy.data.objects.remove(o)


def light(name, kind, loc, energy, color, size=1.0, aim=(0, 0, 1.4)):
    d = bpy.data.lights.new(name, kind)
    d.energy, d.color = energy, color
    if kind == "AREA":
        d.size = size
    if kind == "SUN":
        d.angle = math.radians(3)
    o = bpy.data.objects.new(name, d)
    scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o


light("Sun", "SUN", (2.5, -2.0, 2.2), 4.5, (1.0, 0.72, 0.42))
light("Bounce", "AREA", (-1.5, -1.6, 1.2), 25, (1.0, 0.8, 0.6), 2.5)
light("Rim", "AREA", (-0.6, 1.4, 1.9), 40, (1.0, 0.78, 0.5), 1.0)

# фон: стена с тёплым градиентом
world = scene.world
bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value = (0.32, 0.22, 0.15, 1)
bg.inputs[1].default_value = 0.25
wall_me = bpy.data.meshes.new("Wall")
wall_me.from_pydata([(-3, 0.6, 0), (3, 0.6, 0), (3, 0.6, 3.5), (-3, 0.6, 3.5)], [], [(0, 1, 2, 3)])
wall = bpy.data.objects.new("Wall", wall_me)
scene.collection.objects.link(wall)
wm = bpy.data.materials.new("WallM")
wm.use_nodes = True
next(n for n in wm.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (0.5, 0.36, 0.25, 1)
wall_me.materials.append(wm)

# ---- рендер: AgX, мягкие тени, тени от солнца --------------------------------
for vt in ("AgX",):
    try:
        scene.view_settings.view_transform = vt
        scene.view_settings.look = "AgX - Punchy"
    except TypeError:
        pass
scene.view_settings.exposure = 0.3
ee = scene.eevee
for attr, val in (("use_shadows", True), ("use_raytracing", True), ("taa_render_samples", 48),
                  ("use_gtao", True)):
    if hasattr(ee, attr):
        setattr(ee, attr, val)

cam = scene.camera


def shot(fname, loc, target, lens):
    cam.location = loc
    cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    scene.render.filepath = fname
    bpy.ops.render.render(write_still=True)
    print("SAVED", fname)


shot(OUT + "_portrait.png", (0.18, -1.25, ez - 0.02), (0, 0, ez - 0.14), 50)
shot(OUT + "_34.png", (0.6, -0.95, ez), (0, 0, ez - 0.1), 50)
bpy.ops.wm.save_as_mainfile(filepath=OUT + ".blend")
