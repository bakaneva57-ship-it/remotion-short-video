# Вся анимация ролика «лифт» по длительностям фраз: героиня, двери, разрез, цвет экрана телефона, камера.
# Камера — короткие планы по 1,5–3 с, много облётов вокруг героини (динамика без новых сцен).
# Запуск в живом Blender: exec(open(...).read()) после открытия lift.blend; DUR = путь к dur.json.
import bpy, json, math, os

DUR = os.environ.get("LIFT_DUR", os.path.expanduser("~/Movies/lift-work/voice/v2/dur.json"))
FPS, GAP, TAIL = 30, 0.2, 0.6
dur = json.load(open(DUR))
names = sorted(dur)
start = {}
t = 0.0
for n in names:
    start[n] = t
    t += dur[n] + GAP
F = lambda s: int(round(s * FPS)) + 1
END = F(start["08"] + dur["08"] + TAIL)
sc = bpy.context.scene
sc.frame_start, sc.frame_end, sc.frame_step = 1, END, 1


def keys_clear(o):
    if o.animation_data:
        o.animation_data_clear()


def fcurves(obj):
    a = obj.animation_data.action
    return [fc for l in a.layers for s in l.strips for b in s.channelbags for fc in b.fcurves]


def set_interp(obj, kind):
    for fc in fcurves(obj):
        for kp in fc.keyframe_points:
            kp.interpolation = kind


smooth = lambda u: u * u * (3 - 2 * u)
lerp = lambda a, b, u: tuple(x + (y - x) * u for x, y in zip(a, b))

# --- героиня ---
arm = bpy.data.objects["Dadaria"]
arm.animation_data_create()
arm.animation_data.action = None
for tr in list(arm.animation_data.nla_tracks):
    arm.animation_data.nla_tracks.remove(tr)
w0, w1 = F(start["04"]), F(start["04"] + 2.1)
P_LOBBY, P_WALK0, P_CAB = (0.3, 2.2, 0), (0.3, 2.6, 0), (0.0, -1.35, 0)


def her(f, loc, rz):
    arm.location, arm.rotation_euler = loc, (0, 0, rz)
    arm.keyframe_insert("location", frame=f)
    arm.keyframe_insert("rotation_euler", frame=f)


her(1, P_LOBBY, math.pi)
her(w0 - 1, P_LOBBY, math.pi)
her(w0, P_WALK0, 0)
her(w1, P_CAB, 0)
her(F(start["05"]) - 1, P_CAB, 0)
her(F(start["05"]), (0, -1.4, 0), math.pi)
set_interp(arm, "LINEAR")
walk = bpy.data.actions["MX_WalkInPlace"]
st = arm.animation_data.nla_tracks.new().strips.new("walk", w0, walk)
st.repeat = (w1 - w0 + 4) / 31.0
st.blend_in = st.blend_out = 4
if hasattr(st, "action_slot") and walk.slots:
    st.action_slot = walk.slots[0]


def her_pos(f):
    if f < w0:
        return P_LOBBY
    if f <= w1:
        return lerp(P_WALK0, P_CAB, (f - w0) / (w1 - w0))
    return P_CAB

# --- двери лифта 1 (L, R внутри FBX-иерархии с масштабом 0.0108) ---
from mathutils import Vector
door_keys = [(1, 0), (w0 - 20, 0), (w0, 1), (w1 + 2, 1), (w1 + 20, 0),
             (F(start["07"]) + 6, 0), (F(start["07"]) + 28, 1)]
for n, dx in (("L", 0.8), ("R", -0.8)):
    d = bpy.data.objects[n]
    if "loc0" not in d:
        d["loc0"] = list(d.location)
    keys_clear(d)
    loc0 = Vector(d["loc0"])
    dl = d.parent.matrix_world.to_3x3().inverted() @ Vector((dx, 0, 0))
    for f, o in door_keys:
        d.location = loc0 + dl * o
        d.keyframe_insert("location", frame=f)

# --- разрез: правая стенка шахты/кабины скрыта на планах снаружи; потолок кабины — на виде сверху ---
cut = ["ShaftR", "CabR"] + [o.name for o in bpy.data.objects
                            if (o.name.startswith("Rib") and "-1.16" not in o.name and o.name.endswith("1.1600000000000001"))
                            or o.name.startswith("Rail1.16")]
f6c = F(start["06"] + dur["06"] * 0.75)
plan = {n: [(1, False), (F(start["05"]), True), (F(start["06"]), False), (F(start["08"]), True)] for n in cut}
plan["CabCeil"] = [(1, False), (f6c, True), (F(start["07"]), False)]
for n, ks in plan.items():
    o = bpy.data.objects[n]
    keys_clear(o)
    for f, h in ks:
        o.hide_render = h
        o.keyframe_insert("hide_render", frame=f)
    set_interp(o, "CONSTANT")

# --- экран телефона: голубой → красный в лифте → снова голубой ---
sm = bpy.data.materials["PhoneScreen"]
b = next(n for n in sm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
ec = b.inputs["Emission Color"]
if sm.node_tree.animation_data:
    sm.node_tree.animation_data_clear()
for f, c in ((1, (0.2, 0.75, 1)), (F(start["05"]), (0.2, 0.75, 1)), (F(start["05"]) + 3, (1, 0.08, 0.05)),
             (F(start["07"]) + 15, (1, 0.08, 0.05)), (F(start["07"]) + 18, (0.2, 0.75, 1))):
    ec.default_value = (*c, 1)
    ec.keyframe_insert("default_value", frame=f)

# --- камера: планы как функции u∈[0,1] → (камера, цель, фокус) ---
def orbit(c, r0, r1, a0, a1, h0, h1, tz, l0, l1, front=0.0):
    def fn(u):
        a = math.radians(a0 + (a1 - a0) * u + front)
        r, h = r0 + (r1 - r0) * u, h0 + (h1 - h0) * u
        return (c[0] + r * math.sin(a), c[1] + r * math.cos(a), h), (c[0], c[1], tz), l0 + (l1 - l0) * u
    return fn


def dolly(c0, c1, t0, t1, l0, l1):
    return lambda u: (lerp(c0, c1, smooth(u)), lerp(t0, t1, smooth(u)), l0 + (l1 - l0) * smooth(u))


def follow(off, toff, lens):
    def fn(u, f):
        p = her_pos(f)
        return (p[0] + off[0], p[1] + off[1], off[2]), (p[0] + toff[0], p[1] + toff[1], toff[2]), lens
    return fn


ANT = (-29.86, -45.2, 26.0)
L, CAB = (0.3, 2.2), (0.0, -1.4)
SHOTS = [  # (фраза, доля начала, доля конца, план)
    ("01", 0.0, 0.45, orbit(L, 1.1, 0.9, -70, 10, 1.45, 1.5, 1.3, 30, 32)),
    ("01", 0.45, 1.0, orbit(L, 2.6, 2.3, 40, -20, 0.55, 0.9, 1.45, 20, 22)),
    ("02", 0.0, 0.5, orbit(ANT[:2], 15, 12, 200, 265, 31, 25, 25, 22, 22)),
    ("02", 0.5, 1.0, dolly((-40, -72, 5), (-36, -62, 14), ANT, (-10, -20, 10), 20, 22)),
    ("03", 0.0, 1.0, dolly((-24, -30, 12), (-10, 3.5, 2.2), (-5, -5, 5), (0.3, 2.2, 1.3), 24, 30)),
    ("04", 0.0, 0.55, follow((0.5, 2.3, 1.65), (0.0, -2.0, 1.2), 26)),
    ("04", 0.55, 1.0, dolly((2.4, 1.6, 0.45), (2.1, 1.3, 0.6), (0, -0.8, 1.3), (0, -1.2, 1.3), 20, 20)),
    ("05", 0.0, 0.5, lambda u: ((4.5 * math.cos(math.radians(-35 + 40 * u)), -1.4 + 4.5 * math.sin(math.radians(-35 + 40 * u)), 1.8 + 0.8 * u), (0, -1.4, 1.5), 22)),
    ("05", 0.5, 1.0, dolly((26, -34, 24), (19, -26, 17), (-8, -14, 8), (-2, -4, 4), 20, 22)),
    ("06", 0.0, 0.45, orbit(CAB, 0.75, 0.7, -100, 60, 1.5, 1.55, 1.35, 18, 18)),
    ("06", 0.45, 0.75, dolly((0.5, -2.0, 1.9), (0.42, -1.9, 1.82), (0.05, -1.0, 1.15), (0.05, -1.0, 1.15), 30, 36)),
    ("06", 0.75, 1.0, dolly((0.3, -1.2, 9), (0.2, -1.3, 6.2), (0, -1.4, 0), (0, -1.4, 0.3), 24, 24)),
    ("07", 0.0, 1.0, dolly((0.6, 3.6, 1.5), (0.2, 1.4, 1.5), (0, -1.4, 1.35), (0, -1.4, 1.35), 26, 26)),
    ("08", 0.0, 1.0, None),
]
cam, tg = bpy.data.objects["Cam"], bpy.data.objects["CamTarget"]
for o in (cam, tg, cam.data):
    keys_clear(o)


def final(u):
    # отлёт через открытую правую сторону здания: шахта в разрезе, потом вышка и волны
    e = smooth(u)
    return lerp((5.5, -1.0, 1.7), (30, 12, 24), e), lerp((0, -1.4, 1.4), (-14, -22, 12), e), 22 - 4 * u


for i, (n, a, b_, fn) in enumerate(SHOTS):
    f0 = F(start[n] + dur[n] * a) if a > 0 else (1 if n == "01" else F(start[n] - GAP))
    f1 = (F(start[n] + dur[n] * b_) - 1) if n != "08" else END
    if b_ == 1.0 and n != "08":
        nxt = names[names.index(n) + 1]
        f1 = F(start[nxt] - GAP) - 1
    fn = fn or final
    for f in range(f0, f1 + 1):
        u = (f - f0) / max(1, f1 - f0)
        c, tt, lens = fn(u, f) if fn.__code__.co_argcount == 2 else fn(u)
        cam.location, tg.location, cam.data.lens = c, tt, lens
        cam.keyframe_insert("location", frame=f)
        tg.keyframe_insert("location", frame=f)
        cam.data.keyframe_insert("lens", frame=f)
for o in (cam, tg, cam.data):
    set_interp(o, "LINEAR")
json.dump({"start": start, "dur": dur, "end": END}, open(os.path.join(os.path.dirname(DUR), "timeline.json"), "w"))
print("ANIM OK end", END, {n: F(start[n]) for n in names})
