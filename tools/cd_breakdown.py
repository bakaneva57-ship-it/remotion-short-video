"""Мозги креативного директора, шаг 3–4: субтитры роликов ниши → разбор залётов против обычных по каждому автору (Sonnet) → общий свод.

Вход: knowledge/cd/library.json (ролики с просмотрами и кратностью к медиане автора), library/cd-subs/<id>.*.vtt (yt-dlp).
Выход: knowledge/cd/breakdowns/<автор>.md и knowledge/cd/patterns.md (что отличает залёты в её нише).
Запуск: python3 tools/cd_breakdown.py [--only @автор] [--synth-only] [--no-synth]. Повторный запуск пропускает готовые разборы.
"""
import argparse
import json
import re
import subprocess
from pathlib import Path

HOME = Path(__file__).resolve().parents[1]
LIB = HOME / "knowledge/cd/library.json"
SUBS = HOME / "library/cd-subs"
OUT = HOME / "knowledge/cd/breakdowns"


def vid_id(url: str) -> str:
    m = re.search(r"(?:shorts/|v=|video/)([\w-]+)", url)
    return m.group(1) if m else url.rsplit("/", 1)[-1]


def transcript(vid: str) -> str:
    files = sorted(SUBS.glob(f"{vid}.*.vtt"), key=lambda p: (".ru" not in p.name, len(p.name)))
    if not files:
        return ""
    lines, last = [], ""
    for ln in files[0].read_text(errors="ignore").splitlines():
        ln = re.sub(r"<[^>]+>", "", ln).strip()
        if not ln or "-->" in ln or ln.startswith(("WEBVTT", "Kind:", "Language:")) or ln == last:
            continue
        lines.append(ln)
        last = ln
    return " ".join(lines)[:2500]


def ask(prompt: str) -> str:
    r = subprocess.run(["claude", "-p", "--model", "sonnet", "--strict-mcp-config"], input=prompt, capture_output=True, text=True, timeout=600, cwd=str(HOME))
    return r.stdout.strip()


PROMPT = """Ты разбираешь ролики автора {author} ({platform}) для креативного директора блогера Даши (ниша: ИИ, вайбкодинг, контент, жизнь в Азии; русский язык).
Ниже ролики: «залёт» = kind top, «обычный» = kind recent. Цифры: просмотры и кратность к медиане автора.

{items}

Напиши разбор по-русски, обычным текстом с короткими заголовками через «##», без жирного и без длинных тире:
## Залёты: для каждого — хук дословно (первые 1–2 фразы), тип хука (любопытство, против течения, цифра, признание, контраст, вопрос, история, список, авторитет, эмоция), структура (что за чем), чем держит до конца, призыв.
## Обычные: то же коротко.
## Чем залёты отличаются от обычных: 3–5 пунктов, только то, что видно по данным.
## Что взять Даше: 2–3 приёма под её нишу с примером хука на её тему.
Если транскрипта нет, опирайся на название и честно пометь «без текста»."""


def per_author(only: str | None) -> None:
    data = json.loads(LIB.read_text())
    OUT.mkdir(parents=True, exist_ok=True)
    by: dict[str, list] = {}
    for v in data["videos"]:
        by.setdefault(v["author"], []).append(v)
    for author, vs in by.items():
        if only and author != only:
            continue
        out = OUT / f"{author.lstrip('@').replace('/', '_')}.md"
        if out.exists():
            continue
        items = "\n\n".join(
            f"[{v['kind']}] {v['url']} | {v.get('views')} просм. | кратность {v.get('ratio_to_author_median')} | {v.get('duration')} с\n"
            f"Название: {v.get('title','')[:200]}\nТекст: {transcript(vid_id(v['url'])) or '(без текста)'}"
            for v in sorted(vs, key=lambda x: x["kind"] != "top"))
        text = ask(PROMPT.format(author=author, platform=vs[0]["platform"], items=items))
        if text:
            out.write_text(f"# {author}\n\n{text}\n")
            print("✓", author)
        else:
            print("✗", author)


def synth() -> None:
    parts = [p.read_text()[:3500] for p in sorted(OUT.glob("*.md"))]
    text = ask("Ниже разборы роликов ниши блогера Даши (ИИ, вайбкодинг, контент) по авторам. Собери свод по-русски, без жирного и длинных тире:\n"
               "## Что отличает залёты (8–12 закономерностей, у каждой: сколько авторов подтверждают, пример хука дословно с автором)\n"
               "## Типы хуков, которые залетают в нише (рейтинг)\n## Структуры, которые держат\n## Чего избегать\n## 10 хуков для Даши по этим закономерностям\n\n"
               + "\n\n---\n\n".join(parts))
    (HOME / "knowledge/cd/patterns.md").write_text("# Что залетает в нише: свод разборов (автоматически, tools/cd_breakdown.py)\n\n" + text + "\n")
    print("✓ patterns.md")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--only")
    ap.add_argument("--synth-only", action="store_true")
    ap.add_argument("--no-synth", action="store_true")
    a = ap.parse_args()
    if not a.synth_only:
        per_author(a.only)
    if not a.no_synth:
        synth()
