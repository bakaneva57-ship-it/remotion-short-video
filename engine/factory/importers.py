"""Перенос старого знания из документов в Базу (карта: knowledge/architecture/import-map.md).

Каждый источник → список событий с постоянными id (seed = источник + ключ строки), поэтому повторный запуск не дублирует.
Сначала события пишутся в base/staging/<источник>.jsonl (отстойник), пользователь видит сводку, затем
`tools/factory base import --commit` переносит их в журнал. Документы остаются на месте.
"""
from __future__ import annotations

import json
import re
import subprocess
from collections import Counter
from collections.abc import Callable
from datetime import datetime
from functools import lru_cache
from pathlib import Path
from typing import Any

from . import events as E
from .analyze import footage_event, moodboard_events
from .paths import FACTORY, KNOWLEDGE, LIBRARY, PROJECTS, STAGING_DIR
from .util import rel, slug

TZ = datetime.now().astimezone().tzinfo
YEAR = 2026
STATUS = {"проверен": "proven", "проба": "trial", "не проверен": "untested", "отклонён": "rejected", "отклонен": "rejected",
          "частично": "trial", "разбор": "untested"}


# ---------- помощники ----------
@lru_cache(maxsize=None)
def git_time(p: Path) -> str:
    """Время ПОЯВЛЕНИЯ файла в git (первый коммит; не меняется при правках — иначе id импорта «плывут»),
    иначе время создания файла. Один вызов git на файл за процесс."""
    out = subprocess.run(["git", "-C", str(FACTORY), "log", "--follow", "--diff-filter=A", "--format=%cI", "--", rel(p)],
                         capture_output=True, text=True).stdout.strip().splitlines()
    return out[-1] if out else birth_iso(p)


def birth_iso(p: Path) -> str:
    st = Path(p).stat()
    return datetime.fromtimestamp(getattr(st, "st_birthtime", st.st_mtime)).astimezone().isoformat(timespec="seconds")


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
        out.append(ev("rule.approved", "rule:new", {"rule": "rule:new", "historical": True}, src, key + ":ok", t,
                      refs=[prop["id"]]))  # номер правила подставит events.append по ссылке на предложение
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
    # файлы, уже заведённые в Базе (например, tools/factory fetch), отсеет events.append по личности рефа (путь/ссылка)
    for f in sorted(refs.rglob("*")):
        if f.suffix.lower() not in (".mp4", ".mov", ".webm") or not f.is_file():
            continue
        parts = f.relative_to(refs).parts
        t = birth_iso(f)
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
        make = lambda t, s, data, key, refs=None, mb=mb: ev(t, s, data, mb, key, git_time(mb), refs=refs)  # noqa: E731
        out.append(make("reference.added", rid, {"url": None, "platform": "unknown", "author": "unknown",
                                                 "path": d.get("video", rel(mb.parent))}, "ref"))
        out += moodboard_events(mb.parent, rid, slug(mb.parent.name), make)
    for fj in sorted(PROJECTS.glob("*/footage/footage.json")):
        proj = fj.parent.parent.name
        make = lambda t, s, data, key, refs=None, fj=fj: ev(t, s, data, fj, key, git_time(fj), refs=refs)  # noqa: E731
        out.append(footage_event(fj.parent, proj, make, f"sheets/footage-{proj}"))
    return out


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
        head = fm.group(1) if fm else ""
        mtype = (m.group(1) if (m := re.search(r"type:\s*(\w+)", head)) else "project")
        desc = (m.group(1).strip() if (m := re.search(r"description:\s*(.+)", head)) else f.stem)
        main = " ".join(body.split("**Why:**")[0].split())[:1500]
        if mtype == "feedback":
            type_, data = "feedback.said", {"quote": main, "kind": "rule", "topic": desc, "paraphrase": True}
        else:
            type_, data = "decision.recorded", {"quote": main, "topic": desc, "memory_type": mtype, "paraphrase": True}
        out.append(E.build(type_, "ws:own", data, actor="import:memory", time=find_date(body, birth_iso(f)),
                           source=f"memory/{f.name}", seed=f"memory/{f.name}"))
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
    out.write_text("".join(E.dumps(e) for e in events))
    return out, dict(Counter(e["type"] for e in events)), errors


def commit(name: str) -> tuple[int, int]:
    """Перенести отстойник источника в журнал одной записью: (записано, пропущено как уже существующие).
    Номера правил/ошибок и связь «решение → предложение» выдаёт events.append_many."""
    staged = [json.loads(line) for line in (STAGING_DIR / f"{name}.jsonl").read_text().splitlines()]
    written, skipped = E.append_many(staged, skip_duplicates=True)
    return len(written), len(skipped)
