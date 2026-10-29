# Проверка: движение Mixamo на скелете героини (прямой перенос action по именам костей).
# Запуск: Blender -b heroine_fb.blend -P mixamo_test.py -- Excited out_prefix
import sys, os, bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
NAME, OUT = argv[0], argv[1]
sc = bpy.context.scene
rig = bpy.data.objects["Dadaria"]
before = set(bpy.data.objects.keys())
bpy.ops.import_scene.fbx(filepath=os.path.expanduser(f"~/Movies/vibe-work/mixamo/{NAME}.fbx"))
src = next(o for o in bpy.data.objects if o.name not in before and o.type == "ARMATURE")
act = src.animation_data.action
print("ACTION", act.name, tuple(act.frame_range), "src scale", tuple(src.scale))
for o in [o for o in bpy.data.objects if o.name not in before]:
    o.hide_render = True
for pb in rig.pose.bones:
    pb.rotation_mode = "QUATERNION"


def fcurves(a):
    if hasattr(a, "fcurves") and len(getattr(a, "fcurves", [])):
        return list(a.fcurves)
    out = []
    for layer in a.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                out += list(bag.fcurves)
    return out


# смещение бёдер у Mixamo в сантиметрах (арматура 0.01): переводим в метры
act = act.copy()
s = src.scale[0]
for fc in fcurves(act):
    if fc.data_path.endswith('"].location'):
        for kp in fc.keyframe_points:
            kp.co.y *= s
            kp.handle_left.y *= s
            kp.handle_right.y *= s
print("FCURVES", len(fcurves(act)))
rig.animation_data_create()
rig.animation_data.action = act
if hasattr(rig.animation_data, "action_slot") and act.slots:
    rig.animation_data.action_slot = act.slots[0]
f0, f1 = int(act.frame_range[0]), int(act.frame_range[1])
cam = sc.camera
cam.location = (0.9, -3.2, 1.2)
cam.rotation_euler = (Vector((0, 0, 0.95)) - cam.location).to_track_quat("-Z", "Y").to_euler()
cam.data.lens = 40
sc.render.resolution_percentage = 40
for i, f in enumerate((f0, (f0 + f1) // 2, f1 - 1)):
    sc.frame_set(f)
    sc.render.filepath = f"{OUT}_{i}.png"
    bpy.ops.render.render(write_still=True)
print("DONE")
