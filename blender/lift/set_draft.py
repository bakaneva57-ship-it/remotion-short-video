# Черновое качество: 50% (360x640), 8 сэмплов, каждый 2-й кадр (frame_step в файле), кадры в lift_draft/.
import os, bpy
sc = bpy.context.scene
sc.render.resolution_percentage = 50
sc.eevee.taa_render_samples = 8
out = os.path.join(os.path.dirname(bpy.data.filepath), "lift_draft")
os.makedirs(out, exist_ok=True)
sc.render.image_settings.file_format = "PNG"
sc.render.filepath = os.path.join(out, "f_")
sc.render.use_overwrite = False
