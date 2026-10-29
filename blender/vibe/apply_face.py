# Натягивает лицо с селфи на голову героини (проекция спереди по точкам глаз, носа и рта).
# Запуск: Blender -b heroine.blend -P apply_face.py -- [out_png_prefix]
import sys, os
import bpy
import numpy as np
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
FACE = os.path.expanduser("~/Movies/vibe-work/face")
OUT = argv[0] if argv else os.path.expanduser("~/Movies/vibe-work/char/heroine_photo")
TEX_W, TEX_H = 1575, 2100
# точки на селфи (пиксели полноразмерного face_tex.png): глаз слева, глаз справа, кончик носа, линия рта
PHOTO = {"eyeL": (592, 660), "eyeR": (922, 660), "nose": (756, 832), "mouth": (750, 980)}
SKIN_TONE = (0.874, 0.701, 0.625)

scene = bpy.context.scene
obs = {o.name: o for o in scene.objects}
body = next(o for o in scene.objects if o.name.endswith(".body"))
eyes = next(o for o in scene.objects if o.name.endswith(".high-poly"))
teeth = next(o for o in scene.objects if "teeth" in o.name)


def world_verts(ob):
    """Мировые координаты с учётом ключей формы, но без модификаторов (топология та же)."""
    saved = [(m, m.show_viewport) for m in ob.modifiers]
    for m, _ in saved:
        m.show_viewport = False
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(dg)
    me = ev.to_mesh()
    arr = np.array([tuple(ev.matrix_world @ v.co) for v in me.vertices])
    ev.to_mesh_clear()
    for m, s in saved:
        m.show_viewport = s
    return arr


ev = world_verts(eyes)
# камера смотрит с -Y: левый на фото глаз = персонаж справа (x > 0)
eyeL = ev[ev[:, 0] > 0].mean(0)
eyeR = ev[ev[:, 0] < 0].mean(0)
bv = world_verts(body)
head = bv[(bv[:, 2] > eyeL[2] - 0.12) & (bv[:, 2] < eyeL[2]) & (np.abs(bv[:, 0]) < 0.02)]
nose = head[head[:, 1].argmin()]
# линия рта: самая «вдавленная» точка средней линии на 2.5–4 см ниже кончика носа
mid = bv[(np.abs(bv[:, 0]) < 0.002) & (bv[:, 2] < nose[2] - 0.025) & (bv[:, 2] > nose[2] - 0.04)]
mouth = np.array([0.0, nose[1], mid[mid[:, 1].argmax()][2]])
model = {"eyeL": eyeL, "eyeR": eyeR, "nose": nose, "mouth": mouth}
print("MODEL", {k: [round(float(x), 3) for x in v] for k, v in model.items()})

# аффинная подгонка (x, z) -> (u, v) методом наименьших квадратов
A = np.array([[model[k][0], model[k][2], 1.0] for k in PHOTO])
U = np.array([PHOTO[k][0] / TEX_W for k in PHOTO])
V = np.array([1.0 - PHOTO[k][1] / TEX_H for k in PHOTO])
cu, *_ = np.linalg.lstsq(A, U, rcond=None)
cv, *_ = np.linalg.lstsq(A, V, rcond=None)
print("FIT residual u", np.round(A @ cu - U, 4), "v", np.round(A @ cv - V, 4))


def add_photo_uv(ob):
    me = ob.data
    # UV из позы покоя: проекция «прилипает» к коже и едет вместе со скелетом
    co = world_verts(ob)
    uv = me.uv_layers.get("photo") or me.uv_layers.new(name="photo")
    for loop in me.loops:
        x, _, z = co[loop.vertex_index]
        uv.data[loop.index].uv = (cu[0] * x + cu[1] * z + cu[2], cv[0] * x + cv[1] * z + cv[2])


add_photo_uv(body)
add_photo_uv(eyes)

img = bpy.data.images.load(os.path.join(FACE, "face_tex.png"))
mask = bpy.data.images.load(os.path.join(FACE, "face_mask.png"))
mask.colorspace_settings.name = "Non-Color"


def photo_nodes(nt, use_mask):
    uvn = nt.nodes.new("ShaderNodeUVMap")
    uvn.uv_map = "photo"
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = img
    t.extension = "EXTEND"
    nt.links.new(uvn.outputs[0], t.inputs[0])
    p = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(t.outputs[0], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.55
    if not use_mask:
        return p, None
    mt = nt.nodes.new("ShaderNodeTexImage")
    mt.image = mask
    mt.extension = "CLIP"
    nt.links.new(uvn.outputs[0], mt.inputs[0])
    # только поверхности, смотрящие вперёд (иначе фото тянется полосами по бокам головы)
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Normal"], sep.inputs[0])
    rng = nt.nodes.new("ShaderNodeMapRange")
    rng.inputs["From Min"].default_value, rng.inputs["From Max"].default_value = -0.05, -0.55
    nt.links.new(sep.outputs["Y"], rng.inputs["Value"])
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    nt.links.new(mt.outputs["Color"], mul.inputs[0])
    nt.links.new(rng.outputs[0], mul.inputs[1])
    return p, mul.outputs[0]


# кожа тела: исходный шейдер MPFB, подкрашенный под тон фото, + фото по маске
for slot in body.material_slots:
    m = slot.material
    if not m:
        continue
    nt = m.node_tree
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    # кожа вне лица: ровный тон, снятый со щёк на фото (sRGB -> линейный)
    skin = nt.nodes.new("ShaderNodeBsdfPrincipled")
    lin = tuple(((c + 0.055) / 1.055) ** 2.4 for c in SKIN_TONE)
    skin.inputs["Base Color"].default_value = (*lin, 1)
    skin.inputs["Roughness"].default_value = 0.55
    src = skin.outputs[0]
    p, fac = photo_nodes(nt, True)
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(fac, mix.inputs[0])
    nt.links.new(src, mix.inputs[1])
    nt.links.new(p.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    print("FACE ON", m.name)

# глаза: настоящие глаза с фото
for slot in eyes.material_slots:
    nt = slot.material.node_tree
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    p, _ = photo_nodes(nt, False)
    p.inputs["Roughness"].default_value = 0.15
    nt.links.new(p.outputs[0], out.inputs["Surface"])

# свои брови и ресницы есть на фото
for o in scene.objects:
    if "eyebrow" in o.name or "eyelash" in o.name:
        o.hide_render = True
        o.hide_viewport = True

cam = scene.camera


def shot(fname, loc, target, lens):
    cam.location = loc
    cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    scene.render.filepath = fname
    bpy.ops.render.render(write_still=True)
    print("SAVED", fname)


ez = float(eyeL[2])
shot(OUT + "_front.png", (0, -0.9, ez), (0, 0, ez - 0.04), 70)
shot(OUT + "_34.png", (0.55, -0.7, ez + 0.02), (0, 0, ez - 0.04), 70)
shot(OUT + "_full.png", (1.2, -3.6, 0.9), (0, 0, 0.85), 45)
bpy.ops.wm.save_as_mainfile(filepath=OUT + ".blend")
