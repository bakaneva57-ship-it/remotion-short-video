# Удаляет у камеры ключи на кадрах, которых нет в списке (остатки от сцены-основы).
# Запуск: Blender -b scene.blend -P fix_cam_keys.py -- 1,120
import sys, bpy

keep = {int(x) for x in sys.argv[sys.argv.index("--") + 1].split(",")}
for ob in (bpy.context.scene.camera, bpy.context.scene.camera.data):
    ad = ob.animation_data
    if not ad or not ad.action:
        continue
    a = ad.action
    fcs = list(a.fcurves) if hasattr(a, "fcurves") and len(a.fcurves) else [
        fc for l in a.layers for s in l.strips for b in s.channelbags for fc in b.fcurves]
    for fc in fcs:
        for kp in [k for k in fc.keyframe_points if round(k.co.x) not in keep][::-1]:
            fc.keyframe_points.remove(kp)
    print("FIXED", ob.name, [(fc.data_path, [round(k.co.x) for k in fc.keyframe_points]) for fc in fcs][:2])
bpy.ops.wm.save_mainfile()
