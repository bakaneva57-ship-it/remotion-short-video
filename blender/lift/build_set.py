# Локация «Почему в лифте пропадает связь»: здание в разрезе, металлическая шахта с кабиной,
# вышка связи снаружи, светящиеся волны. Запускается в живом Blender поверх lift.blend
# (героиня, ElevWall, CellTower, ButtonPanel уже импортированы).
import bpy, math, os
from mathutils import Vector

PH = os.path.expanduser("~/Movies/vibe-work/assets/polyhaven")
sc = bpy.context.scene
col = bpy.data.collections.get("Set") or bpy.data.collections.new("Set")
if col.name not in sc.collection.children:
    sc.collection.children.link(col)
for o in list(col.objects):
    bpy.data.objects.remove(o)


def mat_tex(name, tid, scale=1.0, tint=None, metal=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(b.outputs[0], out.inputs[0])
    b.inputs["Metallic"].default_value = metal
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale, scale, scale)
    nt.links.new(tc.outputs["Object"], mp.inputs[0])
    for f, inp in (("Diffuse", "Base Color"), ("Rough", "Roughness"), ("nor_gl", "Normal")):
        p = next((os.path.join(PH, tid, x) for x in os.listdir(os.path.join(PH, tid)) if x.startswith(f)), None)
        if not p:
            continue
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(p, check_existing=True)
        t.projection = "BOX"
        t.projection_blend = 0.3
        nt.links.new(mp.outputs[0], t.inputs[0])
        if f != "Diffuse":
            t.image.colorspace_settings.name = "Non-Color"
        if f == "nor_gl":
            n = nt.nodes.new("ShaderNodeNormalMap")
            nt.links.new(t.outputs[0], n.inputs["Color"])
            nt.links.new(n.outputs[0], b.inputs["Normal"])
        elif f == "Diffuse" and tint:
            mix = nt.nodes.new("ShaderNodeMix")
            mix.data_type = "RGBA"
            mix.blend_type = "MULTIPLY"
            mix.inputs["Factor"].default_value = 1.0
            nt.links.new(t.outputs[0], mix.inputs[6])
            mix.inputs[7].default_value = (*tint, 1)
            nt.links.new(mix.outputs[2], b.inputs["Base Color"])
        else:
            nt.links.new(t.outputs[0], b.inputs[inp])
    return m


def mat_flat(name, color, rough=0.5, metal=0.0, emit=0.0, alpha=1.0, transmission=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Alpha"].default_value = alpha
    b.inputs["Transmission Weight"].default_value = transmission
    if emit:
        b.inputs["Emission Color"].default_value = (*color, 1)
        b.inputs["Emission Strength"].default_value = emit
    if alpha < 1 or transmission:
        m.surface_render_method = "BLENDED" if alpha < 1 else "DITHERED"
    return m


def box(name, size, loc, mat):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(mat)
    for c in o.users_collection:
        c.objects.unlink(o)
    col.objects.link(o)
    return o


concrete = mat_tex("Concrete", "concrete_floor_02", 0.25, tint=(0.95, 0.95, 0.97))
asphalt = mat_tex("Asphalt", "asphalt_02", 0.12)
steel = mat_tex("ShaftSteel", "metal_plate", 0.6, tint=(0.75, 0.78, 0.82), metal=1.0)
beam = mat_flat("Beam", (0.18, 0.2, 0.23), 0.35, 1.0)
glass = mat_flat("Glass", (0.75, 0.88, 0.95), 0.05, 0.0, alpha=0.18)
cabin = mat_flat("Cabin", (0.62, 0.64, 0.66), 0.25, 1.0)
white = mat_flat("WhiteWall", (0.92, 0.92, 0.9), 0.6)

# земля и площадь
box("Ground", (400, 400, 0.1), (0, 0, -0.06), asphalt)
# здание: этажи 4 м, 5 этажей; холл — первый этаж (y>0 перед стеной лифтов)
X0, X1, Y0, Y1, H = -7.0, 4.0, -5.0, 6.0, 4.0
for i in range(6):
    box(f"Slab{i}", (X1 - X0, Y1 - Y0, 0.3), ((X0 + X1) / 2, (Y0 + Y1) / 2, i * H - 0.15 if i else -0.04), concrete)
for x in (X0, X1):
    for y in (Y0, Y1):
        box(f"Col{x}{y}", (0.4, 0.4, 5 * H), (x, y, 5 * H / 2), concrete)
# стеклянные стены: дальняя (к вышке) и левая; правая и ближняя открыты — разрез
box("GlassBack", (X1 - X0, 0.05, 5 * H), ((X0 + X1) / 2, Y0, 5 * H / 2), glass)
box("GlassLeft", (0.05, Y1 - Y0, 5 * H), (X0, (Y0 + Y1) / 2, 5 * H / 2), glass)
# стена лифтового холла по обе стороны от дверей (ElevWall стоит в y=0)
box("LobbyWallL", (X0 + 4.6 - X0, 0.25, H - 0.3), ((X0 - 4.4) / 2 - 0.2, 0.05, (H - 0.3) / 2), white)
box("LobbyWallR", (X1 - 1.15, 0.25, H - 0.3), ((1.15 + X1) / 2, 0.05, (H - 0.3) / 2), white)
box("LobbyWallTop", (5.8, 0.25, H - 2.45), (-1.25, 0.05, 2.45 + (H - 2.45) / 2 - 0.15), white)

# шахта лифта за дверью 1: металл, рёбра; кабина внутри
SX0, SX1, SY0, SY1 = -1.1, 1.1, -2.6, -0.15
box("ShaftBack", (SX1 - SX0, 0.08, 5 * H + 2), (0, SY0, (5 * H - 2) / 2), steel)
box("ShaftL", (0.08, SY1 - SY0, 5 * H + 2), (SX0, (SY0 + SY1) / 2, (5 * H - 2) / 2), steel)
box("ShaftR", (0.08, SY1 - SY0, 5 * H + 2), (SX1, (SY0 + SY1) / 2, (5 * H - 2) / 2), steel)
for k in range(0, 21, 2):
    for x in (SX0 - 0.06, SX1 + 0.06):
        box(f"Rib{k}{x}", (0.06, SY1 - SY0 + 0.1, 0.12), (x, (SY0 + SY1) / 2, k), beam)
    box(f"RibB{k}", (SX1 - SX0 + 0.2, 0.06, 0.12), (0, SY0 - 0.06, k), beam)
for x in (SX0 - 0.06, SX1 + 0.06):
    for y in (SY0 - 0.06, SY1):
        box(f"Rail{x}{y}", (0.1, 0.1, 5 * H + 2), (x, y, (5 * H - 2) / 2), beam)
# кабина: пол, потолок, три стены (передняя — двери ElevWall)
CX0, CX1, CY0, CY1 = -0.95, 0.95, -2.45, -0.2
box("CabFloor", (CX1 - CX0, CY1 - CY0, 0.1), (0, (CY0 + CY1) / 2, 0.0), cabin)
box("CabCeil", (CX1 - CX0, CY1 - CY0, 0.1), (0, (CY0 + CY1) / 2, 2.4), cabin)
box("CabBack", (CX1 - CX0, 0.05, 2.4), (0, CY0, 1.2), cabin)
box("CabL", (0.05, CY1 - CY0, 2.4), (CX0, (CY0 + CY1) / 2, 1.2), cabin)
box("CabR", (0.05, CY1 - CY0, 2.4), (CX1, (CY0 + CY1) / 2, 1.2), cabin)
bpy.ops.object.light_add(type="AREA", location=(0, (CY0 + CY1) / 2, 2.3))
cl = bpy.context.object
cl.name = "CabLight"
cl.data.energy = 120
cl.data.size = 1.2
cl.data.color = (1.0, 0.95, 0.85)
for c in cl.users_collection:
    c.objects.unlink(cl)
col.objects.link(cl)
pn = bpy.data.objects["ButtonPanel"]
pn.location = (CX1 - 0.04, -0.8, 1.25)
pn.rotation_euler = (0, 0, math.pi / 2)

# небо и солнце
w = sc.world or bpy.data.worlds.new("World")
sc.world = w
w.use_nodes = True
nt = w.node_tree
nt.nodes.clear()
env = nt.nodes.new("ShaderNodeTexEnvironment")
env.image = bpy.data.images.load(os.path.join(PH, "sky.hdr"), check_existing=True)
bg = nt.nodes.new("ShaderNodeBackground")
bg.inputs["Strength"].default_value = 1.0
o = nt.nodes.new("ShaderNodeOutputWorld")
nt.links.new(env.outputs[0], bg.inputs[0])
nt.links.new(bg.outputs[0], o.inputs[0])
sun = bpy.data.objects.get("Sun")
if not sun:
    bpy.ops.object.light_add(type="SUN")
    sun = bpy.context.object
    sun.name = "Sun"
sun.data.energy = 3.5
sun.rotation_euler = (math.radians(50), 0, math.radians(35))
print("SET OK", len(col.objects))
