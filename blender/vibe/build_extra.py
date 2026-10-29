# Массовка на MPFB: человек со скелетом mixamo, одежда и волосы из пакетов.
# Запуск: Blender -b -P build_extra.py -- name gender age hair clothes1,clothes2 skin out.blend
import sys, os, bpy

a = sys.argv[sys.argv.index("--") + 1:]
NAME, GENDER, AGE, HAIR, CLOTHES, SKIN, OUT = a[0], float(a[1]), float(a[2]), a[3], a[4].split(","), a[5], a[6]
HS = sys.modules["bl_ext.blender_org.mpfb.services.humanservice"].HumanService
TS = sys.modules["bl_ext.blender_org.mpfb.services.targetservice"].TargetService
bpy.ops.wm.read_factory_settings(use_empty=True)
info = HS._create_default_human_info_dict()
ph = TS.get_default_macro_info_dict()
ph.update({"gender": GENDER, "age": AGE, "weight": 0.55, "muscle": 0.5, "height": 0.5})
ph["race"] = {"african": 0.0, "asian": 0.0, "caucasian": 1.0}
info.update({
    "name": NAME, "phenotype": ph, "rig": "mixamo",
    "eyes": "high-poly/high-poly.mhclo", "eyebrows": "eyebrow001/eyebrow001.mhclo",
    "eyelashes": "eyelashes01/eyelashes01.mhclo",
    "hair": f"{HAIR}/{HAIR}.mhclo" if HAIR != "-" else "",
    "skin_mhmat": f"{SKIN}/{SKIN}.mhmat", "skin_material_type": "ENHANCED",
    "eyes_material_type": "MAKESKIN",
    "clothes": [f"{c}/{c}.mhclo" for c in CLOTHES], "alternative_materials": {},
})
s = HS.get_default_deserialization_settings()
s["subdiv_levels"] = 0
HS.deserialize_from_dict(info, s)
col = bpy.data.collections.new(NAME)
bpy.context.scene.collection.children.link(col)
for o in list(bpy.context.scene.collection.objects):
    bpy.context.scene.collection.objects.unlink(o)
    col.objects.link(o)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("SAVED", OUT, [o.name for o in col.objects])
