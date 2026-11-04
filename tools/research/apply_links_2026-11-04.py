"""Записать в Базу связи, утверждённые пользователем 4.11 («1) да 2) да 3) да … ост сообщение тоже да … да на последнее»):
ролики → файлы, документы → стили, паттерны → стили, рефы → стили; новые стили «как Садеков» и 3D-объяснялка «машина»."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path.home() / "content-factory/engine"))
from factory import events as E, index

ROOT = Path.home() / "content-factory"
P = json.loads((ROOT / "knowledge/styles/links-proposal-2026-11-04.json").read_text())
SRC = "Студия: утверждено пользователем 4.11 (links-proposal-2026-11-04)"
evs = []

# новые стили
NEW = {
 "style:kak-sadekov": {"name": "как Садеков", "engine": "engine:motion", "author": "Садеков",
   "params": {"status": "новый", "gist": "говорящий в наушниках, рядом окна-телефоны с экраном, заголовок «Смонтировал Claude»"}},
 "style:3d-obyasnyalka-mashina": {"name": "3D-объяснялка «машина»", "engine": "engine:3d", "author": "@aiunpacked.explains",
   "params": {"status": "реф", "gist": "фотореалистичная 3D-сцена, камера за машиной, поверх HUD; ключевое слово на зелёном маркере"}},
}
for sid, d in NEW.items():
    evs.append(E.build("style.created", sid, {**d, "version": 1}, actor="user", source=SRC))

# рефы → стили (+ ник автора); машина — в 3D, тутор — Садеков
refs = dict(P["refs"])
refs["ref:unknown:unknown:mashina-primer"][0] = "style:3d-obyasnyalka-mashina"
refs["ref:unknown:unknown:tutor-montazh"] = ["style:kak-sadekov", "Садеков", "«Смонтировал Claude»"]
live_refs = {e["subject"]: e for e in E.find("reference.added")}
for rid, (style, author, _what) in refs.items():
    if not style:
        continue  # «фейк ии» не трогаем
    old = live_refs[rid]
    data = {**old["data"], **({"author": author} if author else {})}
    evs.append(E.build("reference.added", rid, data, actor="user", supersedes=old["id"], refs=[style], source=SRC))

# документы → стили: одна запись на документ со ссылками на все его стили
TOPIC = {
 "knowledge/styles/nata.md": "Разбор стиля «как Ната»", "knowledge/formats/talking-head/PLAYBOOK.md": "Плейбук разговорного формата",
 "projects/kurchanov/PLAYBOOK.md": "Плейбук «как Курчанов»", "projects/reels-church/montage-rules.md": "Правила монтажа Reels (Милена)",
 "projects/reels-church/insert-rules.md": "Правила вставок (Милена)", "projects/reels-church/subtitle-rules.md": "Правила подписей (Милена)",
 "projects/reels-church/show-rules.md": "Правила показа (Милена)", "knowledge/formats/ultra-montage/README.md": "Формат «ультра-монтаж»",
 "projects/crypto-test/february-rules.md": "Правила «как в феврале»", "projects/crypto-test/rules.md": "Правила проекта «Крипто тест»",
 "projects/kids-max/kids-rules.md": "Правила детских мультиков (Макс)", "projects/lift-reel/BRIEF.md": "Бриф ролика про лифт (по 3D-машине)",
}
docs = {}
for style, ds in {**P["docs"], "style:3d-obyasnyalka-mashina": ["knowledge/research/2026-10-26-best-montage-analysis.md", "projects/lift-reel/BRIEF.md"]}.items():
    for d in ds:
        docs.setdefault(d, []).append(style)
live_research = {e["data"]["doc"]: e for e in E.find("research.recorded")}
for doc, styles in docs.items():
    if doc in live_research:
        old = live_research[doc]
        evs.append(E.build("research.recorded", old["subject"], old["data"], actor="user", supersedes=old["id"], refs=styles, source=SRC))
    else:
        evs.append(E.build("research.recorded", "ws:own", {"doc": doc, "topic": TOPIC.get(doc, Path(doc).stem)}, actor="user",
                           refs=styles, source=SRC))

# паттерны → стили
for style, pats in P["patterns"].items():
    for pat, role in pats:
        evs.append(E.build("style.pattern_linked", style, {"pattern": f"pattern:{pat}", "role": role}, actor="user", source=SRC))

# ролики → файлы версий: исправляем запись той же версии, иначе новая
live_ver = {}
for e in E.find("video.version_rendered"):
    live_ver[(e["subject"], e["data"]["version"])] = e
for vid, vers in P["renders"].items():
    for ver, path, kind in vers:
        old = live_ver.get((vid, ver))
        data = {**(old["data"] if old else {"plan_path": ""}), "version": ver, "path": path, "kind": kind}
        evs.append(E.build("video.version_rendered", vid, data, actor="user", source=SRC, **({"supersedes": old["id"]} if old else {})))

written, skipped = E.append_many(evs, skip_duplicates=True)
index.rebuild()
print(f"записано {len(written)}, пропущено как повтор {len(skipped)}")
