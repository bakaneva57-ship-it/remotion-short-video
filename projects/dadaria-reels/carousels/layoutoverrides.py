"""Положение блоков из Студии, общее для live HTML и bravesafe.render."""
from collections import Counter
from html import escape
from html.parser import HTMLParser
import json
from pathlib import Path
import re

_STYLE = re.compile(r'<style id="factory-layout-overrides">[^<]*</style>\n?')
_MARKER = re.compile(r' data-factory-layout="[^"]*"')
_TEXT_TAGS = {"h1", "h2", "h3", "h4", "h5", "h6", "p"}
_VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link",
         "meta", "param", "source", "track", "wbr"}


class _Blocks(HTMLParser):
    def __init__(self, page: str):
        super().__init__()
        self.offsets = [0, *(m.end() for m in re.finditer("\n", page))]
        self.counts = Counter()
        self.stack = []
        self.blocks = {}
        self.feed(page)
        self.close()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        classes = (attrs.get("class") or "").split()
        in_text = "tb" in classes or bool(self.stack and self.stack[-1][1])
        selector = None
        if "data-block" in attrs:
            value = attrs["data-block"]
            selector = f"[data-block={json.dumps(value, ensure_ascii=False)}]" if value else "[data-block]"
        elif "tb" in classes:
            selector = ".tb"
        elif "visual" in classes:
            selector = ".visual"
        elif "zone" in classes:
            selector = ".zone"
        elif in_text and tag in _TEXT_TAGS:
            selector = f".tb {tag}"
        if selector:
            index = self.counts[selector]
            self.counts[selector] += 1
            line, col = self.getpos()
            start = self.offsets[line - 1] + col
            self.blocks[f"{selector}:{index}"] = start + len(tag) + 1
        if tag not in _VOID:
            self.stack.append((tag, in_text))

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in _VOID:
            self.stack.pop()

    def handle_endtag(self, tag):
        for index in range(len(self.stack) - 1, -1, -1):
            if self.stack[index][0] == tag:
                del self.stack[index:]
                break


def load(folder: Path) -> dict:
    file = folder / "src/layout-overrides.json"
    try:
        return json.loads(file.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}


def clean(page: str) -> str:
    return _MARKER.sub("", _STYLE.sub("", page))


def blocks(page: str) -> dict:
    return _Blocks(clean(page)).blocks


def apply(page: str, offsets: dict, *, live: bool = False) -> str:
    page = clean(page)
    if not offsets and not live:
        return page

    rules = []
    for slot, (key, pos) in reversed(list(enumerate(_Blocks(page).blocks.items()))):
        moved = key in offsets
        if not moved and not live:
            continue
        dx = int(offsets[key]["dx"]) if moved else 0
        dy = int(offsets[key]["dy"]) if moved else 0
        marker = f' data-factory-layout="{slot}"'
        if live:
            marker += f' data-layout-key="{escape(key, quote=True)}" data-layout-dx="{dx}" data-layout-dy="{dy}"'
        page = page[:pos] + marker + page[pos:]
        if moved:
            rules.append(
                f'[data-factory-layout="{slot}"]{{'
                f'transform:translate({dx}px,{dy}px)}}'
            )

    if rules:
        style = '<style id="factory-layout-overrides">' + "".join(rules) + "</style>\n"
        # Сохраняем doctype первым, чтобы браузер не переключился в quirks mode.
        end = re.search(r"</head\s*>", page, re.I)
        if end:
            return page[:end.start()] + style + page[end.start():]
        return page + style
    return page


def apply_page(folder: Path, index: int, page: str) -> str:
    return apply(page, load(folder).get(f"{index:02d}", {}))
