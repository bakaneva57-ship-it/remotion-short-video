"""План вставок v2: разнообразие + смысл (правило пользователя 26.10.2026).

    python3 scripts/plan_inserts2.py public/vlad-ultra/final-words.json data/vlad-inserts.json public/vlad-ultra/insert-plan2.json "<куда писать .txt>"

Правила:
- слово в речи -> темы кадра (LEX), берём подходящий кусок; ПОВТОРНО один и тот же кусок и тот же файл подряд не берём;
- каждое видео режется на куски по ~2.6 с: из длинных роликов получается много разных вставок;
- между вставками минимум 0.7 с говорящего; если Влад в кадре больше 3.2 с, ставим вставку по «красивой» теме (vibe);
- «людей/вечеринку» ставим только на слова про людей, не для красоты;
- первые 2.5 с и последние 3 с без вставок.
"""
import json, re, sys
words = json.load(open(sys.argv[1])); cat = json.load(open(sys.argv[2]))["clips"]; out = sys.argv[3]
FPS = 30
def norm(t): return re.sub(r"[^а-яёa-z0-9]", "", t.lower())
# слово -> (темы по приоритету, секунд показа, смысл)
LEX = [
 # (шаблон слова, темы по приоритету, секунд показа, смысл, вес)
 (r"^вьетнам", ["вьетнам", "дорога", "город"], 2.6, "страна", 4),
 (r"^москв", ["москва", "переезд"], 2.6, "Москва", 4),
 (r"^переезжат", ["переезд"], 2.6, "переезд", 4),
 (r"^переехал", ["город", "дананг", "вьетнам"], 2.4, "переехали во Вьетнам", 3),
 (r"^куча|^ребят", ["люди", "команда", "толпа"], 2.6, "ребята", 3),
 (r"^коммьюнити|^комьюнити|^комьюните|^коммьюните", ["люди", "команда", "толпа"], 2.4, "комьюнити", 3),
 (r"^группу", ["группа"], 3.0, "зашли в группу (скрин: сколько участников)", 6),
 (r"^вилл", ["люди", "команда", "природа"], 2.4, "вилла", 3),
 (r"^быт", ["люди", "работа", "вайб"], 2.2, "быт", 1),
 (r"^мотопрогул|^ездить|^ездим|^мотоцикл", ["мотоцикл"], 2.8, "мотопрогулки", 5),
 (r"^водопад", ["водопад"], 2.8, "водопады", 7),
 (r"^4.?00$|^четырех|^четырёх|^400", ["люди", "команда"], 2.6, "400 человек", 3),
 (r"^500$|^пятьсот", ["группа"], 3.0, "500 человек в группу (скрин)", 6),
 (r"^команд", ["люди", "команда", "работа"], 2.6, "команда", 3),
 (r"^дананг|^данан|^нячанг|^ничанг", ["город", "дананг", "вьетнам", "ночь"], 2.6, "города", 3),
 (r"^организов", ["люди", "работа", "команда"], 2.4, "организация", 2),
 (r"^встретил", ["люди", "команда"], 2.4, "встречи", 2),
 (r"^подсняли|^контент", ["вайб", "красиво", "мотоцикл"], 2.4, "съёмки", 2),
 (r"^вайб|^чили?м", ["чил", "вайб", "ночь", "красиво"], 2.6, "вайбы", 3),
 (r"^реквизит", ["ссылка", "группа"], 3.0, "ссылка (скрин группы)", 5),
 (r"^2$|^2000|^двух", ["толпа", "люди"], 3.0, "2 000", 6),
 (r"^разгоняем", ["мотоцикл", "дорога", "вайб"], 2.4, "разгоняемся", 2),
 (r"^присоедин", ["вайб", "красиво", "люди"], 2.4, "призыв", 2),
]
total = words[-1]["endMs"] / 1000
units = []   # (id, theme set, vibe, src_id, in, dur, kind, file, desc)
for c in cat:
    if c["kind"] == "image":
        units.append(dict(c, uid=c["id"], inn=0, udur=c["dur"], src=c["id"]))
    else:
        t, n = 0.4, 0
        while t + 1.9 <= c["dur"]:
            units.append(dict(c, uid=f'{c["id"]}#{n}', inn=round(t, 2), udur=round(min(2.5, c["dur"] - t - 0.05), 2), src=c["id"]))
            t += 2.4; n += 1
used, usecount, plan = set(), {}, []
def free(a, b, gap):
    return all(b + gap <= p["t"] or a >= p["t"] + p["dur"] + gap for p in plan)
def pick(themes, a, recent_srcs):
    for th in themes:
        cand = [u for u in units if th in u["themes"] and (u["uid"] not in used or u.get("reuse"))]
        if not cand: continue
        # меньше всего использованные файлы, не из последних двух вставок, и разные «куски» одного файла идут врозь
        cand.sort(key=lambda u: (u["src"] in recent_srcs, u["kind"] == "image", usecount.get(u["src"], 0), u["inn"], 0 if th == u["themes"][0] else 1))
        return cand[0]
    return None
def put(u, t, dur, word, why, wt=1):
    plan.append(dict(uid=u["uid"], wt=wt, t=round(t, 2), dur=round(dur, 2), file=u["file"], inn=u["inn"], kind=u["kind"], word=word, why=why, desc=u["desc"], src=u["src"], caution=u.get("caution")))
    used.add(u["uid"]); usecount[u["src"]] = usecount.get(u["src"], 0) + 1
gaps = []
for w in words:
    t = w["startMs"] / 1000; tx = norm(w["text"])
    if t < 2.5 or t > total - 3.2: continue
    for pat, themes, dur, why, wt in LEX:
        if not re.search(pat, tx): continue
        a = t - 0.15
        if plan and a < plan[-1]["t"] + plan[-1]["dur"] + 0.7:
            prev = plan[-1]
            nd = a - 0.7 - prev["t"]
            if nd >= 1.4: prev["dur"] = round(nd, 2)
            elif wt > prev["wt"]:
                used.discard(prev["uid"]); usecount[prev["src"]] -= 1; plan.pop()   # более важное слово вытесняет менее важное
            else: break
        recent = [p["src"] for p in plan[-2:]]
        u = pick(themes, t, recent)
        if not u: gaps.append(dict(t=round(t, 1), word=tx, need=themes)); break
        d = u["udur"] if u["kind"] == "video" else u["dur"]
        d = min(d, dur + 0.4) if u["kind"] == "video" else d
        put(u, a, d, tx, why, wt)
        break
# заполнение: говорящий в кадре дольше 3.2 с -> «красивая» вставка
vibe_themes = [["дорога", "вайб"], ["красиво", "вайб"], ["ночь", "город"], ["горы", "закат"], ["мотоцикл", "дорога"], ["чил", "вайб"], ["природа", "вайб"]]
changed = True; vi = 0
while changed:
    changed = False
    plan.sort(key=lambda p: p["t"])
    edges = [2.5] + [x for p in plan for x in (p["t"], p["t"] + p["dur"])] + [total - 3.0]
    for k in range(0, len(edges) - 1, 2):
        s, e = edges[k] + (0.7 if k else 0), edges[k + 1] - 0.7
        if e - s >= 1.8:
            recent = [p["src"] for p in plan if abs(p["t"] - s) < 12]
            for _ in range(len(vibe_themes)):
                th = vibe_themes[vi % len(vibe_themes)]; vi += 1
                cand = [u for u in units if u["vibe"] and any(x in u["themes"] for x in th) and u["uid"] not in used]
                cand.sort(key=lambda u: (u["src"] in recent, u["kind"] == "image", usecount.get(u["src"], 0), u["inn"]))
                if cand:
                    u = cand[0]; d = min(u["udur"] if u["kind"] == "video" else u["dur"], e - s)
                    put(u, s + max(0.0, (e - s - d) / 2), d, "(вайб)", "заполняем: говорящий в кадре больше 3 с"); changed = True; break
            if changed: break
plan.sort(key=lambda p: p["t"])
covered = sum(p["dur"] for p in plan)
json.dump({"total": round(total, 2), "inserts": plan, "gaps": gaps}, open(out, "w"), ensure_ascii=False, indent=1)
srcs = {p["src"] for p in plan}
lines = [f"ПЛАН ВСТАВОК v2. Ролик {total:.0f} с. Вставок: {len(plan)}, разных видео/фото: {len(srcs)} из {len(cat)}, закрыто {covered:.0f} с ({covered/total*100:.0f}%).", ""]
for p in plan: lines.append(f"{p['t']:6.1f} с  +{p['dur']:.1f}  [{p['word']}]  {p['src']}: {p['desc']}" + (f"   ⚠ {p['caution']}" if p.get("caution") else ""))
unused = [c["id"] for c in cat if c["id"] not in srcs]
if unused: lines += ["", "НЕ ИСПОЛЬЗОВАНЫ: " + ", ".join(unused)]
if gaps: lines += ["", "ЧЕГО НЕ ХВАТАЕТ:"] + [f"{g['t']:6.1f} с  [{g['word']}] нужны кадры: {', '.join(g['need'])}" for g in gaps]
open(sys.argv[4], "w").write("\n".join(lines) + "\n"); print("\n".join(lines))
