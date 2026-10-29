# Финальное качество для фонового рендера: 720x1280 (100%), 32 сэмпла, кадры в <сцена>_full/.
# Запуск: Blender -b sNN_*.blend -P set_full.py -a   (файл сцены не сохраняется)
import os, bpy

sc = bpy.context.scene
sc.render.resolution_percentage = 100
if hasattr(sc.eevee, "taa_render_samples"):
    sc.eevee.taa_render_samples = 32
name = os.path.basename(bpy.data.filepath).split("_")[0]
out = os.path.join(os.path.dirname(bpy.data.filepath), f"{name}_full")
os.makedirs(out, exist_ok=True)
sc.render.image_settings.file_format = "PNG"
sc.render.filepath = os.path.join(out, "f_")
sc.render.use_overwrite = False  # при перезапуске готовые кадры не пересчитываются
print("FULL", name, sc.render.resolution_x, sc.render.resolution_y, sc.frame_start, sc.frame_end)
