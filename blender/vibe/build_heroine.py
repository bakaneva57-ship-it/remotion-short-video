# Героиня «dadaria» на MPFB (MakeHuman): тело, лицо, волосы, одежда, скелет mixamo.
# Запуск: Blender -b -P build_heroine.py -- [hair_name] [out_dir]
import sys, os, math
import bpy

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
HAIR = argv[0] if len(argv) > 0 else "o4saken_long01"
OUT = argv[1] if len(argv) > 1 else os.path.expanduser("~/Movies/vibe-work/char")
os.makedirs(OUT, exist_ok=True)

MPFB_DATA = os.path.expanduser("~/Library/Application Support/Blender/5.2/extensions/.user/blender_org/mpfb/data")
EYE_TEX = os.path.join(MPFB_DATA, "eyes/materials/bluegreen_eye.png")
HS = sys.modules["bl_ext.blender_org.mpfb.services.humanservice"].HumanService
TS = sys.modules["bl_ext.blender_org.mpfb.services.targetservice"].TargetService

# пустая сцена
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

info = HS._create_default_human_info_dict()
ph = TS.get_default_macro_info_dict()
ph.update({"gender": 0.0, "age": 0.45, "muscle": 0.45, "weight": 0.5,
           "height": 0.45, "proportions": 0.6, "cupsize": 0.5, "firmness": 0.5})
ph["race"] = {"african": 0.0, "asian": 0.0, "caucasian": 1.0}
info.update({
    "name": "Dadaria",
    "phenotype": ph,
    "rig": "mixamo",
    "eyes": "high-poly/high-poly.mhclo",
    "eyebrows": "eyebrow001/eyebrow001.mhclo",
    "eyelashes": "eyelashes01/eyelashes01.mhclo",
    "teeth": "teeth_base/teeth_base.mhclo",
    "tongue": "tongue01/tongue01.mhclo",
    "hair": f"{HAIR}/{HAIR}.mhclo",
    "skin_mhmat": "young_caucasian_female/young_caucasian_female.mhmat",
    "skin_material_type": "ENHANCED",
    "eyes_material_type": "MAKESKIN",
    "clothes": ["joepal_crude_t-shirt_female/joepal_crude_t-shirt_female.mhclo",
                "toigo_wool_pants/toigo_wool_pants.mhclo",
                "shoes02/shoes02.mhclo"],
    "alternative_materials": {},
    # черты лица с фото: пухлые губы, мягкие щёки, курносый кончик носа, прямые брови
    "targets": [{"target": t, "value": v} for t, v in [
        ("mouth-upperlip-volume-incr", 0.4), ("mouth-lowerlip-volume-incr", 0.4),
        ("mouth-scale-horiz-decr", 0.15),
        ("l-cheek-volume-decr", 0.3), ("r-cheek-volume-decr", 0.3),
        ("nose-point-up", 0.3), ("nose-point-width-incr", 0.2),
        ("eyebrows-trans-down", 0.15), ("eyebrows-angle-down", 0.25),
    ]],
    # серо-зелёные глаза
    "eyes_material_settings": {
        "IrisMajorColor": (0.36, 0.5, 0.42, 1.0), "IrisMinorColor": (0.17, 0.25, 0.2, 1.0),
        "IrisSection4Color": (0.08, 0.1, 0.08, 1.0),
    },
})
if len(argv) > 2:
    info["eyebrows"] = f"{argv[2]}/{argv[2]}.mhclo"
if len(argv) > 3:
    info["clothes"][0] = f"{argv[3]}/{argv[3]}.mhclo"
settings = HS.get_default_deserialization_settings()
settings["subdiv_levels"] = 0
base = HS.deserialize_from_dict(info, settings)
print("HUMAN", base.name, [o.name for o in scene.objects])


# ---- перекраска: волосы мёдом, джинсы голубым, футболка серой -------------
def tint(obj_key, rgb, lo=0.55, hi=1.2):
    """Перекраска: цвет = rgb * яркость текстуры, растянутая в [lo, hi]."""
    for ob in scene.objects:
        if obj_key.lower() not in ob.name.lower() or ob.type != "MESH":
            continue
        for slot in ob.material_slots:
            m = slot.material
            if not m or not m.use_nodes:
                continue
            nt = m.node_tree
            bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if not bsdf:
                continue
            inp = bsdf.inputs["Base Color"]
            tex = next((n for n in nt.nodes if n.type == "TEX_IMAGE" and n.name == "diffuseTexture"), None)
            bw = nt.nodes.new("ShaderNodeRGBToBW")
            rng = nt.nodes.new("ShaderNodeMapRange")
            rng.inputs["To Min"].default_value, rng.inputs["To Max"].default_value = lo, hi
            mix = nt.nodes.new("ShaderNodeMix")
            mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
            mix.inputs[0].default_value = 1.0
            mix.inputs[6].default_value = (*rgb, 1)
            if tex:
                nt.links.new(tex.outputs["Color"], bw.inputs[0])
                nt.links.new(bw.outputs[0], rng.inputs["Value"])
                nt.links.new(rng.outputs[0], mix.inputs[7])
            else:
                mix.inputs[7].default_value = (1, 1, 1, 1)
            nt.links.new(mix.outputs[2], inp)
            print("TINT", ob.name, m.name)


# медовые волосы, светло-голубые джинсы, серая футболка, белые кроссовки
tint(HAIR, (0.5, 0.34, 0.15), 0.45, 1.5)
tint("eyebrow", (0.12, 0.08, 0.05), 0.6, 1.0)
# кожа теплее и румянее
for m in bpy.data.materials:
    if m.name.endswith(".body") and m.use_nodes:
        g = next((n for n in m.node_tree.nodes if n.type == "GROUP"), None)
        if g:
            g.inputs["colorMixIn"].default_value = (1.0, 0.55, 0.42, 1.0)
            g.inputs["colorMixInStrength"].default_value = 0.22
    # процедурные глаза в Eevee дают белую или розовую плёнку: ставим текстуру серо-зелёного глаза
    if m.name.endswith(".high-poly") and m.use_nodes:
        tex = next((n for n in m.node_tree.nodes if n.type == "TEX_IMAGE"), None)
        if tex:
            tex.image = bpy.data.images.load(EYE_TEX)
        print("EYES", [n.type for n in m.node_tree.nodes])
tint("wool_pants", (0.42, 0.56, 0.78), 0.8, 1.15)
tint("t-shirt", (0.42, 0.42, 0.43), 0.9, 1.05)
tint("shoes", (0.9, 0.9, 0.9), 0.85, 1.05)

# ---- свет и камера -----------------------------------------------------------
world = bpy.data.worlds.new("W")
scene.world = world
world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value = (0.93, 0.86, 0.78, 1)
bg.inputs[1].default_value = 0.35


def light(name, kind, loc, rot, energy, color=(1, 1, 1), size=1.0):
    d = bpy.data.lights.new(name, kind)
    d.energy, d.color = energy, color
    if kind == "AREA":
        d.size = size
    o = bpy.data.objects.new(name, d)
    scene.collection.objects.link(o)
    o.location, o.rotation_euler = loc, [math.radians(a) for a in rot]


light("Key", "AREA", (-1.6, -2.2, 2.4), (60, 0, -35), 160, (1.0, 0.88, 0.75), 2.0)
light("Fill", "AREA", (2.0, -1.8, 1.4), (70, 0, 45), 40, (0.85, 0.9, 1.0), 2.0)
light("Rim", "AREA", (0.5, 2.0, 2.2), (-60, 0, 170), 90, (1.0, 0.9, 0.8), 1.5)

floor = bpy.data.meshes.new("Floor")
floor.from_pydata([(-5, -5, 0), (5, -5, 0), (5, 5, 0), (-5, 5, 0)], [], [(0, 1, 2, 3)])
fo = bpy.data.objects.new("Floor", floor)
scene.collection.objects.link(fo)
fm = bpy.data.materials.new("FloorM")
fm.use_nodes = True
next(n for n in fm.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (0.8, 0.75, 0.7, 1)
floor.materials.append(fm)

for eng in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
    try:
        scene.render.engine = eng
        break
    except TypeError:
        pass
scene.render.resolution_x, scene.render.resolution_y = 720, 1280
scene.render.film_transparent = False
try:
    scene.view_settings.view_transform = "Standard"
except TypeError:
    pass

cam_d = bpy.data.cameras.new("Cam")
cam = bpy.data.objects.new("Cam", cam_d)
scene.collection.objects.link(cam)
scene.camera = cam

# высота головы
zs = [(base.matrix_world @ v.co).z for v in base.data.vertices]
top = max(zs)
print("HEIGHT", round(top, 3))


def shot(fname, loc, target, lens):
    from mathutils import Vector
    cam.location = loc
    d = Vector(target) - Vector(loc)
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    cam_d.lens = lens
    scene.render.filepath = os.path.join(OUT, fname)
    bpy.ops.render.render(write_still=True)
    print("SAVED", scene.render.filepath)


shot(f"heroine_{HAIR}_face.png", (0.15, -0.95, top - 0.08), (0, 0, top - 0.14), 70)
shot(f"heroine_{HAIR}_full.png", (1.2, -3.6, top * 0.55), (0, 0, top * 0.5), 45)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, f"heroine_{HAIR}.blend"))
