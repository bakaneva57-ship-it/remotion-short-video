"""Команды завода `factory` (Click). Список и правила: knowledge/architecture/cli-v1.md.

Общее: --json печатает отчёт {command, ok, outputs, events, seconds, warnings}; коды выхода 0 успех, 1 ошибка,
2 проверка не пройдена, 3 нужен «да» на трату. Удалений нет.
"""
from __future__ import annotations

import json
import sys
import time
from typing import Any

import click
from pathlib import Path

from . import events as ev_mod


class Report:
    """Отчёт команды: печатается текстом или JSON (--json)."""

    def __init__(self, command: str, as_json: bool):
        self.data: dict[str, Any] = {"command": command, "ok": True, "outputs": [], "events": [], "warnings": []}
        self.as_json = as_json
        self.t0 = time.monotonic()

    def say(self, text: str) -> None:
        if not self.as_json:
            click.echo(text)

    def fail(self, message: str, code: int = 1) -> None:
        """Вывести причину, записать её в отчёт и выйти с кодом code."""
        self.data["warnings"].append(message)
        self.say(message)
        self.done(code)

    def done(self, code: int = 0) -> None:
        self.data["seconds"] = round(time.monotonic() - self.t0, 2)
        self.data["ok"] = code == 0
        if self.as_json:
            click.echo(json.dumps(self.data, ensure_ascii=False, indent=1))
        sys.exit(code)


json_opt = click.option("--json", "as_json", is_flag=True, help="отчёт в JSON")


@click.group(help="Контент-завод: База и конвейер. Подробно: knowledge/architecture/cli-v1.md")
def main() -> None:
    pass


@main.group(help="База: журнал событий, индекс, поиск, правила")
def base() -> None:
    pass


@base.command("add", help="Записать событие(я) из JSON/JSONL-файла или stdin (-), с проверкой схемы")
@click.argument("src", type=click.File("r"))
@json_opt
def base_add(src, as_json: bool) -> None:
    rep = Report("base add", as_json)
    text = src.read().strip()
    items = [json.loads(text)] if text.startswith("{") and "\n{" not in text else [json.loads(x) for x in text.splitlines() if x.strip()]
    for item in items:
        try:
            ev_mod.append(item)
        except ev_mod.EventError as e:
            rep.fail(f"ОТКЛОНЕНО {item.get('id', '?')}: {e}")
        rep.data["events"].append(item["id"])
        rep.say(f"записано {item['id']} {item['type']} {item['subject']}")
    rep.done(0)


@base.command("rebuild", help="Пересобрать индекс (SQLite + поиск) из журнала с нуля")
@json_opt
def base_rebuild(as_json: bool) -> None:
    from . import index
    rep = Report("base rebuild", as_json)
    counts = index.rebuild()
    rep.data["counts"] = counts
    rep.say(f"индекс собран: {sum(counts.values())} событий")
    for t, n in sorted(counts.items()):
        rep.say(f"  {t}: {n}")
    rep.done(0)


@base.command("search", help="Поиск: по словам (по умолчанию), по смыслу (--meaning) или похожие кадры (--image кадр.jpg)")
@click.argument("query", required=False, default="")
@click.option("--type", "type_", help="только события этого типа, например rule.proposed (поиск по словам)")
@click.option("--meaning", is_flag=True, help="по смыслу (векторы USER-bge-m3)")
@click.option("--image", "image", type=click.Path(exists=True), help="похожие кадры на эту картинку (SigLIP2)")
@click.option("--limit", default=20, show_default=True)
@json_opt
def base_search(query: str, type_: str | None, meaning: bool, image: str | None, limit: int, as_json: bool) -> None:
    rep = Report("base search", as_json)
    if meaning or image:
        from . import embed
        embed.update()  # ничего не делает, если журнал не менялся
        hits = embed.search_image(image, limit) if image else embed.search_text(query, limit)
        line = lambda h: f"{h['score']:.2f}  {h['subject']:<44} {h['label'][:110]}"  # noqa: E731
    else:
        from . import index
        hits = index.search(query, limit=limit, type_=type_)
        line = lambda h: f"{h['time'][:10]}  {h['type']:<22} {h['subject']:<40} {h['snip']}"  # noqa: E731
    rep.data["hits"] = hits
    for h in hits:
        rep.say(line(h))
    rep.say(f"найдено: {len(hits)}")
    rep.done(0)


@base.command("embed", help="Досчитать векторы (текст и картинки) для поиска по смыслу; --download — скачать модели")
@click.option("--download", is_flag=True)
@json_opt
def base_embed(download: bool, as_json: bool) -> None:
    from . import embed
    rep = Report("base embed", as_json)
    if download:
        embed.download()
    done = embed.update(force=True)
    inf = embed.info()
    rep.data.update({"computed": done, "info": inf})
    rep.say(f"посчитано: текст {done['text']}, картинки {done['image']}; всего {inf['items']}")
    rep.done(0)


@base.command("stats", help="Сколько чего в базе")
@json_opt
def base_stats(as_json: bool) -> None:
    from . import index
    rep = Report("base stats", as_json)
    st = index.stats()
    rep.data["stats"] = st
    for k, v in st.items():
        rep.say(f"{k}: {v}")
    rep.done(0)


@base.command("rules", help="Правила: все или по статусу (--pending = ждут утверждения)")
@click.option("--pending", is_flag=True)
@click.option("--status", type=click.Choice(["proposed", "approved", "rejected"]))
@json_opt
def base_rules(pending: bool, status: str | None, as_json: bool) -> None:
    from . import index
    rep = Report("base rules", as_json)
    rows = index.rules("proposed" if pending else status)
    rep.data["rules"] = rows
    for r in rows:
        rep.say(f"{r['id']}  [{r['status']}]  {r['scope']}  {r['text']}")
    rep.say(f"всего: {len(rows)}")
    rep.done(0)


@base.command("rule", help="Решение пользователя по правилу: tools/factory base rule approve rule:0001")
@click.argument("decision", type=click.Choice(["approve", "reject"]))
@click.argument("rule_id")
@click.option("--reason", default="", help="почему (для reject обязательно)")
@click.option("--by", "actor", default="user", show_default=True, help="кто решил (user — решение пользователя)")
@json_opt
def base_rule(decision: str, rule_id: str, reason: str, actor: str, as_json: bool) -> None:
    from . import index
    rep = Report("base rule", as_json)
    found = [r for r in index.rules() if r["id"] == rule_id]
    if not found:
        rep.fail(f"нет правила {rule_id}")
    if found[0]["status"] != "proposed":
        rep.fail(f"{rule_id} уже {found[0]['status']}")
    if decision == "reject" and not reason:
        rep.fail("для отклонения нужна причина: --reason")
    data = {"rule": rule_id} if decision == "approve" else {"rule": rule_id, "reason": reason}
    e = ev_mod.emit(f"rule.{'approved' if decision == 'approve' else 'rejected'}", rule_id, data,
                    actor=actor, refs=[found[0]["proposed"]])
    index.rebuild()
    rep.data["events"].append(e["id"])
    rep.say(f"{rule_id}: {'утверждено' if decision == 'approve' else 'отклонено'} ({e['id']})")
    rep.done(0)


@base.command("import", help="Перенос старого знания: без --commit — в отстойник base/staging/ и сводка; с --commit — в журнал")
@click.argument("sources", nargs=-1)
@click.option("--commit", "do_commit", is_flag=True, help="перенести подготовленное из отстойника в журнал")
@json_opt
def base_import(sources: tuple[str, ...], do_commit: bool, as_json: bool) -> None:
    from . import importers, index
    rep = Report("base import", as_json)
    names = list(sources) or list(importers.SOURCES)
    unknown = [n for n in names if n not in importers.SOURCES]
    if unknown:
        rep.fail(f"нет таких источников: {unknown}; есть: {list(importers.SOURCES)}")
    summary: dict[str, Any] = {}
    bad = 0
    for n in names:
        if do_commit:
            w, s = importers.commit(n)
            summary[n] = {"written": w, "skipped": s}
            rep.say(f"{n:<10} записано {w}, уже было {s}")
        else:
            path, counts, errors = importers.stage(n)
            summary[n] = {"counts": counts, "errors": errors[:5], "file": str(path)}
            bad += len(errors)
            line = f"{n:<10} {sum(counts.values()):>4} событий  " + ", ".join(f"{t} {c}" for t, c in sorted(counts.items()))
            rep.say(line + (f"  ОШИБОК СХЕМЫ: {len(errors)}" if errors else ""))
            for e in errors[:3]:
                rep.say(f"    {e}")
    rep.data["summary"] = summary
    if do_commit:
        index.rebuild()
    rep.done(1 if bad else 0)


@main.command("fetch", help="Скачать ролик по ссылке и разложить по дверям: референс → library/refs/<площадка>/<автор>/…")
@click.argument("url")
@click.option("--as", "as_", type=click.Choice(["ref", "source"]), default="ref", show_default=True)
@click.option("--style", help="к какому стилю относится реф, например style:kak-nata")
@click.option("--project", help="проект для исходника (--as source)")
@click.option("--shelf", help="полка Студии (не стиль), куда положить реф: youtube")
@click.option("--cookies-from", help="взять вход из браузера (safari/chrome) для yt-dlp; без него Instagram идёт через Apify")
@click.option("--approve-spend", is_flag=True, help="«да» на платный шаг (Instagram через Apify ≈ $0,005 за ролик)")
@click.option("--dry-run", is_flag=True, help="только показать, куда ляжет")
@click.option("--analyze", "then_analyze", is_flag=True, help="сразу разобрать скачанный реф (как analyze ref)")
@json_opt
def fetch_cmd(url: str, as_: str, style: str | None, project: str | None, shelf: str | None, cookies_from: str | None,
              approve_spend: bool, dry_run: bool, then_analyze: bool, as_json: bool) -> None:
    from . import fetch as F
    rep = Report("fetch", as_json)
    try:
        res = F.fetch(url, as_=as_, style=style, project=project, shelf=shelf, cookies_from=cookies_from, dry_run=dry_run,
                      approve_spend=approve_spend)
    except F.SpendRequired as e:
        rep.fail(f"нужно «да» на трату: {e}", 3)
    except F.FetchError as e:
        rep.fail(f"не скачалось: {e}")
    rep.data.update(res)
    if res.get("event"):
        rep.data["events"].append(res["event"])
        rep.data["outputs"].append(res["path"])
    rep.say(f"{res['platform']} / {res['author']}: {res.get('title')} ({res.get('duration')} с)")
    rep.say(res.get("skipped") or ("пробный запуск: " if dry_run else "скачано: ") + res["folder"])
    if then_analyze and as_ == "ref" and not dry_run:  # разбор без трат; уже разобранный реф пропускается сам
        from . import analyze as A
        try:
            an = A.analyze_ref(res["subject"])
        except A.AnalyzeError as e:
            rep.fail(f"скачано, но разбор не удался: {e}")
        rep.data["analysis"] = an
        rep.data["events"] += an.get("events", [])
        rep.say("разбор: " + (an.get("skipped") or f"планов {an['shots']}, расшифровка: {an['transcript']}"))
    rep.done(0)


@main.group(help="Разбор: референсы, исходники")
def analyze() -> None:
    pass


@analyze.command("ref", help="Авторазбор рефа: мудборд, планы с кадрами, камера, расшифровка (рус.) → База")
@click.argument("ref")
@click.option("--lang", help="язык речи, если в описании ролика не указан (ru — расшифровка GigaAM)")
@click.option("--force", is_flag=True, help="разобрать заново: новые события исправляют прежние (в журнале остаётся всё)")
@json_opt
def analyze_ref_cmd(ref: str, lang: str | None, force: bool, as_json: bool) -> None:
    from . import analyze as A
    rep = Report("analyze ref", as_json)
    try:
        res = A.analyze_ref(ref, lang=lang, force=force)
    except A.AnalyzeError as e:
        rep.fail(f"разбор не удался: {e}")
    rep.data.update(res)
    rep.data["events"] = res.get("events", [])
    if res.get("skipped"):
        rep.say(f"{ref}: {res['skipped']}")
    else:
        rep.say(f"{ref}: планов {res['shots']}, средний {res['avg_shot']} с, камера {res['camera']}")
        rep.say(f"расшифровка: {res['transcript']}; событий: {len(res['events'])}; разбор: {res['folder']}")
        rep.say(f"читалка: {res.get('reading')}")
    rep.done(0)


@analyze.command("read", help="Читалка рефа: подписи, текст в кадре, лица, удары звука по времени → reading.json + База")
@click.argument("ref")
@click.option("--force", is_flag=True, help="прочитать заново: новое чтение исправляет прежнее")
@json_opt
def analyze_read_cmd(ref: str, force: bool, as_json: bool) -> None:
    from . import analyze as A
    rep = Report("analyze read", as_json)
    try:
        res = A.read_ref(ref, force=force)
    except A.AnalyzeError as e:
        rep.fail(f"чтение не удалось: {e}")
    rep.data.update(res)
    rep.say(f"{ref}: {res.get('skipped') or res['numbers']}")
    rep.done(0)


@analyze.command("creative", help="Креативный помощник: записать его разбор рефа (хук, сценарий, визуал, почему зашло, что взять) из JSON → База")
@click.argument("ref")
@click.argument("src", type=click.Path(exists=True, dir_okay=False))
@json_opt
def analyze_creative_cmd(ref: str, src: str, as_json: bool) -> None:
    """Разбор пишет агент .claude/agents/creative.md (Sonnet); команда только проверяет поля и пишет событие analysis.done kind creative."""
    import json as _j
    from . import events as E
    rep = Report("analyze creative", as_json)
    d = _j.loads(Path(src).read_text(encoding="utf-8"))
    need = ["hook", "script", "visual", "why", "take"]
    miss = [k for k in need if not d.get(k)]
    if miss:
        rep.fail(f"нет полей: {', '.join(miss)}")
    ev = E.emit("analysis.done", ref, {"kind": "creative", **{k: d[k] for k in [*need, "summary"] if k in d}},
                actor="claude", source="креативный помощник (агент creative, 13.11)")
    rep.data["event"] = ev["id"]
    rep.say(f"{ref}: креативный разбор записан ({ev['id']})")
    rep.done(0)


@main.command("critic", help="Проверяющий: балл 0–100 черновика по правилам завода и сверка со стилем рефа (critic-v0.1)")
@click.argument("video", type=click.Path(exists=True, dir_okay=False))
@click.option("--ref", "ref_id", help="реф-образец стиля (ref:…): с ним сверяются цифры подписей и появление")
@click.option("--account", default="dadaria", show_default=True, help="ник, которого НЕ должно быть в ролике (правило 6.11); пусто — не проверять")
@click.option("--draft", is_flag=True, help="черновик: громкость не оценивается (её выравнивает выпускной рендер)")
@click.option("--plan", "plan_path", type=click.Path(exists=True, dir_okay=False),
              help="план ролика (JSON): надписи и лица внутри вставок не считаются подписями и лицом героя")
@json_opt
@click.option("--for", "for_video", help="video:… или clip:… — судить по его единому списку правил (rules for)")
def critic_cmd(video: str, ref_id: str | None, account: str, draft: bool, plan_path: str | None, for_video: str | None,
               as_json: bool) -> None:
    from pathlib import Path as _P
    from . import critic as C
    rep = Report("critic", as_json)
    style_numbers, style_layers = _ref_numbers(ref_id) if ref_id else (None, None)
    if ref_id and style_numbers is None:
        rep.fail(f"у {ref_id} нет чтения: tools/factory analyze read {ref_id}")
    res = C.check(_P(video), style_numbers, style_layers, account, draft, json.loads(_P(plan_path).read_text()) if plan_path else None,
                  rules=_rules_for(for_video) if for_video else None, must=_style_must(None, for_video))
    out = _P(video).parent / "critic" / f"{_P(video).stem}.json"
    C.save(res, out)
    rep.data.update({"score": res["score"], "verdict": res["verdict"], "file": str(out)})
    rep.say(C.report(res))
    rep.done(0)


@main.command("critic-carousel", help="Карусель: техническая проверка и отдельная рецензия Критика перед показом")
@click.argument("folder", type=click.Path(exists=True, file_okay=False))
@json_opt
def critic_carousel_cmd(folder: str, as_json: bool) -> None:
    from pathlib import Path
    from . import carousel_critic as C
    result = C.save(Path(folder))
    click.echo(json.dumps(result, ensure_ascii=False, indent=2) if as_json else
               f"{result['verdict']}: техника {'пройдена' if result['technical']['passed'] else 'не пройдена'}, Критик {result['taste_score']}")
    if not result['allowed']:
        raise click.exceptions.Exit(1)


@main.command("critic-exam", help="Экзамен Проверяющего: доля её правок по форме, пойманных до неё (t-judge-exam, цель ≥ 70 %)")
@json_opt
def critic_exam_cmd(as_json: bool) -> None:
    from . import critic as C, events as E
    rep = Report("critic-exam", as_json)
    res = C.exam(E.find(("video.version_rendered", "feedback.said")))
    for r in res["rows"]:
        mark = "✓" if r["caught"] else ("✗" if r["caught"] is False else "·")
        rep.say(f"{mark} {r['time']} {r['video'].split('/')[-1]:<16} {r['form']:<12} {r['why'] or ''} «{r['quote'][:60]}»")
    rep.say(f"поймано до неё: {res['caught']} из {res['judged']}" + (f" ({res['share']:.0%})" if res["share"] is not None else "")
            + f"; без отчёта той версии: {len(res['rows']) - res['judged']}")
    rep.data.update({k: v for k, v in res.items() if k != "rows"})
    rep.done(0)



@main.group("taste", help="Мозг вкуса: эталоны её да/нет (build) и совпадение Критика с ней (agree)")
def taste_grp() -> None:
    pass


@taste_grp.command("build", help="Собрать эталоны её оценок из Базы → knowledge/cd/etalons/")
@json_opt
def taste_build(as_json: bool) -> None:
    from . import taste as T
    r = T.build()
    click.echo(json.dumps(r, ensure_ascii=False, indent=2) if as_json else f"эталонов {r['total']}: {r['themes']} → {r['file']}")


@taste_grp.command("agree", help="Совпадение вердикта Критика каруселей с её правками (цель ≥ 80 %)")
@json_opt
def taste_agree(as_json: bool) -> None:
    from . import taste as T
    r = T.agree()
    s = f"{r['share']:.0%}" if r["share"] is not None else "нет данных"
    click.echo(json.dumps(r, ensure_ascii=False, indent=2) if as_json else
               f"совпало {r['match']} из {r['judged']} ({s}); без рецензии до правки {r['nodata']} → {r['file']}")


@main.command("retro", help="Собрать разбор «Работа над ошибками» за период")
@click.option("--days", type=click.IntRange(1), default=7, show_default=True, help="Число календарных дней")
@json_opt
def retro_cmd(days: int, as_json: bool) -> None:
    from . import retro

    result = retro.run(days)
    if as_json:
        click.echo(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        for index, gap in enumerate(result["top"], 1):
            click.echo(f"{index}. {gap}")
        click.echo(result["file"])


def _style_must(style_id: str | None, video_id: str | None = None) -> dict:
    """Состав стиля из рецепта (knowledge/recipes/<стиль>.json → must) — для проверок Проверяющего «по стилю» (14.11)."""
    from . import rules
    from .paths import KNOWLEDGE
    style_id = style_id or (rules.video_style(video_id) if video_id else None)
    f = KNOWLEDGE / "recipes" / f"{(style_id or '').removeprefix('style:')}.json"
    return json.loads(f.read_text(encoding="utf-8")).get("must") or {} if style_id and f.is_file() else {}


def _rules_for(video_id: str, style_id: str | None = None) -> list:
    """Единый список правил ролика — тот же, что печатает `rules for --video`."""
    from . import rules
    style_id = style_id or rules.video_style(video_id)
    fmt = "narezka" if video_id.startswith("clip:") else "svoi-razgovornyi"
    return rules.compile_for(fmt, style_id, video_id)


@main.group("rules", help="Правила слоями: загрузить в Базу (load), один список правил на ролик (for)")
def rules_grp() -> None:
    pass


@rules_grp.command("load", help="Записать правила из knowledge/rules/layers.json в Базу (повтор ничего не дублирует)")
@click.argument("file", type=click.Path(exists=True, dir_okay=False), default="knowledge/rules/layers.json")
@json_opt
def rules_load(file: str, as_json: bool) -> None:
    from pathlib import Path

    from . import rules
    rep = Report("rules load", as_json)
    added, skipped = rules.load(Path(file))
    rep.data.update(added=added, skipped=skipped)
    rep.say(f"добавлено: {added}, уже было: {skipped}")
    rep.done(0)


@rules_grp.command("for", help="Список правил для ролика: база + формат + стиль + ролик. Его читают монтажёр и судьи")
@click.option("--video", "video_id", help="video:<проект>/<ролик> или clip:… — стиль берётся из Базы")
@click.option("--style", "style_id", help="style:… (если ролика ещё нет или стиль другой)")
@click.option("--format", "fmt", help="svoi-razgovornyi | narezka | perechislenie | split; по умолчанию clip:… → narezka, иначе свой разговорный")
@json_opt
def rules_for(video_id: str | None, style_id: str | None, fmt: str | None, as_json: bool) -> None:
    from . import rules
    rep = Report("rules for", as_json)
    style_id = style_id or (rules.video_style(video_id) if video_id else None)
    fmt = fmt or ("narezka" if (video_id or "").startswith("clip:") else "svoi-razgovornyi")
    rows = rules.compile_for(fmt, style_id, video_id)
    rep.data.update(format=fmt, style=style_id, rules=rows)
    rep.say(rules.render(rows, f"Правила: формат {fmt}, стиль {style_id or 'не задан'}, ролик {video_id or 'не задан'}"))
    rep.say(f"всего: {len(rows)}")
    rep.done(0)


@main.group("video", help="Ролики в Студии: черновик → База + судьи (draft), вопрос Claude пользователю (ask)")
def video_grp() -> None:
    pass


@video_grp.command("draft", help="Черновик в Студию: ролик и версия в Базу, Проверяющий, оценка судей → «Мои ролики» стиля")
@click.argument("file", type=click.Path(exists=True, dir_okay=False))
@click.option("--video", "video_id", required=True, help="video:<проект>/<ролик>, как папка projects/<проект>/videos/<ролик>")
@click.option("--title", help="название (для нового ролика)")
@click.option("--style", "style_id", help="style:… — ролик покажется в «Моих роликах» этого стиля")
@click.option("--version", required=True, help="подпись версии, например «черновик 7»")
@click.option("--ref", "ref_id", help="реф стиля для сверки Проверяющим")
@click.option("--taste", type=int, help="балл Критика-вкус (агент critic), если уже есть")
@click.option("--rounds", type=int, default=1, show_default=True, help="сколько кругов судей прошло")
@click.option("--notes", default="", help="что осталось / главное из отчёта Критика, одной строкой")
@click.option("--no-check", is_flag=True, help="не запускать Проверяющего (балл возьмётся последний)")
@click.option("--plan", "plan_path", type=click.Path(exists=True, dir_okay=False), help="план ролика (JSON) — из него таймлайн в Студии")
@click.option("--work", "work_id", help="заказ из Студии; без него берётся открытый заказ ролика сам. «Готово» — когда погашены все её правки")
@click.option("--composition", help="композиция Remotion (Tenfold-Blog) — чтобы выборы пользователя пересобирались скриптом")
@click.option("--plan-script", help="скрипт плана от engine/remotion (scripts/plans/tenfold_blog.py)")
@json_opt
def video_draft_cmd(file: str, video_id: str, title: str | None, style_id: str | None, version: str, ref_id: str | None,
                    taste: int | None, rounds: int, notes: str, no_check: bool, plan_path: str | None, work_id: str | None,
                    composition: str | None, plan_script: str | None, as_json: bool) -> None:
    from pathlib import Path as _P
    rep = Report("video draft", as_json)
    path = str(_P(file).resolve())
    # Правило в коде (14.11: «я вообще не увидела, где ты это сделал… как ты эти стили повторил?»): черновик без стиля
    # и без строки «Как повторён стиль» в PASSPORT ролика в Студию не попадает.
    if not style_id:
        rep.fail("нужен --style style:… — без стиля черновик не принимается (правило 14.11)")
    from .paths import FACTORY as _F
    _pp = _F / "projects" / video_id.removeprefix("video:").split("/")[0] / "videos" / video_id.split("/", 1)[1] / "PASSPORT.md"
    if not _pp.is_file() or "как повторён стиль" not in _pp.read_text(encoding="utf-8").lower():
        rep.fail(f"в {_pp.relative_to(_F)} нет строки «Как повторён стиль: …» (что взято из рефа) — правило 14.11")
    if not ev_mod.find("video.created", video_id):
        if not title:
            rep.fail("новый ролик: нужен --title")
        project = "project:" + video_id.removeprefix("video:").split("/")[0]
        ev_mod.emit("video.created", video_id, {"title": title, "project": project, **({"style": style_id} if style_id else {})},
                    actor="claude", source="tools/factory video draft")
    plan_rel = ""
    if not plan_path:  # t-checker-plan-always (15.11): без плана Проверяющий судит надписи наклеек как подписи — ищем сам
        from .paths import FACTORY, PROJECTS
        name = video_id.split("/", 1)[-1]
        cand = PROJECTS / "dadaria-reels/media/clip-inserts" / name / "01/plan.json"
        prev_plan = next((e["data"].get("plan_path") for e in reversed(ev_mod.find("video.version_rendered", video_id)) if e["data"].get("plan_path")), "")
        for c in [cand, FACTORY / prev_plan if prev_plan else None]:
            if c and c.is_file() and c.stat().st_mtime <= _P(path).stat().st_mtime + 60:  # план не новее ролика — его план
                plan_path = str(c)
                rep.say(f"план ролика найден сам: {c}")
                break
    if plan_path:
        from .paths import FACTORY
        p = _P(plan_path).resolve()
        plan_rel = str(p.relative_to(FACTORY)) if p.is_relative_to(FACTORY) else str(p)
    prev = next(reversed(ev_mod.find("video.version_rendered", video_id)), None)  # чего не сказали — как у прошлой версии
    keep = {k: v for k, v in ((prev or {}).get("data") or {}).items() if k in ("composition", "plan_script", "ref")}
    extra = {**keep, **({"composition": composition} if composition else {}), **({"plan_script": plan_script} if plan_script else {}),
             **({"ref": ref_id} if ref_id else {})}
    ev_mod.emit("video.version_rendered", video_id, {"version": version, "path": path, "kind": "draft", "plan_path": plan_rel, "note": notes, **extra},
                actor="claude", source="tools/factory video draft")
    checker, res = None, {}
    if not no_check:
        from . import critic as C
        res = C.check(_P(path), *(_ref_numbers(ref_id) if ref_id else (None, None)), draft=True,
                      plan=json.loads(_P(plan_path).read_text()) if plan_path else None, rules=_rules_for(video_id, style_id),
                      must=_style_must(style_id, video_id))
        C.save(res, _P(path).parent / "critic" / f"{_P(path).stem}.json")
        checker = res["score"]
        rep.say(C.report(res))
    else:  # отчёт Проверяющего по этому же файлу (tools/factory critic), иначе последний балл ролика
        saved = _P(path).parent / "critic" / f"{_P(path).stem}.json"
        last = next((e for e in reversed(ev_mod.find("analysis.done", video_id)) if e["data"].get("kind") == "critic"), None)
        checker = json.loads(saved.read_text())["score"] if saved.exists() else last["data"].get("checker") if last else None
    total = round(0.6 * checker + 0.4 * taste, 1) if checker is not None and taste is not None else None
    verdict = ("пользователю" if total >= 85 else "на правки") if total is not None else "ждёт Критика-вкус"
    if total is None and checker is not None:  # 14.11 её решение: «давай пока критика уберем» — хватает Проверяющего ≥ 85
        verdict = "пользователю" if checker >= 85 else "на правки"
    if rounds >= 3 and total is not None and total < 85:
        verdict = "пользователю после 3 кругов (порог не взят)"
    broken = [b["rule"] for b in (res.get("broken") or [])] if not no_check else []
    if broken:  # 11.11: нарушен запрет из единого списка — «на правки» при любом балле
        verdict = f"на правки: нарушен запрет {', '.join(broken)}"
    ev_mod.emit("analysis.done", video_id, {"kind": "critic", "version": version, "checker": checker, "taste": taste, "total": total,
                                           "verdict": verdict, "rounds": rounds, "notes": notes}, actor="claude", source="tools/factory video draft")
    rep.data.update({"video": video_id, "checker": checker, "taste": taste, "total": total, "verdict": verdict})
    # 11.11 вечер (её: «вы не коннектитесь»): черновик всегда идёт через заказ ролика — открытый берётся сам;
    # заказ закрывается, только когда погашены все её правки (note resolve после проверки кадром), иначе ждёт сверки
    from . import notes as N, work as W
    order = work_id or (W.open_order(video_id) or {}).get("id")
    pend = [n for n in N.pending() if N._order_subject(n["subject"]) == video_id]
    head = f"{version}: Проверяющий {checker}, итог {total} → {verdict}"
    if order:
        if pend:
            W.update(order, "checker", note=f"{head}; сверить по кадрам правок: {len(pend)}", force=True)
        else:
            W.update(order, "done", note=head, force=True)
    for n in pend:
        rep.say(f"  правка ждёт сверки кадром → note resolve {n['id']}: {n['data'].get('quote', '')[:90]}")
    rep.data["pending_notes"] = [n["id"] for n in pend]
    rep.say(f"{video_id} {version}: Проверяющий {checker}, Критик {taste}, итог {total} → {verdict}. В Студии: стиль → «Мои ролики».")
    rep.done(0)


def _ref_numbers(ref_id: str) -> tuple[dict | None, dict | None]:
    """Цифры читалки и слоёв рефа для сверки (кэш слоёв — layers.json рядом с reading.json)."""
    from . import layers as LY
    from .paths import FACTORY
    ev = next((e for e in ev_mod.find("analysis.done", ref_id) if e["data"]["kind"] == "reading"), None)
    if not ev:
        return None, None
    rd = json.loads((FACTORY / ev["data"]["data_path"]).read_text())
    lay = (FACTORY / ev["data"]["data_path"]).with_name("layers.json")
    if not lay.exists():
        ref_video = next(e for e in ev_mod.find("reference.added", ref_id))["data"]["path"]
        caps = LY.captions(FACTORY / ref_video, rd)
        lay.write_text(json.dumps({"summary": LY.summary(caps, LY.windows(rd)), "captions": caps}, ensure_ascii=False))
    return rd["numbers"], json.loads(lay.read_text())["summary"]


@video_grp.command("rebuild", help="Пересобрать ролик по выборам пользователя без Claude: план → черновик → Проверяющий → новая версия")
@click.argument("video_id")
@click.option("--work", "work_id", help="заказ, ход которого показывать в Студии")
@json_opt
def video_rebuild_cmd(video_id: str, work_id: str | None, as_json: bool) -> None:
    import re
    import subprocess
    from pathlib import Path as _P
    from . import critic as C
    from . import work as W
    from .paths import ENGINE, FACTORY, RENDERS
    rep = Report("video rebuild", as_json)
    last = next((e["data"] for e in reversed(ev_mod.find("video.version_rendered", video_id))
                 if e["data"].get("composition") and e["data"].get("plan_script")), None)
    if not last:
        rep.fail("у ролика нет версии с композицией и скриптом плана — пересобрать может только Claude")
    stage = lambda st, note="", eta=None: work_id and W.update(work_id, st, eta, note, actor="script:factory video rebuild")  # noqa: E731
    try:
        n = int((re.findall(r"\d+", last["version"]) or ["0"])[-1]) + 1
        base = re.sub(r"(-\d+)?-черновик$", "", _P(last["path"]).stem)
        plan = FACTORY / last["plan_path"]
        dur = json.loads(plan.read_text()).get("duration", 60)
        stage("plan", "применяю выбор к плану")
        subprocess.run([sys.executable, last["plan_script"]], cwd=ENGINE, check=True, capture_output=True)
        stage("render", f"черновик {n}", round(4 + dur * 0.06, 1))
        subprocess.run(["zsh", "scripts/render_draft.sh", last["composition"], f"{base}-{n}"], cwd=ENGINE, check=True, capture_output=True)
        out = RENDERS / "ЧЕРНОВИКИ" / f"{base}-{n}-черновик.mp4"
        stage("checker", "Проверяющий", 3)
        res = C.check(out, *(_ref_numbers(last["ref"]) if last.get("ref") else (None, None)), draft=True,
                      plan=json.loads(plan.read_text()), rules=_rules_for(video_id), must=_style_must(None, video_id))
        C.save(res, out.parent / "critic" / f"{out.stem}.json")
    except subprocess.CalledProcessError as e:
        stage("failed", f"шаг упал: {(e.stderr or b'').decode(errors='replace')[-300:]}")
        rep.fail(f"пересборка не удалась: {e}")
    subprocess.run([str(FACTORY / "tools" / "factory"), "video", "draft", str(out), "--video", video_id, "--version", f"черновик {n}",
                    "--plan", str(plan), "--no-check", "--notes", "пересобрано скриптом по выбору в Студии",
                    *(["--work", work_id] if work_id else [])], check=True, capture_output=True)
    rep.say(f"{video_id}: черновик {n}, Проверяющий {res['score']}")
    rep.done(0)


@video_grp.command("ask", help="Вопрос Claude пользователю по ролику — появится под роликом в Студии, ответ придёт в Базу")
@click.argument("video_id")
@click.argument("text")
@click.option("--at", type=float, help="секунда в ролике, о которой вопрос: в Студии будет кнопка «▶ N с» (перемотка и кусок)")
@click.option("--options", "options_file", type=click.Path(exists=True, dir_okay=False),
              help="выбор вставки: JSON-список вариантов [{src (от public/), video?, from?, label, why}] — 2–3 штуки")
@click.option("--slot", type=int, help="номер вставки в плане, которую заменит выбранный вариант (тогда пересоберёт скрипт)")
@click.option("--choice", "choices", multiple=True, help="вариант ответа кнопкой в «Мне» (2–4 раза: --choice Убрать --choice Оставить)")
@json_opt
def video_ask_cmd(video_id: str, text: str, at: float | None, options_file: str | None, slot: int | None,
                  choices: tuple[str, ...], as_json: bool) -> None:
    rep = Report("video ask", as_json)
    if not ev_mod.find("video.created", video_id):
        rep.fail(f"нет ролика {video_id}")
    if len(text) > 140:  # её правило 11.11 (studio-ui п. 42): коротко, как пятилетнему; план — в паспорт, в вопрос — одно решение
        rep.fail(f"вопрос длинный ({len(text)} знаков > 140): одно место — один вопрос, без техники; подробности — в паспорт ролика")
    opts = json.loads(open(options_file, encoding="utf-8").read()) if options_file else None
    ev = ev_mod.emit("question.asked", video_id, {"text": text, **({"at": at} if at is not None else {}),
                                                  **({"kind": "insert", "options": opts} if opts else {}),
                                                  **({"slot": slot} if slot is not None else {}),
                                                  **({"choices": list(choices)} if choices else {})}, actor="claude",
                     source="tools/factory video ask")
    rep.data["event"] = ev["id"]
    rep.say(f"вопрос записан: {text}")
    rep.done(0)


@main.command("intake", help="Приёмка исходников: новые / уже в ролике / её копия / в облаке + раскладка новых по роликам (architecture/intake-v0.1.md)")
@click.argument("paths", nargs=-1)
@click.option("--photos", help="её «Фото» за даты: ГГГГ-ММ-ДД или ГГГГ-ММ-ДД..ГГГГ-ММ-ДД")
@click.option("--all", "show_all", is_flag=True, help="показать и использованные (по умолчанию — только сводка по ним)")
@json_opt
def intake_cmd(paths: tuple[str, ...], photos: str | None, show_all: bool, as_json: bool) -> None:
    from . import intake as I
    rep = Report("intake", as_json)
    if not paths and not photos:
        rep.fail("укажите папку/файлы или --photos ДАТА")
    res = I.run(list(paths), photos)
    items = res["items"]
    for it in items:
        if show_all or it["status"] == "новое" or it["cloud"]:
            when = it["when"].strftime("%d.%m %H:%M") if it["when"] else "—"
            dur = f"{it['dur']:.0f} с" if it["dur"] else "?"
            reel = f"→ ролик {it['reel']}" if it.get("reel") else ""
            rep.say(f"{it['file']:<28} {when}  {dur:>6}  {it['status']}{'  [только в облаке]' if it['cloud'] else ''}  {reel}")
    used = [it for it in items if it["status"] != "новое"]
    rep.say(f"\nвсего {len(items)}: новых {len(items) - len(used)}, уже в работе/копии {len(used)}; новых роликов {len(res['groups'])}")
    if used and not show_all:
        from collections import Counter
        for k, n in Counter(it["status"] for it in used).most_common(12):
            rep.say(f"  {n:>3} × {k}")
    rep.data["items"] = [{k: (v.isoformat() if hasattr(v, "isoformat") else v) for k, v in it.items()} for it in items]
    rep.done(0)


@main.command("footage", help="Разбор папки исходников (tools/footage.py) → projects/<проект>/footage/ + событие и листы в Базу")
@click.argument("src")
@click.option("--project", required=True, help="код проекта, например busan")
@json_opt
def footage_cmd(src: str, project: str, as_json: bool) -> None:
    from . import analyze as A
    rep = Report("footage", as_json)
    try:
        res = A.analyze_footage(src, project)
    except A.AnalyzeError as e:
        rep.fail(f"разбор не удался: {e}")
    rep.say(res["report"])
    rep.data["events"].append(res["event"])
    rep.data["outputs"] = [res["folder"], *res["sheets"]]
    rep.done(0)


@main.command("run", context_settings={"ignore_unknown_options": True, "allow_interspersed_args": False},
              help="Шаг конвейера (существующий скрипт): tools/factory run [--json] <шаг> [аргументы скрипта]. Флаги factory — ДО шага, всё после шага уходит скрипту. Список: --list")
@click.argument("step", required=False)
@click.argument("args", nargs=-1, type=click.UNPROCESSED)
@click.option("--list", "list_", is_flag=True, help="все шаги по группам")
@click.option("--approve-spend", is_flag=True, help="«да» на платный шаг")
@json_opt
def run_cmd(step: str | None, args: tuple[str, ...], list_: bool, approve_spend: bool, as_json: bool) -> None:
    from . import pipeline as P
    rep = Report("run", as_json)
    if list_ or not step:
        groups: dict[str, list[str]] = {}
        for name, st in P.STEPS.items():
            groups.setdefault(st.group, []).append(f"  {name:<18} {st.help}{'  [платно]' if st.paid else ''}")
        rep.data["steps"] = {n: {"group": st.group, "help": st.help, "paid": st.paid} for n, st in P.STEPS.items()}
        for g, lines in groups.items():
            rep.say(f"{g}:")
            for line in lines:
                rep.say(line)
        rep.done(0)
    try:
        res = P.run(step, list(args), approve_spend=approve_spend)
    except P.SpendRequired as e:
        rep.fail(str(e), 3)
    except P.StepError as e:
        rep.fail(str(e))
    rep.data.update(res)
    rep.say(res["stdout_tail"] or "")
    if res["code"]:
        rep.fail(f"шаг {step} завершился с кодом {res['code']}: {res['stderr_tail'][-500:]}")
    rep.say(f"готово за {res['seconds']} с ({res['job']})")
    rep.done(0)


@main.group(help="Очередь задач: шаги в фоне по одному (обработчик: jobs worker)")
def jobs() -> None:
    pass


@jobs.command("add", context_settings={"ignore_unknown_options": True, "allow_interspersed_args": False},
              help="Поставить шаг в очередь: tools/factory jobs add [--json] <шаг> [аргументы скрипта] (флаги factory — до шага)")
@click.argument("step")
@click.argument("args", nargs=-1, type=click.UNPROCESSED)
@click.option("--approve-spend", is_flag=True)
@json_opt
def jobs_add(step: str, args: tuple[str, ...], approve_spend: bool, as_json: bool) -> None:
    from . import pipeline as P
    from . import queue as Q
    rep = Report("jobs add", as_json)
    try:
        task_id = Q.add(step, [P._abs(a) for a in args], approve_spend)
    except P.SpendRequired as e:
        rep.fail(str(e), 3)
    except P.StepError as e:
        rep.fail(str(e))
    rep.data["task"] = task_id
    rep.say(f"в очереди: {step} ({task_id}); обработчик — tools/factory jobs worker")
    rep.done(0)


@jobs.command("list", help="Что ждёт в очереди и последние задачи из Базы")
@click.option("--last", default=10, show_default=True)
@json_opt
def jobs_list(last: int, as_json: bool) -> None:
    from . import queue as Q
    rep = Report("jobs list", as_json)
    wait = Q.waiting()
    done = [e for e in ev_mod.find(("job.started", "job.finished", "job.failed"))][-last:]
    rep.data.update({"waiting": wait, "recent": done})
    rep.say(f"ждут: {len(wait)}")
    for w in wait:
        rep.say(f"  {w['id'][:8]}  {w['step']} {' '.join(w['args'])}")
    rep.say("последние:")
    for e in done:
        d = e["data"]
        rep.say(f"  {e['time'][11:19]}  {e['type'][4:]:<9} {d['step']:<14} {d.get('seconds', '')}")
    rep.done(0)


@jobs.command("result", help="Результат задачи по id из jobs add")
@click.argument("task_id")
@json_opt
def jobs_result(task_id: str, as_json: bool) -> None:
    from . import queue as Q
    rep = Report("jobs result", as_json)
    res = Q.result(task_id)
    rep.data["result"] = res
    rep.say(json.dumps(res, ensure_ascii=False, indent=1) if res is not None else "ещё не готово (или такой задачи нет)")
    rep.done(1 if res is None or (isinstance(res, dict) and res.get("error")) else 0)


@jobs.command("worker", help="Обработчик очереди (одна задача за раз); держать запущенным")
def jobs_worker() -> None:
    from . import queue as Q
    if not Q.worker():
        click.echo("обработчик уже запущен (например, вместе со Студией) — второй не нужен")


@main.group("work", help="Заказы из Студии («Отдать в работу»): сторож, взять, этап, готово (studio-work-v0.1)")
def work_grp() -> None:
    pass


@work_grp.command("wait", help="Сторож для открытого чата: отмечается «Claude на связи», выходит, когда есть невзятый заказ")
@json_opt
def work_wait_cmd(as_json: bool) -> None:
    from . import work as W
    rep = Report("work wait", as_json)
    found = W.wait()
    rep.data["requests"] = [{"id": r["id"], "subject": r["subject"], **r["data"]} for r in found]
    for r in found:
        rep.say(f"новый заказ {r['id']}: {r['subject']} ({r['data']['kind']}, правок {len(r['data'].get('items', []))})")
    rep.done(0)


@work_grp.command("list", help="Заказы и их этапы")
@click.option("--all", "all_", is_flag=True, help="и готовые")
@json_opt
def work_list_cmd(all_: bool, as_json: bool) -> None:
    from . import work as W
    rep = Report("work list", as_json)
    for r in W.requests():
        last = r["updates"][-1]["data"]["stage"] if r["updates"] else "requested"
        if all_ or last not in ("done", "failed"):
            ev = r["event"]
            rep.say(f"{ev['id']}  {ev['time'][5:16]}  {ev['subject']}  {ev['data']['kind']}  → {last}")
    rep.done(0)


@work_grp.command("show", help="Заказ одним ответом: ролик, последняя версия и план, все правки и ответы с секундами")
@click.argument("request_id")
@json_opt
def work_show_cmd(request_id: str, as_json: bool) -> None:
    from . import work as W
    rep = Report("work show", as_json)
    try:
        b = W.brief(request_id)
    except ev_mod.EventError as e:
        rep.fail(str(e))
    rep.data.update(b)
    v = b["version"] or {}
    rep.say(f"{b['subject']} ({b['kind']}) {b['note']}\nпоследняя версия: {v.get('version')} {v.get('path')}\nплан: {v.get('plan_path') or '—'}")
    for it in b["items"]:
        where = f"[{it.get('at')}]" if it.get("at") is not None else "[весь]"
        tgt = f" → {it['target'].get('label')}" if it.get("target") else ""
        q = f" (на вопрос: {it['question']})" if it.get("question") else ""
        rep.say(f"- {it['kind']} {where}{tgt}: {it['text']}{q}")
    rep.done(0)


@work_grp.command("stage", help="Этап заказа (taken plan render checker critic done failed waiting) и к какому времени готово")
@click.argument("request_id")
@click.argument("stage")
@click.option("--eta-min", type=float, help="через сколько минут будет готово (весь заказ)")
@click.option("--note", default="", help="что сейчас делается — видно в Студии")
@json_opt
def work_stage_cmd(request_id: str, stage: str, eta_min: float | None, note: str, as_json: bool) -> None:
    from . import work as W
    rep = Report("work stage", as_json)
    try:
        ev = W.update(request_id, stage, eta_min, note)
    except ev_mod.EventError as e:
        rep.fail(str(e))
    rep.data["events"].append(ev["id"])
    rep.say(f"{ev['subject']}: {W.STAGES[stage]}" + (f", готово к {ev['data']['eta'][11:16]}" if ev["data"].get("eta") else ""))
    rep.done(0)


@main.group("note", help="Лента правок: что не сделано (pending), погасить правку (resolve) — notes-ribbon-v0.1")
def note_grp() -> None:
    pass


@note_grp.command("pending", help="Непогашенные правки её (нарезки и ролики); фильтр — кусок id, например p5ze89avv8w")
@click.argument("source", required=False, default="")
@json_opt
def note_pending_cmd(source: str, as_json: bool) -> None:
    from . import notes as N
    rep = Report("note pending", as_json)
    res = N._resolutions()
    items = N.pending(source)
    rep.data["notes"] = [{"id": n["id"], "subject": n["subject"], "time": n["time"],
                          "text": n["data"].get("text") or n["data"].get("quote"), **N.state(n, res)} for n in items]
    for d in rep.data["notes"]:
        rep.say(f"{d['id']}  {d['time'][5:16]}  {d['subject']}  [{d['status']}]  {d['text']}")
    rep.say(f"непогашенных правок: {len(items)}")
    rep.done(0)


@note_grp.command("news", help="ВСЕ её действия в Студии с прошлого просмотра (имена стилей, оценки, ответы, решения, траты) — читать в начале чата")
@click.option("--since", help="с какого времени (ISO, 2026-11-14T00:00); без него — с прошлого просмотра")
@click.option("--mark", is_flag=True, help="отметить просмотренным (следующий news начнёт отсюда)")
@json_opt
def note_news_cmd(since: str | None, mark: bool, as_json: bool) -> None:
    """Её изменения не доходили до Claude (разбор research/2026-11-14-её-изменения-не-доходят.md): лента pending видит 2 типа из 16."""
    from .paths import CACHE
    rep = Report("note news", as_json)
    seen_f = CACHE / "news_seen.txt"
    since = since or (seen_f.read_text().strip() if seen_f.is_file() else "")
    items = [e for e in ev_mod.iter_live() if e.get("actor") == "user" and e["time"] > since]
    def short(e: dict) -> str:
        d = e.get("data") or {}
        return str(d.get("text") or d.get("quote") or d.get("name") and f"{d.get('previous', '')} → {d['name']}" or d.get("verdict")
                   or d.get("answer") or d.get("mark") or d.get("stage") or d.get("title") or json.dumps(d, ensure_ascii=False))[:160]
    rep.data["since"], rep.data["events"] = since, [{"id": e["id"], "time": e["time"], "type": e["type"], "subject": e["subject"], "text": short(e)} for e in items]
    for d in rep.data["events"]:
        rep.say(f"{d['time'][5:16]}  {d['type']:<20} {d['subject']}  {d['text']}")
    rep.say(f"её действий с {since[:16] or 'начала'}: {len(items)}")
    if mark and items:
        seen_f.parent.mkdir(parents=True, exist_ok=True)
        seen_f.write_text(max(e["time"] for e in items))
    rep.done(0)


@main.group("style", help="Стили: текущие имена (её переименования в Студии), цвет")
def style_grp() -> None:
    pass


@style_grp.command("list", help="Стили с ТЕКУЩИМ именем (последний style.renamed) — им называть стиль, не старым")
@json_opt
def style_list_cmd(as_json: bool) -> None:
    rep = Report("style list", as_json)
    st: dict[str, dict] = {}
    for e in ev_mod.iter_live():
        if not e["type"].startswith("style."):
            continue
        s = st.setdefault(e["subject"], {"id": e["subject"], "name": "", "color": None, "created": e["time"]})
        d = e.get("data") or {}
        if e["type"] == "style.created":
            s["name"] = s["name"] or d.get("title") or d.get("name") or ""
        elif e["type"] == "style.renamed":
            s["name"] = d.get("name", s["name"])
        elif e["type"] == "style.colored":
            s["color"] = d.get("color")
    rep.data["styles"] = list(st.values())
    for s in st.values():
        rep.say(f"{s['id']:<34} {s['name']}" + (f"  {s['color']}" if s["color"] else ""))
    rep.done(0)


@note_grp.command("resolve", help="Погасить правку: applied «что сделано» или rejected «почему нет»; заказ закроется сам, если правок не осталось")
@click.argument("note_id")
@click.argument("status", type=click.Choice(["applied", "rejected"]))
@click.argument("what")
@click.option("--version", default="", help="в какой версии/файле сделано")
@click.option("--all-for", is_flag=True, help="NOTE_ID — это нарезка/ролик (clip:… / video:…): погасить все её правки")
@json_opt
def note_resolve_cmd(note_id: str, status: str, what: str, version: str, all_for: bool, as_json: bool) -> None:
    from . import notes as N
    rep = Report("note resolve", as_json)
    try:
        out = N.resolve_all(note_id, status, what, version) if all_for else N.resolve(note_id, status, what, version)
    except ev_mod.EventError as e:
        rep.fail(str(e))
    rep.data.update(out)
    rep.say(f"погашено: {', '.join(out.get('resolved', [note_id]))}; закрыто заказов: {len(out['closed'])}")
    rep.done(0)


@main.group("insta", help="Статистика своих Reels (официальный Instagram API, только чтение): check, pull, refresh")
def insta_grp() -> None:
    pass


def _insta(rep: Report, fn):  # общая обработка ошибок API
    from . import insta as I
    try:
        return fn(I)
    except I.InstaError as e:
        rep.fail(str(e))


@insta_grp.command("check", help="Проверить подключение: какой аккаунт, тип, сколько публикаций")
@json_opt
def insta_check_cmd(as_json: bool) -> None:
    rep = Report("insta check", as_json)
    m = _insta(rep, lambda I: I.me())
    rep.data["account"] = m
    rep.say(f"подключено: @{m.get('username')} ({m.get('account_type')}), публикаций {m.get('media_count')}")
    rep.done(0)


@insta_grp.command("pull", help="Цифры последних Reels → База (analysis.done kind insights)")
@click.option("--limit", default=30, show_default=True, help="сколько последних публикаций смотреть")
@json_opt
def insta_pull_cmd(limit: int, as_json: bool) -> None:
    rep = Report("insta pull", as_json)
    rows = _insta(rep, lambda I: I.pull(limit))
    rep.data["reels"] = rows
    for r in rows:
        rep.say(f"{(r.get('posted') or '')[:10]}  просмотры {r.get('views', '—')}  охват {r.get('reach', '—')}  "
                f"ср. время {r.get('ig_reels_avg_watch_time', '—')}  пролистали за 3 с {r.get('reels_skip_rate', '—')}  {r.get('permalink')}")
    rep.say(f"роликов: {len(rows)}")
    rep.done(0)


@insta_grp.command("refresh", help="Как продлить ключ (новым входом tools/insta_login.py)")
@json_opt
def insta_refresh_cmd(as_json: bool) -> None:
    rep = Report("insta refresh", as_json)
    rep.say(_insta(rep, lambda I: I.refresh()))
    rep.done(0)


@main.command("studio", help="Студия (интерфейс) на http://127.0.0.1:8765 — только на этом Mac")
@click.option("--port", default=8765, show_default=True)
def studio_cmd(port: int) -> None:
    from . import api
    if not api.DIST.exists():
        click.echo("интерфейс не собран: cd engine/studio && npm run build (API работает и без него)")
    import subprocess
    import sys
    # обработчик очереди рядом со Студией, чтобы кнопки выполнялись; если уже запущен — сам выйдет (замок)
    worker = subprocess.Popen([sys.executable, "-m", "factory", "jobs", "worker"])
    click.echo(f"Студия: http://127.0.0.1:{port} (обработчик очереди запущен)")
    try:
        api.serve(port)
    finally:
        worker.terminate()


@video_grp.command("marks", help="Её отметки роликов из Студии (лучший / хороший / нормальный / перемонтировать / не берём), последняя действует")
@click.option("--json", "as_json", is_flag=True, help="отчёт в JSON")
def video_marks_cmd(as_json: bool) -> None:
    names = {"best": "лучший", "good": "хороший", "ok": "нормальный", "redo": "перемонтировать", "meh": "стрёмно", "drop": "не берём"}
    last: dict[str, dict[str, Any]] = {}
    for e in ev_mod.find("decision.recorded"):
        if e["data"].get("kind") == "mark":
            last[e["subject"]] = e
    if as_json:
        click.echo(json.dumps({k: {"mark": v["data"]["mark"], "time": v["time"]} for k, v in last.items()}, ensure_ascii=False, indent=1))
        return
    for subj, e in sorted(last.items(), key=lambda kv: kv[1]["data"]["mark"]):
        click.echo(f"{names.get(e['data']['mark'], e['data']['mark']):16} {subj}  ({e['time'][5:16]})")
    click.echo(f"отметок: {len(last)}")


@video_grp.command("flow", help="Метрики потока (t-flow-metrics, research/2026-11-15-как-строятся-студии.md): часы до первого черновика и до её «нормальный+», черновики, её правки; норма ≤48 ч и 2 круга")
@click.option("--json", "as_json", is_flag=True, help="отчёт в JSON")
def video_flow_cmd(as_json: bool) -> None:
    from datetime import datetime
    hrs = lambda a, b: round((datetime.fromisoformat(b) - datetime.fromisoformat(a)).total_seconds() / 3600, 1)  # noqa: E731
    rows: dict[str, dict[str, Any]] = {}
    for e in ev_mod.find("video.created"):
        rows[e["subject"]] = {"start": e["time"], "drafts": 0, "first_draft": None, "ok": None, "fixes": 0}
    for e in ev_mod.find("video.version_rendered"):
        r = rows.setdefault(e["subject"], {"start": e["time"], "drafts": 0, "first_draft": None, "ok": None, "fixes": 0})
        if e["data"].get("kind") == "draft":
            r["drafts"] += 1
            r["first_draft"] = r["first_draft"] or e["time"]
    for e in ev_mod.find(("feedback.said", "clip.note")):
        if e["subject"] in rows:
            rows[e["subject"]]["fixes"] += 1
    for e in ev_mod.find("decision.recorded"):
        d = e["data"]
        if d.get("kind") == "mark" and e["subject"] in rows and d.get("mark") in ("best", "good", "ok") and not rows[e["subject"]]["ok"]:
            rows[e["subject"]]["ok"] = e["time"]
    out = []
    for subj, r in rows.items():
        if not r["drafts"]:
            continue
        to_ok = hrs(r["start"], r["ok"]) if r["ok"] else None
        over = [w for w, bad in (("дольше 48 ч", to_ok is not None and to_ok > 48), ("больше 2 кругов", r["drafts"] > 3)) if bad]
        out.append({"video": subj, "to_draft_h": hrs(r["start"], r["first_draft"]), "to_ok_h": to_ok, "drafts": r["drafts"],
                    "fixes": r["fixes"], "over": over})
    out.sort(key=lambda x: (x["to_ok_h"] is None, -(x["to_ok_h"] or 0)))
    if as_json:
        click.echo(json.dumps(out, ensure_ascii=False, indent=1))
        return
    click.echo(f"{'ролик':44} {'до черн.':>8} {'до «ок»':>8} {'черн.':>5} {'правки':>6}  норма")
    for x in out:
        ok = f"{x['to_ok_h']} ч" if x["to_ok_h"] is not None else "—"
        click.echo(f"{x['video'].removeprefix('video:'):44} {x['to_draft_h']:>6} ч {ok:>8} {x['drafts']:>5} {x['fixes']:>6}  {', '.join(x['over']) or 'в норме'}")
    done = [x for x in out if x["to_ok_h"] is not None]
    if done:
        med = sorted(x["to_ok_h"] for x in done)[len(done) // 2]
        click.echo(f"принято ею: {len(done)} из {len(out)}; медиана до «нормальный+» {med} ч; "
                   f"в норме (≤48 ч, ≤2 круга): {sum(not x['over'] for x in done)}")


@main.command("clicks", help="Её нажатия в Студии без исполнителя и ещё не отработанные (knowledge/architecture/clicks-v0.1.md): перемонтировать, шрифт, своя вставка, нарезка «брать»")
@click.option("--days", default=7, help="за сколько дней")
@click.option("--json", "as_json", is_flag=True, help="отчёт в JSON")
def clicks_cmd(days: int, as_json: bool) -> None:
    from datetime import datetime, timedelta
    since = (datetime.now().astimezone() - timedelta(days=days)).isoformat(timespec="seconds")
    built: dict[str, str] = {}
    for e in ev_mod.find("video.version_rendered"):
        built[e["subject"]] = max(built.get(e["subject"], ""), e["time"])
    last: dict[tuple, dict] = {}
    for e in ev_mod.iter_live():
        if e.get("actor") != "user" or e["time"] < since:
            continue
        d, t = e.get("data") or {}, e["type"]
        what = None
        if t == "decision.recorded" and d.get("kind") == "mark" and d.get("mark") == "redo":
            what = "перемонтировать ролик"
        elif t == "decision.recorded" and d.get("kind") == "font":
            what = f"шрифт ролика: {d.get('quote', '')}"
        elif t == "decision.recorded" and d.get("kind") == "insert_pick" and d.get("verdict") == "own":
            what = f"своя вставка: {d.get('text') or d.get('quote', '')}"
        elif t == "clip.decision" and d.get("verdict") == "take":
            what = "нарезку брать — собрать"
        elif t == "clip.mark" and d.get("mark") in ("redo", "bad"):
            what = f"нарезка: {d.get('mark')}"
        key = (e["subject"], t, d.get("kind"), d.get("item") or "")
        if t == "decision.recorded" and d.get("kind") == "mark" or t in ("clip.decision", "clip.mark"):
            last.pop(key, None)  # последнее её решение действует: «брать» снято «пропустить», «перемонтировать» — новой оценкой
        if t == "clip.mark" and d.get("mark") == "ready" or t == "clip.stage" and d.get("stage") == "build" and d.get("done"):
            built[e["subject"]] = max(built.get(e["subject"], ""), e["time"])  # нарезка собрана/принята
        if what:
            last[key] = {"time": e["time"], "subject": e["subject"], "what": what, "id": e["id"]}
    from .paths import RENDERS
    out = RENDERS / "ЧЕРНОВИКИ/нарезка"
    for x in last.values():  # нарезки не пишут video.version_rendered — смотрим файл сборки clip:<источник>-NN
        if x["subject"].startswith("clip:"):
            src, nn = x["subject"][5:].rsplit("-", 1)
            fs = [f for f in [out / f"нарезка-{nn}-ЭТОТ.mp4", out / f"нарезка-{src}-{nn}-ЭТОТ.mp4"] if f.is_file()]
            if fs:
                built[x["subject"]] = datetime.fromtimestamp(max(f.stat().st_mtime for f in fs)).astimezone().isoformat(timespec="seconds")
    todo = [x for x in last.values() if built.get(x["subject"], "") < x["time"]]
    if as_json:
        click.echo(json.dumps(todo, ensure_ascii=False, indent=1))
        return
    for x in sorted(todo, key=lambda x: x["time"]):
        click.echo(f"{x['time'][5:16]}  {x['subject']}  {x['what'][:120]}")
    click.echo(f"неотработанных нажатий: {len(todo)}")


@video_grp.command("finals", help="Чистовик сам после её оценки «лучший/хороший/нормальный» (t-final-button): находит ролики без свежего чистовика и собирает его")
@click.option("--loop", is_flag=True, help="сторож: проверять каждые 60 с")
@click.option("--dry", is_flag=True, help="только показать, что собрал бы")
def video_finals_cmd(loop: bool, dry: bool) -> None:
    import subprocess
    import time as _t
    home = Path(__file__).resolve().parents[2]
    clips = home / "projects/dadaria-reels/media/clip-inserts"
    py = home / "engine/remotion/.venv/bin/python"
    failed: set[str] = set()
    while True:
        last: dict[str, dict[str, Any]] = {}
        for e in ev_mod.find("decision.recorded"):
            if e["data"].get("kind") == "mark":
                last[e["subject"]] = e
        for vid, e in last.items():
            if e["data"]["mark"] not in ("best", "good", "ok") or vid in failed or not vid.startswith("video:dadaria-reels/"):
                continue
            name = vid.split("/", 1)[1]
            props = clips / name / "01/props.json"
            drafts = [x["time"] for x in ev_mod.find("video.version_rendered", vid) if x["data"].get("kind") != "final"]
            finals = [x["time"] for x in ev_mod.find("video.version_rendered", vid) if x["data"].get("kind") == "final"
                      and Path(x["data"]["path"]).expanduser().is_file()]
            if not props.is_file() or (finals and max(finals) >= max(drafts or [""])):
                continue  # чистовик уже свежее последнего черновика или ролик собран не через Etot-Clip
            click.echo(f"чистовик: {vid} (отметка {e['data']['mark']})")
            if dry:
                continue
            r = subprocess.run([str(py), str(home / "tools/final_render.py"), name, "1", "--video", vid, "--name", name], cwd=home)
            if r.returncode:
                failed.add(vid)
                click.echo(f"  не собрался (код {r.returncode}) — повторять не буду до перезапуска сторожа")
        if not loop:
            return
        _t.sleep(60)

if __name__ == "__main__":
    main()
