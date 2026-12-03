#!/usr/bin/env python3
"""Проверка русских субтитров. Аргументы — props.json, words.json или видео."""
import argparse
from functools import lru_cache
import json
from pathlib import Path
import re
import subprocess
import sys
import unicodedata

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from factory.paths import EVENTS_DIR, FACTORY, KNOWLEDGE, PROJECTS

VOICE = KNOWLEDGE / "cd/her-voice.md"
TOKEN = re.compile(r"[^\W\d_]+(?:[-‐‑][^\W\d_]+)*")
RUSSIAN = re.compile(r"[а-яё]", re.I)
RUSSIAN_WORD = re.compile(r"[а-яё]+", re.I)
KNOWN_JOINS = {"сегоднязавтра": "сегодня завтра", "тычитай": "ты читай", "вотвот": "вот-вот"}
PROPER = {
    word.casefold(): word
    for word in ("Россия России Россию Россией Москву Москва Москве Москвы Москвой "
                 "Вьетнам Вьетнама Вьетнаме Вьетнамом Корея Корее Кореи Корею Кореей "
                 "Даша Даши Даше Дашу Дашей Дарья Дарьи Дарье Дарью Дарьей "
                 "Инстаграм Инстаграма Инстаграме Телеграм Телеграме Телеграма "
                 "США РФ").split()
}
JXA = """
ObjC.import('AppKit');
function run(argv) {
    const checker = $.NSSpellChecker.sharedSpellChecker;
    if (!ObjC.deepUnwrap(checker.availableLanguages).includes('ru'))
        throw Error('Русский словарь отсутствует');
    const tag = $.NSSpellChecker.uniqueSpellDocumentTag;
    function misspelled(word) {
        const range = checker.checkSpellingOfStringStartingAtLanguageWrapInSpellDocumentWithTagWordCount(
            word, 0, 'ru', false, tag, null);
        return Number(range.length) > 0;
    }
    try {
        if (misspelled('сегодня') || !misspelled('щщъъфыжж'))
            throw Error('Русский словарь не прошёл контрольный запрос');
        return JSON.stringify(JSON.parse(argv[0]).filter(misspelled));
    } finally {
        checker.closeSpellDocumentWithTag(tag);
    }
}
"""


LEXICON_FILE = KNOWLEDGE / "cd/lexicon.json"


def lexicon():
    """Её лексикон (25.11): правильные слова и как их коверкает расшифровка."""
    try:
        data = json.loads(LEXICON_FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return set(), {}
    return ({w.casefold() for w in data.get("right", [])},
            {k.casefold(): v for k, v in data.get("wrong", {}).items()})


def spellcheck(words):
    if not words:
        return set()
    result = subprocess.run(
        ["/usr/bin/osascript", "-l", "JavaScript", "-e", JXA,
         json.dumps(sorted(set(words)), ensure_ascii=False)],
        capture_output=True, text=True, timeout=90,
    )
    if result.returncode or "findMisspelledWordInString received error" in result.stderr:
        reason = ("песочница блокирует службу NSSpellChecker"
                  if "Sandbox restriction" in result.stderr else result.stderr.strip())
        raise ValueError(reason or "osascript завершился с ошибкой")
    return set(json.loads(result.stdout))


@lru_cache(maxsize=1)
def voice_words():
    return {
        line.split("`")[1].casefold()
        for line in VOICE.read_text(encoding="utf-8").splitlines()
        if line.startswith("- Допуск субтитров: `")
    }


def spelling_source(path):
    if path.suffix.lower() == ".json":
        return path
    sidecars = [path.with_suffix(".props.json"), path.with_suffix(".words.json")]
    for candidate in sidecars:
        if candidate.is_file():
            return candidate
    target = path.resolve()
    for journal in sorted(EVENTS_DIR.glob("*.jsonl"), reverse=True):
        for line in reversed(journal.read_text(encoding="utf-8").splitlines()):
            if not line.strip():
                continue
            event = json.loads(line)
            if event["type"] != "video.version_rendered":
                continue
            data = event["data"]
            if not data.get("path") or Path(data["path"]).expanduser().resolve() != target:
                continue
            registered = data.get("plan_path")
            if not registered or registered.startswith("composition:"):
                raise ValueError("у версии в Базе нет пути к субтитрам")
            rendered_plan = FACTORY / registered
            sources = [rendered_plan]
            if rendered_plan.name == "plan.json":
                sources.insert(0, rendered_plan.with_name("props.json"))
            for source in sources:
                if source.is_file():
                    return source
            raise ValueError(f"файл плана версии не найден: {rendered_plan}")
    draft = re.fullmatch(r"нарезка-(.+?)-(?:HQ-)?(\d+)-этот", path.stem, re.I)
    if draft:
        folder = PROJECTS / "dadaria-reels/media/clip-inserts" / draft[1].lower() / draft[2]
        if (folder / "props.json").is_file():
            return folder / "props.json"
    raise ValueError("для видео не найден связанный props.json или именной файл субтитров")


def entries(rows, lowercase=False):
    for row in rows:
        if isinstance(row, str):
            yield row, None
            continue
        time = row.get("from")
        if time is None and row.get("startMs") is not None:
            time = row["startMs"] / 1000
        for field in ("text", "w", "small", "big"):
            value = row.get(field)
            if isinstance(value, str):
                yield value.lower() if lowercase else value, time


def caption_entries(data):
    if isinstance(data, list):
        yield from entries(data)
        return
    plan = data.get("plan", data)
    if "caps" in plan and "dur" in plan:
        for row in [*plan["caps"], *plan.get("accents", [])]:
            yield row["t"], row["s"]
        return
    ultra = plan.get("ultra") or {}
    mode = plan.get("capMode")
    if mode == "word" or plan.get("textStyle") == "korea":
        yield from entries(plan.get("words", []))
    elif mode != "ultra":
        yield from entries(plan.get("captions", []), lowercase=mode == "phrase-small")
        for group in plan.get("lists", []):
            for item in group.get("items", []):
                yield item.get("label", ""), group.get("from")
    phrases = ultra.get("phrases", []) if mode == "ultra" else plan.get("phrases", [])
    for phrase in phrases:
        yield from entries(phrase.get("words", []))
    yield from entries(ultra.get("accents", []))
    if not (mode or "captions" in plan or "phrases" in plan):
        yield from entries(plan.get("words", []))


def audit(path):
    """Возвращает путь, число русских слов, находки и ошибку словаря."""
    source = spelling_source(path)
    data = json.loads(source.read_text(encoding="utf-8-sig"))
    tokens = {}
    for text, time in caption_entries(data):
        for word in TOKEN.findall(unicodedata.normalize("NFC", text)):
            if RUSSIAN.search(word):
                tokens.setdefault(word, []).append(time)
    if not tokens and not any(text.strip() for text, _ in caption_entries(data)):
        raise ValueError("в источнике нет текста субтитров")
    allowed = voice_words()
    lex_right, lex_wrong = lexicon()
    allowed = set(allowed) | lex_right
    issues = {}
    candidates = set()
    tokens_for_parts = {}
    for word in tokens:
        lower = word.casefold()
        if lower in lex_wrong:
            issues[word] = f"её лексикон → {lex_wrong[lower]}"
        elif lower in PROPER:
            if word[0].islower() or (PROPER[lower].isupper() and word != PROPER[lower]):
                issues[word] = f"имя собственное → {PROPER[lower]}"
        elif lower in allowed:
            continue
        elif lower == "вваейб":
            issues[word] = "лишняя буква и опечатка → вайб"
        elif lower in KNOWN_JOINS:
            issues[word] = f"склейка → {KNOWN_JOINS[lower]}"
        else:
            parts = re.split("[-‐‑]", word)
            if any(RUSSIAN.search(part) and not RUSSIAN_WORD.fullmatch(part) for part in parts):
                issues[word] = "смешение кириллицы и других букв"
            elif all(RUSSIAN_WORD.fullmatch(part) for part in parts):
                candidates.add(word)
            else:
                # В Instagram-миграции русскую часть проверяем отдельно.
                candidates.update(part for part in parts if RUSSIAN_WORD.fullmatch(part))
                for part in parts:
                    if RUSSIAN_WORD.fullmatch(part):
                        tokens_for_parts.setdefault(part, []).extend(tokens[word])

    error = None
    try:
        bad = spellcheck(candidates)
    except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
        bad, error = set(), str(exc)

    for word in candidates:
        lower = word.casefold()
        reduced = re.sub(r"(.)\1+", r"\1", lower)
        if reduced != lower and (word in bad or reduced in allowed or re.search(r"(.)\1{2,}", lower)):
            issues[word] = "проверь повтор буквы"
        elif word in bad:
            issues[word] = "нет в русском словаре, проверь написание или склейку"
    locations = {word: tokens.get(word, []) + tokens_for_parts.get(word, []) for word in issues}
    messages = []
    ordered = sorted(issues.items(), key=lambda item: min(
        (t for t in locations[item[0]] if t is not None), default=-1))
    for word, reason in ordered:
        times = sorted({t for t in locations[word] if t is not None})
        where = ", ".join(f"{t:.2f} с" for t in times)
        messages.append(f"«{word}» — {reason}" + (f" ({where})" if where else ""))
    return source, sum(map(len, tokens.values())), messages, error


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", type=Path, nargs="+")
    args = parser.parse_args()
    code = 0
    for path in args.paths:
        try:
            source, count, issues, error = audit(path)
            print(f"{path.name} — {source} · {count} русских слов")
            for issue in issues:
                print(f"  {issue}")
            if error:
                print(f"  СТОП: словарная проверка недоступна — {error}")
                code = 2
            elif issues:
                code = max(code, 1)
        except (OSError, ValueError, TypeError, AttributeError) as exc:
            print(f"{path.name} — СТОП: {exc}")
            code = 2
    return code


if __name__ == "__main__":
    sys.exit(main())
