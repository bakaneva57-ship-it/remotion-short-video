"""План вставок по смыслу речи.

    python3 scripts/plan_inserts.py <расшифровка.json> <каталог.json> <ролик> <кадры ролика с вырезанными паузами: имя в src/data/cuts.ts>

Что делает: ищет в речи ключевые слова (словарь ниже), подбирает вставку из каталога по тегам, расставляет вставки
так, чтобы они не слипались, и каждые 5–10 секунд без привязки к словам ставит «кайфовую» (vibe). Время
пересчитывается на ролик с вырезанными паузами (`src/data/cuts.ts`). Пишет JSON-план и читаемую таблицу.
Если подходящей вставки нет, пишет это в список «чего не хватает».
"""
import json, re, sys
from pathlib import Path

words = json.load(open(sys.argv[1]))
catalog = json.load(open(sys.argv[2]))["clips"]
name = sys.argv[3]
cuts_src = Path("src/data/cuts.ts").read_text(encoding="utf-8")
if sys.argv[4].startswith("identity:"):  # расшифровка уже на времени ролика с вырезанными паузами
    keep = [[0, float(sys.argv[4].split(":")[1])]]
else:
    m = re.search(r'"%s":\s*(\[\[.*?\]\])' % re.escape(name), cuts_src, re.S)
    keep = json.loads(m.group(1))

def to_cut(t):
    acc = 0.0
    for a, b in keep:
        if a <= t <= b:
            return acc + (t - a)
        acc += b - a
    return None

# слово (начало основы) -> теги вставки, длительность показа, пояснение
LEX = [
    (r"^вьетнам", ["вьетнам", "мотопрогулка"], 3.0, "страна, о которой речь", 4),
    (r"^москв", ["москва", "машина"], 3.0, "прошлая жизнь в Москве: дорога", 4),
    (r"^переезж|^переех", ["переезд", "самолёт", "аэропорт"], 3.0, "про переезд", 3),
    (r"^групп", ["группа", "telegram"], 3.0, "про группы/сообщество", 3),
    (r"^пост(?!ро)", ["пост"], 2.5, "про пост (нужен скриншот поста)", 3),
    (r"^вилл", ["люди", "ребята"], 3.0, "про виллу и совместную жизнь", 3),
    (r"^мотопрогул|^мотоцикл|^ездит|^ездим", ["мотопрогулка", "мотоцикл"], 4.0, "про мотопрогулки", 5),
    (r"^водопад", ["водопад", "команда"], 3.5, "про водопады", 4),
    (r"^комментар", ["комментарии"], 3.0, "про комментарии под постом (нужен скриншот комментариев)", 3),
    (r"^дананг|^нячанг|^данан|^ничанг", ["дананг", "вьетнам", "море"], 3.0, "города, где живут", 3),
    (r"^куча|^ребят|^команд|^комьюнит", ["ребята", "люди", "комьюнити"], 3.5, "про людей и команду", 3),
    (r"^чилим|^чил|^вайб", ["чил", "вайб", "вечеринка"], 3.5, "про атмосферу", 2),
    (r"^2$|^2000|^2 000|^двух", ["толпа", "люди", "вечеринка"], 4.0, "про 2000 человек: как выглядит толпа", 5),
    (r"^ссылк|^описани|^реквизит", ["ссылка", "группа", "telegram"], 3.0, "про ссылку", 3),
]
GAP = 0.4       # минимум секунд между вставками (ключевые моменты важнее равномерности)
MAX_IMAGE_USES = 3  # одну картинку/скриншот показываем не больше двух раз
VIBE_EVERY = 9.0  # если без вставок дольше, ставим «кайфовую»
MIN_START, TAIL = 3.0, 3.0

used = {}
def pick(tags, avoid=()):
    best, bs = None, -1
    for c in catalog:
        s = sum(t in c["tags"] for t in tags) * 10 - used.get(c["file"], 0) * 4 - (50 if c["file"] in avoid else 0)
        if s > bs and s >= 10:
            best, bs = c, s
    return best

total = sum(b - a for a, b in keep)
plan, gaps, last_file = [], [], None
for w in words:
    t = w["startMs"] / 1000
    txt = w["text"].strip().lower().strip(".,!?")
    tc = to_cut(t)
    if tc is None or tc < MIN_START or tc > total - TAIL:
        continue
    for pat, tags, dur, why, prio in LEX:
        if not re.search(pat, txt):
            continue
        start = max(0.0, tc - 0.2)
        if plan and start < plan[-1]["cut_t"] + plan[-1]["dur"] + GAP:
            prev = plan[-1]
            if start - prev["cut_t"] >= 1.8:
                prev["dur"] = round(start - GAP - prev["cut_t"], 2)  # каждая фраза получает свою картинку: прежнюю укорачиваем
            elif prio > prev["prio"]:
                plan.pop()  # слова идут слишком быстро: остаётся более важное
            else:
                break
        c = pick(tags, avoid=(last_file,))
        if c and c["kind"] == "image" and used.get(c["file"], 0) >= MAX_IMAGE_USES:
            c = None
        if not c:
            gaps.append((tc, txt, why + (" (подходящие кадры уже показаны 2 раза)" if any(t in c2["tags"] for c2 in catalog for t in tags) else ""), tags))
            break
        d = dur if c["kind"] == "image" else min(dur, c["dur"] - c["in"])
        plan.append({"cut_t": round(start, 2), "orig_t": round(t, 2), "dur": round(d, 2), "file": c["file"], "in": c.get("in", 0), "word": txt, "why": why, "desc": c["desc"], "kind": c["kind"], "caution": c.get("caution"), "prio": prio})
        used[c["file"]] = used.get(c["file"], 0) + 1
        last_file = c["file"]
        break

# заполнение «кайфовыми» вставками
plan.sort(key=lambda x: x["cut_t"])
filled = []
vibes = [c for c in catalog if c["vibe"]]
bounds = sorted((p["cut_t"], p["cut_t"] + p["dur"]) for p in plan)
t = MIN_START
last_end = 0.0
while t < total - TAIL - 3:
    busy = next(((a, b) for a, b in bounds if a - GAP <= t < b + GAP), None)
    if busy:
        t = busy[1] + GAP
        last_end = busy[1]
        continue
    nxt = min([a for a, b in bounds if a > t] + [total])
    if t - last_end >= VIBE_EVERY and nxt - t >= 3.5 + GAP:
        c = pick(["вайб", "чил", "вечеринка", "мотопрогулка", "люди"], avoid=(last_file,)) or vibes[0]
        d = min(3.5, c["dur"] - c["in"])
        filled.append({"cut_t": round(t, 2), "orig_t": None, "dur": round(d, 2), "file": c["file"], "in": c["in"], "word": "(вайб)", "why": "«кайфовая» вставка: больше %d с без вставок" % VIBE_EVERY, "desc": c["desc"], "kind": c["kind"], "caution": c.get("caution"), "prio": 1})
        used[c["file"]] = used.get(c["file"], 0) + 1
        last_file = c["file"]
        bounds.append((t, t + d)); bounds.sort()
        last_end = t + d
        t += d + GAP
    else:
        t += 0.5
plan = sorted(plan + filled, key=lambda x: x["cut_t"])
json.dump({"video": name, "total_cut": round(total, 1), "inserts": plan, "gaps": [dict(t=round(a, 1), word=b, why=c, need=d) for a, b, c, d in gaps]}, open("data/%s-insert-plan.json" % name, "w"), ensure_ascii=False, indent=1)

covered = sum(p["dur"] for p in plan)
lines = [f"ПЛАН ВСТАВОК по смыслу речи. Ролик {name}, {total:.0f} с (с вырезанными паузами). Вставок: {len(plan)}, закрыто {covered:.0f} с ({covered/total*100:.0f}% времени).", "Время в секундах ролика. «Слово» — что именно в речи запустило вставку.", ""]
for p in plan:
    lines.append(f"{p['cut_t']:6.1f} с  +{p['dur']:.1f} с  [{p['word']}]  {p['file']}: {p['desc']}" + (f"   ⚠ {p['caution']}" if p.get("caution") else ""))
if gaps:
    lines += ["", "ЧЕГО НЕ ХВАТАЕТ (слово есть в речи, подходящей вставки в папке нет):"]
    for a, b, c, d in gaps:
        lines.append(f"{a:6.1f} с  [{b}] {c}: нужны кадры «{', '.join(d)}»")
open(sys.argv[5] if len(sys.argv) > 5 else "data/%s-insert-plan.txt" % name, "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
