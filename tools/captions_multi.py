"""Подготовить шесть вариантов из caption в package.json для Студии."""
from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from factory.storage import atomic_text, file_lock

HASHTAG = re.compile(r"(?<![\w/#])#[^\W#]+")
SENTENCE_END = re.compile(r"(?<=[.!?…])\s+(?=[«\"(]*[A-ZА-ЯЁ0-9])")
TIKTOK_LIMIT = 150
SHORTS_TITLE_LIMIT = 70
GENERAL_TAGS = ("#видео", "#короткиевидео", "#видеоблог")
LINKEDIN_WORDS = {
    "хейтила": "критиковала",
    "хейтил": "критиковал",
    "заебал": "надоел",
    "заебала": "надоела",
    "заебало": "надоело",
    "пиздец": "кошмар",
    "хуёво": "плохо",
    "хуево": "плохо",
    "охуенно": "отлично",
    "ебаный": "ужасный",
    "ебаная": "ужасная",
    "дерьмо": "ерунда",
}
FILLERS = re.compile(r"\b(?:бля(?:ть|дь)?|сука|нахуй|блин)\b[,!]?\s*", re.IGNORECASE)
PROFANITY = re.compile(
    r"\b(?:\w*ху[йеяёию]\w*|\w*пизд\w*|(?:\w*[ъь]|за|вы|на|по|про|у|с|от|до|пере|о|об)?[её]б(?:а|л|н|у|и|ё|е)\w*|бляд\w*|блят\w*|пид[оа]р\w*|мудак\w*|мудил\w*)\b",
    re.IGNORECASE,
)
COMMENT_CTA = re.compile(r"^пиши(?:те)? в комментариях кодовое слово\b", re.IGNORECASE)


def shorten(text: str, limit: int) -> str:
    if len(text) <= limit:
        return text
    prefix = text[:limit]
    if not text[limit].isspace():
        prefix = prefix.rpartition(" ")[0]
    prefix = prefix.rstrip(" ,:;—-")
    return f"{prefix.rstrip(' .')[:limit - 1]}…" if prefix else text[:limit - 1] + "…"


def platform_tags(caption: str, old_tiktok: str, requested: list[str]) -> list[str]:
    tags = []
    seen = set()
    for tag in [*requested, *HASHTAG.findall(caption), *HASHTAG.findall(old_tiktok), *GENERAL_TAGS]:
        if not HASHTAG.fullmatch(tag):
            raise ValueError(f"Неверный хэштег {tag!r}, ожидается #слово")
        if tag.casefold() not in seen:
            tags.append(tag)
            seen.add(tag.casefold())
    topical = [tag for tag in tags if tag.casefold() not in GENERAL_TAGS]
    return topical[:5] if len(topical) >= 3 else tags[:3]


def linkedin_copy(paragraphs: list[str]) -> str:
    selected = []
    for paragraph in paragraphs:
        if COMMENT_CTA.match(paragraph) or re.search(r"(?m)^\s*(?:•|- )", paragraph):
            continue
        paragraph = re.sub(r"(?<=\w)\s+[\U0001F300-\U0001FAFF\ufe0f\u200d]+\s+(?=[А-ЯЁA-Z])", ". ", paragraph)
        clean = "".join(
            char for char in paragraph
            if unicodedata.category(char) != "So" and char not in "\u200d\ufe0f"
        )
        clean = re.sub(r"(?<!\()\){2,}", ".", clean)
        clean = re.sub(r"\s+", " ", clean).strip()
        clean = re.sub(r"\s+([.,!?])", r"\1", clean)
        clean = FILLERS.sub("", clean)
        clean = re.sub(r"\b[А-Яа-яЁё]+\b", replace_linkedin_word, clean)
        sentences = [line for line in SENTENCE_END.split(clean) if not PROFANITY.search(line)]
        clean = " ".join(sentences).strip()
        if any(char.isalnum() for char in clean):
            if clean[-1].isalnum():
                clean += "."
            selected.append(clean[0].upper() + clean[1:])
        if len(selected) == 2:
            break
    if not selected:
        raise ValueError("Для LinkedIn нужна нейтральная фраза в исходной подписи")
    return "\n\n".join(selected)


def replace_linkedin_word(match: re.Match[str]) -> str:
    original = match[0]
    replacement = LINKEDIN_WORDS.get(original.lower(), original)
    return replacement.capitalize() if original.istitle() else replacement


def variants(caption: str, old_tiktok: str, requested: list[str]) -> dict[str, str]:
    paragraphs = [
        part.strip() for part in re.split(r"\n\s*\n", HASHTAG.sub("", caption))
        if part.strip()
    ]
    if not paragraphs or not any(char.isalnum() for char in "".join(paragraphs)):
        raise ValueError("В caption отсутствует текст подписи")
    lead = " ".join(paragraphs[0].split())
    sentences = SENTENCE_END.split(lead)
    short = sentences[0]
    for sentence in sentences[1:]:
        if len(short) + 1 + len(sentence) > TIKTOK_LIMIT:
            break
        short += " " + sentence
    tags = platform_tags(caption, old_tiktok, requested)
    title = shorten(sentences[0], SHORTS_TITLE_LIMIT)
    description_parts = paragraphs
    if paragraphs[0].startswith(title):
        remainder = paragraphs[0][len(title):].lstrip()
        description_parts = [part for part in [remainder, *paragraphs[1:]] if part] or paragraphs
    description = "\n\n".join(description_parts)
    return {
        "instagram": caption,
        "tiktok": shorten(short, TIKTOK_LIMIT) + "\n\n" + " ".join(tags),
        "shorts": title + "\n\n" + description,
        "linkedin": linkedin_copy(paragraphs),
        "vk": caption,
        "facebook": caption,
    }


def update_package(path: Path, requested: list[str], write: bool) -> dict[str, str]:
    def generate() -> dict[str, str]:
        package = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(package, dict) or not isinstance(package.get("caption"), str):
            raise ValueError("В JSON требуется строковое поле caption")
        existing = package.get("captions") or {}
        if not isinstance(existing, dict) or not isinstance(existing.get("tiktok", ""), str):
            raise ValueError("Ожидается словарь captions со строкой tiktok")
        captions = variants(package["caption"], existing.get("tiktok", ""), requested)
        if write:
            package["captions"] = {**existing, **captions}
            atomic_text(path, json.dumps(package, ensure_ascii=False, indent=1) + "\n")
        return captions

    if write:
        with file_lock(path):
            return generate()
    return generate()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", type=Path, help="путь к package.json ролика")
    parser.add_argument("--tag", action="append", default=[], help="тематический #хэштег TikTok, можно повторить")
    parser.add_argument("--write", action="store_true", help="сохранить шесть вариантов в captions для Студии")
    args = parser.parse_args()
    try:
        result = update_package(args.package.resolve(), args.tag, args.write)
    except (OSError, ValueError) as error:
        parser.exit(1, f"{args.package}: {error}\n")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
