"""Перенос старого знания из документов в Базу (карта: knowledge/architecture/import-map.md).

Каждый источник → список событий с постоянными id (seed = источник + ключ строки), поэтому повторный запуск не дублирует.
Сначала события пишутся в base/staging/<источник>.jsonl (отстойник), пользователь видит сводку, затем
`tools/factory base import --commit` переносит их в журнал. Документы остаются на месте.
"""
from __future__ import annotations

import json
import re
import subprocess
from collections.abc import Callable
from datetime import datetime
from pathlib import Path
from typing import Any

from . import events as E
from .paths import FACTORY, IMAGES_DIR, KNOWLEDGE, LIBRARY, PROJECTS, STAGING_DIR

TZ = datetime.now().astimezone().tzinfo
YEAR = 2026
TR = dict(zip("абвгдеёжзийклмнопрстуфхцчшщъыьэюя",
              ["a", "b", "v", "g", "d", "e", "e", "zh", "z", "i", "y", "k", "l", "m", "n", "o", "p", "r", "s", "t", "u",
               "f", "h", "ts", "ch", "sh", "sch", "", "y", "", "e", "yu", "ya"]))
STATUS = {"проверен": "proven", "проба": "trial", "не проверен": "untested", "отклонён": "rejected", "отклонен": "rejected",
          "частично": "trial", "разбор": "untested"}


# ---------- помощники ----------
def rel(p: Path) -> str:
    return str(p.relative_to(FACTORY))


def slug(text: str, limit: int = 48) -> str:
    s = "".join(TR.get(ch, ch) for ch in text.lower())
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s[:limit].strip("-") or "x"


def git_time(p: Path) -> str:
    out = subprocess.run(["git", "-C", str(FACTORY), "log", "-1", "--format=%cI", "--", rel(p)],
                         capture_output=True, text=True).stdout.strip()
    return out or datetime.fromtimestamp(p.stat().st_mtime, TZ).isoformat(timespec="seconds")


def find_date(text: str, fallback: str) -> str:
    """Первая дата вида 29.10 / 29.10.2026 / 2026-10-29 в тексте → ISO (полдень), иначе fallback."""
    m = re.search(r"(\d{4})-(\d{2})-(\d{2})", text)
    if m:
        y, mo, d = map(int, m.groups())
    else:
        m = re.search(r"\b(\d{1,2})\.(\d{2})(?:\.(\d{4}))?\b", text)
        if not m:
            return fallback
        d, mo, y = int(m.group(1)), int(m.group(2)), int(m.group(3) or YEAR)
    try:
        return datetime(y, mo, d, 12, 0, tzinfo=TZ).isoformat(timespec="seconds")
    except ValueError:
        return fallback


def cells(line: str) -> list[str]:
    """Ячейки строки таблицы; экранированная черта `\\|` внутри ячейки не делит её."""
    keep = line.strip().strip("|").replace("\\|", "\x00")
    return [c.strip().replace("\x00", "|") for c in keep.split("|")]


def is_table_row(line: str) -> bool:
    return line.startswith("|") and not re.match(r"^\|[\s:|-]+\|?$", line.strip())


def clean(s: str) -> str:
    return re.sub(r"\*\*|`", "", s).strip()


def ev(type_: str, subject: str, data: dict[str, Any], src: Path, key: str, time: str, **kw: Any) -> dict[str, Any]:
    return E.build(type_, subject, data, actor=f"import:{rel(src)}", time=time, source=rel(src), seed=f"{rel(src)}#{key}", **kw)


# ---------- источники ----------
def imp_pitfalls() -> list[dict]:
    src = KNOWLEDGE / "pitfalls.md"
    base_t = git_time(src)
    out, n = [], 0
    for line in src.read_text().splitlines():
        if is_table_row(line):
            c = cells(line)
            if len(c) < 3 or c[0] in ("Что случилось", "Симптом"):
                continue
            n += 1
            data = {"symptom": clean(c[0]), "cause": clean(c[1]), "fix": clean(" | ".join(c[2:]))}
        elif line.startswith("- ") and len(line) > 30:
            n += 1
            data = {"symptom": clean(line[2:]), "cause": "", "fix": "", "paraphrase": True}
        else:
            continue
        out.append(ev("error.found", "error:new", data, src, f"row{n}:{data['symptom'][:60]}", find_date(line, base_t)))
    return out


def imp_catalog() -> list[dict]:
    src = KNOWLEDGE / "patterns" / "catalog.md"
    text = src.read_text()
    base_t = git_time(src)
    out = []
    for m in re.finditer(r"^### (\d+)\. (.+?)\n(.*?)(?=^### |^## |\Z)", text, re.S | re.M):
        num, name, body = m.group(1), clean(m.group(2)), m.group(3)
        fields: dict[str, str] = {}
        reactions: list[str] = []
        for fm in re.finditer(r"^- ([А-ЯЁA-Za-z][^:\n]{1,60}): (.+)$", body, re.M):
            key, val = fm.group(1).strip(), fm.group(2).strip()
            if key.startswith("Реакция"):
                if len(val.strip(" .«»")) > 4:  # «Реакция пользователя: нет.» — реакции нет, не записываем
                    reactions.append(val)
            else:
                fields[key] = f"{fields[key]} {val}" if key in fields else val
        status_raw = fields.get("Статус", "").lower()
        status = next((v for k, v in STATUS.items() if status_raw.startswith(k)), "untested")
        pid = f"pattern:{slug(name)}"
        t = find_date(body, base_t)
        desc = " ".join(clean(fields[k]) for k in ("Что", "Рецепт") if k in fields) or clean(body[:400])
        out.append(ev("pattern.defined", pid, {"name": name, "description": desc, "status": status,
                                               "params": {k: clean(v) for k, v in fields.items() if k not in ("Что", "Рецепт", "Реакция", "Статус")},
                                               "catalog_no": int(num)}, src, f"card{num}", t))
        for k, r in enumerate(reactions):
            out.append(ev("reaction.recorded", pid, {"quote": clean(r), "on": pid, "sentiment": "0"},
                          src, f"card{num}:reaction{k}", find_date(r, t)))
    return out


AUTO_CHECKS = [  # ключевые слова пункта → автоматическая проверка (import-map §2)
    (r"пауз", "check_pauses"), (r"мигани|flashscan", "flashscan"), (r"LUFS", "loudness"),
    (r"на лицо|не на лице|залезает на лицо", "text_not_on_face"), (r"один раз", "unique_inserts"),
    (r"[Бб]езопасная зона", "safe_zone"), (r"держится|≥ ?\d|минимум \d", "check_inserts"),
]


def imp_checklist() -> list[dict]:
    src = KNOWLEDGE / "rules" / "checklist.md"
    base_t = git_time(src)
    out, section = [], ""
    for n, line in enumerate(src.read_text().splitlines()):
        if line.startswith("## "):
            section = clean(line[3:])
            continue
        m = re.match(r"^- \[ \] (.+)$", line)
        if not m:
            continue
        text = clean(m.group(1))
        script = next((s for pat, s in AUTO_CHECKS if re.search(pat, text)), None)
        check = {"kind": "auto", "script": script, "params": {}} if script else {"kind": "critic", "question": text[:200]}
        t = find_date(text, base_t)
        key = f"item{n}:{text[:60]}"
        prop = ev("rule.proposed", "rule:new", {"text": text, "evidence": [], "scope": "factory", "check": check,
                                                "section": section}, src, key, t)
        out.append(prop)
        out.append(ev("rule.approved", "rule:new", {"rule": "<по proposed>", "historical": True}, src, key + ":ok", t,
                      refs=[prop["id"]]))
    return out


def imp_styles() -> list[dict]:
    src = KNOWLEDGE / "styles" / "README.md"
    base_t = git_time(src)
    out = []
    engines = {"A": "engine:real", "B": "engine:real", "C": "engine:mult", "D": "engine:3d"}
    for line in src.read_text().splitlines():
        if not (is_table_row(line) and line.startswith("| **")):
            continue
        c = cells(line)
        name, author, fmt, gist, comp, status = (clean(x) for x in c[:6])
        sid = f"style:{slug(name)}"
        eng = engines.get(fmt.split("/")[0].strip(), "engine:real")
        out.append(ev("style.created", sid, {"name": name, "engine": eng, "author": author, "version": 1,
                                             "params": {"format": fmt, "gist": gist, "composition": comp, "status": status}},
                      src, f"style:{name}", base_t))
    return out


def imp_projects() -> list[dict]:
    out = []
    for proj in sorted(p for p in PROJECTS.iterdir() if p.is_dir()):
        readme = proj / "README.md"
        if readme.exists():
            text = readme.read_text()
            title = clean(text.splitlines()[0].lstrip("# ")) if text else proj.name
            style = ""
            for line in text.splitlines():
                c = cells(line) if is_table_row(line) else []
                if len(c) >= 2 and c[0].startswith("Формат"):
                    style = clean(c[1])
            out.append(ev("project.created", f"project:{proj.name}", {"name": title, "style": style or "—", "style_version": 1},
                          readme, "project", find_date(text[:300], git_time(readme))))
        ch = proj / "CHANGELOG.md"
        if ch.exists():
            out += _changelog_decisions(ch)
    return out


def _changelog_decisions(src: Path) -> list[dict]:
    out = []
    text = src.read_text()
    for m in re.finditer(r"^## (\d{4}-\d{2}-\d{2}[^\n]*)\n(.*?)(?=^## |\Z)", text, re.S | re.M):
        head, body = m.group(1), m.group(2)
        why = re.search(r"\*\*Почему:\*\*\s*(.+?)(?=\n- \*\*|\Z)", body, re.S)
        if not why:
            continue
        quote = " ".join(why.group(1).split())
        if "«" not in quote:  # решением пользователя считаем только запись с её цитатой
            continue
        out.append(ev("decision.recorded", "ws:own" if src.parent == KNOWLEDGE else f"project:{src.parent.name}",
                      {"quote": quote, "topic": clean(head.split("—", 1)[-1])},
                      src, f"ch:{head[:80]}", find_date(head, git_time(src))))
    return out


def imp_changelog() -> list[dict]:
    return _changelog_decisions(KNOWLEDGE / "CHANGELOG.md")


def imp_passports() -> list[dict]:
    out = []
    for pas in sorted(PROJECTS.glob("*/videos/*/PASSPORT.md")):
        proj, vid = pas.parent.parent.parent.name, pas.parent.name
        vsub = f"video:{proj}/{vid}"
        text = pas.read_text()
        base_t = git_time(pas)
        title = clean(text.splitlines()[0].split(":", 1)[-1])
        out.append(ev("video.created", vsub, {"title": title, "project": f"project:{proj}"}, pas, "video", base_t))
        section = ""
        plan_path = ""
        for line in text.splitlines():
            if line.startswith("## "):
                section = line[3:].strip()
                continue
            if not is_table_row(line):
                continue
            c = cells(line)
            if c[0] in ("Поле", "Версия", "Дата"):
                continue
            if section == "" and c[0] == "План":
                plan_path = clean(c[1])
            elif section.startswith("Версии") and len(c) >= 3:
                out.append(ev("video.version_rendered", vsub, {"version": clean(c[0]), "path": clean(c[3]) if len(c) > 3 else "",
                                                               "kind": "final", "plan_path": plan_path, "note": clean(c[2])},
                              pas, f"ver:{c[0]}", find_date(c[1], base_t)))
            elif section.startswith("Правки") and len(c) >= 3:
                out.append(ev("feedback.said", vsub, {"quote": clean(c[2]), "kind": "fix", "timecode": clean(c[1]),
                                                      "done": clean(c[3]) if len(c) > 3 else ""},
                              pas, f"fb:{c[0]}:{c[2][:50]}", find_date(c[0], base_t)))
            elif section.startswith("Ошибки") and len(c) >= 4:
                out.append(ev("error.found", "error:new", {"symptom": clean(c[1]), "cause": clean(c[2]), "fix": clean(c[3])},
                              pas, f"err:{c[1][:60]}", find_date(c[0], base_t), refs=[vsub]))
        score = pas.parent / "SCORE.md"
        if score.exists():
            out.append(ev("analysis.done", vsub, {"kind": "score", "data_path": rel(score)}, score, "score", git_time(score)))
    return out


def imp_refs() -> list[dict]:
    out = []
    refs = LIBRARY / "refs"
    # файлы, уже записанные в Базу не импортом (например, tools/factory fetch), повторно не заводим
    known = {e["data"].get("path") for e, _, _ in E.iter_events()
             if e["type"] in ("reference.added", "source.added") and not e["actor"].startswith("import:")}
    for f in sorted(refs.rglob("*")):
        if f.suffix.lower() not in (".mp4", ".mov", ".webm") or not f.is_file() or rel(f) in known:
            continue
        parts = f.relative_to(refs).parts
        t = datetime.fromtimestamp(f.stat().st_mtime, TZ).isoformat(timespec="seconds")
        if "исходник" in " ".join(parts[:-1]):
            out.append(ev("source.added", f"asset:{rel(f)}", {"path": rel(f), "project": "unassigned",
                                                               "group": " / ".join(parts[:-1])}, refs, rel(f), t))
            continue
        author = "anarbachoo" if "ната" in parts else "unknown"
        rid = f"ref:unknown:{author}:{slug(Path(parts[-1]).stem, 40)}"
        refs_list = ["style:kak-nata"] if author == "anarbachoo" else []
        out.append(ev("reference.added", rid, {"url": None, "platform": "unknown", "author": author, "path": rel(f),
                                               "group": " / ".join(parts[:-1])}, refs, rel(f), t, refs=refs_list or None))
    return out


def imp_research() -> list[dict]:
    out = []
    for f in sorted((KNOWLEDGE / "research").glob("*.md")):
        if f.name == "README.md":
            continue
        first = f.read_text().splitlines()[0].lstrip("# ").strip() if f.stat().st_size else f.stem
        out.append(ev("research.recorded", "ws:own", {"doc": rel(f), "topic": first}, f, "doc", find_date(f.name, git_time(f))))
    return out


def imp_media_analyses() -> list[dict]:
    out = []
    for mb in sorted(PROJECTS.glob("*/moodboard/*/moodboard.json")):
        d = json.loads(mb.read_text())
        rid = f"ref:unknown:unknown:{slug(mb.parent.name)}"
        out.append(ev("reference.added", rid, {"url": None, "platform": "unknown", "author": "unknown",
                                               "path": d.get("video", rel(mb.parent))}, mb, "ref", git_time(mb)))
        out.append(ev("analysis.done", rid, {"kind": "moodboard", "data_path": rel(mb), "shots": d["shots"],
                                             "avg_shot": d.get("avg_shot"), "palette": d.get("palette"),
                                             "sheet": _image(mb.parent / "sheet.jpg", f"sheets/{slug(mb.parent.name)}.jpg"),
                                             "palette_image": _image(mb.parent / "palette.png", f"palettes/{slug(mb.parent.name)}.png")},
                      mb, "moodboard", git_time(mb)))
        bounds = [0.0, *d["cuts"], d["duration"]]
        for n in range(1, len(bounds)):
            key = _image(mb.parent / "frames" / f"shot{n:03d}.jpg", f"keyframes/{slug(mb.parent.name)}/shot{n:03d}.jpg")
            if key:
                out.append(ev("shot.detected", f"shot:{rid}#{n}", {"from": bounds[n - 1], "to": bounds[n], "keyframe": key},
                              mb, f"shot{n}", git_time(mb), refs=[rid]))
    for fj in sorted(PROJECTS.glob("*/footage/footage.json")):
        d = json.loads(fj.read_text())
        proj = fj.parent.parent.name
        sheets = [x for sh in sorted(fj.parent.glob("sheet-*.jpg")) if (x := _image(sh, f"sheets/footage-{proj}/{sh.name}"))]
        out.append(ev("footage.analyzed", f"project:{proj}",
                      {"path": d["src"], "clips": len(d["clips"]), "report": rel(fj.parent / "FOOTAGE.md"), "sheets": sheets},
                      fj, "footage", git_time(fj)))
    return out


def _image(src: Path, dst_rel: str, max_side: int = 512) -> str | None:
    """Скопировать картинку в base/images (длинная сторона ≤ max_side). Возвращает путь от base/ или None, если нет файла.
    Уже скопированное не перезаписывается (база только пополняется)."""
    if not src.exists():
        return None
    dst = IMAGES_DIR / dst_rel
    if not dst.exists():
        from PIL import Image
        dst.parent.mkdir(parents=True, exist_ok=True)
        with Image.open(src) as im:
            im.thumbnail((max_side, max_side))
            im.save(dst, quality=85) if dst.suffix.lower() in (".jpg", ".jpeg") else im.save(dst)
    return f"images/{dst_rel}"


def imp_credits() -> list[dict]:
    src = KNOWLEDGE / "credits.md"
    out = []
    for n, line in enumerate(src.read_text().splitlines()):
        m = re.match(r"^- \*\*(.+?)\*\*\s*(?:\(`([^`]+)`\))?:?\s*(.+)$", line)
        if m:
            out.append(ev("asset.added", f"asset:{m.group(2) or slug(m.group(1))}",
                          {"name": clean(m.group(1)), "path": m.group(2) or "", "license": clean(m.group(3))}, src, f"l{n}", git_time(src)))
    return out


def imp_memory() -> list[dict]:
    mem = Path.home() / ".claude" / "projects" / "-Users-darabakaneva-content-factory" / "memory"
    out = []
    for f in sorted(mem.glob("*.md")):
        if f.name == "MEMORY.md":
            continue
        text = f.read_text()
        fm = re.search(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
        body = (fm.group(2) if fm else text).strip()
        mtype = re.search(r"type:\s*(\w+)", fm.group(1)).group(1) if fm and re.search(r"type:\s*(\w+)", fm.group(1)) else "project"
        desc = re.search(r"description:\s*(.+)", fm.group(1)).group(1).strip() if fm and "description:" in fm.group(1) else f.stem
        t = datetime.fromtimestamp(f.stat().st_mtime, TZ).isoformat(timespec="seconds")
        main = " ".join(body.split("**Why:**")[0].split())[:1500]
        if mtype == "feedback":
            e = E.build("feedback.said", "ws:own", {"quote": main, "kind": "rule", "topic": desc, "paraphrase": True},
                        actor="import:memory", time=find_date(body, t), source=f"memory/{f.name}", seed=f"memory/{f.name}")
        else:
            e = E.build("decision.recorded", "ws:own", {"quote": main, "topic": desc, "memory_type": mtype, "paraphrase": True},
                        actor="import:memory", time=find_date(body, t), source=f"memory/{f.name}", seed=f"memory/{f.name}")
        out.append(e)
    return out


SOURCES: dict[str, Callable[[], list[dict]]] = {
    "pitfalls": imp_pitfalls, "catalog": imp_catalog, "checklist": imp_checklist, "styles": imp_styles,
    "projects": imp_projects, "changelog": imp_changelog, "passports": imp_passports, "refs": imp_refs,
    "research": imp_research, "analyses": imp_media_analyses, "credits": imp_credits, "memory": imp_memory,
}


def stage(name: str) -> tuple[Path, dict[str, int], list[str]]:
    """Собрать события источника в отстойник. Возвращает (файл, счёт по типам, ошибки схемы)."""
    events = SOURCES[name]()
    errors = []
    for e in events:
        try:
            E.check(e)
        except E.EventError as x:
            errors.append(f"{e['id']}: {x}")
    STAGING_DIR.mkdir(parents=True, exist_ok=True)
    out = STAGING_DIR / f"{name}.jsonl"
    out.write_text("".join(json.dumps(e, ensure_ascii=False, separators=(",", ":")) + "\n" for e in events))
    counts: dict[str, int] = {}
    for e in events:
        counts[e["type"]] = counts.get(e["type"], 0) + 1
    return out, counts, errors


def commit(name: str) -> tuple[int, int]:
    """Перенести отстойник источника в журнал: (записано, уже было). Номера rule:new/error:new выдаются по порядку;
    rule.approved из импорта получает номер правила из своего rule.proposed."""
    f = STAGING_DIR / f"{name}.jsonl"
    written = skipped = 0
    existing = {e["id"]: e["subject"] for e, _, _ in E.iter_events()}
    proposed_subject: dict[str, str] = {}
    for line in f.read_text().splitlines():
        e = json.loads(line)
        if e["type"] == "rule.approved" and e["data"].get("rule") == "<по proposed>":
            rule = proposed_subject.get(e["refs"][0])
            if not rule:
                skipped += 1
                continue
            e["subject"] = rule
            e["data"]["rule"] = rule
        if e["id"] in existing:
            skipped += 1
            e["subject"] = existing[e["id"]]
        else:
            E.append(e)
            written += 1
            existing[e["id"]] = e["subject"]
        if e["type"] == "rule.proposed":
            proposed_subject[e["id"]] = e["subject"]
    return written, skipped
