# Переводит все FBX Mixamo из ~/Movies/vibe-work/mixamo в одну библиотеку действий actions.blend
# (имена MX_<название>, смещение бёдер из сантиметров в метры).
# Запуск: Blender -b --factory-startup -P mixamo_library.py
import os, glob, bpy

D = os.path.expanduser("~/Movies/vibe-work/mixamo")


def fcurves(a):
    if hasattr(a, "fcurves") and len(getattr(a, "fcurves", [])):
        return list(a.fcurves)
    out = []
    for layer in a.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                out += list(bag.fcurves)
    return out


bpy.ops.wm.read_factory_settings(use_empty=True)
for path in sorted(glob.glob(os.path.join(D, "*.fbx"))):
    name = os.path.splitext(os.path.basename(path))[0].replace(" ", "")
    before = set(bpy.data.objects.keys())
    bpy.ops.import_scene.fbx(filepath=path)
    new = [o for o in bpy.data.objects if o.name not in before]
    src = next(o for o in new if o.type == "ARMATURE")
    act = src.animation_data.action
    act.name = f"MX_{name}"
    s = src.scale[0]
    for fc in fcurves(act):
        if fc.data_path.endswith('"].location'):
            for kp in fc.keyframe_points:
                kp.co.y *= s
                kp.handle_left.y *= s
                kp.handle_right.y *= s
    act.use_fake_user = True
    for o in new:
        bpy.data.objects.remove(o)
    print("ACTION", act.name, tuple(act.frame_range))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(D, "actions.blend"))
