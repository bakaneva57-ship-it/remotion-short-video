import bpy, math, os, random

HERE = os.path.dirname(os.path.abspath(__file__))
RENDERS_DIR = os.path.abspath(os.path.join(HERE, "../../../renders/h2o"))
os.makedirs(RENDERS_DIR, exist_ok=True)

for o in list(bpy.data.objects): bpy.data.objects.remove(o)
for m in list(bpy.data.materials): bpy.data.materials.remove(m)

s = bpy.context.scene; rnd = s.render
rnd.resolution_x, rnd.resolution_y = 1080, 1440 # 3:4 ratio
rnd.fps = 24
s.frame_start = 0; s.frame_end = 239 # 10 seconds = 240 frames

try:
    rnd.engine = 'BLENDER_EEVEE_NEXT'
    s.eevee.sampling_render = 16
except:
    try:
        rnd.engine = 'BLENDER_EEVEE'
        s.eevee.taa_render_samples = 16
    except: pass

def hexc(h):
    h = h.lstrip('#')
    return tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4))

def mat(n, h, a=1):
    m = bpy.data.materials.new(n); m.use_nodes = True
    b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    b.inputs[0].default_value = (*hexc(h), 1)
    b.inputs['Alpha'].default_value = a
    return m

def add(op, mt, **k):
    op(**k); o = bpy.context.object; o.data.materials.append(mt); return o

def box(name, loc, dim, mt):
    o = add(bpy.ops.mesh.primitive_cube_add, mt, location=loc)
    o.scale = [d/2 for d in dim]; o.name = name; return o

def dummy(name, h, loc, face=0):
    m = mat(name, h)
    root = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(root)
    root.location = loc; root.rotation_euler[2] = face
    body = add(bpy.ops.mesh.primitive_cylinder_add, m, radius=0.25, depth=1.0, location=(0,0,0.5))
    body.parent = root
    head = bpy.data.objects.new(name+'_голова', None); bpy.context.collection.objects.link(head)
    head.parent = root; head.location = (0,0,1.2)
    sp = add(bpy.ops.mesh.primitive_uv_sphere_add, m, radius=0.2, location=(0,0,0))
    sp.parent = head
    no = add(bpy.ops.mesh.primitive_cone_add, m, radius1=0.06, depth=0.18, location=(0,-0.25,-0.03), rotation=(math.radians(90),0,0))
    no.parent = head
    return root, head

def key(o, path, f, v, i=None):
    a = getattr(o, path)
    if i is None: setattr(o, path, v); o.keyframe_insert(path, frame=f)
    else: a[i] = v; o.keyframe_insert(path, index=i, frame=f)

# Room & props
grey = mat('серый', '#8D99AE'); wall = mat('стена', '#A5ADB8')
box('Пол', (0,0,-0.01), (12,12,0.02), grey)
box('Стена_зад', (0,3.0,2), (12,0.1,4), wall)
box('Стена_бок', (-3.5,0,2), (0.1,12,4), wall)
table = box('Стол', (0,0,0.75), (2.4,1.0,0.06), grey)

for x in (-0.75, -0.22, 0.3): box('Стул', (x,0.85,0.25), (0.45,0.45,0.5), grey)
cop_chair = box('Стул_коп', (0,-0.95,0.25), (0.45,0.45,0.5), grey)

# Characters
ricky, rh = dummy('Рикки', '#FF6B35', (-0.75,0.85,0.3))
cleo, ch = dummy('Клео', '#00A896', (-0.22,0.85,0.3))
emma, eh = dummy('Эмма', '#E0FBFC', (0.3,0.85,0.3))
cop, coph = dummy('Следователь', '#2B2D42', (0,-0.95,0.3), math.pi)

# Arm of cop
arm = add(bpy.ops.mesh.primitive_cylinder_add, mat('рука_коп', '#2B2D42'), radius=0.06, depth=0.55, location=(0.2,-0.75,0.95), rotation=(math.radians(90),0,0))
folder = add(bpy.ops.mesh.primitive_cube_add, mat('папка', '#8B5A2B'), location=(0.1,-0.2,0.8))
folder.scale = (0.2, 0.15, 0.01)

cup = add(bpy.ops.mesh.primitive_cylinder_add, mat('стакан', '#FFFFFF'), radius=0.05, depth=0.13, location=(0.2,-0.1,0.845))

# Cooler in corner
box('Кулер', (-2.4,2.2,0.5), (0.35,0.35,1.0), grey)
add(bpy.ops.mesh.primitive_cylinder_add, mat('бутыль', '#2E86FF', 0.6), radius=0.14, depth=0.4, location=(-2.4,2.2,1.2))

# ==================== ANIMATIONS (240 FRAMES = 10 SEC) ====================
# Beat 1 (0–60 f / 0–2.5s): Cop leans in and SLAMS folder
for f, a in [(0,0), (25,-18), (35,-5), (55,-12)]: key(cop, 'rotation_euler', f, math.radians(a), 0)
for f, z in [(0,0.95), (25,1.2), (35,0.82), (55,0.85)]: key(arm, 'location', f, z, 2)
for f, z in [(0,0.8), (25,0.95), (35,0.79), (55,0.79)]: key(folder, 'location', f, z, 2)

# Beat 2 (60–105 f / 2.5–4.4s): Ricky tilts head up with smirk; Cleo looks at her
rh.rotation_euler[0] = math.radians(-8)
for f, r in [(0,-8), (60,-8), (80,-15), (105,-15), (180,-10)]: key(rh, 'rotation_euler', f, math.radians(r), 0)
for f, r in [(0,0), (60,0), (75,math.radians(-25)), (110,math.radians(-25)), (180,math.radians(20))]: key(ch, 'rotation_euler', f, r, 2)

# Beat 3 (105–165 f / 4.4–6.9s): Cup shakes violently; Cop recoils chair!
key(cup, 'location', 0, 0.2, 0); key(cup, 'location', 105, 0.2, 0)
for f in range(106, 155, 2):
    key(cup, 'location', f, 0.2 + (0.02 if f%4 else -0.02), 0)
    key(cup, 'location', f, 0.845 + (0.015 if f%4 else 0), 2)

# Cop recoils and pulls arm back
for f, y in [(0,-0.75), (105,-0.3), (120,-1.4), (239,-1.4)]: key(arm, 'location', f, y, 1)
for f, y in [(0,-0.95), (110,-0.95), (130,-1.5), (239,-1.5)]:
    key(cop, 'location', f, y, 1)
    key(cop_chair, 'location', f, y, 1)

# Beat 4 (165–239 f / 6.9–10s): Emma smirks, Cleo turns to Emma, Ricky crosses arms
for f, r in [(0,0), (160,0), (180,math.radians(-15)), (239,math.radians(-15))]: key(eh, 'rotation_euler', f, r, 2)

# ==================== CAMERA: DYNAMIC 10-SECOND REEL (3:4) ====================
bpy.ops.object.light_add(type='AREA', location=(0,0,3.5)); L = bpy.context.object; L.data.energy = 800; L.data.size = 3
bpy.ops.object.light_add(type='SUN', location=(3,-3,4)); S = bpy.context.object; S.data.energy = 2.5

bpy.ops.object.camera_add(); cam = bpy.context.object; s.camera = cam
tgt = bpy.data.objects.new('цель_динамика', None); bpy.context.collection.objects.link(tgt)
c = cam.constraints.new('TRACK_TO'); c.target = tgt; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
rig = bpy.data.objects.new('рука_динамика', None); bpy.context.collection.objects.link(rig); cam.parent = rig

# 4 camera beats across 10 seconds:
# 1. 0–55: Medium wide over shoulder (slamming folder)
# 2. 60–100: Crash-zoom to Rikki with 4-deg Dutch tilt roll
# 3. 105–155: Whip down to boiling cup & cop's recoiling arm
# 4. 165–239: Pull back to wide group shot: girls smirking together, cop scared in foreground
cam_beats = [
    (0,   (0.85, -2.1, 1.5),  (-0.2, 0.85, 1.3),  32),
    (50,  (0.8, -2.0, 1.45),  (-0.2, 0.85, 1.28), 32),
    # Crash zoom on Rikki (bust shot)
    (65,  (-0.45, -0.9, 1.35), (-0.75, 0.85, 1.15), 46),
    (100, (-0.46, -0.85, 1.35), (-0.75, 0.85, 1.15), 48),
    # Whip pan down to boiling cup & cop's hand
    (110, (0.0, -1.1, 1.25),  (0.2, -0.1, 0.85),  38),
    (150, (0.05, -1.2, 1.25), (0.2, -0.1, 0.85),  38),
    # Pull back to wide group triumph shot
    (170, (0.4, -2.4, 1.45),  (-0.2, 0.85, 1.2),  30),
    (239, (0.35, -2.5, 1.45), (-0.2, 0.85, 1.2),  30)
]

for f, loc, t, lens in cam_beats:
    cam.location = loc; cam.keyframe_insert('location', frame=f)
    tgt.location = t; tgt.keyframe_insert('location', frame=f)
    cam.data.lens = lens; cam.data.keyframe_insert('lens', frame=f)

random.seed(999)
for f in range(0, 240, 2):
    # Dynamic camera shake on every frame
    shake = 0.015 if not (55<f<70 or 105<f<120 or 160<f<175) else 0.045
    rig.location = (random.uniform(-shake, shake), random.uniform(-shake, shake), random.uniform(-shake, shake))
    rig.keyframe_insert('location', frame=f)

frame_dir = os.path.join(HERE, "frames_10s_dynamic")
os.makedirs(frame_dir, exist_ok=True)
rnd.filepath = os.path.join(frame_dir, "f_")
bpy.ops.render.render(animation=True)

out_mp4 = os.path.join(RENDERS_DIR, "scene1_10s_dynamic_3x4.mp4")
os.system(f"ffmpeg -y -framerate 24 -i '{frame_dir}/f_%04d.png' -c:v libx264 -pix_fmt yuv420p '{out_mp4}'")
print("RENDERED 10s DYNAMIC SCENE 1 SUCCESSFULLY TO:", out_mp4)
