import bpy, math
import os as _os; _HERE=_os.path.dirname(_os.path.abspath(__file__))
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
s=bpy.context.scene; r=s.render
r.resolution_x,r.resolution_y=540,960; r.fps=24; s.frame_start=0; s.frame_end=119
try: r.engine='BLENDER_EEVEE_NEXT'
except TypeError:
    try: r.engine='BLENDER_EEVEE'
    except TypeError: pass
def hexc(h): h=h.lstrip('#'); return tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4))
def mat(n,h,a=1):
    m=bpy.data.materials.new(n); m.use_nodes=True
    b=next(x for x in m.node_tree.nodes if x.type=="BSDF_PRINCIPLED")
    b.inputs[0].default_value=(*hexc(h),1); b.inputs['Alpha'].default_value=a; return m
def add(op,mt,**k):
    op(**k); o=bpy.context.object; o.data.materials.append(mt); return o
def box(name,loc,dim,mt):
    o=add(bpy.ops.mesh.primitive_cube_add,mt,location=loc); o.scale=[d/2 for d in dim]; o.name=name; return o
grey=mat('серый','#8D99AE'); wall=mat('стена','#B8BCC4')
box('Пол',(0,0,-0.01),(10,10,0.02),grey); box('Стена_зад',(0,2.5,2),(10,0.1,4),wall); box('Стена_бок',(-3,0,2),(0.1,10,4),wall)
box('Стол',(0,0,0.75),(2.4,1.0,0.06),grey)
for x in (-0.8,-0.25,0.3): box('Стул',(x,0.85,0.25),(0.45,0.45,0.5),grey)
box('Стул_коп',(0,-0.95,0.25),(0.45,0.45,0.5),grey)
def dummy(name,h,loc,face=0):
    m=mat(name,h)
    root=bpy.data.objects.new(name,None); bpy.context.collection.objects.link(root); root.location=loc; root.rotation_euler[2]=face
    body=add(bpy.ops.mesh.primitive_cylinder_add,m,radius=0.25,depth=1.0,location=(0,0,0.5)); body.parent=root
    head=bpy.data.objects.new(name+'_голова',None); bpy.context.collection.objects.link(head); head.parent=root; head.location=(0,0,1.2)
    sp=add(bpy.ops.mesh.primitive_uv_sphere_add,m,radius=0.2,location=(0,0,0)); sp.parent=head
    no=add(bpy.ops.mesh.primitive_cone_add,m,radius1=0.06,depth=0.18,location=(0,-0.25,-0.03),rotation=(math.radians(90),0,0)); no.parent=head
    return root,head
# девочки смотрят на -Y (на копа), коп смотрит на +Y
ricky,rh=dummy('Рикки','#FF6B35',(-0.8,0.85,0.3))
cleo,ch=dummy('Клео','#00A896',(-0.25,0.85,0.3))
emma,eh=dummy('Эмма','#E0FBFC',(0.3,0.85,0.3))
cop,coph=dummy('Следователь','#2B2D42',(0,-0.95,0.3),math.pi)
def key(o,path,f,v,i=None):
    a=getattr(o,path)
    if i is None: setattr(o,path,v); o.keyframe_insert(path,frame=f)
    else: a[i]=v; o.keyframe_insert(path,index=i,frame=f)
# Рикки откинулась, нос вверх, не двигается
ricky.rotation_euler[0]=math.radians(-4); rh.rotation_euler[0]=math.radians(-8)
# Клео: голова вниз, вертит
ch.rotation_euler[0]=math.radians(15)
for f,z in [(0,0),(8,12),(16,-12),(24,10),(32,-12),(40,12),(48,-10),(62,12),(76,-12),(90,10),(104,-12),(119,8)]: key(ch,'rotation_euler',f,math.radians(z),2)
# Эмма прямо — без анимации
# Коп наклоняется и жестикулирует
for f,a in [(0,0),(15,14),(25,10),(35,16),(45,12)]: key(cop,'rotation_euler',f,math.radians(-a),0)
# рука копа
arm=add(bpy.ops.mesh.primitive_cylinder_add,mat('рука','#2B2D42'),radius=0.06,depth=0.5,location=(0.3,-0.75,0.95),rotation=(math.radians(90),0,0)); arm.name='Рука_коп'
for f,y in [(0,-0.75),(43,-0.3),(80,-0.3),(86,-1.7),(119,-1.7)]: key(arm,'location',f,y,1)
# пропсы
add(bpy.ops.mesh.primitive_cube_add,mat('папка','#8B5A2B'),location=(-0.35,-0.15,0.79)).scale=(0.22,0.16,0.01)
cup=add(bpy.ops.mesh.primitive_cylinder_add,mat('стакан','#FFFFFF'),radius=0.05,depth=0.13,location=(0.3,-0.1,0.845)); cup.name='Кофе'
key(cup,'location',0,0.3,0); key(cup,'location',80,0.3,0)
for f in range(82,120,2): key(cup,'location',f,0.3+(0.012 if f%4 else -0.012),0)
for x in (-0.6,-0.45,0.45,0.6): add(bpy.ops.mesh.primitive_torus_add,grey,major_radius=0.05,minor_radius=0.012,location=(x,0.25,0.79))
box('Кулер',(-2.6,2.1,0.5),(0.35,0.35,1.0),grey)
add(bpy.ops.mesh.primitive_cylinder_add,mat('бутыль','#2E86FF',0.6),radius=0.14,depth=0.4,location=(-2.6,2.1,1.2))
bpy.ops.object.light_add(type='AREA',location=(0,0,3.2)); L=bpy.context.object; L.data.energy=600; L.data.size=3
bpy.ops.object.light_add(type='SUN',location=(2,-3,4)); bpy.context.object.data.energy=2
# камера: через плечо копа -> краш-зум на Рикки
bpy.ops.object.camera_add(); cam=bpy.context.object; s.camera=cam
tgt=bpy.data.objects.new('цель',None); bpy.context.collection.objects.link(tgt)
c=cam.constraints.new('TRACK_TO'); c.target=tgt; c.track_axis='TRACK_NEGATIVE_Z'; c.up_axis='UP_Y'
rig=bpy.data.objects.new('рука_оператора',None); bpy.context.collection.objects.link(rig); cam.parent=rig
for f,loc,t,lens in [(0,(0.85,-2.0,1.55),(-0.25,0.85,1.35),30),(43,(0.82,-1.95,1.55),(-0.35,0.85,1.35),30),(52,(-0.55,-0.9,1.45),(-0.8,0.85,1.2),45),(119,(-0.57,-0.85,1.45),(-0.8,0.85,1.2),47)]:
    cam.location=loc; cam.keyframe_insert('location',frame=f); tgt.location=t; tgt.keyframe_insert('location',frame=f)
    cam.data.lens=lens; cam.data.keyframe_insert('lens',frame=f)
import random; random.seed(3)
for f in range(0,120,3):
    a=0.012 if not 45<f<55 else 0.03
    rig.location=(random.uniform(-a,a),random.uniform(-a,a),random.uniform(-a,a)); rig.keyframe_insert('location',frame=f)
r.filepath=_os.path.join(_HERE,'frames','f_')
bpy.ops.wm.save_as_mainfile(filepath=_os.path.join(_HERE,'scene1.blend'))
bpy.ops.render.render(animation=True)
