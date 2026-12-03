"""Студия сама: автореестр черновиков, очередь «Тебе», «застряло» (studio-autonomy-v0.1, шаги 1, 2, 4, 6).

Ничего не пишет в схему Базы заново: «Тебе» считается из событий (черновик без просмотра, вопрос без ответа, заказ без движения)
и из отметок просмотра в .cache/user_seen.json. Автореестр помнит увиденные файлы в .cache/drafts_seen.json.
"""
from __future__ import annotations

import json
import logging
import re
import time
from datetime import datetime, timedelta
from pathlib import Path
from urllib.parse import quote
from typing import Any

from . import events as E, work as W
from .storage import atomic_text, serialized
from .paths import CACHE, ENGINE, KNOWLEDGE, PROJECTS, RENDERS

SEEN = CACHE / "user_seen.json"
FILES = CACHE / "drafts_seen.json"
WATCH = [RENDERS / "ЧЕРНОВИКИ", RENDERS / "готовые"]
STUCK_H = 2
FRESH_DAYS = 3
_TAIL = re.compile(r"(-?(черновик|draft|круг|v|ч)?-?\d*)+$")


def judged_ok(vid: str, version: str, version_time: str = "") -> bool:
    """12.11 её правка: только прошедший судей черновик идёт в «Мне» (итог ≥ 85 или «пользователю»).
    Вынесено из for_you() — 25.11, чтобы me_tasks() в api.py тоже мог фильтровать черновики."""
    a = [x["data"] for x in E.find("analysis.done", vid) if x["data"].get("kind") == "critic" and x["data"].get("version") == version]
    if a and str(a[-1].get("verdict", "")).startswith("на правки"):
        return False
    made = E.find("video.created", vid)
    rf = KNOWLEDGE / "recipes" / f"{str((made[-1]['data'].get('style') if made else '') or '').removeprefix('style:')}.json"
    if a and rf.is_file() and json.loads(rf.read_text(encoding="utf-8")).get("critic") and version_time >= "2026-11-14T16" and a[-1].get("taste") is None:
        return False
    return bool(a) and ((a[-1].get("total") or (a[-1].get("checker") if version_time >= "2026-11-13T22" else 0) or 0) >= 85 or str(a[-1].get("verdict", "")).startswith("пользователю"))


def _load(p: Path) -> dict[str, Any]:
    try:
        return json.loads(p.read_text())
    except (FileNotFoundError, ValueError):
        return {}


def _save(p: Path, d: dict[str, Any]) -> None:
    CACHE.mkdir(parents=True, exist_ok=True)
    atomic_text(p, json.dumps(d, ensure_ascii=False, indent=1))


def _base(stem: str) -> str:
    """Имя без хвоста версии: blog-15k-5-черновик → blog-15k."""
    s = stem.lower()
    for _ in range(3):
        s = re.sub(r"[-_ ](черновик|draft|v\d+|\d+|круг\d*)$", "", s)
    return s


def _known() -> dict[str, str]:
    """Основа имени файла → ролик, по уже занесённым версиям."""
    out: dict[str, str] = {}
    for e in E.find("video.version_rendered"):
        p = e["data"].get("path")
        if p:
            out[_base(Path(p).stem)] = e["subject"]
    return out


def _registered_paths() -> set[str]:
    return {e["data"].get("path") for e in E.find("video.version_rendered")}


@serialized(lambda *args, **kwargs: FILES)
def scan(register: bool = True) -> dict[str, list[str]]:
    """Шаг 1. Новые файлы в папках черновиков: узнанные заносятся как версия, неузнанные ждут её ответа («Тебе»).
    Первый запуск только запоминает то, что уже лежит, чтобы не завалить Студию старьём."""
    seen = _load(FILES)
    first = not seen
    seen.setdefault("files", {})
    seen.setdefault("unmatched", [])
    known, reg = _known(), _registered_paths()
    added, unknown = [], []
    for d in WATCH:
        if not d.is_dir():
            continue
        for f in sorted(d.glob("*.mp4")):
            key = str(f)
            if key in seen["files"]:
                continue
            seen["files"][key] = f.stat().st_mtime
            if first or key in reg:
                continue
            if time.time() - f.stat().st_mtime < 20:  # ещё дописывается рендером — вернёмся в следующий раз
                del seen["files"][key]
                continue
            vid = known.get(_base(f.stem))
            if vid and register:
                n = len(E.find("video.version_rendered", vid)) + 1
                E.emit("video.version_rendered", vid, {"version": f"авто-{n}", "path": key, "kind": "draft", "plan_path": "",
                                                        "note": "занесён сторожем папки черновиков"},
                       actor="claude", source="autopilot: сторож черновиков")
                added.append(f"{f.name} → {vid}")
            else:
                seen["unmatched"].append(key)
                unknown.append(f.name)
    _save(FILES, seen)
    return {"added": added, "unknown": unknown}


@serialized(lambda *args, **kwargs: FILES)
def resolve_unmatched(path: str, video_id: str) -> None:
    """Она ответила «куда отнести?»: файл заносится версией выбранного ролика."""
    seen = _load(FILES)
    seen["unmatched"] = [p for p in seen.get("unmatched", []) if p != path]
    _save(FILES, seen)
    n = len(E.find("video.version_rendered", video_id)) + 1
    E.emit("video.version_rendered", video_id, {"version": f"авто-{n}", "path": path, "kind": "draft", "plan_path": "",
                                                "note": "отнесён вручную из «Тебе»"}, actor="user", source="Студия: Тебе")


@serialized(lambda *args, **kwargs: SEEN)
def mark_seen(key: str) -> None:
    s = _load(SEEN)
    s[key] = E.now_iso()
    _save(SEEN, s)


def stuck() -> list[dict[str, Any]]:
    """Шаг 4. Заказы без движения дольше STUCK_H часов (не готовые и не упавшие)."""
    now = datetime.now().astimezone()
    out = []
    for r in W.requests():
        ups = r["updates"]
        stage = ups[-1]["data"]["stage"] if ups else "requested"
        if stage in ("done", "failed"):
            continue
        last = ups[-1]["time"] if ups else r["event"]["time"]
        if now - W._t(last) > timedelta(hours=STUCK_H):
            out.append({"id": r["event"]["id"], "subject": r["event"]["subject"], "stage": stage, "since": last,
                        "kind": r["event"]["data"]["kind"]})
    return out


def draft_url(vid: str) -> str | None:
    """Адрес последнего черновика ролика для плеера Студии (/files/renders/…), если файл на месте."""
    for e in reversed(E.find("video.version_rendered", vid)):
        f = Path(e["data"].get("path", ""))
        if f.is_absolute() and f.is_relative_to(RENDERS) and f.exists():
            return f"/files/renders/{f.relative_to(RENDERS)}"
    return None


def public_url(src: str) -> str | None:
    return f"/files/public/{src}" if src and (ENGINE / "public" / src).is_file() else None


def for_you() -> list[dict[str, Any]]:
    """Шаг 2. Очередь «Тебе»: что ждёт её самой."""
    seen, tasks = _load(SEEN), []
    cutoff = (datetime.now().astimezone() - timedelta(days=FRESH_DAYS)).isoformat(timespec="seconds")
    last: dict[str, dict] = {}
    for e in E.find("video.version_rendered"):
        last[e["subject"]] = e
    def name(vid: str) -> str:  # 11.11: без кодовых имён — название ролика из Базы
        made = E.find("video.created", vid)
        return (made[-1]["data"].get("title") if made else None) or vid.split("/")[-1]

    def her_last(vid: str, answers: bool = True) -> str:  # 11.11 вечер: её правка, ответ или оценка после — значит, она уже сделала своё, задачу не кидаем
        kinds = ("feedback.said", "question.answered", "decision.recorded", "work.requested") if answers else ("feedback.said", "decision.recorded")
        return max((x["time"] for x in E.find(kinds, vid)
                    if x["actor"] == "user"), default="")

    from . import notes as _N  # 18.11 её слова: «почему мне попадает то, что ещё не готово… только то, что реально могу посмотреть»
    open_notes = {n["subject"] for n in _N.pending()}  # есть её непогашенная правка — черновик не готов, ей не показываем
    for vid, e in last.items():
        if vid in open_notes:
            continue
        if e["time"] >= cutoff and e["time"] > seen.get(vid, "") and e["time"] > her_last(vid) and judged_ok(vid, e["data"].get("version", ""), e["time"]):  # 14.11: старые черновики без Критика не всплывают
            tasks.append({"kind": "watch", "key": vid, "video": name(vid), "title": f"черновик: {e['data'].get('version', '')}",
                          "link": f"/video/{quote(vid, safe='')}", "time": e["time"], "file": draft_url(vid)})
    for subj in {q["subject"] for q in E.find("question.asked")}:
        answered = {a["data"]["question"] for a in E.find("question.answered", subj)}
        for q in E.find("question.asked", subj):
            decided = max((x["time"] for x in E.find("decision.recorded", subj) if x["actor"] == "user" and x["data"].get("topic") != "вставка к фразе"), default="")
            if q["id"] not in answered and q["id"] not in seen and q["time"] >= cutoff and q["time"] > decided:  # 14.11 аудит: её правка к ролику прятала вопрос («в "Мне" нет никаких вопросов») — вопрос гасит только ответ или «Посмотрела»  # 11.11: «посмотрела» гасит и вопрос; 12.11: ответ на один вопрос не прячет соседние (её «ничего не происходит»)
                d = q["data"]  # 11.11 п. 36: конкретно — ролик, секунда, кадр из черновика, варианты кнопками
                tasks.append({"kind": "answer", "key": q["id"], "video": name(subj), "title": str(d.get("text", "")),
                              "link": f"/video/{quote(subj, safe='')}", "time": q["time"], "subject": subj,
                              "at": d.get("at"), "choices": d.get("choices", []), "file": draft_url(subj),
                              "options": [{"label": o.get("label", ""), "url": public_url(o.get("src", ""))} for o in d.get("options", [])]})
    # 14.11 аудит: план вставок без её ответов не был виден в «Мне» вовсе (у «Ленты» 8 вставок ждали, задач 0)
    for pf in (PROJECTS / "dadaria-reels/media/clip-inserts").glob("*/01/inserts.plan.json"):
        try:
            p = json.loads(pf.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        items, vid = p.get("items", []), p.get("video") or f"video:dadaria-reels/{pf.parent.parent.name}"
        wait = [i for i in items if not i.get("verdict")]
        t = datetime.fromtimestamp(pf.stat().st_mtime).astimezone().isoformat(timespec="seconds")
        key = f"inserts:{vid}"
        built = [e for e in E.find("video.version_rendered", vid) if e["time"] > t and "не согласован" not in e["data"].get("version", "")]
        if not wait or t < cutoff or seen.get(key, "") >= t or built:  # после плана уже собрана согласованная версия — спрашивать поздно
            continue
        nf = pf.parent / "norm.json"
        norm = json.loads(nf.read_text(encoding="utf-8")) if nf.is_file() else {}
        about = f" · ролик {norm['duration']:.0f} с, по образцу стиля нужно ~{norm['need']}, предложено {len(items)}" if norm.get("need") else ""
        tasks.append({"kind": "inserts", "key": key, "video": name(vid), "title": f"вставки ждут ответа: {len(wait)} из {len(items)}{about}",
                      "link": f"/video/{quote(vid, safe='')}", "time": t})
    # 13.11 её слова: «все что мне нужно смотреть лучше в "мне" кидать» — свежие нарезки (файл …-ЭТОТ.mp4) тоже сюда
    titles: dict[str, dict] = {}
    for tf in (KNOWLEDGE / "clips").glob("thesis-*.json"):
        try:
            titles[tf.stem[7:].lower()] = json.loads(tf.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            pass
    clip_cut = (datetime.now().astimezone() - timedelta(hours=12)).isoformat(timespec="seconds")
    for f in (RENDERS / "ЧЕРНОВИКИ" / "нарезка").glob("нарезка-*-ЭТОТ.mp4"):
        m = re.match(r"нарезка-(.+)-(\d\d)-ЭТОТ$", f.stem)
        if not m:
            continue
        t = datetime.fromtimestamp(f.stat().st_mtime).astimezone().isoformat(timespec="seconds")
        cid = f"clip:{m[1].lower()}-{m[2]}"
        ti = (titles.get(m[1].lower(), {}).get(str(int(m[2])), {}).get("titles") or [""])[0]
        if not ti or t < clip_cut or seen.get(cid, "") >= t or her_last(cid) >= t:  # только свежие (12 ч) и с названием — иначе «Мне» тонет в старых нарезках
            continue
        tasks.append({"kind": "watch", "key": cid, "video": f"Нарезка {int(m[2])}" + (f" · {ti}" if ti else ""), "title": "новая версия нарезки",
                      "link": "/clips", "time": t, "file": f"/files/renders/{f.relative_to(RENDERS)}"})
    # Уникализация: показать в «Мне» если есть новые отрендеренные варианты без отметки (23.11)
    try:
        uniq_f = KNOWLEDGE / "uniq.json"
        if False and uniq_f.is_file():  # 25.11 её решение: уникализации больше не выкладываем, в «Мне» не показывать
            uniq_data = json.loads(uniq_f.read_text())
            for vname, vrec in uniq_data.get("videos", {}).items():
                has_new = False
                for _vid, vdata in vrec.get("variants", {}).items():
                    path = Path(vdata.get("file", ""))
                    if path.is_file() and not vdata.get("mark"):
                        mtime = datetime.fromtimestamp(path.stat().st_mtime).astimezone().isoformat(timespec="seconds")
                        key = f"uniq:{vname}"
                        if seen.get(key, "") < mtime:
                            has_new = True
                            break
                if has_new:
                    tasks.append({"kind": "watch", "key": f"uniq:{vname}", "video": f"Уникализация: {vname}", "title": "3 версии готовы — выбери",
                                  "link": "/uniq", "time": mtime})
    except Exception:
        pass
    # «Куда отнести файл» ей больше не показываем (13.11: «я не знаю, куда отнести файл… я вообще не знаю, как он выглядит») — разносит Claude сам
    # «Застряло» не показываем ей: это заказы, которые ждёт Клод, от неё ничего не нужно (список: страница «Очередь» и tools/check.py)
    return sorted(tasks, key=lambda t: t["time"], reverse=True)


def seen_recent(limit: int = 8) -> list[dict[str, Any]]:
    """Что она уже отметила «посмотрела» (свёрнуто в «Мне»): ключ и время, свежие сверху."""
    s = _load(SEEN)
    out, asked = [], {q["id"]: q for q in E.find("question.asked")}
    for key, t in sorted(s.items(), key=lambda kv: kv[1], reverse=True)[:limit]:
        q = asked.get(key)
        subj = (q or {}).get("subject", key)
        made = E.find("video.created", subj)
        out.append({"key": key, "time": t, "video": (made[-1]["data"].get("title") if made else subj.split("/")[-1]),
                    "what": "вопрос" if q else "черновик"})
    return out


@serialized(lambda *args, **kwargs: SEEN)
def unseen(key: str) -> None:
    s = _load(SEEN)
    s.pop(key, None)
    _save(SEEN, s)


def integrity() -> list[str]:
    """Шаг 6. Предупреждения для check.py: рендер без записи в Базе, застрявшие заказы, правки без заказа."""
    out = []
    reg = _registered_paths()
    for d in WATCH:
        if d.is_dir():
            for f in d.glob("*.mp4"):
                if str(f) not in reg and time.time() - f.stat().st_mtime < FRESH_DAYS * 86400:
                    out.append(f"рендер без записи в Базе: {f.name}")
    for s in stuck():
        out.append(f"заказ без движения > {STUCK_H} ч: {s['subject']} ({s['stage']}, с {s['since'][:16]})")
    done: dict[str, str] = {}
    ordered: dict[str, str] = {}
    for r in W.requests():
        sj = r["event"]["subject"].removesuffix("-note").removesuffix("-all")
        ordered[sj] = max(ordered.get(sj, ""), r["event"]["time"])
        for u in r["updates"]:
            if u["data"]["stage"] == "done":
                done[sj] = max(done.get(sj, ""), u["time"])
    for n in E.find("clip.note"):
        if n["time"] > done.get(n["subject"], "") and n["time"] > ordered.get(n["subject"], ""):
            out.append(f"правка без заказа: {n['subject']} ({n['time'][:16]})")
    return out


def run_forever(period: float = 30.0) -> None:
    """Фон Студии: раз в period секунд просматривает папки черновиков."""
    while True:
        try:
            scan()
        except Exception:
            logging.getLogger(__name__).exception("Сторож Студии: ошибка обхода черновиков")
        time.sleep(period)
