"""
Диалог двух блочных 3D-персонажей (по фото) в стиле вирусных Reels/Shorts.
Blender 5.x. Строит сцену, риг, анимацию, камеры (Shot-Reverse-Shot, 9:16),
сохраняет dialogue.blend и рендерит видео.

Запуск (из терминала):
  /Applications/Blender.app/Contents/MacOS/Blender -b -P create_dialogue.py
Опции после "--":
  --stills 40,120,200   отрендерить только эти кадры (PNG) вместо видео
  --preview             половинное разрешение и мало сэмплов
  --no-render           только собрать сцену и сохранить .blend
  --frames 1-200        рендерить только этот диапазон кадров (для параллельного рендера, JPEG в --frames-dir)
  --hq                  полное качество (по умолчанию быстрый режим: кадр ~1,4 с)
  --burn-subs           вшить субтитры в кадр (по умолчанию НЕТ: субтитры накладывает Remotion)
  --out ПАПКА           куда класть результат (по умолчанию рядом со скриптом)
"""

import bpy
import json
import math
import os
import random
import re
import subprocess
import sys
from mathutils import Vector, Matrix

# -----------------------------------------------------------------------------
# Настройки
# -----------------------------------------------------------------------------
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def arg_val(name, default=None):
    return argv[argv.index(name) + 1] if name in argv else default


HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
OUT = arg_val("--out", HERE)
os.makedirs(OUT, exist_ok=True)
BLEND_FILE = os.path.join(OUT, "dialogue.blend")
VIDEO_FILE = os.path.join(OUT, "dialogue.mp4")
PREVIEW = "--preview" in argv
STILLS = [int(x) for x in arg_val("--stills", "").split(",") if x]
NO_RENDER = "--no-render" in argv
BURN_SUBS = "--burn-subs" in argv
HQ = "--hq" in argv        # полное качество: размытие фона, трассировка, тени у всех ламп (в 2 раза дольше)
FRAME_RANGE = tuple(int(x) for x in arg_val("--frames", "").split("-")) if arg_val("--frames") else None
FRAMES_DIR = arg_val("--frames-dir")        # куда класть JPEG-кадры (в параллельном режиме)
PH = os.path.join(HERE, "assets", "polyhaven")   # ассеты Poly Haven (download_polyhaven.py)
TIMING = None
_tp = arg_val("--timing", os.path.join(HERE, "timing.json"))
if os.path.exists(_tp) and "--no-audio" not in argv:
    with open(_tp, encoding="utf-8") as _f:
        TIMING = json.load(_f)       # реальные тайминги озвучки (prepare_audio.py)
AUDIO_FILE = os.path.join(HERE, "аудио", "dialogue_audio.wav")

FPS = 30
CAM_MAN = (1.0, -5.0, 1.85)         # камеры «вопрос–ответ»: над плечом собеседника
CAM_WOMAN = (-1.0, -5.0, 1.85)
CAM_WIDE = (0.0, -7.8, 2.2)
CAM_TWO = (0.0, -5.8, 1.9)          # двойной план для объятия
ORBIT_DEG = 55                      # на сколько градусов камера облетает пару
HUG_DX = 0.45                       # на сколько метров каждый шагает навстречу
HUG_LINE, HUG_FRAC = 7, 0.55        # объятие начинается на 55% этой реплики
CHAR_MAN_X, CHAR_WOMAN_X = -1.35, 1.35
BACKDROP_Y = 2.6                      # плоскость фона-фото за персонажами
BACKDROP_W, BACKDROP_H = 4.4, 5.87    # м; фото 3:4
# где на фото голова человека (доли ширины/высоты): по ней фото совмещается с 3D-головой
BACKDROP_HEAD = {"man": (0.613, 0.34), "woman": (0.447, 0.44)}
RES_X, RES_Y = (540, 960) if PREVIEW else (1080, 1920)
SAMPLES = int(arg_val("--samples", 8 if PREVIEW else 10))
SYL = 0.17            # секунд на слог
MAX_JAW = 0.10        # максимальное раскрытие рта, рад
JAW_SIGN = 1.0        # знак поворота челюсти (проверено визуально)
random.seed(7)

# Вертикальные размеры персонажа (м). Лицом персонаж смотрит в -Y.
HEAD_W, HEAD_D, HEAD_H = 1.0, 0.9, 0.9
JAW_H = 0.32
HEAD_BOTTOM = 1.4
FACE_Y = -HEAD_D / 2

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

# -----------------------------------------------------------------------------
# Материалы
# -----------------------------------------------------------------------------
_mats = {}


def mat(name, color=None, rough=0.6, metal=0.0, emit=None, strength=0.0,
        alpha=1.0, pixel=0.0):
    """Principled-материал. pixel>0 — «воксельный» шахматный шум по цвету."""
    if name in _mats:
        return _mats[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    c = (*color[:3], 1.0)
    bsdf.inputs["Base Color"].default_value = c
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if alpha < 1.0:
        bsdf.inputs["Alpha"].default_value = alpha
        try:
            m.surface_render_method = "BLENDED"
        except Exception:
            pass
    if emit is not None:
        bsdf.inputs["Emission Color"].default_value = (*emit[:3], 1.0)
        bsdf.inputs["Emission Strength"].default_value = strength
    if pixel > 0:
        chk = nt.nodes.new("ShaderNodeTexChecker")
        chk.inputs["Scale"].default_value = 5.0
        chk.inputs["Color1"].default_value = c
        chk.inputs["Color2"].default_value = (c[0] * (1 - pixel), c[1] * (1 - pixel),
                                              c[2] * (1 - pixel), 1.0)
        nt.links.new(chk.outputs["Color"], bsdf.inputs["Base Color"])
    _mats[name] = m
    return m


def neon(name, color, strength=8.0):
    return mat(name, color, emit=color, strength=strength, rough=0.4)


def ph_mat(name, folder, tint=(1, 1, 1), scale=0.4, rough_mul=1.0, fallback=(0.1, 0.1, 0.15)):
    """Материал из текстур Poly Haven (Diffuse/Rough/nor_gl). Нет файлов — плоский цвет."""
    d = os.path.join(PH, folder)
    if name in _mats:
        return _mats[name]
    if not os.path.isdir(d):
        return mat(name, fallback, rough=0.4)
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    coord = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale, scale, scale)
    nt.links.new(coord.outputs["Object"], mp.inputs["Vector"])

    def img(fn, nonc):
        n = nt.nodes.new("ShaderNodeTexImage")
        n.image = bpy.data.images.load(os.path.join(d, fn))
        if nonc:
            n.image.colorspace_settings.name = "Non-Color"
        nt.links.new(mp.outputs["Vector"], n.inputs["Vector"])
        return n
    diff = img("Diffuse.jpg", False)
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 1.0
    mix.inputs["B"].default_value = (*tint, 1.0)
    nt.links.new(diff.outputs["Color"], mix.inputs["A"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    rough = img("Rough.jpg", True)
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = rough_mul
    nt.links.new(rough.outputs["Color"], mul.inputs[0])
    nt.links.new(mul.outputs["Value"], bsdf.inputs["Roughness"])
    nor = img("nor_gl.jpg", True)
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(nor.outputs["Color"], nm.inputs["Color"])
    nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    _mats[name] = m
    return m


# -----------------------------------------------------------------------------
# Геометрия
# -----------------------------------------------------------------------------
_BOX_FACES = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1),
              (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]


def box_mesh(name, dims):
    sx, sy, sz = dims
    verts = [(x * sx / 2, y * sy / 2, z * sz / 2)
             for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], _BOX_FACES)
    me.update()
    return me


def new_box(name, dims, world_matrix, material, bevel=0.0):
    ob = bpy.data.objects.new(name, box_mesh(name, dims))
    scene.collection.objects.link(ob)
    ob.data.materials.append(material)
    ob.matrix_world = world_matrix
    if bevel:
        b = ob.modifiers.new("bevel", "BEVEL")
        b.width = bevel
        b.segments = 2
        b.limit_method = "ANGLE"
    return ob


def attach(ob, parent, bone=None):
    """Привязка с сохранением мирового положения (в т.ч. к кости)."""
    mw = ob.matrix_world.copy()
    ob.parent = parent
    if bone:
        ob.parent_type = "BONE"
        ob.parent_bone = bone
        b = parent.data.bones[bone]
        pm = parent.matrix_world @ b.matrix_local @ Matrix.Translation((0, b.length, 0))
        ob.matrix_parent_inverse = pm.inverted()
    else:
        ob.matrix_parent_inverse = parent.matrix_world.inverted()
    ob.matrix_basis = mw


# -----------------------------------------------------------------------------
# Сборщик анимации: все ключи собираем и вставляем один раз, без конфликтов
# -----------------------------------------------------------------------------
class Anim:
    def __init__(self):
        self.ch = {}

    def key(self, target, path, idx, frame, value, interp="BEZIER"):
        k = (id(target), path, idx)
        if k not in self.ch:
            self.ch[k] = [target, path, idx, {}, interp]
        self.ch[k][3][int(frame)] = value

    def snapshot(self):
        return {k: set(v[3]) for k, v in self.ch.items()}

    def prune(self, snap, targets, after):
        """Удаляет ключи, добавленные после snapshot у targets, позже кадра after."""
        ids = {id(t) for t in targets}
        for k, v in self.ch.items():
            if k[0] in ids:
                for f in [f for f in v[3] if f > after and f not in snap.get(k, ())]:
                    del v[3][f]

    def bake(self):
        prefs = bpy.context.preferences.edit
        for target, path, idx, keys, interp in self.ch.values():
            prefs.keyframe_new_interpolation_type = interp
            for f in sorted(keys):
                if idx < 0:      # пользовательское свойство (управляющие значения лица)
                    target[path[2:-2]] = keys[f]
                    target.keyframe_insert(data_path=path, frame=f)
                else:
                    getattr(target, path)[idx] = keys[f]
                    target.keyframe_insert(data_path=path, index=idx, frame=f)
        prefs.keyframe_new_interpolation_type = "BEZIER"


anim = Anim()


# -----------------------------------------------------------------------------
# Персонаж: блочное тело, риг, лицо
# -----------------------------------------------------------------------------
class Character:
    def __init__(self, name, origin, rot_z, look):
        self.name = name
        self.look = look
        self.parts = []
        data = bpy.data.armatures.new(f"{name}_Rig")
        self.arm = bpy.data.objects.new(f"{name}_Rig", data)
        scene.collection.objects.link(self.arm)
        self.arm.location = origin
        self.arm.rotation_euler.z = rot_z
        self.arm.show_in_front = True
        bpy.context.view_layer.objects.active = self.arm
        bpy.ops.object.mode_set(mode="EDIT")
        eb = data.edit_bones

        def bone(n, head, tail, parent=None):
            b = eb.new(n)
            b.head, b.tail = head, tail
            if parent:
                b.parent = eb[parent]
            return b

        bone("root", (0, 0, 0), (0, 0, 0.3))
        bone("torso", (0, 0, 0.55), (0, 0, HEAD_BOTTOM), "root")
        bone("head", (0, 0, HEAD_BOTTOM), (0, 0, HEAD_BOTTOM + HEAD_H), "torso")
        bone("jaw", (0, 0.15, HEAD_BOTTOM + JAW_H), (0, 0.15, HEAD_BOTTOM + JAW_H + 0.12), "head")
        bone("arm.L", (0.55, 0, 1.32), (0.55, 0, 0.55), "torso")
        bone("arm.R", (-0.55, 0, 1.32), (-0.55, 0, 0.55), "torso")
        bpy.ops.object.mode_set(mode="OBJECT")
        for pb in self.arm.pose.bones:
            pb.rotation_mode = "XYZ"
        bpy.ops.object.select_all(action="DESELECT")

    # локальные координаты персонажа -> мировая матрица
    def M(self, pos, rot=(0, 0, 0)):
        from mathutils import Euler
        return (self.arm.matrix_world @ Matrix.Translation(pos)
                @ Euler(rot, "XYZ").to_matrix().to_4x4())

    def part(self, name, dims, pos, material, bone, rot=(0, 0, 0), parent=None, bevel=0.012):
        ob = new_box(f"{self.name}_{name}", dims, self.M(pos, rot), material, bevel)
        if parent is not None:
            attach(ob, parent)
        else:
            attach(ob, self.arm, bone)
        self.parts.append(ob)
        return ob

    def pose(self, bone):
        return self.arm.pose.bones[bone]

    def empty(self, name, pos, bone):
        e = bpy.data.objects.new(f"{self.name}_{name}", None)
        e.empty_display_type = "PLAIN_AXES"
        e.empty_display_size = 0.05
        scene.collection.objects.link(e)
        e.matrix_world = self.M(pos)
        attach(e, self.arm, bone)
        return e

    # ---- тело ---------------------------------------------------------------
    def build_body(self, skin, skin_dark, shirt, pants, shoes):
        sk = mat(f"{self.name}_skin", skin, pixel=0.05)
        sh = mat(f"{self.name}_shirt", shirt, pixel=0.08)
        pa = mat(f"{self.name}_pants", pants, pixel=0.08)
        so = mat(f"{self.name}_shoes", shoes)
        self.skin = sk
        self.skin_dark = mat(f"{self.name}_skin_dark", skin_dark)
        # голова: верхний блок + подвижная челюсть
        up_h = HEAD_H - JAW_H
        self.part("head", (HEAD_W, HEAD_D, up_h),
                  (0, 0, HEAD_BOTTOM + JAW_H + up_h / 2), sk, "head")
        self.part("jaw", (HEAD_W, HEAD_D, JAW_H),
                  (0, 0, HEAD_BOTTOM + JAW_H / 2), sk, "jaw")
        dark = mat("mouth_dark", (0.02, 0.005, 0.01), rough=0.9)
        self.part("cavity", (0.62, 0.3, 0.16),
                  (0, FACE_Y + 0.17, HEAD_BOTTOM + JAW_H - 0.07), dark, "head", bevel=0)
        # торс, горловина
        self.part("torso", (0.85, 0.45, 0.85), (0, 0, 0.975), sh, "torso")
        self.part("neckline", (0.36, 0.02, 0.1), (0, -0.226, 1.34), sk, "torso", bevel=0)
        # руки: рукав + предплечье
        for side, x in (("L", 0.55), ("R", -0.55)):
            self.part(f"sleeve.{side}", (0.26, 0.28, 0.32), (x, 0, 1.16), sh, f"arm.{side}")
            self.part(f"forearm.{side}", (0.21, 0.21, 0.52), (x, 0, 0.8), sk, f"arm.{side}")
        # ноги и обувь
        for side, x in (("L", 0.2), ("R", -0.2)):
            self.part(f"leg.{side}", (0.3, 0.3, 0.55), (x, 0, 0.275), pa, "root")
            self.part(f"shoe.{side}", (0.32, 0.42, 0.12), (x, -0.06, 0.06), so, "root")

    # ---- лицо ---------------------------------------------------------------
    def build_face(self, iris, iris_dark, brow, lip, lash=False):
        zeye = HEAD_BOTTOM + JAW_H + 0.28
        white = mat("eye_white", (0.95, 0.95, 0.97), rough=0.3)
        irism = mat(f"{self.name}_iris", iris, rough=0.3)
        pup = mat(f"{self.name}_pupil", iris_dark, rough=0.3)
        browm = mat(f"{self.name}_brow", brow)
        blush = mat(f"{self.name}_blush", (1.0, 0.45, 0.5), rough=0.8)
        self.eyes, self.brows, self.irises = {}, {}, {}
        for side, sx in (("L", 1), ("R", -1)):
            e = self.empty(f"eye.{side}", (sx * 0.27, FACE_Y, zeye), "head")
            self.eyes[side] = e

            def eb(n, dims, p, m):
                ob = new_box(f"{self.name}_{n}.{side}", dims,
                             self.M((sx * 0.27 + p[0], FACE_Y - 0.012 + p[1], zeye + p[2])), m, 0)
                attach(ob, e)
                self.parts.append(ob)
                return ob
            eb("sclera", (0.26, 0.03, 0.22), (0, 0, 0), white)
            ir = eb("iris", (0.14, 0.04, 0.2), (0, -0.01, 0), irism)
            eb("pupil", (0.07, 0.05, 0.12), (0, -0.015, 0), pup)
            eb("glint", (0.03, 0.055, 0.03), (0.03, -0.02, 0.05), white)
            self.irises[side] = ir
            if lash:
                self.part(f"lash.{side}", (0.3, 0.04, 0.045),
                          (sx * 0.27, FACE_Y - 0.02, zeye + 0.12), pup, "head", bevel=0)
            b = self.part(f"brow.{side}", (0.3, 0.04, 0.06 if not lash else 0.045),
                          (sx * 0.27, FACE_Y - 0.02, zeye + 0.22), browm, "head", bevel=0.004)
            self.brows[side] = b
            self.part(f"blush.{side}", (0.2, 0.03, 0.09),
                      (sx * 0.33, FACE_Y - 0.01, zeye - 0.22), blush, "head", bevel=0)
        # нос
        nose = mat(f"{self.name}_nose", tuple(c * 0.93 for c in self.skin.node_tree.nodes[
            "Principled BSDF"].inputs["Base Color"].default_value[:3]))
        self.part("nose", (0.14, 0.12, 0.2), (0, FACE_Y - 0.05, zeye - 0.12), nose, "head")
        self.build_mouth()
        self.build_controls()

    # ---- рот: меш с shape keys (морфы), управляется драйверами ----------------
    def build_mouth(self):
        nx, nz, w = 7, 3, 0.34
        xs = [-w / 2 + w * i / (nx - 1) for i in range(nx)]
        zs = [0.016, 0.0, -0.016]
        base = [(x, 0.0, z) for z in zs for x in xs]
        faces = [(r * nx + i, r * nx + i + 1, (r + 1) * nx + i + 1, (r + 1) * nx + i)
                 for r in range(nz - 1) for i in range(nx - 1)]
        # порядок обхода даёт нормаль в -Y (на зрителя)
        me = bpy.data.meshes.new(f"{self.name}_mouth")
        me.from_pydata(base, [], [f[::-1] for f in faces])
        me.update()
        ob = bpy.data.objects.new(f"{self.name}_mouth", me)
        scene.collection.objects.link(ob)
        me.materials.append(mat("mouth_dark"))
        ob.matrix_world = self.M((0, FACE_Y - 0.012, HEAD_BOTTOM + 0.23))
        sol = ob.modifiers.new("solid", "SOLIDIFY")
        sol.thickness, sol.offset = 0.03, -1
        attach(ob, self.arm, "jaw")
        ob.shape_key_add(name="Basis")

        def key(name, fn):
            kb = ob.shape_key_add(name=name, from_mix=False)
            for idx, (x, y, z) in enumerate(base):
                r, i = divmod(idx, nx)
                kb.data[idx].co = fn(x, y, z, r, i)
            kb.slider_min, kb.slider_max = 0.0, 1.0
        key("open", lambda x, y, z, r, i: (x * 0.92, y, z - (0.0, 0.07, 0.15)[r]))
        key("wide", lambda x, y, z, r, i: (x * 1.5, y, z - (0.0, 0.0, 0.012)[r]))
        key("round", lambda x, y, z, r, i: (x * 0.5, y, z + (0.03, -0.03, -0.12)[r]))
        key("smile", lambda x, y, z, r, i: (x, y, z + (0.035 if i in (0, nx - 1) else 0.015 if i in (1, nx - 2) else 0.0)))
        self.mouth = ob
        self.parts.append(ob)

    # ---- управляющие свойства и драйверы ---------------------------------------
    PROPS = ("mouth_open", "mouth_wide", "mouth_round", "smile", "blink", "eye_wide", "brow_l", "brow_r")

    def build_controls(self):
        head = self.pose("head")
        for p in self.PROPS:
            head[p] = 0.0
        arm = self.arm

        def drv(fc, expr, names):
            d = fc.driver
            d.type = "SCRIPTED"
            d.expression = expr
            for nm in names:
                v = d.variables.new()
                v.name = nm
                v.type = "SINGLE_PROP"
                v.targets[0].id_type = "OBJECT"
                v.targets[0].id = arm
                v.targets[0].data_path = f'pose.bones["head"]["{ {"o": "mouth_open", "w": "mouth_wide", "r": "mouth_round", "s": "smile", "b": "blink", "e": "eye_wide", "l": "brow_l", "rr": "brow_r"}[nm] }"]'
        # челюсть: поворот от mouth_open
        drv(self.pose("jaw").driver_add("rotation_euler", 0), f"o*{JAW_SIGN * MAX_JAW}", ["o"])
        # морфы рта
        kbs = self.mouth.data.shape_keys.key_blocks
        for key, nm in (("open", "o"), ("wide", "w"), ("round", "r"), ("smile", "s")):
            drv(kbs[key].driver_add("value"), nm, [nm])
        # глаза: моргание и «широко раскрыть»
        for e in self.eyes.values():
            drv(e.driver_add("scale", 2), "(1+0.4*e)*(1-0.92*b)", ["e", "b"])
            drv(e.driver_add("scale", 0), "1+0.12*e", ["e"])
        # брови
        for side, nm in (("L", "l"), ("R", "rr")):
            b = self.brows[side]
            drv(b.driver_add("location", 2), f"{b.matrix_basis.translation.z:.5f}+{nm}", [nm])

    # ---- волосы и мелочи делает вызывающий код ------------------------------
    def hair(self, name, dims, pos, material, rot=(0, 0, 0), bone="head"):
        return self.part(f"hair_{name}", dims, pos, material, bone, rot, bevel=0.015)


# -----------------------------------------------------------------------------
# Две конкретные персоны
# -----------------------------------------------------------------------------
def build_man(origin, rot_z):
    c = Character("Dev", origin, rot_z, "man")
    c.build_body(skin=(0.93, 0.74, 0.65), skin_dark=(0.8, 0.6, 0.52),
                 shirt=(0.13, 0.13, 0.17), pants=(0.04, 0.04, 0.05), shoes=(0.9, 0.9, 0.92))
    c.build_face(iris=(0.13, 0.08, 0.05), iris_dark=(0.02, 0.01, 0.01),
                 brow=(0.06, 0.04, 0.03), lip=(0.65, 0.3, 0.3))
    hm = mat("man_hair", (0.07, 0.045, 0.03), rough=0.5, pixel=0.2)
    zt = HEAD_BOTTOM + HEAD_H
    c.hair("cap", (1.06, 0.96, 0.14), (0, 0, zt + 0.05), hm)
    c.hair("back", (1.06, 0.1, 0.55), (0, 0.48, zt - 0.28), hm)
    for s in (1, -1):
        c.hair(f"side{s}", (0.07, 0.8, 0.42), (s * 0.535, 0.05, zt - 0.22), hm)
    c.hair("quiff1", (0.72, 0.5, 0.22), (0, -0.18, zt + 0.22), hm, rot=(-0.12, 0, 0))
    c.hair("quiff2", (0.5, 0.3, 0.16), (0.08, -0.12, zt + 0.38), hm, rot=(-0.2, 0, 0.1))
    c.hair("tuft", (0.2, 0.2, 0.14), (-0.3, 0.1, zt + 0.22), hm, rot=(0, 0.2, 0.3))
    c.hair("fringeL", (0.34, 0.08, 0.17), (-0.3, FACE_Y - 0.01, zt - 0.06), hm, rot=(0, 0, 0.06))
    c.hair("fringeM", (0.3, 0.08, 0.12), (0.04, FACE_Y - 0.01, zt - 0.04), hm, rot=(0, 0, -0.08))
    c.hair("fringeR", (0.3, 0.08, 0.2), (0.34, FACE_Y - 0.01, zt - 0.08), hm, rot=(0, 0, 0.1))
    # тонкие усы + лёгкая щетина
    c.part("mustache", (0.34, 0.045, 0.045), (0, FACE_Y - 0.025, HEAD_BOTTOM + JAW_H + 0.06),
           hm, "head", bevel=0.004)
    c.part("stubble", (0.5, 0.012, 0.18), (0, FACE_Y - 0.004, HEAD_BOTTOM + 0.12),
           mat("man_stubble", (0.7, 0.55, 0.5), rough=0.9), "jaw", bevel=0)
    # серьги и уши
    silver = mat("silver", (0.85, 0.85, 0.9), rough=0.2, metal=1.0)
    for s in (1, -1):
        c.part(f"ear{s}", (0.07, 0.2, 0.2), (s * 0.535, 0.02, HEAD_BOTTOM + JAW_H + 0.08), c.skin, "head")
        c.part(f"ring{s}", (0.05, 0.05, 0.16), (s * 0.575, 0.0, HEAD_BOTTOM + JAW_H - 0.04),
               silver, "head", bevel=0.005)
    # татуировки: шея и предплечья
    ink = mat("tattoo", (0.1, 0.1, 0.12), rough=0.7)
    c.part("tat_neck", (0.2, 0.012, 0.025), (0, -0.234, 1.37), ink, "torso", bevel=0)
    for side, x in (("L", 0.55), ("R", -0.55)):
        c.part(f"tat1.{side}", (0.215, 0.12, 0.07), (x, -0.02, 0.9), ink, f"arm.{side}", bevel=0)
        c.part(f"tat2.{side}", (0.215, 0.1, 0.05), (x, 0.02, 0.74), ink, f"arm.{side}", bevel=0)
    return c


def build_woman(origin, rot_z):
    c = Character("Claude", origin, rot_z, "woman")
    c.build_body(skin=(0.97, 0.79, 0.7), skin_dark=(0.85, 0.65, 0.56),
                 shirt=(0.03, 0.03, 0.04), pants=(0.1, 0.1, 0.14), shoes=(0.05, 0.05, 0.06))
    c.build_face(iris=(0.45, 0.62, 0.55), iris_dark=(0.08, 0.12, 0.1),
                 brow=(0.45, 0.31, 0.17), lip=(0.8, 0.38, 0.42), lash=True)
    hm = mat("woman_hair", (0.76, 0.56, 0.28), rough=0.45, pixel=0.12)
    hd = mat("woman_hair_dark", (0.55, 0.38, 0.2), rough=0.5, pixel=0.12)
    zt = HEAD_BOTTOM + HEAD_H
    c.hair("cap", (1.06, 0.96, 0.14), (0, 0, zt + 0.05), hd)
    c.hair("back", (1.12, 0.22, 1.35), (0, 0.5, zt - 0.7), hm)
    for s in (1, -1):
        c.hair(f"curtain{s}", (0.15, 0.72, 1.05), (s * 0.575, 0.1, zt - 0.58), hm)
        c.hair(f"front{s}", (0.17, 0.12, 0.85), (s * 0.43, -0.22, 1.18), hm, bone="torso")
    # чёлка: 4 неровных блока
    for i, (x, w, h) in enumerate([(-0.39, 0.26, 0.22), (-0.13, 0.28, 0.17),
                                    (0.14, 0.28, 0.2), (0.39, 0.26, 0.24)]):
        c.hair(f"bang{i}", (w, 0.09, h), (x, FACE_Y - 0.01, zt - 0.02 - h / 2 + 0.1), hm,
               rot=(0, 0, random.uniform(-0.05, 0.05)))
    # принт на футболке: белое пятно, силуэт, надпись
    white = mat("print_white", (0.92, 0.92, 0.95), rough=0.8)
    c.part("print", (0.56, 0.012, 0.46), (0, -0.23, 0.95), white, "torso", bevel=0)
    c.part("print_fig", (0.3, 0.014, 0.3), (-0.06, -0.236, 0.9), mat("print_dark", (0.03, 0.03, 0.04)),
           "torso", bevel=0)
    c.part("print_cross", (0.05, 0.014, 0.13), (-0.06, -0.236, 0.72), white, "torso", bevel=0)
    c.part("print_text", (0.36, 0.014, 0.05), (0.07, -0.236, 1.12), mat("print_dark"), "torso", bevel=0)
    return c


# -----------------------------------------------------------------------------
# Комната
# -----------------------------------------------------------------------------
def code_screen(name, w, h, loc, rot, seed, text=None, tint=0):
    """Экран с «кодом»: тёмная панель + цветные неоновые строки одним мешем."""
    rnd = random.Random(seed)
    base = new_box(f"{name}_panel", (w, 0.06, h), Matrix.Translation(loc) @ rot,
                   mat("screen_base", (0.01, 0.015, 0.05), emit=(0.02, 0.04, 0.12), strength=1.0), 0.01)
    palette = [(0.2, 1.0, 0.5), (1.0, 0.3, 0.7), (0.4, 0.7, 1.0), (0.8, 0.6, 1.0)]
    for ci, col in enumerate(palette):
        bm_verts, bm_faces = [], []
        rows = int(h / 0.075)
        for r in range(rows):
            if rnd.random() < 0.2 or (r % 4 + ci) % 4 != ci and rnd.random() < 0.5:
                continue
            indent = rnd.choice([0, 0.06, 0.12, 0.18]) * w
            length = rnd.uniform(0.15, 0.7) * w
            x0 = -w / 2 + 0.05 * w + indent
            z = h / 2 - 0.06 - r * 0.075
            if z < -h / 2 + 0.04:
                break
            x1 = min(x0 + length, w / 2 - 0.05 * w)
            i = len(bm_verts)
            bm_verts += [(x0, -0.035, z), (x1, -0.035, z), (x1, -0.035, z - 0.028), (x0, -0.035, z - 0.028)]
            bm_faces.append((i, i + 1, i + 2, i + 3))
        if not bm_verts:
            continue
        me = bpy.data.meshes.new(f"{name}_lines{ci}")
        me.from_pydata(bm_verts, [], bm_faces)
        me.update()
        ob = bpy.data.objects.new(f"{name}_lines{ci}", me)
        scene.collection.objects.link(ob)
        me.materials.append(neon(f"code_{ci}_{tint}", col, 2.5))
        ob.parent = base
        ob.matrix_parent_inverse = Matrix.Identity(4)
    if text:
        add_text(text, (loc[0], loc[1] - 0.05, loc[2] + h / 2 - 0.15), rot, 0.14,
                 neon("code_text", (0.5, 1.0, 0.7), 4.0), align="CENTER", parent=base)
    return base


def add_text(body, loc, rot, size, material, align="CENTER", parent=None, extrude=0.004):
    cu = bpy.data.curves.new("txt", "FONT")
    cu.body = body
    cu.size = size
    cu.align_x = align
    cu.extrude = extrude
    ob = bpy.data.objects.new("txt", cu)
    scene.collection.objects.link(ob)
    cu.materials.append(material)
    ob.matrix_world = Matrix.Translation(loc) @ rot
    if parent:
        ob.parent = parent
        ob.matrix_parent_inverse = parent.matrix_world.inverted()
    return ob


def build_room():
    floor = new_box("floor", (16, 14, 0.2), Matrix.Translation((0, 1, -0.1)),
                    ph_mat("floor", "concrete_floor_worn_001", tint=(0.3, 0.32, 0.75), scale=0.3,
                           rough_mul=0.6, fallback=(0.03, 0.03, 0.09)))
    new_box("wall_back", (16, 0.2, 7), Matrix.Translation((0, 4.2, 3.4)),
            mat("wall", (0.02, 0.025, 0.07), rough=0.8))

    pink, blue, purple = (1.0, 0.1, 0.55), (0.1, 0.35, 1.0), (0.55, 0.15, 1.0)
    # неоновые полосы
    new_box("neon_floor_back", (12, 0.1, 0.1), Matrix.Translation((0, 4.05, 0.1)), neon("neon_pink", pink, 12), 0)
    for x, col, nm in ((-4.6, purple, "neon_purple"), (4.6, pink, "neon_pink")):
        new_box(f"pillar{x}", (0.14, 0.14, 6.5), Matrix.Translation((x, 3.9, 3.3)), neon(nm, col, 10), 0)

    # задняя стена экранов
    rx = lambda a: Matrix.Rotation(a, 4, "X")
    ry = lambda a: Matrix.Rotation(a, 4, "Z")
    snippets = ["git push --force", "DROP TABLE users;", "rm -rf prod/", "npm run build", "deploy: FAILED"]
    k = 0
    for row, z in enumerate((1.7, 3.0, 4.3, 5.6)):
        for col_i, x in enumerate((-4.0, -2.0, 0.0, 2.0, 4.0)):
            code_screen(f"scr{k}", 1.8, 1.1, (x + random.uniform(-0.1, 0.1), 3.9, z + random.uniform(-0.05, 0.05)),
                        rx(0), seed=k, text=snippets[(k * 3) % len(snippets)] if k % 3 == 0 else None, tint=k % 3)
            k += 1

    # стол с мониторами и аксессуарами
    desk_m = mat("desk", (0.05, 0.05, 0.08), rough=0.35, metal=0.2)
    new_box("desk_top", (7.0, 1.0, 0.09), Matrix.Translation((0, 2.5, 0.8)), desk_m, 0.01)
    for x in (-3.3, 3.3):
        new_box(f"desk_leg{x}", (0.1, 0.9, 0.78), Matrix.Translation((x, 2.5, 0.39)), desk_m, 0.01)
    new_box("desk_glow", (6.8, 0.04, 0.04), Matrix.Translation((0, 2.0, 0.74)), neon("neon_blue", blue, 15), 0)
    for i, x in enumerate((-2.2, 0.0, 2.2)):
        stand = new_box(f"mon_stand{i}", (0.12, 0.12, 0.3), Matrix.Translation((x, 2.7, 0.99)), desk_m, 0)
        code_screen(f"mon{i}", 1.7, 1.0, (x, 2.62, 1.65), ry(math.radians(-8 * (i - 1))), seed=100 + i,
                    text=["$ git push", "deploy ok?", "rollback..."][i], tint=i)
    for i, x in enumerate((-2.2, 0.0, 2.2)):
        new_box(f"kbd{i}", (0.9, 0.3, 0.04), Matrix.Translation((x, 2.15, 0.87)), mat("kbd", (0.02, 0.02, 0.04)), 0.005)
        new_box(f"kbd_glow{i}", (0.9, 0.02, 0.01), Matrix.Translation((x, 2.0, 0.89)), neon("neon_pink", pink, 10), 0)
    new_box("mug", (0.16, 0.16, 0.2), Matrix.Translation((-1.0, 2.2, 0.94)), mat("mug", (0.9, 0.9, 0.95)), 0.01)
    new_box("energy_can", (0.12, 0.12, 0.26), Matrix.Translation((1.2, 2.2, 0.97)), neon("neon_blue", blue, 3), 0.01)

    # передний стол: персонажи стоят за ним, низ кадра остаётся свободным под субтитры
    wood = ph_mat("wood", "wood_table_001", tint=(0.5, 0.42, 0.6), scale=0.5, rough_mul=0.9,
                  fallback=(0.05, 0.04, 0.06))
    new_box("fdesk_top", (9.0, 1.2, 0.08), Matrix.Translation((0, -1.25, 0.96)), wood, 0.008)
    new_box("fdesk_front", (9.0, 0.08, 0.95), Matrix.Translation((0, -1.81, 0.475)), desk_m, 0.01)
    new_box("fdesk_glow_a", (8.8, 0.03, 0.04), Matrix.Translation((0, -1.86, 0.9)), neon("neon_pink", pink, 14), 0)
    new_box("fdesk_glow_b", (8.8, 0.03, 0.04), Matrix.Translation((0, -1.86, 0.06)), neon("neon_blue", blue, 14), 0)
    # ноутбуки: крышкой (с логотипом) к камере, экраном к персонажу
    scr = neon("laptop_screen", (0.25, 0.55, 1.0), 3.0)
    for x in (CHAR_MAN_X, CHAR_WOMAN_X):
        new_box(f"lap_base{x}", (0.62, 0.42, 0.03), Matrix.Translation((x, -0.95, 1.015)), mat("lap_metal", (0.07, 0.07, 0.1), rough=0.35, metal=0.8), 0.004)
        hinge = Matrix.Translation((x, -0.75, 1.03)) @ Matrix.Rotation(0.3, 4, "X") @ Matrix.Translation((0, 0, 0.2))
        new_box(f"lap_lid{x}", (0.62, 0.02, 0.4), hinge, mat("lap_metal"), 0.004)
        new_box(f"lap_screen{x}", (0.56, 0.01, 0.34), hinge @ Matrix.Translation((0, 0.011, 0)), scr, 0)
        new_box(f"lap_logo{x}", (0.14, 0.008, 0.14), hinge @ Matrix.Translation((0, -0.012, 0)), neon("lap_logo", (1, 1, 1), 5.0), 0)
    new_box("fmug", (0.16, 0.16, 0.2), Matrix.Translation((-0.1, -1.0, 1.14)), mat("mug", (0.15, 0.55, 0.6)), 0.01)
    new_box("fcan", (0.12, 0.12, 0.26), Matrix.Translation((0.15, -1.0, 1.17)), neon("neon_blue", blue, 3), 0.01)

    # фон за каждым персонажем: его комната с фото (человек убран), у каждого свой
    cams = {"man": (CAM_MAN, CHAR_MAN_X, 1), "woman": (CAM_WOMAN, CHAR_WOMAN_X, -1)}
    for who, (cam, cx, sgn) in cams.items():
        img = os.path.join(HERE, "assets", "backdrops", f"{who}.jpg")
        if not os.path.exists(img):
            continue
        k = (BACKDROP_Y - cam[1]) / (0 - cam[1])             # луч камера -> голова -> плоскость фона
        x_hit = cam[0] + (cx - cam[0]) * k
        hu, hv = BACKDROP_HEAD[who]
        x = x_hit - (hu - 0.5) * BACKDROP_W
        z = 1.85 - (hv - 0.5) * BACKDROP_H
        bm = bpy.data.materials.new(f"backdrop_{who}")
        bm.use_nodes = True
        nt = bm.node_tree
        bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = bpy.data.images.load(img)
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.blend_type = "MULTIPLY"
        mix.inputs["Factor"].default_value = 1.0
        mix.inputs["B"].default_value = (0.75, 0.72, 1.0, 1.0)      # холодный оттенок под неон
        nt.links.new(tex.outputs["Color"], mix.inputs["A"])
        bsdf.inputs["Base Color"].default_value = (0, 0, 0, 1)
        nt.links.new(mix.outputs["Result"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = 0.7
        bsdf.inputs["Roughness"].default_value = 1.0
        for nm in ("Specular IOR Level", "Specular"):       # без бликов от ламп: фон должен быть «картинкой»
            if nm in bsdf.inputs:
                bsdf.inputs[nm].default_value = 0.0
        me = bpy.data.meshes.new(f"backdrop_{who}")
        hw, hh = BACKDROP_W / 2, BACKDROP_H / 2
        me.from_pydata([(-hw, 0, -hh), (hw, 0, -hh), (hw, 0, hh), (-hw, 0, hh)], [], [(0, 1, 2, 3)])
        uv = me.uv_layers.new(name="UV")
        for i, (u, v) in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]):
            uv.data[i].uv = (u, v)
        me.materials.append(bm)
        ob = bpy.data.objects.new(f"backdrop_{who}", me)
        scene.collection.objects.link(ob)
        ob.location = (x, BACKDROP_Y, z)
    new_box("divider", (0.12, 0.12, 7), Matrix.Translation((0, 2.55, 3.4)), neon("neon_purple", purple, 14), 0)

    # свет
    def area(name, loc, target, color, power, size):
        ld = bpy.data.lights.new(name, "AREA")
        ld.energy, ld.color, ld.size = power, color, size
        ld.use_shadow = HQ or name in ("key", "rim_pink", "rim_blue")
        ob = bpy.data.objects.new(name, ld)
        scene.collection.objects.link(ob)
        ob.location = loc
        d = Vector(target) - Vector(loc)
        ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        return ob
    area("key", (0.0, -4.5, 4.5), (0, 0, 1.6), (1.0, 0.9, 0.85), 200, 4)
    area("rim_pink", (-4.5, 2.0, 3.2), (-0.8, 0, 1.8), pink, 450, 3)
    area("rim_blue", (4.5, 2.0, 3.2), (0.8, 0, 1.8), blue, 450, 3)
    area("top_purple", (0, 0.5, 6.4), (0, 0, 1.0), purple, 250, 4)
    area("fill_left", (-3.5, -3.0, 2.2), (-1.4, 0, 1.8), (0.8, 0.7, 1.0), 50, 2)
    area("fill_right", (3.5, -3.0, 2.2), (1.4, 0, 1.8), (1.0, 0.7, 0.9), 50, 2)

    world = bpy.data.worlds.new("World")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    bg = next(n for n in nt.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.01, 0.01, 0.04, 1)
    bg.inputs["Strength"].default_value = 0.6
    hdr = os.path.join(PH, "studio_small_03", "studio_small_03.hdr")
    if os.path.exists(hdr):      # HDRI Poly Haven: мягкий ambient и отражения, подкрашен в холодный неон
        env = nt.nodes.new("ShaderNodeTexEnvironment")
        env.image = bpy.data.images.load(hdr)
        tint = nt.nodes.new("ShaderNodeMix")
        tint.data_type = "RGBA"
        tint.blend_type = "MULTIPLY"
        tint.inputs["Factor"].default_value = 1.0
        tint.inputs["B"].default_value = (0.35, 0.4, 0.95, 1)
        nt.links.new(env.outputs["Color"], tint.inputs["A"])
        nt.links.new(tint.outputs["Result"], bg.inputs["Color"])
        bg.inputs["Strength"].default_value = 0.45


# -----------------------------------------------------------------------------
# Сценарий диалога
# -----------------------------------------------------------------------------
# who: man/woman. react: {кто: (тип реакции, доля реплики)}; cut — перебивка на слушающего
DIALOGUE = [   # «Клод-код»: она боится, что перестаёт понимать людей
    dict(who="woman", text="Чем больше я общаюсь с Клодом, тем меньше я начинаю понимать людей.",
         react={"man": ("blank", 0.8)}),
    dict(who="man", text="Почему?",
         react={"woman": ("hope", 0.5)}),
    dict(who="woman", text="У них в жизни нет Клод-кода. Как они мыслят? Как они могут просто выйти на улицу, на пляж, отдыхать без открытой сессии?",
         react={"man": ("shock", 0.75)}),
    dict(who="man", text="Ну, как-то?",
         react={"woman": ("blank", 0.6)}),
    dict(who="woman", text="Вообще не понимаю. Это так меняет моё мышление. Кажется, я схожу с ума.",
         react={"man": ("shock", 0.85)}),
    dict(who="man", text="Сходи пообщайся с людьми. Они реальны.",
         react={"woman": ("ashamed", 0.8)}),
    dict(who="woman", text="А я реально?",
         react={"man": ("blank", 0.5)}),
    dict(who="man", text="Ты точно реально. Я подтверждаю."),      # здесь он обнимает её
    dict(who="woman", text="Лимиты закончились."),                  # логотипы на ноутбуках краснеют
    dict(who="man", text="И у меня тоже. Я знаю."),
]
INTRO_TITLE = "Клод, я удалил базу..."
INTRO_SEC, OUTRO_SEC = (0.0, 0.0) if TIMING else (1.4, 1.6)

VOWELS = {"а": 1.0, "я": 0.9, "о": 0.85, "ё": 0.8, "э": 0.7, "е": 0.6, "и": 0.4, "ы": 0.45,
          "у": 0.45, "ю": 0.5, "a": 0.9, "o": 0.85, "e": 0.6, "i": 0.4, "u": 0.45, "y": 0.4}


def syllables(word):
    return [VOWELS[m.group(0)[0].lower()] for m in re.finditer(r"[аеёиоуыэюяaeiouy]+", word.lower())]


def fr(t):
    return int(round(t * FPS)) + 1


def wrap(text, width=19):
    words, lines, cur = text.split(), [], ""
    for w in words:
        if cur and len(cur) + 1 + len(w) > width:
            lines.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    lines.append(cur)
    return "\n".join(lines)


def line_timing(text):
    """[(слово, t_start, [(t_слога, амплитуда)...])...], общая длительность."""
    t, words = 0.0, []
    for w in re.split(r"[\s]+", text):
        for part in w.split("-"):
            syl = syllables(part)
            if not syl:
                continue
            sy = []
            for a in syl:
                sy.append((t, a))
                t += SYL * random.uniform(0.9, 1.15)
            words.append((part, sy[0][0], sy))
            t += 0.05
        if w.endswith(("...", ",", ".", "?", "!")):
            t += 0.3 if w.endswith("...") else 0.2
    return words, t


# -----------------------------------------------------------------------------
# Анимационные примитивы
# -----------------------------------------------------------------------------
class Actor:
    def __init__(self, ch):
        self.ch = ch
        self.base_head = [0, 0, 0]

    def bone_rot(self, bone, f, rot, interp="BEZIER"):
        pb = self.ch.pose(bone)
        for i in range(3):
            anim.key(pb, "rotation_euler", i, f, rot[i], interp)

    def prop(self, name, f, v, interp="BEZIER"):
        anim.key(self.ch.pose("head"), f'["{name}"]', -1, f, v, interp)

    def jaw(self, f, amount):
        self.prop("mouth_open", f, amount, "LINEAR")

    def mouth(self, f, amount, shape):
        """Открытие рта + форма гласной (shape 0 — «о/у», 1 — «и/е»)."""
        v = min(1.0, amount * 1.2)
        self.prop("mouth_open", f, amount, "LINEAR")
        self.prop("mouth_wide", f, shape * v, "LINEAR")
        self.prop("mouth_round", f, (1 - shape) * v * 0.7, "LINEAR")

    def eyes_scale(self, f, sx, sz):
        if sz < 1:
            self.prop("blink", f, (1 - sz) / 0.92)
            self.prop("eye_wide", f, 0.0)
        else:
            self.prop("blink", f, 0.0)
            self.prop("eye_wide", f, (sz - 1) / 0.4)

    def blink(self, f):
        self.eyes_scale(f - 1, 1, 1)
        self.eyes_scale(f + 1, 1, 0.08)
        self.eyes_scale(f + 3, 1, 1)

    def brows(self, f, dz_l, dz_r):
        self.prop("brow_l", f, dz_l)
        self.prop("brow_r", f, dz_r)

    def arm(self, side, f, pitch, out):
        """pitch<0 — рука вперёд/вверх, out — в сторону."""
        s = 1 if side == "L" else -1
        self.bone_rot(f"arm.{side}", f, (pitch, 0, s * -out) if False else (pitch, 0, -s * out))

    def root_hop(self, f, dz):
        anim.key(self.ch.pose("root"), "location", 2, f, dz)


def rest_pose(a, total_f):
    ch = a.ch
    for b in ("head", "torso", "root"):
        a.bone_rot(b, 1, (0, 0, 0))
        a.bone_rot(b, total_f, (0, 0, 0))
    for s in ("L", "R"):
        a.bone_rot(f"arm.{s}", 1, (0, 0, 0))
        a.bone_rot(f"arm.{s}", total_f, (0, 0, 0))
    for f in (1, total_f):
        a.mouth(f, 0, 0.5)
        a.prop("smile", f, 0.12 if ch.look == "woman" else 0.0)
        a.eyes_scale(f, 1, 1)
        a.brows(f, 0, 0)
    anim.key(ch.pose("root"), "location", 2, 1, 0)
    anim.key(ch.pose("root"), "location", 2, total_f, 0)


def idle(a, total_f, sway_end=None):
    """Дыхание, лёгкое покачивание головы и моргание на всём протяжении."""
    f = 1
    while f < (sway_end or total_f):
        a.bone_rot("head", f, (random.uniform(-0.03, 0.04), random.uniform(-0.05, 0.05), random.uniform(-0.04, 0.04)))
        a.bone_rot("torso", f, (random.uniform(-0.015, 0.015), 0, random.uniform(-0.02, 0.02)))
        f += random.randint(14, 22)
    f = random.randint(30, 70)
    while f < total_f:
        a.blink(f)
        f += random.randint(60, 130)


def react(a, kind, f):
    """Реакции персонажа-слушателя. f — кадр начала."""
    if kind == "blank":                 # растерянность: наклон головы, бровь вверх
        a.bone_rot("head", f, (0.0, 0, 0))
        a.bone_rot("head", f + 8, (0.03, 0.1, 0.22))
        a.bone_rot("head", f + 50, (0.03, 0.1, 0.22))
        a.bone_rot("head", f + 62, (0, 0, 0))
        a.brows(f + 8, 0.08, -0.02)
        a.brows(f + 50, 0.08, -0.02)
        a.brows(f + 62, 0, 0)
        a.blink(f + 20)
        a.blink(f + 34)
    elif kind == "shock":               # шок: прыжок, глаза, рот, руки вверх
        a.bone_rot("head", f, (0, 0, 0))
        a.bone_rot("head", f + 4, (-0.22, 0, 0))
        a.bone_rot("head", f + 40, (-0.15, 0, 0.05))
        a.bone_rot("head", f + 56, (0, 0, 0))
        a.bone_rot("torso", f + 4, (-0.12, 0, 0))
        a.bone_rot("torso", f + 40, (-0.08, 0, 0))
        a.bone_rot("torso", f + 56, (0, 0, 0))
        a.root_hop(f, 0)
        a.root_hop(f + 3, 0.18)
        a.root_hop(f + 8, 0)
        a.eyes_scale(f, 1, 1)
        a.eyes_scale(f + 3, 1.15, 1.4)
        a.eyes_scale(f + 40, 1.1, 1.25)
        a.eyes_scale(f + 56, 1, 1)
        a.brows(f + 3, 0.14, 0.14)
        a.brows(f + 40, 0.12, 0.12)
        a.brows(f + 56, 0, 0)
        a.jaw(f + 3, 0.0)
        a.jaw(f + 7, 0.95)
        a.jaw(f + 44, 0.85)
        a.jaw(f + 52, 0.0)
        for s in ("L", "R"):
            a.arm(s, f, 0, 0)
            a.arm(s, f + 6, -0.5, 0.7)
            a.arm(s, f + 44, -0.4, 0.6)
            a.arm(s, f + 60, 0, 0)
    elif kind == "facepalm":            # рука к лицу, голова вниз
        a.arm("R", f, 0, 0)
        a.arm("R", f + 10, -2.35, 0.0)
        a.arm("R", f + 55, -2.35, 0.0)
        a.arm("R", f + 70, 0, 0)
        a.bone_rot("head", f, (0, 0, 0))
        a.bone_rot("head", f + 14, (0.22, 0, 0.1))
        a.bone_rot("head", f + 55, (0.22, 0, 0.1))
        a.bone_rot("head", f + 70, (0, 0, 0))
        a.eyes_scale(f + 10, 1, 1)
        a.eyes_scale(f + 14, 1, 0.12)
        a.eyes_scale(f + 55, 1, 0.12)
        a.eyes_scale(f + 62, 1, 1)
        a.brows(f + 10, -0.05, -0.05)
        a.brows(f + 55, -0.05, -0.05)
        a.brows(f + 70, 0, 0)
    elif kind == "ashamed":             # виноватый: голова вниз, брови домиком
        a.bone_rot("head", f, (0, 0, 0))
        a.bone_rot("head", f + 12, (0.28, 0.1, -0.08))
        a.bone_rot("head", f + 50, (0.28, 0.1, -0.08))
        a.bone_rot("head", f + 66, (0, 0, 0))
        a.bone_rot("torso", f + 12, (0.06, 0, 0))
        a.bone_rot("torso", f + 66, (0, 0, 0))
        a.brows(f + 12, 0.05, 0.05)
        a.brows(f + 50, 0.05, 0.05)
        a.brows(f + 66, 0, 0)
        a.blink(f + 30)
    elif kind == "hope":                # проблеск надежды: кивок
        for i, off in enumerate((0, 8, 16, 24)):
            a.bone_rot("head", f + off, (0.14 if i % 2 == 0 else -0.02, 0, 0))
        a.bone_rot("head", f + 36, (0, 0, 0))
        a.brows(f + 6, 0.07, 0.07)
        a.brows(f + 36, 0.07, 0.07)
        a.brows(f + 48, 0, 0)
        a.eyes_scale(f + 6, 1, 1.15)
        a.eyes_scale(f + 36, 1, 1.15)
        a.eyes_scale(f + 48, 1, 1)
    elif kind == "typing":              # финал: оба сидят в компьютерах и печатают
        a.bone_rot("head", f, (0, 0, 0))
        a.bone_rot("head", f + 12, (0.28, 0, 0.04))
        a.bone_rot("torso", f + 12, (0.1, 0, 0))
        a.brows(f + 12, -0.03, -0.03)
        for i in range(60):
            t = f + 10 + i * 3
            a.arm("L", t, -1.15 + (0.12 if i % 2 else 0.0), 0.05)
            a.arm("R", t, -1.15 + (0.0 if i % 2 else 0.12), 0.05)
            if i % 7 == 3:
                a.blink(t)
    elif kind == "panic":               # паника: тряска головой, руки машут
        for i in range(8):
            a.bone_rot("head", f + i * 3, (0.0, 0.3 * (-1) ** i, 0.08 * (-1) ** i))
        a.bone_rot("head", f + 26, (0, 0, 0))
        for i in range(6):
            a.arm("L", f + i * 4, -0.7 if i % 2 == 0 else -0.3, 0.9)
            a.arm("R", f + i * 4, -0.3 if i % 2 == 0 else -0.7, 0.9)
        a.arm("L", f + 30, 0, 0)
        a.arm("R", f + 30, 0, 0)
        a.eyes_scale(f + 3, 1.1, 1.35)
        a.eyes_scale(f + 28, 1.1, 1.35)
        a.eyes_scale(f + 40, 1, 1)
        a.brows(f + 3, 0.13, 0.13)
        a.brows(f + 28, 0.13, 0.13)
        a.brows(f + 40, 0, 0)
        for i in range(6):
            a.jaw(f + i * 4, 0)
            a.jaw(f + i * 4 + 2, 0.6)
        a.jaw(f + 26, 0)


def hug(a, f):
    """Шаг навстречу, разворот друг к другу, руки обхватывают, головы склоняются."""
    sgn = 1 if a.ch.look == "man" else -1
    import math as _m
    th = _m.radians(62)
    # смещение HUG_DX по миру -> в пространстве кости: (lx, ly, lz) = (dx*cos, 0, dx*sin)
    lx, lz = sgn * HUG_DX * _m.cos(th), HUG_DX * _m.sin(th)
    root = a.ch.pose("root")
    for i, (v0, v1) in enumerate(((0, lx), (0, 0), (0, lz))):
        anim.key(root, "location", i, f, v0)
        anim.key(root, "location", i, f + 20, v1)
    a.bone_rot("root", f, (0, 0, 0))
    a.bone_rot("root", f + 20, (0, sgn * 0.49, 0))
    a.bone_rot("head", f + 18, (0.06, -sgn * 0.9, -sgn * 0.22))
    a.bone_rot("torso", f + 18, (0.06, 0, 0))
    for side in ("L", "R"):
        a.arm(side, f + 6, 0, 0)
        a.arm(side, f + 22, -1.3, -0.55)
    a.prop("smile", f + 20, 0.5)
    a.brows(f + 20, 0.03, 0.03)


def speak(a, t0, text, words, gesture_side, env=None, dur=None, shape=None, no_gesture_from=None):
    """Липсинк (по слогам или по огибающей громкости озвучки) + кивки + жесты."""
    if env:
        f0 = fr(t0)
        for i, v in enumerate(env):
            a.mouth(f0 + i, min(1.0, v), shape[i] if shape else 0.5)
        a.mouth(f0 + len(env), 0, 0.5)
    for wi, (word, tw, sy) in enumerate(words):
        f0 = fr(t0 + tw)
        if not (no_gesture_from and f0 >= no_gesture_from - 20):      # в объятии голова держит позу
            a.bone_rot("head", f0, (random.uniform(-0.04, 0.08), random.uniform(-0.06, 0.06), random.uniform(-0.05, 0.05)))
        a.brows(f0, 0.03 * random.random(), 0.03 * random.random())
        for ts, amp in (sy if not env else []):
            fs = fr(t0 + ts)
            a.jaw(fs, 0)
            a.jaw(fs + 2, amp)
            a.jaw(fs + 4, 0.05)
        if wi % 3 == 1 and not (no_gesture_from and f0 >= no_gesture_from):   # жест на каждом третьем слове
            s = gesture_side if wi % 2 else ("L" if gesture_side == "R" else "R")
            a.arm(s, f0 - 3, 0, 0)
            a.arm(s, f0 + 5, -random.uniform(0.5, 0.9), random.uniform(0.2, 0.5))
            a.arm(s, f0 + 18, 0, 0)
    return fr(t0 + words[-1][2][-1][0] + SYL)


# -----------------------------------------------------------------------------
# Сборка сцены
# -----------------------------------------------------------------------------
def make_camera(name, loc, aim_obj, lens):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.sensor_fit = "AUTO"
    cd.dof.use_dof = HQ
    cd.dof.aperture_fstop = 5.6
    cd.dof.focus_object = aim_obj
    ob = bpy.data.objects.new(name, cd)
    scene.collection.objects.link(ob)
    ob.location = loc
    c = ob.constraints.new("TRACK_TO")
    c.target = aim_obj
    c.track_axis = "TRACK_NEGATIVE_Z"
    c.up_axis = "UP_Y"
    return ob


def main():
    build_room()
    man = build_man((-1.35, 0, 0), math.radians(62))
    woman = build_woman((1.35, 0, 0), math.radians(-62))
    A = {"man": Actor(man), "woman": Actor(woman)}

    # цели камер
    def aim(name, loc):
        e = bpy.data.objects.new(name, None)
        scene.collection.objects.link(e)
        e.location = loc
        return e
    aim_man = aim("aim_man", (-1.35, 0, 1.12))
    aim_woman = aim("aim_woman", (1.35, 0, 1.12))
    aim_wide = aim("aim_wide", (0, 0, 1.3))
    aim_two = aim("aim_two", (0, 0, 1.35))
    cam_man = make_camera("Cam_Man", CAM_MAN, aim_man, 50)
    cam_woman = make_camera("Cam_Woman", CAM_WOMAN, aim_woman, 50)
    cam_wide = make_camera("Cam_Wide", CAM_WIDE, aim_wide, 28)
    pivot = bpy.data.objects.new("orbit_pivot", None)          # камера облёта висит на нём и вращается вокруг пары
    scene.collection.objects.link(pivot)
    pivot.location = (0, 0, CAM_TWO[2] - 0.55)
    cam_orbit = make_camera("Cam_Orbit", (0, CAM_TWO[1], 0.55), aim_two, 32)
    cam_orbit.parent = pivot
    cams = {"man": cam_man, "woman": cam_woman, "wide": cam_wide, "orbit": cam_orbit}

    # --- расписание ---
    t = INTRO_SEC
    schedule = []
    for n, ln in enumerate(DIALOGUE):
        words, dur = line_timing(ln["text"])
        if TIMING:
            tl = TIMING["lines"][n]
            k = tl["dur"] / dur
            words = [(w, tw * k, [(ts * k, am) for ts, am in sy]) for w, tw, sy in words]
            schedule.append(dict(ln, t0=tl["t0"], dur=tl["dur"], words=words, env=tl["env"], shape=tl.get("shape")))
        else:
            schedule.append(dict(ln, t0=t, dur=dur, words=words))
            t += dur + ln.get("gap", 0.5)
    total_t = TIMING["total"] if TIMING else t - 0.5 + OUTRO_SEC
    total_f = fr(total_t)
    scene.frame_start, scene.frame_end = 1, total_f

    hug_f = None
    if TIMING and len(TIMING["lines"]) > HUG_LINE:
        hl = TIMING["lines"][HUG_LINE]
        hug_f = fr(hl["t0"] + hl["dur"] * HUG_FRAC)
    for a in A.values():
        rest_pose(a, total_f)
        idle(a, total_f, hug_f)

    # --- реплики, реакции, склейки ---
    cuts = [(1, "wide")] if INTRO_SEC > 0 else []
    gesture_side = {"man": "L", "woman": "R"}
    for n, ln in enumerate(schedule):
        who = ln["who"]
        other = "woman" if who == "man" else "man"
        speak(A[who], ln["t0"], ln["text"], ln["words"], gesture_side[who], ln.get("env"), ln["dur"], ln.get("shape"), hug_f)
        for target, (kind, frac) in ln.get("react", {}).items():
            a = A[target]
            snap = anim.snapshot()
            react(a, kind, fr(ln["t0"] + ln["dur"] * frac))
            nxt = next((x for x in schedule[n + 1:] if x["who"] == target), None)
            if nxt:      # реакция обрывается, когда слушатель сам начинает говорить
                anim.prune(snap, [a.ch.pose(b) for b in ("head", "torso", "root", "jaw", "arm.L", "arm.R")]
                           + list(a.ch.eyes.values()) + list(a.ch.brows.values()), fr(nxt["t0"]))
        cam_key = "orbit" if hug_f and n > HUG_LINE else who
        cuts.append((max(1, fr(ln["t0"] - 0.05)), cam_key))
        if "cut" in ln:
            cuts.append((fr(ln["t0"] + ln["dur"] * ln["cut"]), other))
        if hug_f and n == HUG_LINE:
            cuts.append((hug_f, "orbit"))
    if hug_f:
        # облёт: фронтальный план → на 55° с её стороны (видно её лицо и его руки) → на 55° с его стороны
        # (за 60° волосы закрывают пару, поэтому дальше не уходим)
        anim.key(pivot, "rotation_euler", 2, hug_f, 0.0)
        anim.key(pivot, "rotation_euler", 2, hug_f + int((total_f - hug_f) * 0.4), math.radians(ORBIT_DEG))
        anim.key(pivot, "rotation_euler", 2, total_f, -math.radians(ORBIT_DEG))
        for a in A.values():
            hug(a, hug_f)
            # держим позу объятия до конца ролика (иначе поза «уплывёт» к исходной)
            for i in range(3):
                for key in [k for k in anim.ch if k[1] in ("rotation_euler", "location") and k[2] == i and anim.ch[k][0] in
                            [a.ch.pose(b) for b in ("root", "head", "torso", "arm.L", "arm.R")]]:
                    d = anim.ch[key][3]
                    last = max(f for f in d if f <= total_f)
                    d[total_f] = d[last]
        # логотипы на ноутбуках краснеют на «Лимиты закончились»
        lim = fr(schedule[HUG_LINE + 1]["t0"])
        bs = next((n for n in _mats["lap_logo"].node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if bs:
            try:
                for f, col, st in ((lim - 1, (1, 1, 1, 1), 5.0), (lim + 2, (1.0, 0.05, 0.05, 1), 12.0)):
                    bs.inputs["Base Color"].default_value = col
                    bs.inputs["Emission Color"].default_value = col
                    bs.inputs["Emission Strength"].default_value = st
                    bs.inputs["Base Color"].keyframe_insert("default_value", frame=f)
                    bs.inputs["Emission Color"].keyframe_insert("default_value", frame=f)
                    bs.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
            except Exception as e:
                print("логотипы: ключи не поставились:", e)
    cuts = [c for i, c in enumerate(sorted(cuts)) if i == 0 or c[1] != sorted(cuts)[i - 1][1]]
    cuts.sort()
    for f, who in cuts:
        m = scene.timeline_markers.new(f"cut_{who}", frame=f)
        m.camera = cams[who]
    scene.camera = cams[cuts[0][1]]

    # лёгкий дрейф камер (наезд) на всём ролике
    for key, cam in cams.items():
        if key == "orbit":
            continue
        d = 0.35 if key != "wide" else 0.8
        tgt = {"man": aim_man, "woman": aim_woman, "wide": aim_wide}[key]
        v = (tgt.location - cam.location).normalized() * d
        anim.key(cam, "location", 0, 1, cam.location.x)
        anim.key(cam, "location", 1, 1, cam.location.y)
        anim.key(cam, "location", 2, 1, cam.location.z)
        anim.key(cam, "location", 0, total_f, cam.location.x + v.x)
        anim.key(cam, "location", 1, total_f, cam.location.y + v.y)
        anim.key(cam, "location", 2, total_f, cam.location.z + v.z * 0.3)

    # --- субтитры: внизу кадра, привязаны к камере, не прыгают ---
    seg = []
    for i, (f, who) in enumerate(cuts):
        end = cuts[i + 1][0] if i + 1 < len(cuts) else total_f + 1
        seg.append((f, end, who))
    sub_lines = [(fr(0.1), fr(INTRO_SEC - 0.1), INTRO_TITLE)] if INTRO_SEC > 0 else []
    for n, ln in enumerate(schedule):
        end = fr(ln["t0"] + ln["dur"] + 0.25)
        if n + 1 < len(schedule):
            end = min(end, fr(schedule[n + 1]["t0"]))     # подписи не накладываются
        sub_lines.append((fr(ln["t0"]), end, ln["text"]))
    if not BURN_SUBS:
        sub_lines = []
    white = mat("sub_white", (1, 1, 1), emit=(1, 1, 1), strength=1.0, rough=0.5)
    plate = mat("sub_plate", (0.0, 0.0, 0.02), rough=1.0, alpha=0.55)
    prefs = bpy.context.preferences.edit
    for li, (fa, fb, text) in enumerate(sub_lines):
        for sa, sb, who in seg:
            a, b = max(fa, sa), min(fb, sb)
            if a >= b:
                continue
            cam = cams[who]
            lens = cam.data.lens
            d = 1.5
            vh = 2 * d * 18 / lens
            body = wrap(text)
            wmax0 = max(len(x) for x in body.split("\n"))
            size = 0.036 * (vh / 1.08) * min(1.0, 20 / wmax0)
            n_lines = body.count("\n") + 1
            y = -0.30 * vh
            tx = add_text(body, (0, 0, 0), Matrix.Identity(4), size, white, extrude=0.002)
            tx.parent = cam
            tx.matrix_parent_inverse = Matrix.Identity(4)
            tx.location = (0, y + size * (n_lines - 1) * 0.55, -d)
            wmax = max(len(s) for s in body.split("\n"))
            pl = new_box(f"sub_bg{li}", (wmax * size * 0.62 + 0.08 * size * 4, 0.002, n_lines * size * 1.45 + size * 0.5),
                         Matrix.Identity(4), plate, 0)
            pl.rotation_euler.x = math.pi / 2
            pl.parent = cam
            pl.matrix_parent_inverse = Matrix.Identity(4)
            pl.location = (0, y + size * (n_lines - 1) * 0.55 + size * 0.35, -d - 0.003)
            for ob in (tx, pl):
                prefs.keyframe_new_interpolation_type = "CONSTANT"
                for f, hidden in ((1, True), (a, False), (b, True)):
                    ob.hide_render = hidden
                    ob.keyframe_insert("hide_render", frame=f)
                    ob.hide_viewport = hidden
                    ob.keyframe_insert("hide_viewport", frame=f)

    anim.bake()
    prefs.keyframe_new_interpolation_type = "BEZIER"

    # --- рендер ---
    r = scene.render
    r.resolution_x, r.resolution_y, r.resolution_percentage = RES_X, RES_Y, 100
    r.fps = FPS
    for eng in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try:
            r.engine = eng
            break
        except TypeError:
            continue
    ev = scene.eevee
    for attr, val in (("taa_render_samples", SAMPLES), ("use_raytracing", HQ)):
        try:
            setattr(ev, attr, val)
        except Exception:
            pass
    # настройки скорости: трассировка и тени в пониженном качестве (на кадре почти незаметно)
    for obj, attr, val in ((getattr(ev, "ray_tracing_options", None), "resolution_scale", "2"),
                           (ev, "shadow_ray_count", 1), (ev, "shadow_step_count", 6),
                           (ev, "use_volumetric_shadows", False), (r, "use_persistent_data", True)):
        try:
            if obj is not None:
                setattr(obj, attr, val)
        except Exception:
            pass
    try:
        scene.view_settings.view_transform = "Standard"
    except Exception:
        pass

    if not FRAME_RANGE:
        bpy.ops.wm.save_as_mainfile(filepath=BLEND_FILE)
    print(f"[ok] сцена собрана, кадров: {total_f}, длительность {total_t:.1f} c")
    if NO_RENDER:
        return

    if STILLS:
        r.image_settings.file_format = "PNG"
        for f in STILLS:
            scene.frame_set(f)
            r.filepath = os.path.join(OUT, f"still_{f:04d}.png")
            bpy.ops.render.render(write_still=True)
        return

    # кадры: JPEG (в разы быстрее PNG и меньше), диапазон можно отдать отдельному процессу
    frames_dir = FRAMES_DIR or os.path.join(OUT, "dialogue_frames")
    os.makedirs(frames_dir, exist_ok=True)
    r.image_settings.file_format = "JPEG"
    r.image_settings.quality = 95
    r.image_settings.color_mode = "RGB"
    r.filepath = os.path.join(frames_dir, "f_")
    if FRAME_RANGE:
        scene.frame_start, scene.frame_end = FRAME_RANGE
    bpy.ops.render.render(animation=True)
    if FRAME_RANGE:
        print(f"[ok] кадры {FRAME_RANGE[0]}-{FRAME_RANGE[1]} готовы")
        return
    cmd = ["ffmpeg", "-y", "-framerate", str(FPS), "-i", os.path.join(frames_dir, "f_%04d.jpg")]
    if TIMING and os.path.exists(AUDIO_FILE):
        cmd += ["-i", AUDIO_FILE, "-c:a", "aac", "-b:a", "192k", "-t", f"{TIMING['total']}"]
    cmd += ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16", VIDEO_FILE]
    subprocess.run(cmd, check=True)
    print(f"[ok] видео: {VIDEO_FILE}")


main()
