"""Нарезка «Курчанов»: границы кусков по словам расшифровки, внутренние паузы > GAP вырезаются.
Запуск: python3 -I scripts/kurchanov_plan.py <a.json> <takes.json> <out plan.json>
Результат: segs (откуда резать и куда ставить) и слова на новой шкале времени."""
import json, sys, re
words = json.load(open(sys.argv[1]))
takes = json.load(open(sys.argv[2]))["takes"]
PAD_IN, PAD_OUT, GAP = 0.03, 0.05, 0.45
FIX = {"рилз": "рилс", "рил": "рилс"}
segs, out_words, tl = [], [], 0.0
for tk in takes:
    a, b = tk["src"]
    idx = [i for i, w in enumerate(words) if a - 0.03 <= w["startMs"] / 1000 <= b]
    groups, cur = [], [idx[0]]
    for i in idx[1:]:
        if words[i]["startMs"] / 1000 - words[cur[-1]]["endMs"] / 1000 > GAP:
            groups.append(cur); cur = [i]
        else:
            cur.append(i)
    groups.append(cur)
    for g in groups:
        s = words[g[0]]["startMs"] / 1000 - PAD_IN
        if g[0] > 0: s = max(s, words[g[0] - 1]["endMs"] / 1000 + 0.02)
        e = words[g[-1]]["endMs"] / 1000 + PAD_OUT
        if g[-1] + 1 < len(words): e = min(e, words[g[-1] + 1]["startMs"] / 1000 - 0.02)
        segs.append({"take": tk["id"], "src0": round(s, 3), "dur": round(e - s, 3), "t0": round(tl, 3)})
        for i in g:
            w = words[i]
            txt = re.sub(r"[.,!?—:;…]", "", w["text"].strip()).lower()
            if not txt or re.fullmatch(r"[эм-]+|а-а+|аа+|э-э.*", txt): continue
            out_words.append({"t": round(w["startMs"] / 1000 - s + tl, 3), "e": round(min(w["endMs"] / 1000, e) - s + tl, 3), "w": FIX.get(txt, txt), "take": tk["id"]})
        tl += e - s
json.dump({"total": round(tl, 3), "segs": segs, "words": out_words}, open(sys.argv[3], "w"), ensure_ascii=False, indent=1)
print("итого", round(tl, 1), "с; кусков", len(segs), "слов", len(out_words))
