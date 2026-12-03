import bpy, math, os, random

HERE = os.path.dirname(os.path.abspath(__file__))
RENDERS_DIR = os.path.abspath(os.path.join(HERE, "../../../renders/h2o"))
os.makedirs(RENDERS_DIR, exist_ok=True)

def reset_scene():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    for m in list(bpy.data.materials): bpy.data.materials.remove(m)
    s = bpy.context.scene; r = s.render
    # 3:4 Cinematic aspect ratio (1080x1440)
    r.resolution_x, r.resolution_y = 1080, 1440
    r.fps = 24
    try:
        r.engine = 'BLENDER_EEVEE_NEXT'
        s.eevee.sampling_render = 16
    except:
        try:
            r.engine = 'BLENDER_EEVEE'
            s.eevee.taa_render_samples = 16
        except: pass
    return s, r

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

def setup_lights():
    bpy.ops.object.light_add(type='AREA', location=(0,0,3.5)); L = bpy.context.object; L.data.energy = 800; L.data.size = 3
    bpy.ops.object.light_add(type='SUN', location=(3,-3,4)); S = bpy.context.object; S.data.energy = 2

# ==================== SCENE 1: INTERROGATION (0–6s, 144 frames) ====================
def build_scene1():
    print("--- Building Scene 1 (3:4) ---")
    s, r = reset_scene()
    s.frame_start = 0; s.frame_end = 143
    grey = mat('серый', '#8D99AE'); wall = mat('стена', '#A5ADB8')
    box('Пол', (0,0,-0.01), (10,10,0.02), grey)
    box('Стена_зад', (0,2.5,2), (10,0.1,4), wall)
    box('Стена_бок', (-3,0,2), (0.1,10,4), wall)
    box('Стол', (0,0,0.75), (2.4,1.0,0.06), grey)
    for x in (-0.75, -0.22, 0.3): box('Стул', (x,0.85,0.25), (0.45,0.45,0.5), grey)
    box('Стул_коп', (0,-0.95,0.25), (0.45,0.45,0.5), grey)
    
    ricky, rh = dummy('Рикки', '#FF6B35', (-0.75,0.85,0.3))
    cleo, ch = dummy('Клео', '#00A896', (-0.22,0.85,0.3))
    emma, eh = dummy('Эмма', '#E0FBFC', (0.3,0.85,0.3))
    cop, coph = dummy('Следователь', '#2B2D42', (0,-0.95,0.3), math.pi)

    # Ricky posture
    ricky.rotation_euler[0] = math.radians(-4); rh.rotation_euler[0] = math.radians(-8)
    # Cleo head wobble
    ch.rotation_euler[0] = math.radians(12)
    for f, z in [(0,0),(12,10),(24,-10),(36,8),(48,-10),(60,10),(80,-8),(100,8),(120,-8),(143,0)]:
        key(ch, 'rotation_euler', f, math.radians(z), 2)
    
    # Cop gesture
    for f, a in [(0,0),(20,12),(40,8),(60,14),(80,10)]: key(cop, 'rotation_euler', f, math.radians(-a), 0)
    arm = add(bpy.ops.mesh.primitive_cylinder_add, mat('рука', '#2B2D42'), radius=0.06, depth=0.5, location=(0.25,-0.75,0.95), rotation=(math.radians(90),0,0))
    for f, y in [(0,-0.75),(50,-0.3),(95,-0.3),(105,-1.7),(143,-1.7)]: key(arm, 'location', f, y, 1)

    # Props
    cup = add(bpy.ops.mesh.primitive_cylinder_add, mat('стакан', '#FFFFFF'), radius=0.05, depth=0.13, location=(0.25,-0.15,0.845))
    key(cup, 'location', 0, 0.25, 0); key(cup, 'location', 95, 0.25, 0)
    for f in range(96, 144, 2): key(cup, 'location', f, 0.25 + (0.015 if f%4 else -0.015), 0)
    box('Кулер', (-2.4,2.0,0.5), (0.35,0.35,1.0), grey)
    add(bpy.ops.mesh.primitive_cylinder_add, mat('бутыль', '#2E86FF', 0.6), radius=0.14, depth=0.4, location=(-2.4,2.0,1.2))

    setup_lights()
    
    # Camera: 3:4 lens tracking
    bpy.ops.object.camera_add(); cam = bpy.context.object; s.camera = cam
    tgt = bpy.data.objects.new('цель', None); bpy.context.collection.objects.link(tgt)
    c = cam.constraints.new('TRACK_TO'); c.target = tgt; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
    rig = bpy.data.objects.new('рука_оператора', None); bpy.context.collection.objects.link(rig); cam.parent = rig

    # Keyframes: wide over shoulder -> crash zoom on Rikki bust shot with table visible
    for f, loc, t, lens in [
        (0, (0.85, -2.1, 1.5), (-0.2, 0.85, 1.3), 32),
        (55, (0.8, -2.0, 1.5), (-0.25, 0.85, 1.3), 32),
        (68, (-0.45, -0.95, 1.35), (-0.75, 0.85, 1.15), 45),
        (143, (-0.48, -0.9, 1.35), (-0.75, 0.85, 1.15), 46)
    ]:
        cam.location = loc; cam.keyframe_insert('location', frame=f)
        tgt.location = t; tgt.keyframe_insert('location', frame=f)
        cam.data.lens = lens; cam.data.keyframe_insert('lens', frame=f)
    
    random.seed(42)
    for f in range(0, 144, 3):
        a = 0.01 if not 55 < f < 70 else 0.03
        rig.location = (random.uniform(-a,a), random.uniform(-a,a), random.uniform(-a,a))
        rig.keyframe_insert('location', frame=f)

    frame_dir = os.path.join(HERE, "frames_s1")
    os.makedirs(frame_dir, exist_ok=True)
    r.filepath = os.path.join(frame_dir, "f_")
    bpy.ops.render.render(animation=True)
    os.system(f"ffmpeg -y -framerate 24 -i '{frame_dir}/f_%04d.png' -c:v libx264 -pix_fmt yuv420p '{RENDERS_DIR}/scene1_3x4.mp4'")

# ==================== SCENE 2: WATER TELEKINESIS (6–12s, 144 frames) ====================
def build_scene2():
    print("--- Building Scene 2: Water Telekinesis ---")
    s, r = reset_scene()
    s.frame_start = 0; s.frame_end = 143
    grey = mat('серый', '#8D99AE'); wall = mat('стена', '#A5ADB8')
    box('Пол', (0,0,-0.01), (10,10,0.02), grey)
    box('Стена_зад', (0,2.5,2), (10,0.1,4), wall)
    box('Стена_бок', (-3,0,2), (0.1,10,4), wall)
    box('Стол', (0,0,0.75), (2.4,1.0,0.06), grey)
    
    ricky, rh = dummy('Рикки', '#FF6B35', (-0.75,0.85,0.3))
    cleo, ch = dummy('Клео', '#00A896', (-0.22,0.85,0.3))
    emma, eh = dummy('Эмма', '#E0FBFC', (0.3,0.85,0.3))

    # Cooler in corner
    box('Кулер', (-2.2,1.8,0.5), (0.35,0.35,1.0), grey)
    cooler_bottle = add(bpy.ops.mesh.primitive_cylinder_add, mat('бутыль', '#2E86FF', 0.6), radius=0.14, depth=0.4, location=(-2.2,1.8,1.2))
    
    # Cleo raises arms (arm primitives)
    arm_l = add(bpy.ops.mesh.primitive_cylinder_add, mat('рука_к', '#00A896'), radius=0.05, depth=0.4, location=(-0.35,0.5,0.8), rotation=(0,math.radians(30),0))
    arm_r = add(bpy.ops.mesh.primitive_cylinder_add, mat('рука_к2', '#00A896'), radius=0.05, depth=0.4, location=(-0.09,0.5,0.8), rotation=(0,math.radians(-30),0))
    for f, z in [(0,0.8),(40,1.1),(143,1.15)]:
        key(arm_l, 'location', f, z, 2); key(arm_r, 'location', f, z, 2)

    # Water sphere floating up from cooler to center of room!
    water_orb = add(bpy.ops.mesh.primitive_uv_sphere_add, mat('вода_сфера', '#00F0FF', 0.8), radius=0.28, location=(-2.2,1.8,1.2))
    for f, loc in [(0,(-2.2,1.8,1.2)), (30,(-2.2,1.8,1.6)), (70,(-0.8,0.2,1.5)), (143,(-0.4,0.0,1.55))]:
        key(water_orb, 'location', f, loc[0], 0)
        key(water_orb, 'location', f, loc[1], 1)
        key(water_orb, 'location', f, loc[2], 2)

    setup_lights()
    bpy.ops.object.camera_add(); cam = bpy.context.object; s.camera = cam
    tgt = bpy.data.objects.new('цель_с2', None); bpy.context.collection.objects.link(tgt)
    c = cam.constraints.new('TRACK_TO'); c.target = tgt; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
    rig = bpy.data.objects.new('рука_с2', None); bpy.context.collection.objects.link(rig); cam.parent = rig

    # Camera pans from cooler to floating water orb and Cleo's focused face
    for f, loc, t, lens in [
        (0, (-0.2, -1.8, 1.4), (-2.0, 1.8, 1.3), 30),
        (50, (0.0, -1.6, 1.4), (-1.2, 1.0, 1.4), 35),
        (100, (0.3, -1.3, 1.35), (-0.3, 0.4, 1.35), 42),
        (143, (0.4, -1.2, 1.35), (-0.25, 0.5, 1.35), 45)
    ]:
        cam.location = loc; cam.keyframe_insert('location', frame=f)
        tgt.location = t; tgt.keyframe_insert('location', frame=f)
        cam.data.lens = lens; cam.data.keyframe_insert('lens', frame=f)

    random.seed(88)
    for f in range(0, 144, 3):
        rig.location = (random.uniform(-0.015,0.015), random.uniform(-0.015,0.015), random.uniform(-0.015,0.015))
        rig.keyframe_insert('location', frame=f)

    frame_dir = os.path.join(HERE, "frames_s2")
    os.makedirs(frame_dir, exist_ok=True)
    r.filepath = os.path.join(frame_dir, "f_")
    bpy.ops.render.render(animation=True)
    os.system(f"ffmpeg -y -framerate 24 -i '{frame_dir}/f_%04d.png' -c:v libx264 -pix_fmt yuv420p '{RENDERS_DIR}/scene2_3x4.mp4'")

# ==================== SCENE 3: ICE BLAST & DOOR BREACH (12–18s, 144 frames) ====================
def build_scene3():
    print("--- Building Scene 3: Ice Blast & Door Breach ---")
    s, r = reset_scene()
    s.frame_start = 0; s.frame_end = 143
    grey = mat('серый', '#8D99AE'); wall = mat('стена', '#A5ADB8')
    box('Пол', (0,0,-0.01), (10,10,0.02), grey)
    box('Стена_перед', (0,-2.5,2), (10,0.1,4), wall)
    door = box('Дверь_решетка', (0,-2.5,1.2), (1.2,0.1,2.4), mat('решетка', '#4A5568'))
    
    emma, eh = dummy('Эмма', '#E0FBFC', (0,1.2,0.3))
    eh.rotation_euler[0] = math.radians(5)
    arm_e = add(bpy.ops.mesh.primitive_cylinder_add, mat('рука_э', '#E0FBFC'), radius=0.06, depth=0.6, location=(0,0.8,1.1), rotation=(math.radians(90),0,0))

    # Ice projectile forming and blasting through door!
    ice_ram = add(bpy.ops.mesh.primitive_cone_add, mat('лед_таран', '#FFFFFF', 0.9), radius1=0.3, depth=1.2, location=(0,0.2,1.2), rotation=(math.radians(-90),0,0))
    for f, y in [(0,0.2), (50,0.0), (80,-2.4), (110,-5.0), (143,-7.0)]:
        key(ice_ram, 'location', f, y, 1)

    # Door blown outwards at frame 80
    for f, rot in [(0,0), (78,0), (85,math.radians(-80)), (143,math.radians(-90))]:
        key(door, 'rotation_euler', f, rot, 0)

    setup_lights()
    bpy.ops.object.camera_add(); cam = bpy.context.object; s.camera = cam
    tgt = bpy.data.objects.new('цель_с3', None); bpy.context.collection.objects.link(tgt)
    c = cam.constraints.new('TRACK_TO'); c.target = tgt; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
    rig = bpy.data.objects.new('рука_с3', None); bpy.context.collection.objects.link(rig); cam.parent = rig

    # Low-angle dramatic shot: Emma throws hand forward, camera whips to door blowing open
    for f, loc, t, lens in [
        (0, (0.8, 0.4, 0.9), (0, 1.0, 1.2), 28),
        (50, (0.9, -0.2, 0.85), (0, 0.3, 1.1), 32),
        (80, (0.9, -0.8, 0.8), (0, -2.5, 1.0), 38),
        (143, (0.95, -1.0, 0.8), (0, -3.5, 0.9), 40)
    ]:
        cam.location = loc; cam.keyframe_insert('location', frame=f)
        tgt.location = t; tgt.keyframe_insert('location', frame=f)
        cam.data.lens = lens; cam.data.keyframe_insert('lens', frame=f)

    random.seed(101)
    for f in range(0, 144, 3):
        a = 0.02 if not 75 < f < 90 else 0.05
        rig.location = (random.uniform(-a,a), random.uniform(-a,a), random.uniform(-a,a))
        rig.keyframe_insert('location', frame=f)

    frame_dir = os.path.join(HERE, "frames_s3")
    os.makedirs(frame_dir, exist_ok=True)
    r.filepath = os.path.join(frame_dir, "f_")
    bpy.ops.render.render(animation=True)
    os.system(f"ffmpeg -y -framerate 24 -i '{frame_dir}/f_%04d.png' -c:v libx264 -pix_fmt yuv420p '{RENDERS_DIR}/scene3_3x4.mp4'")

# ==================== SCENE 4: PIER RUN & OCEAN DIVE (18–30s, 288 frames) ====================
def build_scene4():
    print("--- Building Scene 4: Pier Run & Ocean Dive ---")
    s, r = reset_scene()
    s.frame_start = 0; s.frame_end = 287
    wood = mat('дерево', '#5C4033'); ocean = mat('океан', '#0B3C5D', 0.85)
    box('Пирс', (0,0,-0.1), (3.0,18.0,0.2), wood)
    box('Океан', (0,15,-0.6), (30.0,20.0,0.5), ocean)
    
    # 3 girls running together along pier towards edge (Y=6.0 to Y=8.5)
    g1, _ = dummy('Рикки_бег', '#FF6B35', (-0.6,-4.0,0.2))
    g2, _ = dummy('Клео_бег', '#00A896', (0.0,-4.5,0.2))
    g3, _ = dummy('Эмма_бег', '#E0FBFC', (0.6,-4.2,0.2))

    for f, y in [(0,-4.0),(120,2.0),(200,8.0),(240,10.0),(287,11.5)]:
        key(g1, 'location', f, y, 1)
        key(g2, 'location', f, y-0.5, 1)
        key(g3, 'location', f, y-0.2, 1)

    # At frame 210, they leap off pier edge (Z rises, then dives into ocean)
    for f, z in [(0,0.2),(200,0.2),(230,1.8),(260,-0.4),(287,-1.0)]:
        key(g1, 'location', f, z, 2)
        key(g2, 'location', f, z, 2)
        key(g3, 'location', f, z, 2)

    # Big water splash cones at frame 250
    splash = add(bpy.ops.mesh.primitive_cone_add, mat('всплеск', '#FFFFFF', 0.8), radius1=1.2, depth=2.5, location=(0,10.0,-0.4))
    splash.scale = (0.01, 0.01, 0.01)
    key(splash, 'scale', 0, 0.01, 0); key(splash, 'scale', 235, 0.01, 0)
    key(splash, 'scale', 255, 1.2, 0); key(splash, 'scale', 287, 1.8, 0)

    # Sunset warm lighting
    bpy.ops.object.light_add(type='SUN', location=(-5,15,6)); S = bpy.context.object
    S.data.energy = 4; S.data.color = (1.0, 0.65, 0.4)

    bpy.ops.object.camera_add(); cam = bpy.context.object; s.camera = cam
    tgt = bpy.data.objects.new('цель_с4', None); bpy.context.collection.objects.link(tgt)
    c = cam.constraints.new('TRACK_TO'); c.target = tgt; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
    rig = bpy.data.objects.new('рука_с4', None); bpy.context.collection.objects.link(rig); cam.parent = rig

    # Running camera behind girls -> high angle as they leap -> huge water splash hits camera!
    for f, loc, t, lens in [
        (0, (0.0, -8.0, 1.2), (0.0, -3.0, 0.9), 28),
        (120, (0.0, -2.0, 1.3), (0.0, 3.0, 1.0), 30),
        (200, (0.0, 4.0, 1.5), (0.0, 8.5, 1.2), 35),
        (250, (0.0, 7.5, 1.4), (0.0, 10.0, 0.5), 24),
        (287, (0.0, 8.5, 1.2), (0.0, 10.5, 0.0), 22)
    ]:
        cam.location = loc; cam.keyframe_insert('location', frame=f)
        tgt.location = t; tgt.keyframe_insert('location', frame=f)
        cam.data.lens = lens; cam.data.keyframe_insert('lens', frame=f)

    random.seed(777)
    for f in range(0, 288, 3):
        a = 0.025 if f < 220 else 0.06
        rig.location = (random.uniform(-a,a), random.uniform(-a,a), random.uniform(-a,a))
        rig.keyframe_insert('location', frame=f)

    frame_dir = os.path.join(HERE, "frames_s4")
    os.makedirs(frame_dir, exist_ok=True)
    r.filepath = os.path.join(frame_dir, "f_")
    bpy.ops.render.render(animation=True)
    os.system(f"ffmpeg -y -framerate 24 -i '{frame_dir}/f_%04d.png' -c:v libx264 -pix_fmt yuv420p '{RENDERS_DIR}/scene4_3x4.mp4'")

# ==================== MAIN EXECUTION ====================
if __name__ == "__main__":
    build_scene1()
    build_scene2()
    build_scene3()
    build_scene4()

    # Stitch all 4 parts into complete 30-second cut!
    list_path = os.path.join(HERE, "concat_list.txt")
    with open(list_path, "w") as f:
        f.write(f"file '{RENDERS_DIR}/scene1_3x4.mp4'\n")
        f.write(f"file '{RENDERS_DIR}/scene2_3x4.mp4'\n")
        f.write(f"file '{RENDERS_DIR}/scene3_3x4.mp4'\n")
        f.write(f"file '{RENDERS_DIR}/scene4_3x4.mp4'\n")
    
    os.system(f"ffmpeg -y -f concat -safe 0 -i '{list_path}' -c copy '{RENDERS_DIR}/h2o_30s_blocking_3x4.mp4'")
    print("ALL SCENES RENDERED & STITCHED SUCCESSFULLY!")

